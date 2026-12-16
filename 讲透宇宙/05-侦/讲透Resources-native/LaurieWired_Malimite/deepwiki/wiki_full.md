# Page: Introduction to Malimite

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Casks/malimite.rb](Casks/malimite.rb)
- [media/gatekeeper_allow.png](media/gatekeeper_allow.png)
- [media/malimite_dependencies.png](media/malimite_dependencies.png)
- [media/malimite_gatekeeper.png](media/malimite_gatekeeper.png)
- [media/malimite_ghidra_path.png](media/malimite_ghidra_path.png)
- [media/malimite_open.png](media/malimite_open.png)
- [pom.xml](pom.xml)
- [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java](src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java)

</details>



This guide provides comprehensive instructions for installing Malimite on macOS, Windows, and Linux platforms. It covers prerequisites, automated installation via Homebrew, manual setup, and the critical Ghidra library configuration required for decompilation.

## System Requirements

Before installing Malimite, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | macOS 10.14+, Windows 10+, Linux (Ubuntu 18.04+, Fedora 30+) |
| Java Runtime | Java 11 or newer (required) [pom.xml:13-14](), [Casks/malimite.rb:10]() |
| Ghidra | Version 10.0 or newer (recommended for decompilation) [Casks/malimite.rb:40-42]() |
| Build Tool | Maven (only if building from source) [pom.xml:1-178]() |

Sources: [pom.xml:13-14](), [Casks/malimite.rb:10](), [Casks/malimite.rb:40-42]()

## Installation Workflow

The following diagram illustrates the decision path for installing Malimite and its core dependencies.

### Installation Logic Flow
```mermaid
flowchart TD
    Start["Start Installation"] --> CheckOS{"Select Platform"}
    
    CheckOS -->|"macOS"| MacOptions{"Choose Method"}
    CheckOS -->|"Windows/Linux"| Manual["Manual Installation"]
    
    MacOptions -->|"Recommended"| Homebrew["Homebrew (Cask)"]
    MacOptions -->|"Alternative"| Manual
    
    Homebrew --> BrewInstall["brew install --cask malimite"]
    
    Manual --> Download["Download Malimite ZIP"]
    Download --> Extract["Extract Malimite-1-1.jar"]
    
    BrewInstall --> GhidraCheck{"Ghidra Installed?"}
    Extract --> GhidraCheck
    
    GhidraCheck -->|"No"| InstallGhidra["brew install --cask ghidra"]
    GhidraCheck -->|"Yes"| SetupLibs["GhidraSetup.setupGhidraLibs"]
    
    InstallGhidra --> SetupLibs
    SetupLibs --> End["Installation Complete"]
    
    subgraph "Code Entities"
    BrewInstall -.-> malimite_rb["Casks/malimite.rb"]
    SetupLibs -.-> GhidraSetup_java["GhidraSetup.java"]
    end
```
Sources: [Casks/malimite.rb:1-43](), [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:25-87]()

## macOS Installation via Homebrew

The `malimite.rb` Cask automates the deployment of the JAR and the creation of a shell wrapper.

### Installation Steps
1. **Install Malimite**:
   ```bash
   brew install --cask malimite
   ```
2. **Install Ghidra** (Recommended):
   ```bash
   brew install --cask ghidra
   ```

### Implementation Details
The Homebrew Cask performs the following:
- **Dependency**: Declares a dependency on `java` [Casks/malimite.rb:10]().
- **Postflight**: Moves the staged JAR to `${HOMEBREW_PREFIX}/libexec/malimite` [Casks/malimite.rb:13-17]().
- **Wrapper**: Generates a bash script at `${HOMEBREW_PREFIX}/bin/malimite` that executes `java -jar` with passed arguments [Casks/malimite.rb:19-23]().

Sources: [Casks/malimite.rb:10-23]()

## Manual Installation (Windows/Linux)

For non-macOS platforms, Malimite is distributed as a "fat" JAR containing all dependencies (managed via `maven-shade-plugin`).

### Setup Steps
1. Download `Malimite-1-1.zip` from the GitHub Releases page [Casks/malimite.rb:5]().
2. Extract the contents to a local directory.
3. Ensure Java 11 is available in your PATH.
4. Launch via command line:
   ```bash
   java -jar Malimite-1-1.jar
   ```

### Build-time Considerations
If you are building the JAR yourself, the `pom.xml` uses the `maven-shade-plugin` to package dependencies like `rsyntaxtextarea`, `flatlaf`, and `antlr4-runtime` [pom.xml:45-58](). It specifically excludes signature files (`META-INF/*.SF`, `*.RSA`) to prevent security exceptions when running the shaded JAR [pom.xml:148-158]().

Sources: [pom.xml:45-58](), [pom.xml:148-158](), [Casks/malimite.rb:5]()

## Ghidra Integration and Library Setup

Malimite requires a specific JSON library (`json-20210307.jar`) to be present in the Ghidra patch directory to facilitate communication between the Malimite UI and the Ghidra headless analyzer.

### Ghidra Library Injection Process
```mermaid
sequenceDiagram
    participant U as User/Admin
    participant GS as GhidraSetup.java
    participant G as Ghidra Filesystem
    participant R as Maven Central

    GS->>G: Check path [Ghidra/patch/]
    GS->>R: Download json-20210307.jar
    Note over GS, G: Attempting standard I/O
    alt Permission Denied
        GS->>U: Request Admin/Sudo
        U->>GS: Grant Permission
        GS->>G: sudo mkdir -p [patchDir]
        GS->>G: sudo cp [tempJar] [jsonJarPath]
    else Success
        GS->>G: Files.copy(in, jsonJarPath)
    end
```

### Implementation: GhidraSetup.java
The `GhidraSetup` class manages this requirement:
- **Download URL**: It fetches the library from `repo1.maven.org` [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:11]().
- **Pathing**: It targets the `Ghidra/patch` subdirectory within the user-provided Ghidra path [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:26]().
- **Privilege Escalation**: If standard file operations fail, it invokes `runAsAdmin` using `sudo` commands (`mkdir -p`, `cp`) to ensure the library is installed [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:43-69]().

Sources: [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:11-27](), [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:43-69]()

## Troubleshooting Common Issues

| Issue | Cause | Resolution |
|-------|-------|------------|
| **Gatekeeper Block** | macOS unsigned binary policy | Right-click Malimite in Finder and select "Open", or allow via System Settings > Privacy & Security [media/gatekeeper_allow.png](). |
| **Ghidra Path Error** | Incorrect directory selected | Ensure the path points to the root Ghidra folder (containing the `Ghidra` subfolder), not the executable [media/malimite_ghidra_path.png](). |
| **Permission Denied** | Lack of write access to Ghidra | Run Malimite as Administrator once to allow `GhidraSetup` to install required libs [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:43-47](). |
| **Java Version Mismatch** | Using Java < 11 | Verify version with `java -version`. Update to OpenJDK 11 or 17 [pom.xml:132](). |

Sources: [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:43-47](), [pom.xml:132](), [media/gatekeeper_allow.png](), [media/malimite_ghidra_path.png]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/Malimite.java](src/main/java/com/lauriewired/malimite/Malimite.java)
- [src/main/java/com/lauriewired/malimite/configuration/Config.java](src/main/java/com/lauriewired/malimite/configuration/Config.java)
- [src/main/java/com/lauriewired/malimite/ui/SafeMenuAction.java](src/main/java/com/lauriewired/malimite/ui/SafeMenuAction.java)
- [src/main/java/com/lauriewired/malimite/ui/SelectFile.java](src/main/java/com/lauriewired/malimite/ui/SelectFile.java)
- [src/main/java/com/lauriewired/malimite/ui/WrapLayout.java](src/main/java/com/lauriewired/malimite/ui/WrapLayout.java)

</details>



This guide provides step-by-step instructions for basic Malimite operations: opening files, initiating analysis, and navigating the decompilation interface. Malimite is designed as a specialized tool for iOS and macOS binary analysis, leveraging Ghidra for its decompilation engine.

## Launching and Initial Configuration

Malimite is a Java-based application that utilizes the `FlatLaf` look-and-feel library for its interface. Upon startup, the `Malimite` class initializes the global configuration and sets the theme.

```mermaid
graph TD
    subgraph "Initialization Flow"
    A["Malimite.main()"] --> B["new Config()"]
    B --> C["Load malimite.properties"]
    C --> D{"isMac()?"}
    D -- "Yes" --> E["Set apple.laf.useScreenMenuBar"]
    D -- "No" --> F["Skip macOS properties"]
    E --> G["FlatLaf.setup()"]
    F --> G
    G --> H["createAndShowGUI()"]
    end

    subgraph "Code Entities"
    B1["Config.java"]
    G1["FlatDarkLaf / FlatLightLaf"]
    H1["ApplicationMenu.java"]
    end

    B -- "Uses" --> B1
    G -- "Uses" --> G1
    H -- "Uses" --> H1
```

The landing screen serves as the primary entry point for new analysis tasks. It features a `JTextField` for the file path and a "Recent Projects" panel that dynamically populates based on the `projects.list` property in `malimite.properties`.

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:34-55](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:34-47](), [src/main/java/com/lauriewired/malimite/Malimite.java:175-184]()

## Opening Files for Analysis

Malimite supports opening IPA files, macOS `.app` bundles, and raw Mach-O binaries.

### File Selection Methods

| Method | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Manual Selection** | Uses `JFileChooser` via the "Select File" button. | [src/main/java/com/lauriewired/malimite/Malimite.java:158-163]() |
| **Drag and Drop** | Implemented via `DropTarget` and `DropTargetAdapter` on the main panel. | [src/main/java/com/lauriewired/malimite/Malimite.java:230-264]() |
| **Recent Projects** | Reads `config.getProjectPaths()` and generates clickable labels. | [src/main/java/com/lauriewired/malimite/Malimite.java:182-228]() |

### Drag-and-Drop Implementation
The drag-and-drop system specifically looks for `DataFlavor.javaFileListFlavor`. When a file is dropped, the `drop` method in the `DropTargetAdapter` extracts the file path and updates the `filePathText` field.

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:230-264](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:139-145]()

## The Analysis Lifecycle

When the "Analyze File" button is clicked, Malimite transitions from the landing screen to the `AnalysisWindow`. This process is orchestrated by `FileProcessing` and involves several stages.

```mermaid
sequenceDiagram
    participant U as User
    participant M as Malimite.java
    participant AW as AnalysisWindow.java
    participant DB as SQLiteDBHandler
    participant G as Ghidra (Headless)

    U->>M: Click "Analyze File"
    M->>AW: new AnalysisWindow(path, config)
    AW->>AW: startAnalysis()
    Note over AW: Extracts IPA/App
    AW->>AW: detectArchitecture()
    Note over AW: If Fat Binary, show selection
    AW->>DB: Initialize SQLite (WAL Mode)
    AW->>G: Launch DecompilerBridge
    G-->>AW: Return Decompiled JSON/C
    AW->>DB: Store Classes & Functions
    AW->>AW: updateTree()
```

### Universal Binary Handling
If a Mach-O file contains multiple architectures (a "Fat" binary), Malimite detects this during the initial processing phase. It parses the Mach-O headers and presents a selection dialog to the user, ensuring only the relevant architecture slice is sent to the decompiler.

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:186-232](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:760-827]()

## Navigating the Interface

Once analysis is complete, the `AnalysisWindow` provides a multi-pane environment for exploring the codebase.

### Tab Management (`SelectFile.java`)
Malimite uses a custom tab system implemented in `SelectFile.java` to manage open decompiled files.
*   **Active State**: Tabs track their active status via `FileTab.setActive(boolean)`.
*   **Scrolling**: If many files are open, `leftArrow` and `rightArrow` buttons handle horizontal scrolling within the `fileTabsPanel`.
*   **Dynamic Loading**: Clicking a tab triggers `setActiveFile(String filePath)`, which updates the main `RSyntaxTextArea` with the corresponding code from the database.

### The File and Class Tree
The left-hand sidebar contains a `JTree` that categorizes the application into:
1.  **Classes**: Hierarchical view of Obj-C/Swift classes and their methods.
2.  **Files**: The physical file structure of the app bundle (Resources, Plists, etc.).
3.  **Decompiled**: A flat list of all functions processed by the decompiler.

### Analysis Panels
The right-hand side contains collapsible panels for metadata:
*   **Mach-O Strings**: Strings extracted directly from the binary's data sections.
*   **Resource Strings**: Key-value pairs parsed from `.strings` and `.plist` files.
*   **Function Assist**: The interface for AI-assisted analysis (Summarization, Vulnerability detection).

Sources: [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:36-109](), [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:111-125](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:245-758]()

## Updating Preferences
Users can modify the environment via `PreferencesDialog`. Changes to the theme (Dark/Light) are applied reactively. The `Malimite.updateTheme(String theme)` method iterates through all open windows and recursively updates the UI component tree, specifically forcing a refresh on `RSyntaxTextArea` instances to reapply custom syntax highlighting.

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:99-123](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:100-105]()

---

# Page: User Interface Guide

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java](src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java)
- [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java](src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java)

</details>



This guide provides a comprehensive overview of Malimite's user interface, explaining the main components and how to use them effectively. It covers the main window layout, file navigation, code viewing capabilities, and specialized panels for analysis tasks.

For installation instructions, please see [Installation Guide](#1.1). For information on decompilation processes, see [Decompilation System](#3).

## Main Window Layout

Malimite's interface is designed to provide efficient navigation and analysis of iOS and macOS application binaries. The main window is managed by the `AnalysisWindow` class [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:93-93]().

The interface is divided into several key areas using nested `JSplitPane` components:

```mermaid
graph TD
    subgraph "AnalysisWindow (JFrame)"
        direction TB
        MenuBar["ApplicationMenu (JMenuBar)"]
        
        subgraph "mainSplitPane (JSplitPane)"
            direction LR
            LeftPanel["Left Panel (JPanel)"]
            
            subgraph "rightSplitPane (JSplitPane)"
                direction LR
                CenterPanel["Center Panel (JPanel)"]
                
                subgraph "rightVerticalSplitPane (JSplitPane)"
                    direction TB
                    FunctionAssist["functionAssistPanel (JPanel)"]
                    Strings["stringsPanel / resourceStringsPanel"]
                end
            end
        end
        
        StatusBar["statusPanel (JPanel)"]
    end

    %% Code Entity Mapping
    LeftPanel --- fileTree["fileTree (JTree)"]
    CenterPanel --- fileContentArea["fileContentArea (RSyntaxTextArea)"]
    FunctionAssist --- actionSelector["actionSelector (JComboBox)"]
    Strings --- stringsTable["stringsTable (JTable)"]
```

The interface is organized into a three-panel layout:

1.  **Left Panel**: Navigation and project overview. Contains the `fileTree` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100-100]() and `infoDisplay` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:128-128]().
2.  **Center Panel**: Code viewing and editing. Uses `RSyntaxTextArea` for syntax-highlighted code display [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:98-98]().
3.  **Right Panel**: Analysis tools. Includes `functionAssistPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:115-115]() for AI tasks and `stringsPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:116-116]() for binary string exploration.

For details, see [Main Window Layout](#2.1).

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:112-130](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:245-757]()

## Menu System

The `ApplicationMenu` class [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:17-17]() constructs the top-level menu bar. It provides access to global configurations, view toggles, and advanced analysis windows.

```mermaid
mindmap
  root((ApplicationMenu))
    File
      PreferencesDialog
      LibraryConfigDialog
      EditFunction
    View
      Expand_Collapse_Tree
      Line_Wrap
      Zoom_Controls
    Windows
      Search_In_File
      Search_In_Code
      Xrefs_ReferenceHandler
      EntrypointsDialog
    Help
      About
```

Key menu functionalities include:
*   **Preferences**: Managed via `PreferencesDialog` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:41-43]().
*   **Xrefs**: Invokes the `ReferenceHandler` to find cross-references for the current selection [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:154-166]().
*   **Search**: Toggles the in-file `searchPanel` or opens the global `SearchResultsDialog` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:126-144]().

For details, see [Menu System](#2.2).

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:28-189]()

## File Tree and Navigation

The `fileTree` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100-100]() is the primary navigation component. It is a `JTree` populated with nodes representing classes, files, and decompiled output.

*   **Classes Node**: Organized by class name, containing individual methods/functions.
*   **Files Node**: Reflects the physical structure of the analyzed IPA or APP bundle.
*   **Decompiled Node**: Populated during the `DynamicDecompile` process.

Navigation interactions are handled via `TreeSelectionListener` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:31-31](). Selecting a node triggers `updateFileContent`, which retrieves data from the `SQLiteDBHandler` or the file system.

For details, see [File Navigation](#2.3).

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:256-364](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100-100]()

## Code Display and Analysis

The central `fileContentArea` is an `RSyntaxTextArea` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:98-98](). It provides:
*   **Syntax Highlighting**: Configured via `SyntaxConstants.SYNTAX_STYLE_CPLUSPLUS` for decompiled code [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:62-62]().
*   **Function Editing**: Enabled via `AnalysisWindow.startEditing(path)` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:55-66]().

### AI-Assisted Analysis
The `functionAssistPanel` allows users to select an `AIBackend.Model` and an action (e.g., "Auto Fix", "Summarize") from the `actionSelector` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:159-159](). This bridges the UI to the AI analysis logic.

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:369-390](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:518-597]()

## Configuration and Preferences

User settings are managed through the `Config` class and the `PreferencesDialog`. These settings persist in `malimite.properties`.

Key configurable items:
*   **Ghidra Path**: Required for the `DecompilerBridge`.
*   **AI API Keys**: For OpenAI, Claude, and local models.
*   **Theme**: Support for Light and Dark modes.

For details, see [Configuration and Preferences](#2.4).

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:110-110](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:41-43]()

## Keyboard Shortcuts Reference

| Action | Shortcut | Code Reference |
|--------|----------|----------------|
| **Search in File** | `Ctrl+F` (or `Meta+F` on Mac) | [ApplicationMenu.java:126-131]() |
| **Search in Code** | `Ctrl+H` | [ApplicationMenu.java:133-144]() |
| **Show Xrefs** | `Ctrl+X` | [ApplicationMenu.java:154-166]() |
| **Edit Function** | `Ctrl+E` | [ApplicationMenu.java:55-66]() |
| **Toggle Right Panel** | `Ctrl+L` | [ApplicationMenu.java:146-150]() |
| **Zoom In/Out** | `Ctrl+Plus` / `Ctrl+Minus` | [ApplicationMenu.java:104-112]() |

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:41-166]()

---

# Page: Main Window Layout

# Main Window Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java](src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java)
- [src/main/java/com/lauriewired/malimite/ui/SafeMenuAction.java](src/main/java/com/lauriewired/malimite/ui/SafeMenuAction.java)
- [src/main/java/com/lauriewired/malimite/ui/SelectFile.java](src/main/java/com/lauriewired/malimite/ui/SelectFile.java)
- [src/main/java/com/lauriewired/malimite/ui/WrapLayout.java](src/main/java/com/lauriewired/malimite/ui/WrapLayout.java)

</details>



This page describes the main analysis window layout and core components of Malimite. It covers the organization of the user interface, key panels, implementation details, and their relationships.

## Overview

The Malimite analysis window, implemented in `AnalysisWindow.java`, provides an integrated environment for examining iOS and macOS applications. The main window is a singleton `JFrame` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:96]() divided into three primary sections using nested `JSplitPane` components: a left navigation panel, a central code display area, and a right utility panel that can be toggled.

### UI Component Hierarchy

The following diagram maps the logical layout to the specific Java Swing components and class members defined in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        MW["Main Window"]
        LT["Left Tree View"]
        CV["Code Viewer"]
        FA["Function Assist"]
        MS["Mach-O Strings"]
        RS["Resource Strings"]
    end

    subgraph "Code Entity Space"
        direction TB
        analysisFrame["analysisFrame (JFrame)"]
        mainSplitPane["mainSplitPane (JSplitPane)"]
        leftSplitPane["leftSplitPane (JSplitPane)"]
        rightSplitPane["rightSplitPane (JSplitPane)"]
        fileTree["fileTree (JTree)"]
        fileContentArea["fileContentArea (RSyntaxTextArea)"]
        functionAssistPanel["functionAssistPanel (JPanel)"]
        stringsPanel["stringsPanel (JPanel)"]
        resourceStringsPanel["resourceStringsPanel (JPanel)"]
        
        analysisFrame --> mainSplitPane
        mainSplitPane --> leftSplitPane
        mainSplitPane --> rightSplitPane
        
        leftSplitPane --> fileTree
        rightSplitPane --> fileContentArea
        rightSplitPane --> functionAssistPanel
        rightSplitPane --> stringsPanel
        rightSplitPane --> resourceStringsPanel
    end

    MW -.-> analysisFrame
    LT -.-> fileTree
    CV -.-> fileContentArea
    FA -.-> functionAssistPanel
    MS -.-> stringsPanel
    RS -.-> resourceStringsPanel
```

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:96-136]()

## Left Panel: Navigation and Metadata

The left panel is a vertical `JSplitPane` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:112]() containing the file hierarchy and application metadata.

### File Tree (`JTree`)
The `fileTree` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100]() uses a `DefaultTreeModel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:99]() to display three primary root nodes:
- **Classes**: Populated via `populateClassesNode()`, showing Objective-C/Swift classes and methods.
- **Decompiled**: Shows files processed through the `DynamicDecompile` [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:1]() engine.
- **Files**: Displays the raw bundle structure extracted from the IPA or Mach-O.

### Info Display (`JTextPane`)
The `infoDisplay` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:128]() shows metadata like Bundle ID, Version, and Team ID, extracted from the `InfoPlist` [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:1]() and `MobileProvision` [src/main/java/com/lauriewired/malimite/files/MobileProvision.java:1]() objects.

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:96-109](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:128-130]()

## Center Panel: Code Viewer and Tabs

The center area handles file display and multi-file navigation.

### File Tabs (`SelectFile`)
Managed by the `SelectFile` class, this component provides a browser-like tab interface. It consists of a `fileTabsContainer` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:28]() containing a `fileTabsPanel` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:29]() with `FlowLayout`. 
- **Tab Creation**: `SelectFile.addFile(TreePath path)` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:127]() creates a new `FileTab` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:36]().
- **Tab Scrolling**: Uses `leftArrow` and `rightArrow` buttons [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:30-31]().

### Code Content Area (`RSyntaxTextArea`)
The `fileContentArea` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:98]() is an `RSyntaxTextArea` wrapped in an `RTextScrollPane` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:63](). 
- **Syntax Highlighting**: Configured via `SyntaxConstants.SYNTAX_STYLE_CPLUSPLUS` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:62]().
- **Search Integration**: The `searchPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:150]() interacts with this area, storing `searchResults` as a `List<Integer>` of offsets [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:156]().

Sources: [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:25-125](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:149-156]()

## Right Panel: Analysis Utilities

The right side of the window uses a `rightVerticalSplitPane` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:114]() to host specialized analysis panels.

### Function Assist Panel
The `functionAssistPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:115]() provides the AI interface.
- **Model Selection**: Uses `actionSelector` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:159]() to choose between AI operations (Summarize, Fix, etc.).
- **Backend**: Interfaces with `AIBackend` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:1]() to send code snippets to configured LLMs.

### Strings Panels
Two dedicated panels manage string analysis:
1. **Mach-O Strings**: `stringsPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:116]() displays strings from the binary.
2. **Resource Strings**: `resourceStringsPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:134]() displays strings from `.strings` and `.plist` files, parsed via `ResourceParser` [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:1]().

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:113-117](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:132-136]()

## Data Flow and Interaction

The following diagram illustrates how user interactions in the UI trigger data retrieval from the database and updates to the view.

```mermaid
sequenceDiagram
    participant User
    participant Tree as fileTree (JTree)
    participant DB as SQLiteDBHandler
    participant Editor as fileContentArea (RSyntaxTextArea)
    participant Tabs as SelectFile

    User->>Tree: Double-click Class Node
    Tree->>DB: query class source code
    DB-->>Tree: return source string
    Tree->>Tabs: addFile(TreePath)
    Tabs->>Editor: setText(sourceCode)
    Tabs->>Editor: setSyntaxEditingStyle()
```

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100-104](), [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:127-159]()

## Window Management and Lifecycle

- **Initialization**: `AnalysisWindow.show(File file, Config configInstance)` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:186]() is the entry point, which resets previous state and initializes the `JFrame`.
- **Teardown**: `closeWindow()` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:162]() explicitly nullifies static references to UI components and database handlers to prevent memory leaks.
- **Concurrency**: Long-running analysis tasks use `SwingWorker` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:28]() to keep the UI responsive, updating the `processingBar` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:124]() on the Event Dispatch Thread (EDT).

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:162-200]()

---

# Page: Menu System

# Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java](src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java)
- [src/main/java/com/lauriewired/malimite/ui/EntrypointsDialog.java](src/main/java/com/lauriewired/malimite/ui/EntrypointsDialog.java)

</details>



## Purpose and Scope

This document covers the Menu System in Malimite, which provides users with access to the application's features through a traditional menu bar interface. The Menu System organizes commands and functions into logical categories, enabling users to navigate, search, view, and manipulate decompiled code. It acts as the primary orchestration layer for invoking dialogs such as `PreferencesDialog`, `LibraryConfigDialog`, and `EntrypointsDialog`.

## Menu Structure Overview

The Malimite Menu System consists of four main menus: File, View, Windows, and Help. Each menu contains commands organized by function, with keyboard shortcuts provided for commonly used operations.

Title: Menu Hierarchy and Code Associations
```mermaid
graph TD
    MenuBar["JMenuBar"]
    FileMenu["JMenu: 'File'"]
    ViewMenu["JMenu: 'View'"]
    WindowsMenu["JMenu: 'Windows'"]
    HelpMenu["JMenu: 'Help'"]
    
    MenuBar --> FileMenu
    MenuBar --> ViewMenu
    MenuBar --> WindowsMenu
    MenuBar --> HelpMenu
    
    FileMenu --> FilePrefs["PreferencesDialog.show()"]
    FileMenu --> FileClose["parentFrame.dispose()"]
    FileMenu --> FileLib["LibraryConfigDialog.show()"]
    FileMenu --> FileEdit["AnalysisWindow.startEditing()"]
    
    ViewMenu --> ViewExpand["NodeOperations.expandAllTreeNodes()"]
    ViewMenu --> ViewCollapse["NodeOperations.collapseAllTreeNodes()"]
    ViewMenu --> ViewWrap["RSyntaxTextArea.setLineWrap()"]
    ViewMenu --> ViewZoomIn["AnalysisWindow.zoomIn()"]
    ViewMenu --> ViewZoomOut["AnalysisWindow.zoomOut()"]
    
    WindowsMenu --> WinSearch["AnalysisWindow.toggleSearchPanel()"]
    WindowsMenu --> WinCode["SearchResultsDialog.show()"]
    WindowsMenu --> WinXref["ReferenceHandler.handleReferenceRequest()"]
    WindowsMenu --> WinEntry["EntrypointsDialog.show()"]
```
Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:28-35](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:41-66](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:126-172]()

## Menu Implementation

The Menu System is implemented in the `ApplicationMenu` class [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:17-17](). It maintains references to the `parentFrame`, the `fileTree` (JTree), and the `config` (Config) to execute context-aware actions [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:18-20]().

Title: ApplicationMenu Class Relationships
```mermaid
classDiagram
    class ApplicationMenu {
        -JFrame parentFrame
        -JTree fileTree
        -Config config
        +createMenuBar() JMenuBar
        -createFileMenu() JMenu
        -createViewMenu() JMenu
        -createWindowsMenu() JMenu
        -createHelpMenu() JMenu
    }
    ApplicationMenu ..> AnalysisWindow : invokes static methods
    ApplicationMenu ..> NodeOperations : manipulates JTree
    ApplicationMenu ..> SQLiteDBHandler : passes to dialogs
```
Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:17-26](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:59-59](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:77-77]()

## File Menu

The File menu contains commands related to application and file management.

| Command | Implementation | Shortcut |
|---------|-------------|------------------|
| Preferences | `PreferencesDialog.show(parentFrame, config)` | `CTRL_DOWN_MASK + VK_COMMA` |
| Close Window | `parentFrame.dispose()` | `CTRL_DOWN_MASK + VK_W` |
| Configure Libraries | `LibraryConfigDialog.show(parentFrame, config)` | - |
| Edit Function | `AnalysisWindow.startEditing(path)` | `CTRL_DOWN_MASK + VK_E` |

The "Edit Function" logic includes a validation check: the selected `TreePath` must have a depth of 4 and reside under the "Classes" node [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:56-58]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:37-69]()

## View Menu

The View menu handles UI state and text rendering options for the `RSyntaxTextArea`.

*   **Tree Operations**: Uses `NodeOperations` to traverse and modify the `fileTree` state (Expand/Collapse All) [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:76-86]().
*   **Text Wrapping**: Toggles `setLineWrap` and `setWrapStyleWord` on the `RSyntaxTextArea` instance retrieved from `AnalysisWindow.getFileContentArea()` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:94-98]().
*   **Zooming**: Forwards calls to `AnalysisWindow.zoomIn()`, `zoomOut()`, and `resetZoom()` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:104-117]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:71-120]()

## Windows Menu

The Windows menu provides access to specialized analysis tools and panels.

*   **Search in Code**: Triggers a `JOptionPane.showInputDialog` and passes the resulting term to `SearchResultsDialog.show()` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:133-141]().
*   **Xrefs (Cross-references)**: Collects context (current class, function, and executable) from `AnalysisWindow` and invokes `ReferenceHandler.handleReferenceRequest()` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:154-166]().
*   **Entrypoints**: Opens the `EntrypointsDialog` which scans the database for known iOS/macOS lifecycle methods like `applicationDidFinishLaunching` or `viewDidLoad` [src/main/java/com/lauriewired/malimite/ui/EntrypointsDialog.java:12-45]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:122-175](), [src/main/java/com/lauriewired/malimite/ui/EntrypointsDialog.java:47-48]()

## Entrypoints Logic

The `EntrypointsDialog` class defines a static set `ENTRYPOINT_FUNCTIONS` containing 30+ standard Apple framework entry points [src/main/java/com/lauriewired/malimite/ui/EntrypointsDialog.java:13-45](). It queries the `SQLiteDBHandler` via `getAllClassesAndFunctions()` and filters the results against this set [src/main/java/com/lauriewired/malimite/ui/EntrypointsDialog.java:63-75]().

Title: Entrypoint Detection Flow
```mermaid
sequenceDiagram
    participant Menu as ApplicationMenu
    participant EPDialog as EntrypointsDialog
    participant DB as SQLiteDBHandler
    participant UI as AnalysisWindow

    Menu->>EPDialog: show(parentFrame, dbHandler)
    EPDialog->>DB: getAllClassesAndFunctions()
    DB-->>EPDialog: Map<String, List<String>>
    Note over EPDialog: Filter functions against ENTRYPOINT_FUNCTIONS set
    EPDialog->>EPDialog: Sort by Class/Function
    EPDialog-->>User: Display JTable
    User->>EPDialog: Double-click Row
    EPDialog->>UI: showFileContent("Classes/ClassName/FuncName")
```
Sources: [src/main/java/com/lauriewired/malimite/ui/EntrypointsDialog.java:47-116]()

## Platform-Specific Adaptations

Malimite adjusts menu behavior based on the host OS using `config.isMac()`. This primarily affects the "Search" and "Right Panel" keyboard shortcuts, switching between `META_DOWN_MASK` (Command) and `CTRL_DOWN_MASK` (Control) [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:130-130](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:149-149]().

## Keyboard Shortcuts Summary

| Menu | Command | Windows/Linux | macOS |
|------|---------|---------------|-------|
| File | Preferences | Ctrl+, | Ctrl+, |
| File | Close Window | Ctrl+W | Ctrl+W |
| File | Edit Function | Ctrl+E | Ctrl+E |
| View | Expand All | Ctrl+E | Ctrl+E |
| View | Collapse All | Ctrl+C | Ctrl+C |
| View | Line Wrap | Alt+W | Alt+W |
| View | Zoom In | Ctrl+= | Ctrl+= |
| View | Zoom Out | Ctrl+- | Ctrl+- |
| Windows | Search | Ctrl+F | Command+F |
| Windows | Search in Code | Ctrl+H | Ctrl+H |
| Windows | Right Panel | Ctrl+L | Command+L |
| Windows | Xrefs | Ctrl+X | Ctrl+X |

*Note: There is a known shortcut overlap between "Edit Function" and "Expand All" (both Ctrl+E) [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:66](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:78]().*

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:43-165]()

---

# Page: File Navigation

# File Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java](src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java)
- [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java](src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java](src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java](src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java)
- [src/main/java/com/lauriewired/malimite/ui/SafeMenuAction.java](src/main/java/com/lauriewired/malimite/ui/SafeMenuAction.java)
- [src/main/java/com/lauriewired/malimite/ui/SelectFile.java](src/main/java/com/lauriewired/malimite/ui/SelectFile.java)
- [src/main/java/com/lauriewired/malimite/ui/WrapLayout.java](src/main/java/com/lauriewired/malimite/ui/WrapLayout.java)

</details>



This document explains how to navigate files in Malimite, manage file tabs, and locate references within the codebase. It focuses on the UI components and interactions that enable efficient navigation through decompiled code. For information about the main window layout, see [Main Window Layout](), and for menu system navigation, see [Menu System]().

## File Tab System

Malimite provides a tab-based file navigation system that allows you to open multiple files simultaneously and switch between them. Each open file appears as a tab at the top of the code editor panel. This system is managed by the `SelectFile` class.

### Code Entity Mapping: Tab Management
The following diagram maps the logical UI components of the tab system to their corresponding class members and types in the codebase.

| Logical Component | Code Entity | Type |
| :--- | :--- | :--- |
| **Tab Container** | `fileTabsContainer` | `JPanel` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:28]() |
| **Tab Row** | `fileTabsPanel` | `JPanel` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:29]() |
| **Individual Tab** | `FileTab` | `private static class` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:36]() |
| **Open Files Registry** | `openFiles` | `Map<String, FileTab>` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:26]() |
| **Tab Order** | `fileOrder` | `List<String>` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:27]() |

```mermaid
flowchart TD
    User["User"] -->|"Clicks on file"| FileTree["fileTree (JTree)"]
    FileTree -->|"Triggers"| SelectFile["SelectFile.addFile()"]
    SelectFile -->|"Instantiates"| FileTab["FileTab (JPanel)"]
    SelectFile -->|"Updates"| TabsPanel["fileTabsPanel"]
    SelectFile -->|"Notifies"| Analysis["AnalysisWindow.showFileContent()"]
    Analysis -->|"Sets text in"| CodeEditor["fileContentArea (RSyntaxTextArea)"]
    
    subgraph "SelectFile State"
        FileTab -->|"label"| NameLabel["nameLabel"]
        FileTab -->|"label"| CloseButton["closeButton"]
        SelectFile -->|"Registry"| OpenFiles["openFiles (HashMap)"]
        SelectFile -->|"Sequence"| FileOrder["fileOrder (ArrayList)"]
        SelectFile -->|"Pointer"| ActiveFile["activeFile (String)"]
    end
```

Sources: [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:25-40](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:98-100]()

### Opening and Switching Files
When a user selects a node in the `fileTree`, the `addFile(TreePath path)` method is invoked [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:127](). 

1. **Path Resolution**: The `buildPathFromNode` utility converts the `TreePath` into a string identifier [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:130]().
2. **Deduplication**: It checks `openFiles.containsKey(filePath)` to prevent duplicate tabs [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:141]().
3. **Activation**: The `setActiveFile(filePath)` method handles visual highlighting of the tab and calls `AnalysisWindow.showFileContent()` to load the code into the `RSyntaxTextArea` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:185-195]().

### Tab Interactions
*   **Selection**: Left-clicking a `FileTab` triggers `setActiveFile` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:70]().
*   **Closing**: Clicking the `closeButton` (×) or middle-clicking the tab (Mouse Button 2) calls `closeFile(filePath)` [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:66-88]().
*   **Scrolling**: If the number of tabs exceeds the viewable area, `leftArrow` and `rightArrow` buttons adjust the `scrollPosition` and re-render the panel [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:112-122]().

Sources: [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:63-90](), [src/main/java/com/lauriewired/malimite/ui/SelectFile.java:111-125]()

## Cross-Reference (Xref) Navigation

Malimite allows users to jump between call sites and definitions using the cross-reference system. This is primarily handled by `ReferenceHandler` and `ReferencesDialog`.

### Finding References
Navigation is triggered via the `x` key or a menu action. The `ReferenceHandler` identifies the symbol under the cursor or the current selection using `IDENTIFIER_PATTERN` (`[a-zA-Z_$][a-zA-Z0-9_$]*`) [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:13-38]().

```mermaid
sequenceDiagram
    participant U as User
    participant RH as ReferenceHandler
    participant RD as ReferencesDialog
    participant DB as SQLiteDBHandler
    participant AW as AnalysisWindow
    
    U->>RH: Presses 'x' in RSyntaxTextArea
    RH->>RH: getWordAtCursor()
    RH->>RD: show(parent, dbHandler, symbol, ...)
    RD->>DB: isFunctionName(symbol)
    RD->>DB: getLocalVariableReferences(...)
    DB-->>RD: List<Map<String, String>>
    RD->>U: Displays JTable with results
    U->>RD: Double-click row
    RD->>AW: showFileContent(targetPath)
    AW->>AW: fileContentArea.setCaretPosition(lineOffset)
```

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:15-44](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:19-123](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:15-24]()

### The References Dialog
The `ReferencesDialog` dynamically adjusts its schema based on whether the selected identifier is a function or a local variable [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:29-46]().

*   **Variable Mode**: Displays "Type", "Variable", "Function", and "Line". It queries the `TypeInformation` and `LocalVariableReferences` tables [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:133-140]().
*   **Function Mode**: Displays "Type", "Source", "Target", and "Line". It queries the `FunctionReferences` table via `dbHandler.getFunctionCrossReferences()` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:190]().

### Navigating to a Reference
When a user double-clicks a row in the `referencesTable`, the `handleDoubleClick` method is executed [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:108-115](). It resolves the file path and line number from the table model and instructs `AnalysisWindow` to update the view [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:214-261]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-146](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:156-205]()

## Navigation Shortcuts

Keyboard interactions are centralized in `KeyboardShortcuts` and attached to the `RSyntaxTextArea` instance.

| Key | Action | Implementation |
| :--- | :--- | :--- |
| `x` | Show References | `showReferencesForSelectedWord` [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:17-24]() |
| `Enter` (Table) | Navigate | `handleDoubleClick` in `ReferencesDialog` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:108]() |

The `KeyboardShortcuts.showReferencesForSelectedWord` method retrieves the current class context via `AnalysisWindow.getCurrentClassName()` to ensure the database query is scoped correctly [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:46-55]().

Sources: [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:12-56](), [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:15-24]()

---

# Page: Configuration and Preferences

# Configuration and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/configuration/Config.java](src/main/java/com/lauriewired/malimite/configuration/Config.java)
- [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java](src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java)
- [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java](src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java)
- [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java](src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java)

</details>



This page documents Malimite's configuration system, explaining how to customize application settings and preferences. It covers the core configuration manager, preference dialog, library configuration, and how these components interact to provide a customizable environment for analyzing iOS and macOS applications.

## Configuration System Overview

Malimite uses a property-based configuration system that stores user preferences in a properties file named `malimite.properties` [src/main/java/com/lauriewired/malimite/configuration/Config.java:15](). The configuration system is managed by the `Config` class [src/main/java/com/lauriewired/malimite/configuration/Config.java:13](), which handles several types of settings:

- **UI Settings**: Application theme (dark/light) [src/main/java/com/lauriewired/malimite/configuration/Config.java:17]()
- **Environment Settings**: Ghidra installation path [src/main/java/com/lauriewired/malimite/configuration/Config.java:16]()
- **AI Integration**: API keys for AI services (encrypted) and local model URL [src/main/java/com/lauriewired/malimite/configuration/Config.java:19-21]()
- **Project Management**: Recently opened project paths [src/main/java/com/lauriewired/malimite/configuration/Config.java:22]()
- **Library Definitions**: Custom library configurations for decompilation optimization [src/main/java/com/lauriewired/malimite/configuration/Config.java:23-24]()

### Configuration Architecture

The following diagram illustrates the relationship between the configuration handler and the UI components.

**Configuration Class Relationships**
```mermaid
classDiagram
    class "Config" {
        -Properties properties
        -String configDirectory
        -String ghidraPath
        -String theme
        -String encryptedOpenAIApiKey
        -String encryptedClaudeApiKey
        +loadConfig()
        +saveConfig()
        +getGhidraPath()
        +setGhidraPath()
        +getTheme()
        +setTheme()
        +getOpenAIApiKey()
        +setOpenAIApiKey()
        +getLocalModelUrl()
        +setLocalModelUrl()
        +getAddedLibraries()
        +getRemovedLibraries()
        +addLibrary(String)
        +removeLibrary(String)
    }
    
    class "malimite.properties" {
        ghidra.path
        app.theme
        os.type
        openai.api.key.encrypted
        claude.api.key.encrypted
        local.model.url
        projects.list
        libraries.added
        libraries.removed
    }
    
    class "PreferencesDialog" {
        +show(JFrame, Config)
    }
    
    class "LibraryConfigDialog" {
        +show(JFrame, Config)
    }
    
    class "LibraryDefinitions" {
        +getDefaultLibraries()
        +getActiveLibraries(Config)
    }
    
    "Config" --> "malimite.properties" : "reads/writes via properties.load()/store()"
    "PreferencesDialog" --> "Config" : "modifies via set methods"
    "LibraryConfigDialog" --> "Config" : "modifies via addLibrary/removeLibrary"
    "LibraryConfigDialog" --> "LibraryDefinitions" : "retrieves active list"
    "LibraryDefinitions" --> "Config" : "queries added/removed lists"
```
Sources: [src/main/java/com/lauriewired/malimite/configuration/Config.java:13-211](), [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java:9-150](), [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java:9-106]()

The `Config` class provides the following key functions:
1. **Loading configuration**: Reads settings from `malimite.properties` using `properties.load(fis)` [src/main/java/com/lauriewired/malimite/configuration/Config.java:53]().
2. **Saving configuration**: Writes settings to disk using `properties.store(fos, ...)` [src/main/java/com/lauriewired/malimite/configuration/Config.java:68]().
3. **Securing sensitive data**: Encrypts API keys using `KeyEncryption.encrypt(key)` before storing them in the properties object [src/main/java/com/lauriewired/malimite/configuration/Config.java:115]().

## Preferences Dialog

The `PreferencesDialog` provides a graphical interface for modifying core configuration settings. It is invoked via the `show` method [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java:12]().

**Preferences Data Flow**
```mermaid
flowchart TD
    subgraph "PreferencesDialog_UI"
        direction LR
        ThemeSelector["JComboBox themeComboBox"] --> ThemeValue["'dark' / 'light'"]
        GhidraPathField["JTextField ghidraPathField"] --> PathValue["String path"]
        BrowseButton["JButton browseButton"] --> FileChooser["JFileChooser (DIRECTORIES_ONLY)"]
        FileChooser --> GhidraPathField
        OpenAIKeyField["JPasswordField openaiKeyField"] --> RawKey["char[] password"]
        LocalModelURL["JTextField localModelUrlField"] --> URLValue["String url"]
        SaveButton["JButton saveButton"] --> SaveLogic["Action Listener"]
    end
    
    SaveLogic -->|"config.setTheme()"| ConfigObj["Config Object"]
    SaveLogic -->|"config.setGhidraPath()"| ConfigObj
    SaveLogic -->|"config.setOpenAIApiKey()"| ConfigObj
    SaveLogic -->|"config.saveConfig()"| ConfigObj
    
    SaveLogic -->|"GhidraSetup.setupGhidraLibs()"| GhidraFS["Ghidra Installation Directory"]
    SaveLogic -->|"Malimite.updateTheme()"| AppUI["Global UI Theme Update"]
```
Sources: [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java:28-131](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:78-137]()

### Key Settings in PreferencesDialog
- **Theme**: Controls the `app.theme` property. Changing this triggers `Malimite.updateTheme(newTheme)` [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java:127]().
- **Ghidra Path**: Updates `ghidra.path`. If changed, the dialog triggers `GhidraSetup.setupGhidraLibs(newGhidraPath)` to ensure required JSON dependencies are present in the Ghidra environment [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java:113]().
- **AI Integration**:
    - **OpenAI API Key**: Stored as `openai.api.key.encrypted` [src/main/java/com/lauriewired/malimite/configuration/Config.java:19]().
    - **Local Model URL**: Defaults to `http://localhost:1234/v1/chat/completions` [src/main/java/com/lauriewired/malimite/configuration/Config.java:131]().

## Library Configuration

The `LibraryConfigDialog` allows users to define prefixes for classes that should be treated as external libraries. Classes matching these prefixes are skipped during heavy decompilation tasks to optimize performance [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java:21-25]().

### Logic and Persistence
The system maintains three lists to determine the active library set:
1. **Default Libraries**: Hardcoded list in `LibraryDefinitions.DEFAULT_LIBRARIES` [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:12-59]().
2. **Added Libraries**: Custom prefixes stored in the `libraries.added` property [src/main/java/com/lauriewired/malimite/configuration/Config.java:23]().
3. **Removed Libraries**: Default prefixes the user has chosen to ignore, stored in `libraries.removed` [src/main/java/com/lauriewired/malimite/configuration/Config.java:24]().

The final active set is calculated by `LibraryDefinitions.getActiveLibraries(config)`:
- Start with `DEFAULT_LIBRARIES`.
- Subtract `config.getRemovedLibraries()`.
- Add `config.getAddedLibraries()`.
- Sort the result alphabetically [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:66-79]().

### Default Library Categories
Malimite includes over 50 default iOS/macOS frameworks:

| Category | Example Libraries (Prefixes) |
|----------|------------------|
| **UI Frameworks** | `UIKit`, `SwiftUI`, `QuartzCore`, `SceneKit` |
| **System/Data** | `Foundation`, `CoreData`, `SystemConfiguration`, `Security` |
| **Media/Vision** | `AVFoundation`, `CoreImage`, `Vision`, `ARKit` |
| **Specialized** | `HealthKit`, `HomeKit`, `StoreKit`, `AppTrackingTransparency` |

Sources: [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:12-59]()

## Configuration File Structure

The `malimite.properties` file uses the standard Java Properties format. Key-value pairs are persisted as follows:

| Property Key | Config Class Constant | Description |
|--------------|-----------------------|-------------|
| `ghidra.path` | `GHIDRA_PATH_KEY` | Root directory of Ghidra installation |
| `app.theme` | `THEME_KEY` | UI theme: `dark` or `light` |
| `os.type` | `OS_TYPE_KEY` | Detected OS (win, mac, nix) |
| `openai.api.key.encrypted` | `ENCRYPTED_OPENAI_API_KEY` | Encrypted OpenAI string |
| `local.model.url` | `LOCAL_MODEL_URL` | Endpoint for local LLMs (e.g., LM Studio) |
| `projects.list` | `PROJECTS_LIST_KEY` | Pipe-separated (`\|`) list of recent projects |
| `libraries.added` | `ADDED_LIBRARIES_KEY` | Pipe-separated custom library prefixes |
| `libraries.removed` | `REMOVED_LIBRARIES_KEY` | Pipe-separated removed default prefixes |

Sources: [src/main/java/com/lauriewired/malimite/configuration/Config.java:15-24](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:144-168]()

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/configuration/Project.java](src/main/java/com/lauriewired/malimite/configuration/Project.java)
- [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java](src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java)
- [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java](src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java)
- [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java](src/main/java/com/lauriewired/malimite/utils/PlistUtils.java)

</details>



The Decompilation System is the core component of Malimite responsible for converting iOS and macOS Mach-O executables into readable code. This document covers the technical architecture of how Malimite interfaces with Ghidra, processes Mach-O binaries, and makes the decompiled code available for analysis.

## Overview

The Decompilation System takes Mach-O executables from iOS or macOS applications and performs the following operations:

1. Extracts architecture-specific slices from universal binaries if necessary.
2. Interfaces with Ghidra to perform decompilation via `GhidraProject`.
3. Processes decompiled output and extracts metadata through a socket-based bridge.
4. Handles Swift symbol detection and demangling.
5. Organizes code into a class and function hierarchy.
6. Stores all data in a SQLite database via `SQLiteDBHandler` for retrieval by the UI.

The system is designed to work across multiple platforms and supports both Swift and Objective-C codebases.

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:25-46](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:32-105]()

## Architecture

The Decompilation System follows a layered architecture that separates concerns between the UI interaction, processing logic, and data storage.

**System Component Mapping**
```mermaid
flowchart TD
    subgraph "UI Layer"
        UI["AnalysisWindow"] -- "Initiates decompilation" --> DD["DynamicDecompile"]
        DD -- "Updates UI" --> FileTree["JTree (fileTree)"]
    end
    
    subgraph "Processing Layer"
        DD -- "Controls process" --> GP["GhidraProject"]
        DD -- "Creates" --> MachoObj["Macho Object"]
        MachoObj -- "Provides binary info" --> GP
        GP -- "Executes" --> GHA["Ghidra analyzeHeadless"]
        GP -- "Communicates via socket" --> GS["DumpClassData.java (Ghidra Script)"]
        GS -- "Extracts data" --> CD["Class Data"]
        GS -- "Extracts data" --> FD["Function Data"]
        GS -- "Extracts data" --> SD["String Data"]
    end
    
    subgraph "Data Layer"
        GP -- "Stores data" --> DBH["SQLiteDBHandler"]
        DBH -- "Persists" --> SQLite[(SQLite Database)]
    end
    
    subgraph "Configuration"
        LD["LibraryDefinitions"] -- "getActiveLibraries()" --> GP
        Conf["Config"] -- "getAnalyzeHeadlessPath()" --> GP
    end
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:35-46](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:35-99](), [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:71-75]()

## Decompilation Workflow

The decompilation process is orchestrated by `DynamicDecompile`, which utilizes a `SwingWorker` to perform heavy lifting off the Event Dispatch Thread (EDT).

**Decompilation Sequence**
```mermaid
sequenceDiagram
    participant UI as "AnalysisWindow"
    participant DD as "DynamicDecompile"
    participant Macho as "Macho"
    participant GP as "GhidraProject"
    participant Ghidra as "Ghidra Headless"
    participant Script as "DumpClassData.java"
    participant DB as "SQLiteDBHandler"
    
    UI->>DD: decompileFile()
    Note over DD: Shows JDialog progress
    DD->>Macho: new Macho(extractedMachoPath)
    Note over Macho: Analyzes Mach-O headers
    
    DD->>GP: new GhidraProject()
    DD->>GP: decompileMacho()
    
    GP->>GP: Create ServerSocket (Port 8765+)
    GP->>Ghidra: ProcessBuilder.start()
    Ghidra->>Script: Run script with port arg
    Script->>GP: Socket connection & HEARTBEAT
    
    Script->>GP: Stream Class/Function/String data
    Note right of Script: Ends with END_CLASS_DATA, etc.
    
    GP->>DB: insertClass() / updateFunctionDecompilation()
    
    DD->>UI: populateDecompiledNode()
    Note over UI: Refresh JTree
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:65-152](), [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:48-155]()

### Process Initiation
Decompilation begins in `DynamicDecompile.decompileFile()`. This method sets up a `JDialog` with a `JProgressBar` and a `JTextArea` for real-time console output from Ghidra. The background `SwingWorker` manages the lifecycle of the `GhidraProject` and updates the `fileTree` upon completion.

Sources: [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:35-63](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:117-147]()

### Communication Bridge
The `GhidraProject` class implements a custom socket protocol to receive decompilation results from Ghidra. It attempts to bind to `BASE_PORT` (8765) and increments the port if it is already in use. It specifically looks for a `HEARTBEAT` message followed by `CONNECTED` before accepting data streams.

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:31-32](), [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:127-148]()

## Core Components

### Ghidra Integration
Malimite executes Ghidra's `analyzeHeadless` utility. It passes a set of specific arguments to optimize iOS/macOS analysis, such as enabling the "Objective-C" and "String Extraction" analyzers while disabling "DWARF" to speed up the process. For details, see [Ghidra Integration](#3.1).

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:77-95]()

### Mach-O Processing
The `Macho` class and `Project` configuration handle the complexities of Apple's binary format. This includes identifying if a binary is a "Universal Binary" (Fat Mach-O) and listing its architectures. It also tracks whether the project is Swift-based. For details, see [Mach-O Processing](#3.2).

Sources: [src/main/java/com/lauriewired/malimite/configuration/Project.java:28-41](), [src/main/java/com/lauriewired/malimite/configuration/Project.java:54-65]()

### Cross-Reference (Xref) Analysis
Once decompilation is complete, Malimite uses an ANTLR4-based parser to scan the resulting C-style code for references. This allows the UI to provide "Go to Definition" and "Find References" functionality. For details, see [Cross-Reference Analysis](#3.3).

## Data Storage and UI Mapping

The decompilation results are structured into the SQLite database. The `GhidraProject` parses the incoming socket stream and calls `dbHandler` methods to persist classes and functions.

| Data Type | Persistence Method | Target Table |
| :--- | :--- | :--- |
| Class Metadata | `dbHandler.insertClass()` | `Classes` |
| Decompiled Code | `dbHandler.updateFunctionDecompilation()` | `Functions` |
| Mach-O Strings | `dbHandler.insertMachoString()` | `MachoStrings` |

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:259-281]()

After the database is populated, `DynamicDecompile.populateDecompiledNode()` is called to transform the flat database records into the hierarchical `DefaultMutableTreeNode` structure displayed in the sidebar.

Sources: [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:176-222]()

## Child Pages
- [Ghidra Integration](#3.1) — Explanation of how Malimite interfaces with Ghidra for decompilation, including the DecompilerBridge socket protocol, DumpClassData.java script, analyzeHeadless invocation, and the setup-ghidra-libs.sh dependency script.
- [Mach-O Processing](#3.2) — Details on how Malimite processes Mach-O binaries, including handling of universal binaries (fat headers, architecture slices), Swift detection heuristics, and the DynamicDecompile orchestration lifecycle.
- [Cross-Reference Analysis](#3.3) — How Malimite analyzes and extracts cross-references from decompiled code using the ANTLR4-based SyntaxParser (CPP14 grammar), CrossReferenceVisitor, and how results are stored and queried via the database.

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompilerBridge/ghidra/DumpClassData.java](DecompilerBridge/ghidra/DumpClassData.java)
- [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java](src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java)
- [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java](src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java)
- [src/main/java/com/lauriewired/malimite/files/MobileProvision.java](src/main/java/com/lauriewired/malimite/files/MobileProvision.java)
- [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java](src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java)
- [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java](src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java)

</details>



This page documents how Malimite interfaces with the Ghidra reverse engineering framework to decompile iOS and macOS applications. It covers the communication architecture, the `DecompilerBridge` socket protocol, the `DumpClassData.java` script, and the automated environment setup.

## Communication Architecture

Malimite uses a client-server architecture to communicate with Ghidra. The main application (Malimite) acts as a server that orchestrates the `analyzeHeadless` process and waits for data via a TCP socket.

### DecompilerBridge Workflow

```mermaid
sequenceDiagram
    participant M as "GhidraProject (Malimite)"
    participant AH as "analyzeHeadless (Ghidra)"
    participant DS as "DumpClassData.java (Script)"
    participant DB as "SQLiteDBHandler"
    
    M->>M: [31-32, 51-68] Find available port (BASE_PORT 8765)
    M->>AH: [77-95] Launch ProcessBuilder with -postScript DumpClassData.java
    AH->>DS: [19] Execute Script
    DS->>M: [206] Send "HEARTBEAT"
    M-->>DS: [121-131] Accept & Verify Heartbeat
    DS->>M: [211] Send "CONNECTED"
    DS->>M: [216-220] Send JSON Class Data (END_CLASS_DATA)
    DS->>M: [221-225] Send JSON Memory Map (END_MACHO_DATA)
    DS->>M: [226-230] Send JSON Decompiled Functions (END_DATA)
    DS->>M: [231-235] Send JSON Strings (END_STRING_DATA)
    M->>DB: [168-281] Parse JSON and populate SQLite tables
    M->>AH: [94] Process terminates (-deleteProject)
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:31-235](), [DecompilerBridge/ghidra/DumpClassData.java:204-235]()

## Core Components

The integration relies on three distinct layers to bridge the Java-based Malimite UI with the Ghidra backend.

| Component | Role | Key File |
|-----------|------|----------|
| **Orchestrator** | Manages the lifecycle of the Ghidra process and the socket server. | `GhidraProject.java` |
| **Bridge Script** | A `GhidraScript` that iterates over the program database to extract JSON data. | `DumpClassData.java` |
| **Dependency Setup** | Ensures Ghidra has the necessary `org.json` library in its classpath. | `GhidraSetup.java` |

### System Entity Mapping

```mermaid
graph TD
    subgraph "Malimite (Java Space)"
        GP["GhidraProject Class"]
        GS["GhidraSetup Class"]
        DBH["SQLiteDBHandler"]
    end
    
    subgraph "Ghidra (Headless Space)"
        DCD["DumpClassData Script"]
        DI["DecompInterface"]
        FM["FunctionManager"]
    end

    GP -- "invokes" --> AH["analyzeHeadless binary"]
    AH -- "runs" --> DCD
    GS -- "patches" --> GPL["Ghidra/patch/ folder"]
    DCD -- "calls" --> DI
    DCD -- "queries" --> FM
    GP -- "writes to" --> DBH
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:25-46](), [DecompilerBridge/ghidra/DumpClassData.java:19-122](), [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:8-25]()

## Dependency Management: setup-ghidra-libs

Ghidra does not include a JSON library by default, which `DumpClassData.java` requires for data serialization. Malimite automates this via `GhidraSetup.java`.

- **Library**: `json-20210307.jar` [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:9-10]()
- **Location**: Downloaded and placed into Ghidra's `Ghidra/patch/` directory, which Ghidra automatically adds to its classpath [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:26-34]().
- **Privilege Escalation**: If standard I/O fails, the tool attempts to use `sudo` to create the directory and copy the JAR [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:43-65]().

Sources: [src/main/java/com/lauriewired/malimite/utils/GhidraSetup.java:1-88]()

## Headless Invocation

The `GhidraProject.decompileMacho` method constructs a complex command to run Ghidra without a GUI. Key flags used include:

- `-import`: Loads the Mach-O binary [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:81-82]().
- `-postScript DumpClassData.java`: Runs the extraction script after analysis [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:85-86]().
- `-enableAnalyzer "Objective-C"`: Ensures Obj-C metadata is recovered [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:89]().
- `-deleteProject`: Cleans up temporary Ghidra project files after extraction [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:94]().

Sources: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:77-95]()

## Data Extraction Logic (`DumpClassData.java`)

The script performs four primary extraction tasks:

### 1. Class and Namespace Mapping
It iterates through the `FunctionManager` and groups functions by their `Namespace`. It handles special Ghidra namespaces like `<global>` (mapped to "Global") and `<EXTERNAL>` (mapped to "External") [DecompilerBridge/ghidra/DumpClassData.java:49-79]().

### 2. Decompilation and Library Filtering
To optimize performance, Malimite allows users to define "Library" prefixes (e.g., `UIKit`, `Foundation`) [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:12-59](). 
- **Application Code**: Fully decompiled using `DecompInterface.decompileFunction` [DecompilerBridge/ghidra/DumpClassData.java:154-165]().
- **Library Code**: Namespace matches a prefix; basic info is collected but the decompiler is skipped to save time [DecompilerBridge/ghidra/DumpClassData.java:134-143]().

### 3. Memory and Data Segments
The script uses `MemoryBlock` and `Listing.getDefinedData` to map out the binary's segments, capturing labels, addresses, and values for Mach-O analysis [DecompilerBridge/ghidra/DumpClassData.java:81-119]().

### 4. String Extraction
Iterates through initialized memory blocks to find defined data of type `String` or `char[]`, filtering for strings with a minimum length of 5 [DecompilerBridge/ghidra/DumpClassData.java:172-202]().

Sources: [DecompilerBridge/ghidra/DumpClassData.java:35-202](), [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java:20-26]()

## Library Configuration

Users can customize which namespaces are treated as libraries via the `LibraryConfigDialog`. This configuration is persisted in the `Config` object and passed to Ghidra as a comma-separated argument [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java:51-76](), [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:73-75]().

Sources: [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java:8-106](), [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:66-79]()

---

# Page: Mach-O Processing

# Mach-O Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/configuration/Project.java](src/main/java/com/lauriewired/malimite/configuration/Project.java)
- [src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java](src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java)
- [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java](src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java)
- [src/main/java/com/lauriewired/malimite/files/InfoPlist.java](src/main/java/com/lauriewired/malimite/files/InfoPlist.java)
- [src/main/java/com/lauriewired/malimite/files/Macho.java](src/main/java/com/lauriewired/malimite/files/Macho.java)
- [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java](src/main/java/com/lauriewired/malimite/utils/PlistUtils.java)

</details>



## Purpose and Scope

This page documents how Malimite processes Mach-O binaries found in iOS and macOS applications. It covers the detection and handling of universal binaries (fat binaries), architecture identification, extraction of specific architecture slices, Swift language detection heuristics, and the orchestration of the decompilation lifecycle via `DynamicDecompile`.

For information about how the extracted Mach-O binaries are decompiled with Ghidra, see [Ghidra Integration](3.1). For details on how iOS app structure is analyzed, see [iOS App Structure Analysis](4.1).

## Mach-O Binary Overview

Mach-O (Mach Object) is the native executable file format used by Apple platforms. It contains executable code, symbols, and resources. Malimite's `Macho` class is responsible for parsing these headers to identify the binary's structure and contents. [src/main/java/com/lauriewired/malimite/files/Macho.java:15-30]()

### Key Mach-O Characteristics
- **Universal Binaries**: Can contain multiple architecture slices (e.g., ARM64 and x86_64). [src/main/java/com/lauriewired/malimite/files/Macho.java:118-120]()
- **Architecture Slices**: Individual executables within a fat binary, defined by CPU type, subtype, offset, and size. [src/main/java/com/lauriewired/malimite/files/Macho.java:126-129]()
- **Runtime Indicators**: Binaries contain strings and symbols indicating whether they use the Swift or Objective-C runtime. [src/main/java/com/lauriewired/malimite/files/Macho.java:155-158]()

## Mach-O Processing Lifecycle

The processing of a Mach-O binary is orchestrated by `DynamicDecompile`, which manages the background execution and UI updates.

### Decompilation Orchestration
The `DynamicDecompile.decompileFile` method initiates a `SwingWorker` to handle the heavy lifting of Mach-O analysis and Ghidra invocation without freezing the UI. [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:65-148]()

```mermaid
flowchart TD
    subgraph "DynamicDecompile.decompileFile"
        Start["Start"] --> Worker["SwingWorker.doInBackground()"]
        Worker --> OpenProj["FileProcessing.openProject()"]
        OpenProj --> InitMacho["new Macho()"]
        InitMacho --> GhidraInit["new GhidraProject()"]
        GhidraInit --> DecompMacho["GhidraProject.decompileMacho()"]
        DecompMacho --> Done["SwingWorker.done()"]
        Done --> UpdateUI["addDecompiledNode() / populateMachoStringsPanel()"]
    end

    subgraph "Code Entity Mapping"
        InitMacho --- M_Class["Macho.java"]
        GhidraInit --- G_Class["GhidraProject.java"]
        UpdateUI --- A_Window["AnalysisWindow.java"]
    end
```
Sources: [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:35-153](), [src/main/java/com/lauriewired/malimite/files/Macho.java:32-43]()

## Universal Binary Handling

Malimite identifies universal binaries by checking for magic numbers: `0xcafebabe` (Native) or `0xbebafeca` (Reverse Byte Order). [src/main/java/com/lauriewired/malimite/files/Macho.java:19-20]()

### Architecture Detection and Extraction
When a universal binary is detected, `processMacho()` iterates through the architecture headers to store offsets and sizes for each slice. [src/main/java/com/lauriewired/malimite/files/Macho.java:124-135]()

```mermaid
flowchart TD
    subgraph "Macho.processMacho()"
        Magic["Read Magic Number"] --> IsFat{"isUniversal?"}
        IsFat -->|Yes| ReadCount["Read archCount"]
        ReadCount --> Loop["Loop archCount times"]
        Loop --> ReadHeader["Read cpuType, offset, size"]
        ReadHeader --> Store["Add to offsets/sizes Lists"]
        Store --> Loop
    end

    subgraph "Macho.extractMachoArchitecture()"
        Select["User selects Architecture"] --> FindSlice["Find matching cpuType/offset"]
        FindSlice --> Extract["extractSlice() via RandomAccessFile"]
        Extract --> Replace["replaceOldMachoWithNew()"]
    end
```
Sources: [src/main/java/com/lauriewired/malimite/files/Macho.java:113-146](), [src/main/java/com/lauriewired/malimite/files/Macho.java:54-72]()

### Architecture Mapping
Malimite maps CPU types to human-readable names:
- **0x0100000C**: ARM64 [src/main/java/com/lauriewired/malimite/files/Macho.java:197]()
- **0x01000007**: x86_64 [src/main/java/com/lauriewired/malimite/files/Macho.java:192]()

## Swift Detection and Demangling

Malimite uses heuristics to detect Swift code and provides basic demangling for Swift symbols.

### Swift Heuristics
The `detectSwift` method reads the binary content and searches for specific signature strings. [src/main/java/com/lauriewired/malimite/files/Macho.java:148-165]()

| Indicator | Significance |
|-----------|--------------|
| `Swift Runtime` | Presence of Swift runtime environment |
| `SwiftCore` | Linkage to the Swift standard library |
| `_swift_` | Common prefix for Swift internal functions |
| `_$s` | Standard Swift 5+ mangled name prefix |

Sources: [src/main/java/com/lauriewired/malimite/files/Macho.java:155-158]()

### Symbol Demangling
The `DemangleSwift.demangleSwiftName` method attempts to parse mangled names starting with `_$s`. It extracts the class name and method segments by parsing the length-prefixed strings within the mangled identifier. [src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java:19-57]()

```mermaid
flowchart LR
    Mangled["_$s..."] --> Strip["Strip Prefix"]
    Strip --> ExtractClass["extractNumber() -> Class Name"]
    ExtractClass --> Loop["While remaining chars"]
    Loop --> ExtractMethod["extractNumber() -> Method Segment"]
    ExtractMethod --> Loop
    Loop --> Result["DemangledName Object"]
```
Sources: [src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java:25-64]()

## Executable Identification via Info.plist

Before processing the Mach-O, Malimite often identifies the primary executable by parsing the `Info.plist` file found in the application bundle. The `InfoPlist` class extracts the `CFBundleExecutable` and `CFBundleIdentifier` keys. [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:63-88]()

- **Binary Plist Support**: Uses `PlistUtils.isBinaryPlist` to detect the `bplist` header and `PropertyListParser` to decode it. [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:34-38](), [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java:15-22]()
- **Archive Extraction**: If the app is an IPA or ZIP, it uses `FileProcessing.readContentFromZip` to access the plist data. [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:27]()

Sources: [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:19-49](), [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java:11-42]()

## Key Implementation Details

### Macho Class State
The `Macho` class maintains the following state after processing:
- `isUniversal`: Boolean indicating a fat binary. [src/main/java/com/lauriewired/malimite/files/Macho.java:26]()
- `isSwift`: Boolean indicating Swift runtime detection. [src/main/java/com/lauriewired/malimite/files/Macho.java:30]()
- `cpuTypes`, `offsets`, `sizes`: Lists containing metadata for each architecture slice. [src/main/java/com/lauriewired/malimite/files/Macho.java:22-25]()

### Slice Extraction Implementation
The `extractSlice` method uses a `RandomAccessFile` to seek to the specific `offset` of a slice and writes `size` bytes to a new file. [src/main/java/com/lauriewired/malimite/files/Macho.java:78-92]() This extracted slice is then treated as a standalone Mach-O binary for further analysis. [src/main/java/com/lauriewired/malimite/files/Macho.java:50]()

Sources: [src/main/java/com/lauriewired/malimite/files/Macho.java:15-51](), [src/main/java/com/lauriewired/malimite/files/Macho.java:74-93]()

---

# Page: Cross-Reference Analysis

# Cross-Reference Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/antlr4/CPP14Lexer.g4](src/main/antlr4/CPP14Lexer.g4)
- [src/main/antlr4/CPP14Parser.g4](src/main/antlr4/CPP14Parser.g4)
- [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java](src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java)
- [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java](src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java](src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java](src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java)

</details>



This document describes Malimite's cross-reference analysis system, which identifies and tracks relationships between different code elements in decompiled applications. The system enables users to trace function calls, variable references, and type relationships throughout iOS and macOS applications using an ANTLR4-based parsing pipeline.

## 1. Overview and Purpose

The cross-reference analysis system serves multiple critical functions:

1.  **Function Call Tracking**: Identifies calls between different classes and methods to build a call graph.
2.  **Variable Scoping**: Tracks local variable usage and definitions within functions.
3.  **Type Inference**: Captures type information for variables during declaration.
4.  **Interactive Navigation**: Provides a mechanism to follow references throughout the codebase via UI triggers.

The system works by analyzing decompiled C++ code generated by Ghidra, extracting relationships between code elements using the `SyntaxParser`, and storing these relationships in a SQLite database for quick lookup.

```mermaid
graph TD
    subgraph "Cross-Reference Analysis System"
        Parser["SyntaxParser"] --> |"Analyzes code"| Visitor["CrossReferenceVisitor"]
        Visitor --> |"Extracts"| FuncRefs["FunctionRefResult"]
        Visitor --> |"Extracts"| VarRefs["VariableRefResult"]
        Visitor --> |"Extracts"| TypeInfo["TypeInfoResult"]
        FuncRefs --> DB["SQLiteDBHandler"]
        VarRefs --> DB
        TypeInfo --> DB
        DB --> UI["ReferencesDialog"]
    end
    User["User"] --> |"Presses 'x' on identifier"| UI
    UI --> |"Navigate to reference"| RSyntaxTextArea["RSyntaxTextArea"]
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:53-77](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:19-123]()

## 2. System Architecture

The cross-reference analysis system consists of several interconnected components spanning the decompilation and UI layers:

```mermaid
flowchart LR
    subgraph "Decompilation Process"
        Ghidra["Ghidra Decompiler"] --> |"Produces"| RawCode["Decompiled C++ Code"]
    end
    
    subgraph "Code Entity Space"
        RawCode --> SyntaxParser["SyntaxParser"]
        SyntaxParser --> |"Uses"| CPP14Parser["CPP14Parser"]
        CPP14Parser --> |"Generates"| ParseTree["Parse Tree"]
        ParseTree --> |"Visited by"| CrossRefVisitor["CrossReferenceVisitor"]
        
        CrossRefVisitor --> |"Identifies"| FuncCalls["FunctionRefResult"]
        CrossRefVisitor --> |"Identifies"| VarUsages["VariableRefResult"]
        CrossRefVisitor --> |"Identifies"| TypeDecls["TypeInfoResult"]
        
        FuncCalls --> |"Stored in"| SQLiteDB["SQLiteDBHandler"]
        VarUsages --> |"Stored in"| SQLiteDB
        TypeDecls --> |"Stored in"| SQLiteDB
    end
    
    subgraph "Natural Language / UI Space"
        KeyHandler["ReferenceHandler"] --> |"Triggers"| RefDialog["ReferencesDialog"]
        SQLiteDB --> |"Provides data to"| RefDialog
        RefDialog --> |"Navigates to"| AnalysisWin["AnalysisWindow"]
    end
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:14-30](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:13-18](), [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:12-15]()

## 3. Cross-Reference Collection Process

### 3.1 ANTLR Parser Integration

Malimite uses ANTLR4 with a C++14 grammar to parse decompiled code. The `SyntaxParser` class initializes the `CPP14Lexer` and `CPP14Parser` to process the code into a structured format.

- **Lexer**: `CPP14Lexer` breaks the raw text into tokens based on the C++14 specification [src/main/antlr4/CPP14Lexer.g4:5-392]().
- **Parser**: `CPP14Parser` organizes tokens into a `translationUnit` parse tree [src/main/antlr4/CPP14Parser.g4:37-39]().

Sources: [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:15-16]()

### 3.2 Reference Collection Method

The core reference collection happens in the `collectCrossReferences` method. It sets up the token stream and invokes the `CrossReferenceVisitor` on the resulting parse tree.

```mermaid
sequenceDiagram
    participant AW as AnalysisWindow
    participant SP as SyntaxParser
    participant CP as CPP14Parser
    participant CRV as CrossReferenceVisitor
    participant DB as SQLiteDBHandler
    
    AW->>SP: setContext(functionName, className)
    AW->>SP: collectCrossReferences(formattedCode)
    SP->>CP: translationUnit()
    CP-->>SP: ParseTree
    SP->>CRV: visit(ParseTree)
    
    Note over CRV: Traverses Tree
    CRV->>CRV: visitPostfixExpression()
    CRV->>DB: insertFunctionReference()
    
    CRV->>CRV: visitDeclarationStatement()
    CRV->>DB: insertTypeInformation()
    
    CRV->>CRV: visitIdExpression()
    CRV->>DB: insertLocalVariableReference()
```

Sources: [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:53-77]()

### 3.3 Cross-Reference Visitor Implementation

The `CrossReferenceVisitor` inner class extends `CPP14ParserBaseVisitor<Void>` and overrides specific visit methods to extract semantic information from the syntax tree:

| Method | Target Syntax | Extracted Data |
|--------|---------------|----------------|
| `visitPostfixExpression` | `func()` or `Class::method()` | Function calls, including class-qualified names [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:148-169](). |
| `visitDeclarationStatement` | `int x = 5;` | Variable types and initial declarations [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:172-187](). |
| `visitIdExpression` | `x = 10;` | Local variable usage throughout the function body [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:231-246](). |

The visitor calculates adjusted line numbers via `calculateActualLineNumber` to ensure references point to the correct location in the UI [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:162]().

## 4. Data Models

Malimite uses three primary internal classes to represent cross-reference results before they are persisted to the database:

### 4.1 FunctionRefResult
Tracks call relationships between functions.
- `sourceFunction`, `sourceClass`: The caller context.
- `targetFunction`, `targetClass`: The callee.
- `lineNumber`: Location of the call.
- `executableName`: Binary slice identifier.

Sources: [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:91-108]()

### 4.2 VariableRefResult
Tracks where local variables are used.
- `variableName`: The identifier.
- `functionName`, `className`: The scope.
- `lineNumber`: Location of usage.

Sources: [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:129-144]()

### 4.3 TypeInfoResult
Stores the data type of variables extracted during declaration.
- `variableName`: The identifier.
- `variableType`: The C++ type (e.g., `int`, `char*`).
- `lineNumber`: Location of declaration.

Sources: [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:110-127]()

## 5. User Interface and Interaction

### 5.1 Reference Triggering
Users can trigger the cross-reference analysis through two primary mechanisms:
1.  **Keyboard Shortcut**: Pressing the 'x' or 'X' key while the cursor is over an identifier [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:19-21]().
2.  **Context Detection**: The `ReferenceHandler` uses `getWordAtCursor` to extract the identifier under the caret if no text is explicitly selected [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:51-78]().

### 5.2 ReferencesDialog
The `ReferencesDialog` class manages the display of cross-reference results in a tabular format.

- **Dynamic Column Selection**: The dialog switches columns based on whether it is displaying "Variable References" or "Function References" [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:42-46]().
- **Variable Detection**: Uses `isLocalVariable` to check `SQLiteDBHandler` for existing type information or local variable records before deciding how to query the database [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-146]().
- **Navigation**: Double-clicking a row in the `referencesTable` triggers `handleDoubleClick`, which navigates the main `AnalysisWindow` to the specific file and line [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:105-115]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:13-123](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:15-24]()

## 6. Database Integration

All extracted references are queried via the `SQLiteDBHandler`. Key query methods include:
- `getLocalVariableReferences`: Retrieves usages of a specific variable within a class/function scope [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:161]().
- `getTypeInformation`: Fetches the declared type of a variable [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:149]().
- `isFunctionName`: Determines if an identifier corresponds to a known function in the database [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:127]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-154]()

---

# Page: File Processing System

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

# Page: iOS App Structure Analysis

# iOS App Structure Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompilerBridge/ghidra/DumpClassData.java](DecompilerBridge/ghidra/DumpClassData.java)
- [src/main/java/com/lauriewired/malimite/files/InfoPlist.java](src/main/java/com/lauriewired/malimite/files/InfoPlist.java)
- [src/main/java/com/lauriewired/malimite/files/Macho.java](src/main/java/com/lauriewired/malimite/files/Macho.java)
- [src/main/java/com/lauriewired/malimite/files/MobileProvision.java](src/main/java/com/lauriewired/malimite/files/MobileProvision.java)
- [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java](src/main/java/com/lauriewired/malimite/utils/FileProcessing.java)

</details>



This document describes how Malimite analyzes iOS application structure, focusing on the extraction and processing of metadata from iOS application bundles. This includes archive traversal, `Info.plist` parsing for executable identification, and provisioning profile extraction.

## 1. iOS Application Structure Overview

iOS applications are packaged as bundles (`.app` directories) or archives (`.ipa` files). Malimite's `FileProcessing` utility handles the initial ingestion, determining if the input is a directory or a ZIP-based archive.

```mermaid
graph TD
    subgraph "Archive Ingestion [FileProcessing.java]"
        INPUT["Input File/Path"] --> IS_ARCHIVE{"isArchiveFile()"}
        IS_ARCHIVE -- "Yes (.ipa/.zip)" --> UNZIP["unzipExecutable()"]
        IS_ARCHIVE -- "No (.app/dir)" --> DIRECT["Direct File Access"]
    end

    subgraph "Metadata Extraction [InfoPlist.java / MobileProvision.java]"
        UNZIP --> PL["readContentFromZip()"]
        DIRECT --> PL
        PL --> INFOP["InfoPlist Parsing"]
        PL --> PROV["MobileProvision Parsing"]
    end

    subgraph "Binary Localization"
        INFOP --> EXEC_NAME["CFBundleExecutable"]
        EXEC_NAME --> FIND_BIN["Locate Mach-O Binary"]
        FIND_BIN --> MACHO_PROC["Macho.java Processing"]
    end
```
Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:156-170](), [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:19-32]()

## 2. Info.plist Analysis

The `Info.plist` (Information Property List) is the core configuration file for iOS apps. Malimite uses it primarily to identify the main binary and the bundle identity.

### 2.1 Parsing Logic
The `InfoPlist` class handles both XML and Binary Plist formats by leveraging `PlistUtils` and the `com.dd.plist` library.

| Function | Role | Implementation Detail |
|----------|------|-----------------------|
| `extractCFBundleExecutable` | Identifies the binary name | Casts `NSObject` to `NSDictionary` and retrieves "CFBundleExecutable" [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:63-73]() |
| `extractCFBundleIdentifier` | Identifies the app ID | Retrieves "CFBundleIdentifier" string [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:78-88]() |
| `createEmpty` | Fallback mechanism | Returns an `InfoPlist` object with "unknown" values [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:51-58]() |

### 2.2 Data Flow for Plist Extraction
```mermaid
sequenceDiagram
    participant IP as "InfoPlist"
    participant FP as "FileProcessing"
    participant PU as "PlistUtils"
    participant PP as "PropertyListParser"
    
    IP->>FP: "readContentFromZip(filePath, entryPath)"
    FP-->>IP: "byte[] plistData"
    IP->>PU: "isBinaryPlist(plistData)"
    PU-->>IP: "boolean"
    alt is Binary
        IP->>PP: "parse(plistData)"
    else is XML
        IP->>PP: "parse(plistContent.getBytes())"
    end
    PP-->>IP: "NSObject (NSDictionary)"
    IP->>IP: "extractCFBundleExecutable(NSObject)"
```
Sources: [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:19-49](), [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:80-99]()

## 3. Provisioning Profile Analysis

The `embedded.mobileprovision` file contains the application's digital signature and entitlements. This file is a Cryptographic Message Syntax (CMS) signed container.

### 3.1 MobileProvision Extraction
The `MobileProvision` class uses Bouncy Castle (`CMSSignedData`) to strip the CMS wrapper and extract the inner XML payload.

1.  **CMS Decapsulation**: `CMSSignedData` is initialized with the raw byte array [src/main/java/com/lauriewired/malimite/files/MobileProvision.java:17-18]().
2.  **XML Boundary Detection**: The code searches for `<?xml` and `</plist>` tags within the signed content to isolate the property list [src/main/java/com/lauriewired/malimite/files/MobileProvision.java:21-30]().
3.  **Format Conversion**: `parseProvisioningProfile` checks if the extracted XML is actually a binary plist and converts it to a standard XML string for UI display [src/main/java/com/lauriewired/malimite/files/MobileProvision.java:37-56]().

Sources: [src/main/java/com/lauriewired/malimite/files/MobileProvision.java:11-57]()

## 4. Archive Traversal and Binary Extraction

When an `.ipa` or `.zip` is provided, Malimite must locate the Mach-O executable specified in the `Info.plist`.

### 4.1 Implementation in FileProcessing
-   **`isArchiveFile`**: Checks if the file extension is `.ipa`, `.zip`, or `.jar` [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:204-208]().
-   **`unzipExecutable`**: Iterates through `ZipEntry` objects. It looks for an entry that is not a directory and ends with the `executableName` string [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:49-68]().
-   **`extractFile`**: Uses a `BufferedOutputStream` with a 4096-byte buffer to write the binary to the project directory [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:70-78]().

### 4.2 Universal Binary Handling (Fat Headers)
Once extracted, the binary is passed to the `Macho` class. If the binary is "Universal" (contains multiple architectures), Malimite detects the magic numbers `0xcafebabe` or `0xbebafeca` [src/main/java/com/lauriewired/malimite/files/Macho.java:118-122]().

```mermaid
graph LR
    subgraph "Macho.java: processMacho()"
        MAGIC{"Check Magic"}
        MAGIC -- "0xcafebabe" --> FAT["Universal Binary"]
        MAGIC -- "Other" --> THIN["Thin Binary"]
        
        FAT --> READ_ARCH["Read archCount"]
        READ_ARCH --> LOOP["Loop i < archCount"]
        LOOP --> EXTRACT["extractSlice(offset, size)"]
    end
```
Sources: [src/main/java/com/lauriewired/malimite/files/Macho.java:113-139](), [src/main/java/com/lauriewired/malimite/files/Macho.java:74-93]()

## 5. Integration with Decompilation

The metadata extracted during structure analysis is used to populate the `Project` configuration and eventually the SQLite database.

-   **Project Initialization**: `openProject` creates the `project.json` containing the `executableName` and `filePath` [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:138-154]().
-   **Swift Detection**: During the Mach-O processing phase, Malimite scans the binary for strings like `Swift Runtime`, `SwiftCore`, or the `$s` mangling prefix to set the `isSwift` flag [src/main/java/com/lauriewired/malimite/files/Macho.java:148-165]().
-   **Ghidra Scripting**: The `DumpClassData.java` script uses the extracted architecture and binary to perform the headless analysis, eventually dumping class and function data back to Malimite [DecompilerBridge/ghidra/DumpClassData.java:58-79]().

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:138-154](), [src/main/java/com/lauriewired/malimite/files/Macho.java:148-165](), [DecompilerBridge/ghidra/DumpClassData.java:58-79]()

---

# Page: Resource Parsing

# Resource Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/configuration/Project.java](src/main/java/com/lauriewired/malimite/configuration/Project.java)
- [src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java](src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java)
- [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java](src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java)
- [src/main/java/com/lauriewired/malimite/utils/NodeOperations.java](src/main/java/com/lauriewired/malimite/utils/NodeOperations.java)
- [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java](src/main/java/com/lauriewired/malimite/utils/PlistUtils.java)
- [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java](src/main/java/com/lauriewired/malimite/utils/ResourceParser.java)

</details>



## Overview

The Resource Parser subsystem in Malimite handles the extraction and processing of various resource files from iOS and macOS application bundles. These resources include property lists, localization strings, configuration files, interface builder files, and more. The system identifies these resources, extracts readable strings from them, and stores the data in Malimite's database for easy access during analysis.

This page documents the Resource Parser's architecture, functionality, and integration with other Malimite systems, including specialized utilities for Plists, Swift symbol demangling, and tree-path construction.

## Resource Types and Identification

Malimite identifies resource files based on their file extensions using predefined regex patterns defined in the `RESOURCE_PATTERNS` list.

| File Extension | Resource Type | Description |
|----------------|---------------|-------------|
| `.plist` | plist | Configuration and settings files |
| `.strings` | strings | Localization string files |
| `.json` | json | JSON configuration and data files |
| `.xml` | xml | Various XML configuration data |
| `.mobileprovision`| mobileprovision| Provisioning profiles |
| `.storyboardc` | storyboard | Compiled interface builder files |
| `.xcassets` | assets | Asset catalogs |
| `.nib` | nib | Compiled interface elements |
| `.xib` | xib | XML interface builder files |

The `isResource(String fileName)` method performs the pattern matching to determine if a file should be processed for string extraction.

Sources: [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:21-45]()

## Resource Parsing Architecture

The following diagram maps the Natural Language concepts of resource handling to the specific Code Entities in the Malimite codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Resource Identification"]
        B["Binary Plist Decoding"]
        C["Tree Path Construction"]
        D["Swift Symbol Cleanup"]
    end

    subgraph "Code Entity Space"
        A1["ResourceParser.isResource()"]
        B1["PlistUtils.decodeBinaryPropertyList()"]
        C1["NodeOperations.buildFullPathFromNode()"]
        D1["DemangleSwift.demangleSwiftName()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```

Sources: [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:36-45](), [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java:29-41](), [src/main/java/com/lauriewired/malimite/utils/NodeOperations.java:15-37](), [src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java:19-64]()

## Core Implementation Details

### Plist Processing (PlistUtils)
Malimite distinguishes between XML and binary Plists using `PlistUtils.isBinaryPlist()`, which checks for the `bplist` magic header [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java:15-22](). Binary plists are converted to a JSON representation via `PropertyListParser` and `Gson` to ensure cross-platform compatibility without relying on native macOS libraries [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java:29-41]().

### Resource String Extraction
The `parseResourceForStrings` method is the primary entry point for processing. It reads the `InputStream` into a byte array to allow multiple reads [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:51-60]().

1. **Type Handling**: It routes to `handlePlist()` for `.plist` files or `MobileProvision.extractEmbeddedXML()` for provisioning profiles [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:66-75]().
2. **Filtering**: Lines are split by non-printable characters `[^\\p{Print}]+`. Segments are only stored if they contain more than 4 non-whitespace characters to reduce noise [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:85-95]().
3. **Storage**: Extracted strings are inserted into the database via `dbHandler.insertResourceString()` [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:91]().

### Swift Symbol Demangling
For Swift-based Mach-O resources, Malimite provides `DemangleSwift` to transform mangled internal names into human-readable class and method names.
* **Prefix Check**: Only processes strings starting with `_$s` [src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java:20-22]().
* **Extraction**: Iteratively extracts numeric lengths and subsequent string segments to reconstruct the `className` and `fullMethodName` [src/main/java/com/lauriewired/malimite/decompile/DemangleSwift.java:24-57]().

### Tree Path Operations (NodeOperations)
When resources are displayed in the UI `JTree`, Malimite uses `NodeOperations` to resolve the physical file path from a UI node.
* **`buildFullPathFromNode(TreeNode node)`**: Recursively traverses parents to build a slash-delimited path, explicitly skipping the virtual "Hidden" or "Files" root nodes [src/main/java/com/lauriewired/malimite/utils/NodeOperations.java:15-37]().
* **`findInfoPlistNode(DefaultMutableTreeNode root)`**: Specifically searches for the `Info.plist` within the `.app/` directory structure to initialize project metadata [src/main/java/com/lauriewired/malimite/utils/NodeOperations.java:65-87]().

## Data Flow: Resource Extraction to Database

The following diagram illustrates the lifecycle of a resource file being processed during a `DynamicDecompile` session.

```mermaid
sequenceDiagram
    participant DD as "DynamicDecompile"
    participant RP as "ResourceParser"
    participant PU as "PlistUtils"
    participant DB as "SQLiteDBHandler"

    DD->>RP: parseResourceForStrings(inputStream, fileName)
    Note over RP: Read into contentBytes
    
    alt fileName ends with .plist
        RP->>PU: isBinaryPlist(contentBytes)
        alt is binary
            PU-->>RP: true
            RP->>PU: decodeBinaryPropertyList(contentBytes)
            PU-->>RP: JSON String
        else is XML
            PU-->>RP: false
            Note over RP: Convert bytes to UTF-8 String
        end
    end

    loop for each line in content
        RP->>RP: Split by non-printable chars
        RP->>RP: Filter length > 4
        RP->>DB: insertResourceString(fileName, segment, type)
    end
```

Sources: [src/main/java/com/lauriewired/malimite/utils/ResourceParser.java:51-105](), [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java:15-41](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:123-125]()

## Integration with UI and Project State

Resource parsing results are consumed by the `AnalysisWindow` to populate the Resource Strings panel.
* **Project Metadata**: The `Project` class stores `bundleIdentifier` and `isSwift` flags, which are often derived from parsed `Info.plist` resources [src/main/java/com/lauriewired/malimite/configuration/Project.java:11-12]().
* **Tree Population**: `NodeOperations.populateClassesNode` is used to refresh the UI tree once resources and classes are extracted from the database [src/main/java/com/lauriewired/malimite/utils/NodeOperations.java:89-106]().

Sources: [src/main/java/com/lauriewired/malimite/configuration/Project.java:34-42](), [src/main/java/com/lauriewired/malimite/utils/NodeOperations.java:89-106]()

---

# Page: AI-Assisted Analysis

# AI-Assisted Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java](src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)

</details>



This page documents the AI-assisted analysis capabilities of Malimite, which enable users to leverage artificial intelligence for analyzing and understanding decompiled code. These features help users quickly interpret, translate, and identify potential security issues in iOS/macOS applications. 

## Overview

Malimite integrates with various AI providers to enhance the reverse engineering workflow. The AI analysis features allow users to process selected code sections directly from the `AnalysisWindow` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:93-115]().

The AI backend communicates with external services (OpenAI, local models, and planned Claude integration) to perform tasks such as code translation, summarization, and vulnerability scanning.

### AI Analysis System Architecture

The following diagram bridges the **Natural Language Space** (User Prompts/Actions) to the **Code Entity Space** (Internal Classes and Methods).

```mermaid
graph TD
    User["User"] -->|"Selects Action in actionSelector"| AnalysisWindow["AnalysisWindow"]
    AnalysisWindow -->|"getCurrentProject()"| Project["Project"]
    AnalysisWindow -->|"sendToModel()"| AIBackend["AIBackend"]
    
    subgraph "Natural Language Space (Prompts)"
        AIBackend -->|"getPromptForAction()"| Prompts["Prompt Templates"]
        Prompts -->|"DEFAULT_PROMPT"| AutoFix["'Auto Fix' Action"]
        Prompts -->|"SUMMARIZE_PROMPT"| Summarize["'Summarize' Action"]
        Prompts -->|"VULNERABILITY_PROMPT"| FindVulns["'Find Vulnerabilities' Action"]
    end
    
    subgraph "Code Entity Space (Backend Logic)"
        AIBackend -->|"decrypt()"| KeyEncryption["KeyEncryption"]
        AIBackend -->|"sendOpenAIRequest()"| OpenAI["OpenAI API"]
        AIBackend -->|"sendLocalModelRequest()"| Local["Local Model (Ollama/LM Studio)"]
    end
    
    Project -->|"isSwift()"| AutoFix
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-101](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:159-160](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141]()

## Sub-Topics

### [AI Models and Configuration](#5.1)
Malimite supports multiple AI providers, including OpenAI's GPT-4 variants and local models. This child page covers:
*   Configuring the `Model` objects within `AIBackend` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:22-45]().
*   Secure API key storage using `KeyEncryption.decrypt()` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:120-130]().
*   Setting the `localModelUrl` in the global `Config` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:136-136]().

For details, see [AI Models and Configuration](#5.1).

### [AI Analysis Features](#5.2)
The tool provides specialized prompts to assist with reverse engineering tasks. This child page covers:
*   **Auto Fix**: Translating decompiled C-style code into idiomatic Swift or Objective-C [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:82-86]().
*   **Summarize**: Generating high-level descriptions of function logic [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:65-69]().
*   **Find Vulnerabilities**: Identifying memory safety issues and logic flaws [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:71-76]().
*   **UI Integration**: Using the `actionSelector` and `functionAssistPanel` in the `AnalysisWindow` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:115-159]().

For details, see [AI Analysis Features](#5.2).

## AI Backend Implementation

The `AIBackend` class manages the lifecycle of an AI request. It handles prompt construction, provider-specific authentication, and JSON response parsing.

### AI Entity Mapping

This diagram maps the internal data structures to the external AI providers supported by the system.

```mermaid
classDiagram
    class AIBackend {
        <<Service>>
        +sendToModel(provider, modelId, inputText, config)
        +getPromptForAction(action, functionCode)
    }
    class Model {
        <<Data>>
        +String displayName
        +String provider
        +String modelId
    }
    class Config {
        <<Persistence>>
        +getOpenAIApiKey()
        +getLocalModelUrl()
    }
    class KeyEncryption {
        <<Security>>
        +decrypt(encryptedKey)
    }

    AIBackend --> Model : uses
    AIBackend --> Config : reads
    AIBackend --> KeyEncryption : invokes
    
    note for AIBackend "Routes to OPENAI_API_URL or local URL"
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:21-55](), [src/main/java/com/lauriewired/malimite/configuration/Config.java](), [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java:13-13]()

## Summary of Analysis Actions

The behavior of the AI is governed by predefined prompts in `AIBackend`.

| Action | Prompt Variable | Logic / Target |
| :--- | :--- | :--- |
| **Auto Fix** | `DEFAULT_PROMPT` | Detects `isSwift()` to choose target language [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:83-85](). |
| **Summarize** | `SUMMARIZE_PROMPT` | Focuses on purpose and library patterns [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:65-69](). |
| **Find Vulnerabilities** | `VULNERABILITY_PROMPT` | Analyzes memory safety and auth bypasses [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:71-76](). |

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-77]()

---

# Page: AI Models and Configuration

# AI Models and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/configuration/Config.java](src/main/java/com/lauriewired/malimite/configuration/Config.java)
- [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java](src/main/java/com/lauriewired/malimite/security/KeyEncryption.java)
- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)

</details>



This page documents the AI model integration within Malimite, explaining how to configure and use different AI models for analyzing decompiled code. It covers the technical implementation of the `AIBackend`, the security model for API keys, and the configuration persistence via `Config`.

## Supported AI Models

Malimite supports integration with multiple AI providers through the `AIBackend.Model` inner class [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:22-36](). The available models are defined in the `SUPPORTED_MODELS` array [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:38-45]().

| Provider | Model ID | Display Name | Description |
|----------|----------|--------------|-------------|
| OpenAI | `gpt-4-turbo` | OpenAI GPT-4 Turbo | Default model for high-accuracy analysis [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:51-53]() |
| OpenAI | `gpt-4-mini` | OpenAI GPT-4 Mini | Faster, cost-effective alternative |
| Local | `local-model` | Local Model | Support for self-hosted models (Ollama, LM Studio) |
| Anthropic | `claude-v1` | Claude | *Implementation pending/disabled* [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:43-44]() |

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:22-53]()

## AI Configuration and Security

### API Key Encryption
Malimite prioritizes security by ensuring API keys are never stored in plaintext. The `KeyEncryption` utility [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java:12-50]() uses **AES** encryption with a key derived from **PBKDF2WithHmacSHA256** [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java:18-21](). The encryption secret is dynamically generated using the current system username to tie the configuration to the specific user session [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java:14]().

### Configuration Storage
The `Config` class manages the persistence of these encrypted keys within the `malimite.properties` file [src/main/java/com/lauriewired/malimite/configuration/Config.java:13-33]().

- **OpenAI Key**: Stored under `openai.api.key.encrypted` [src/main/java/com/lauriewired/malimite/configuration/Config.java:19]().
- **Claude Key**: Stored under `claude.api.key.encrypted` [src/main/java/com/lauriewired/malimite/configuration/Config.java:20]().
- **Local URL**: Stored under `local.model.url`, defaulting to `http://localhost:1234/v1/chat/completions` [src/main/java/com/lauriewired/malimite/configuration/Config.java:131]().

Sources: [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java:12-50](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:13-137]()

## Data Flow: Code to AI Space

The following diagram illustrates how decompiled code entities are extracted and transmitted to AI providers.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AW["AnalysisWindow"] -- "getFunctionCode()" --> FB["Function Body"]
        CP["Project"] -- "isSwift()" --> Lang["Language Context"]
    end

    subgraph "Natural Language Space"
        AB["AIBackend.getPromptForAction()"]
        SP["System Prompts"]
    end

    AW --> AB
    Lang --> AB
    FB --> AB
    SP --> AB

    AB -- "inputText" --> SM["AIBackend.sendToModel()"]
    
    subgraph "Security & Config"
        C["Config.getOpenAIApiKey()"] --> KE["KeyEncryption.decrypt()"]
        KE --> SM
    end

    SM -- "HTTP POST (JSON)" --> API["External AI Provider"]
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:78-101](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-125](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:110-118]()

## Local Model Integration

Malimite facilitates offline analysis through the `sendLocalModelRequest` method [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:136](). This allows integration with tools like **Ollama** or **LM Studio**. 

The configuration is handled via `Config.setLocalModelUrl(String url)` [src/main/java/com/lauriewired/malimite/configuration/Config.java:135-137](). When a request is sent, the backend attempts to communicate with the provided URL using a standard OpenAI-compatible JSON payload.

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:135-137](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:131-137]()

## Implementation of AI Actions

The `AIBackend` defines three primary analysis modes through `getPromptForAction(String action, String functionCode)` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:78-101]():

1.  **Auto Fix**: Uses `DEFAULT_PROMPT` to translate decompiled code into cleaner Swift or Objective-C [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-63](). It uses "BEGIN_FUNCTION" and "END_FUNCTION" delimiters to facilitate programmatic parsing of the response.
2.  **Summarize**: Uses `SUMMARIZE_PROMPT` to provide high-level functional overviews in Markdown format [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:65-69]().
3.  **Find Vulnerabilities**: Uses `VULNERABILITY_PROMPT` to identify security flaws like memory safety issues or authentication bypasses [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:71-76]().

### Request Lifecycle Diagram

```mermaid
sequenceDiagram
    participant UI as "AnalysisWindow / Function Assist"
    participant AB as "AIBackend"
    participant CFG as "Config"
    participant SEC as "KeyEncryption"
    participant HTTP as "HttpURLConnection"

    UI->>AB: sendToModel(provider, modelId, text, config)
    AB->>CFG: getOpenAIApiKey()
    CFG-->>AB: encryptedKey
    AB->>SEC: decrypt(encryptedKey)
    SEC-->>AB: decryptedKey
    AB->>HTTP: sendOpenAIRequest(url, decryptedKey, text, modelId)
    HTTP-->>AB: JSON Response
    AB->>AB: parseOpenAIResponse()
    AB-->>UI: Result String
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:154-185](), [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java:37-49]()

## Error Handling

Malimite implements specific exceptions and UI feedback for AI operations:
- **ApiKeyMissingException**: Thrown when a provider is selected but no key is found in `Config` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:109-113]().
- **showApiKeyMissingDialog**: A `SwingUtilities.invokeLater` call that alerts the user to visit the Preferences menu [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:143-152]().
- **JSON Parsing**: The backend utilizes `org.json` to safely extract content from model responses, handling potential `JSONException` scenarios [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:15-17]().

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:109-152]()

---

# Page: AI Analysis Features

# AI Analysis Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java](src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)

</details>



This page documents the AI-powered analysis capabilities integrated into Malimite. These features allow users to leverage artificial intelligence to better understand, analyze, and fix decompiled code from iOS and macOS applications.

## Overview

Malimite includes several AI-assisted analysis features designed to help researchers and reverse engineers work with decompiled code more efficiently. The system connects to various AI services (including OpenAI models and local LLMs) to perform code analysis tasks through the `Function Assist` panel in the `AnalysisWindow`.

### Natural Language to Code Entity Bridge

The following diagram illustrates how Malimite bridges the gap between natural language prompts and the technical code entities (classes and functions) stored in the database.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P["Prompt (Markdown/Text)"]
        A["Analysis Action (Summarize/Vulnerability)"]
    end

    subgraph "Code Entity Space (Malimite Internals)"
        FW["AnalysisWindow (UI)"]
        DB[("SQLiteDBHandler")]
        FN["Function Entity"]
        CL["Class Entity"]
    end

    subgraph "AI Processing"
        BK["AIBackend"]
        MOD["Model (GPT-4/Local)"]
    end

    FW -- "getPromptForAction()" --> BK
    BK -- "sendToModel()" --> MOD
    MOD -- "BEGIN_FUNCTION/END_FUNCTION" --> FW
    FW -- "updateFunctionCode()" --> DB
    DB -- "searchCodebase()" --> CL
    CL -- "contains" --> FN
    FN -- "functionCode" --> P
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:78-101](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:93-130](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:1-50]()

## Supported AI Analysis Actions

Malimite offers three primary AI analysis capabilities, managed via the `actionSelector` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:159-159]().

| Analysis Action | Purpose | Output Format | Implementation Detail |
|----------------|---------|---------------|-----------------------|
| **Auto Fix** | Translates decompiled code to readable Objective-C or Swift | Code with delimiters | Uses `BEGIN_FUNCTION`/`END_FUNCTION` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:62-62]() |
| **Summarize** | Provides a concise explanation of functions | Markdown text | Uses `SUMMARIZE_PROMPT` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:65-69]() |
| **Find Vulnerabilities** | Analyzes code for security issues | Markdown with headers | Uses `VULNERABILITY_PROMPT` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:71-76]() |

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-76](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:78-101]()

## Function Assist Panel

The `functionAssistPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:115-115]() is the primary interface for AI features. It is a toggleable component in the `rightSplitPane` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:113-113]().

### UI Data Flow

The following diagram shows how code data moves from the UI selection into the AI request pipeline.

```mermaid
sequenceDiagram
    participant UI as AnalysisWindow
    participant LIST as functionList (JList)
    participant BK as AIBackend
    participant API as AI Service Provider

    UI->>LIST: populate with functions from current class
    Note over UI, LIST: User selects functions & action
    UI->>BK: getPromptForAction(action, selectedCode)
    BK-->>UI: returns formatted Prompt String
    UI->>UI: showConfirmationDialog()
    UI->>BK: sendToModel(provider, modelId, prompt, config)
    BK->>API: HTTP POST (JSON Payload)
    API-->>BK: JSON Response
    BK-->>UI: Final Analysis/Code
```

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:518-597](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141]()

## Prompt Construction and Delimiters

For "Auto Fix" operations, Malimite uses a specific protocol to ensure the AI output can be parsed back into the codebase.

### The BEGIN_FUNCTION/END_FUNCTION Protocol
To allow the application to identify where one function ends and another begins in the AI's response, the `DEFAULT_PROMPT` instructs the model to surround each translated function with specific delimiters:
- `BEGIN_FUNCTION`
- `END_FUNCTION`

This is critical for the `Function Acceptance Dialog` logic (handled in the UI) to correctly map AI suggestions back to the `Functions` table in the `SQLiteDBHandler`.

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-63]()

### Language Detection
The prompt is dynamically adjusted based on the project type. The `getPromptForAction` method checks `currentProject.isSwift()` to determine if the target language should be "Swift" or "Objective-C" [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:83-85]().

## Supported AI Models

Malimite defines supported models in the `AIBackend.Model` inner class [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:22-36]().

| Display Name | Provider | Model ID |
|--------------|----------|----------|
| OpenAI GPT-4 Turbo | openai | gpt-4-turbo |
| OpenAI GPT-4 Mini | openai | gpt-4-mini |
| Local Model | local | local-model |

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:38-45]()

## AI Backend Implementation

The `AIBackend` class manages the lifecycle of an AI request:

1.  **API Key Retrieval**: Uses `KeyEncryption.decrypt()` to fetch keys from the `Config` object [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:120-120]().
2.  **Request Formatting**: 
    *   `sendOpenAIRequest`: Formats a JSON payload for `https://api.openai.com/v1/chat/completions` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:154-185]().
    *   `sendLocalModelRequest`: Sends requests to a user-defined URL (e.g., LM Studio or Ollama) [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:214-239]().
3.  **Response Parsing**: Extracts the `content` field from the JSON response path `choices[0].message.content` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:180-182]().

### Error Handling
If an API key is missing, the backend throws an `ApiKeyMissingException` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:109-113]() and triggers `showApiKeyMissingDialog` to alert the user [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:143-152]().

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-152](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:154-239]()

---

# Page: Database System

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java)

</details>



The Database System in Malimite is responsible for storing, retrieving, and managing all analysis data extracted from decompiled iOS and macOS applications. It serves as the central data repository that enables code navigation, cross-reference tracking, and search functionality throughout the application. For detailed information about searching the database, see [Search and Query Capabilities](#6.2).

## Overview

Malimite uses an SQLite database backend to store decompiled code, class structure information, function definitions, strings extracted from binaries, resource data, and cross-references between code elements. This lightweight database approach allows for efficient storage and retrieval of analysis data without external database dependencies. The system utilizes Write-Ahead Logging (WAL) mode and disables synchronous writes to optimize performance during heavy ingestion phases [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:47-48]().

### Data Flow Architecture

The following diagram illustrates how the `SQLiteDBHandler` bridges the gap between the "Natural Language Space" (Search/Analysis) and the "Code Entity Space" (Classes/Functions).

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        GhidraDecomp["Ghidra Decompilation"]
        MachoAnal["Mach-O Analysis"]
        ResParsing["Resource Parsing"]
        SyntaxParser["SyntaxParser"]
    end

    subgraph "Database Logic [SQLiteDBHandler]"
        DBInit["initializeDatabase()"]
        ClassOps["insertClass()"]
        FuncOps["insertFunction()"]
        RefOps["insertFunctionReference()"]
        TypeOps["insertTypeInformation()"]
    end

    subgraph "SQLite Storage [project.db]"
        ClassesTable["Classes"]
        FunctionsTable["Functions"]
        RefsTable["FunctionReferences"]
        StringsTable["MachoStrings"]
    end

    subgraph "Natural Language & Analysis Space"
        SearchUI["searchCodebase()"]
        XrefUI["getFunctionCrossReferences()"]
        AssistUI["Function Assist (AI)"]
    end

    GhidraDecomp --> FuncOps
    SyntaxParser --> RefOps
    MachoAnal --> StringsTable
    
    FuncOps --> FunctionsTable
    ClassOps --> ClassesTable
    RefOps --> RefsTable
    
    FunctionsTable --> SearchUI
    RefsTable --> XrefUI
    FunctionsTable --> AssistUI
```
Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:26-131](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-635]()

## Database Schema

The Malimite database schema is designed to efficiently store and relate various components of decompiled applications. It uses composite primary keys (e.g., `ClassName` and `ExecutableName`) to support analysis of multi-binary bundles or universal binaries [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:62-69]().

For a detailed breakdown of all tables and their relationships, see [Database Schema](#6.1).

### Core Tables and Entities

The system maps code entities to the following schema structure:

```mermaid
erDiagram
    "Functions [Table]" {
        string FunctionName
        string ParentClass
        string DecompilationCode
        string ExecutableName
    }
    "Classes [Table]" {
        string ClassName
        string Functions "JSON List"
        string ExecutableName
    }
    "FunctionReferences [Table]" {
        string sourceFunction
        string targetFunction
        int lineNumber
    }
    
    "Classes [Table]" ||--|{ "Functions [Table]" : "contains"
    "Functions [Table]" ||--o{ "FunctionReferences [Table]" : "calls/called_by"
```

| Entity | Code Implementation | Table Name |
|------------|-------------|------------|
| Classes | `insertClass` | `Classes` |
| Functions | `insertFunction` | `Functions` |
| Mach-O Strings | `insertMachoString` | `MachoStrings` |
| Resources | `insertResourceString` | `ResourceStrings` |
| References | `insertFunctionReference` | `FunctionReferences` |

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:58-117]()

## SQLiteDBHandler

The `SQLiteDBHandler` class [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:26]() provides a comprehensive API for interacting with the SQLite database. It encapsulates all database operations, including initialization, CRUD operations for all tables, and specialized queries for cross-reference analysis.

### Key Methods and Responsibilities

- **Initialization**: Sets up the environment using `PRAGMA journal_mode=WAL` for concurrent access [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:47]().
- **Data Ingestion**: `populateFunctionData` handles the bulk import of JSON-formatted decompilation results from the Ghidra bridge [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:171-177]().
- **State Management**: `GetTransaction` provides access to the active `java.sql.Connection` for atomic operations [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:133-135]().

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:37-135]()

## Cross-Reference Tracking

A key feature of the database system is its ability to track references between code elements, enabling the navigation and analysis of relationships in the codebase. This is primarily handled by the `SyntaxParser` which feeds data into the `FunctionReferences`, `LocalVariableReferences`, and `TypeInformation` tables [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:86-117]().

### Tracking Mechanisms
- **Function References**: Recorded via `insertFunctionReference` to map call graphs [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:420]().
- **Variable Usage**: Tracked via `insertLocalVariableReference` to identify where specific registers or stack variables are accessed [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:453]().
- **Type Propagation**: Stored via `insertTypeInformation` to maintain context for decompiled types [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:515]().

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:420-515]()

## Search and Query Capabilities

The database provides a comprehensive search function that allows users to find classes, functions, and variables across the codebase. The `searchCodebase` method performs a multi-table `UNION` query to aggregate results from `Classes`, `Functions`, and `LocalVariableReferences` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-660]().

For detailed information on how search is implemented and how to use the search UI, see [Search and Query Capabilities](#6.2).

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-702]()

## Integration with Syntax Parser

The database system works closely with the `SyntaxParser` to analyze code and extract references. When function code is updated (e.g., through AI renaming or manual edits), the `updateFunctionDecompilation` method performs the following reactive update cycle [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:254-260]():

1. **Purge**: Clears existing references for the function to avoid stale data.
2. **Update**: Writes the new `DecompilationCode` to the `Functions` table.
3. **Re-parse**: Invokes `SyntaxParser.parseAndStoreReferences` to populate the database with fresh analysis data.

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:254-306]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java)
- [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java](src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java)

</details>



This document provides a comprehensive breakdown of the SQLite database schema used by Malimite to store and manage decompiled code, class structures, cross-references, and other analysis data. The database serves as the central repository for all data extracted during the decompilation process and enables the application's search, navigation, and analysis features.

## Overview

Malimite employs a SQLite database managed by the `SQLiteDBHandler` class [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:26-26]() to persistently store analysis artifacts. The database is initialized with **Write-Ahead Logging (WAL)** mode enabled and synchronous processing disabled to optimize write performance during the heavy ingestion phase of decompilation [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:47-48]().

The database stores:
- Decompiled class and function definitions.
- Function cross-references and local variable references.
- Type information extracted via ANTLR parsing.
- Strings extracted from Mach-O binaries and application resources.

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:26-51]()

## Database Schema Diagram

The following diagram illustrates the relationships between the core tables, highlighting the use of composite primary keys and foreign key constraints to maintain referential integrity between functions and their references.

```mermaid
erDiagram
    "Classes" ||--o{ "Functions" : "contains"
    "Functions" ||--o{ "FunctionReferences" : "references"
    "Functions" ||--o{ "LocalVariableReferences" : "contains"
    "Functions" ||--o{ "TypeInformation" : "defines"
    
    "Classes" {
        string ClassName PK
        string Functions "JSON Array"
        string ExecutableName PK
    }
    
    "Functions" {
        string FunctionName PK
        string ParentClass PK
        string DecompilationCode
        string ExecutableName PK
    }
    
    "FunctionReferences" {
        int id PK
        string sourceFunction FK
        string sourceClass FK
        string targetFunction FK
        string targetClass FK
        int lineNumber
        string ExecutableName
    }
    
    "LocalVariableReferences" {
        int id PK
        string variableName
        string containingFunction FK
        string containingClass FK
        int lineNumber
        string ExecutableName
    }
    
    "TypeInformation" {
        int id PK
        string variableName
        string variableType
        string functionName FK
        string className FK
        int lineNumber
        string ExecutableName
    }
    
    "MachoStrings" {
        int id PK
        string address
        string value
        string segment
        string label
        string ExecutableName
    }
    
    "ResourceStrings" {
        int id PK
        string resourceId
        string value
        string type
    }
```

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:58-117]()

## Table Definitions

### Classes Table
Stores high-level structure of the binary, mapping classes to their constituent functions.
- **Primary Key**: `(ClassName, ExecutableName)` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:62-62]().
- **Functions**: Stored as a JSON string array to represent the list of methods within the class [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:60-60]().

### Functions Table
The central table for decompiled code.
- **Primary Key**: `(FunctionName, ParentClass, ExecutableName)` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:69-69]().
- **DecompilationCode**: Stores the raw C/C++ like output from the decompiler [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:67-67]().

### FunctionReferences Table
Tracks call graphs between functions.
- **Foreign Keys**: References the `Functions` table using composite keys `(sourceFunction, sourceClass)` and `(targetFunction, targetClass)` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:94-95]().

### TypeInformation Table
Stores variable type metadata extracted by the `SyntaxParser` [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:110-127]().
- **variableType**: The resolved type string (e.g., `int`, `NSString*`) [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:111-111]().

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:58-117](), [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:91-144]()

## Data Flow to SQLite Database

The data flow bridges the gap between raw binary analysis and the structured relational model.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Input)"
        Input["IPA / Mach-O Binary"]
        Ghidra["Ghidra Decompilation"]
        Resources["App Resources (.strings, .plist)"]
    end
    
    subgraph "Code Entity Space (Processing)"
        MachoHandler["MachoHandler"]
        SyntaxParser["SyntaxParser"]
        DBHandler["SQLiteDBHandler"]
    end
    
    subgraph "Database Entities"
        T_Classes["Table: Classes"]
        T_Functions["Table: Functions"]
        T_Xrefs["Table: FunctionReferences"]
        T_Strings["Table: MachoStrings"]
    end
    
    Input --> MachoHandler
    Ghidra --> DBHandler
    DBHandler -- "code" --> SyntaxParser
    
    MachoHandler -- "insertMachoString()" --> T_Strings
    DBHandler -- "insertClass()" --> T_Classes
    DBHandler -- "insertFunction()" --> T_Functions
    SyntaxParser -- "insertFunctionReference()" --> T_Xrefs
```

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:192-237](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:420-449](), [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:53-77]()

## Key Database Operations

### Reactive Update Cycle
When a user or an AI process modifies a function's code, Malimite performs a reactive update to keep the database consistent:
1. **Transaction Start**: A transaction is retrieved via `GetTransaction()` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:133-135]().
2. **Code Update**: `updateFunctionDecompilation()` is called to overwrite the `DecompilationCode` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:265-276]().
3. **Reference Purge**: `clearFunctionReferences()` removes stale XREFs for that function [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:308-316]().
4. **Reparsing**: The `SyntaxParser` extracts new references from the updated code [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:53-77]().
5. **Re-insertion**: New references are inserted via `insertFunctionReference()` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:420-430]().

### Search and Query Implementation
The `searchCodebase()` method implements a multi-table search using SQL `LIKE` queries. It aggregates results from:
- **Functions**: Searching `FunctionName` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:643-643]().
- **LocalVariableReferences**: Searching `variableName` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:662-662]().
- **Classes**: Searching `ClassName` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:682-682]().

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:265-324](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-702](), [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java:53-77]()

---

# Page: Search and Query Capabilities

# Search and Query Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java)
- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java](src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)

</details>



This page documents the search and query capabilities in Malimite, which allow users to search through decompiled code and analyze relationships between code elements. These features are essential for navigating and understanding complex applications after decompilation.

For information about the database structure that supports these features, see [6.1 Database Schema]().

## Database Search System

Malimite provides a comprehensive search system implemented in the `SQLiteDBHandler` class that allows users to search across different types of entities in the codebase:

- **Functions**: Names of decompiled methods.
- **Variables**: Local variable names extracted during parsing.
- **Classes**: Names of classes or source files.

The search capability uses SQL `LIKE` queries with wildcard matching and is case-insensitive, making it easy to locate code elements without knowing their exact names.

### Search Process Diagram

```mermaid
flowchart TD
    User["User"] -->|"Enter search term"| ApplicationMenu["ApplicationMenu"]
    ApplicationMenu -->|"SearchResultsDialog.show()"| SearchResultsDialog["SearchResultsDialog"]
    SearchResultsDialog -->|"dbHandler.searchCodebase(term)"| SQLiteDBHandler["SQLiteDBHandler"]
    
    subgraph "SQLiteDBHandler.searchCodebase"
        direction TB
        Q1["SELECT from Classes"]
        Q2["SELECT from Functions"]
        Q3["SELECT from LocalVariableReferences"]
    end

    SQLiteDBHandler --> Q1
    SQLiteDBHandler --> Q2
    SQLiteDBHandler --> Q3
    
    Q1 & Q2 & Q3 -->|"ResultSet"| ListMap["List of Maps"]
    ListMap -->|"loadSearchResults()"| ResultsTable["JTable (resultsTable)"]
    
    ResultsTable -->|"Double-click"| HandleClick["handleDoubleClick()"]
    HandleClick -->|"AnalysisWindow.showFileContent()"| UI["Main UI Navigation"]
```

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-702](), [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java:67-81](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:133-144]()

### Search Implementation

The `searchCodebase` method in `SQLiteDBHandler` performs three distinct searches and aggregates them into a single list of results. Each result is represented as a `Map<String, String>` containing keys for `type`, `name`, `container`, `executable`, and `line`.

1.  **Function Search**: Searches for matching function names in the `Functions` table [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:642-652]().
2.  **Variable Search**: Searches for matching variable names in the `LocalVariableReferences` table [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:654-666]().
3.  **Class Search**: Searches for matching class names in the `Classes` table [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:631-640]().

The search pattern is constructed as follows to ensure partial matches:
`String termPattern = "%" + searchTerm.toLowerCase() + "%";` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-630]()

## Reference Queries

Malimite provides powerful cross-reference (Xref) capabilities to help users understand relationships between code elements.

### Function Cross-References

The `getFunctionCrossReferences` method queries the `FunctionReferences` table to find all call sites for a specific function. This is critical for impact analysis when modifying or auditing a specific method.

- **Source**: The function and class where the call originates.
- **Target**: The function being called.
- **Line**: The specific line number in the source code.

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:479-507]()

### Variable References

The `getLocalVariableReferences` method allows users to track every usage of a specific variable within a given function scope. This is useful for data flow analysis.

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:552-579]()

### Reference Query Sequence

```mermaid
sequenceDiagram
    participant U as "User"
    participant RH as "ReferenceHandler"
    participant DB as "SQLiteDBHandler"
    participant RD as "ReferencesDialog"
    participant AW as "AnalysisWindow"
    
    U->>RH: "Presses 'X' on Code Identifier"
    RH->>DB: "isFunctionName(identifier)"
    DB-->>RH: "boolean"
    
    alt "is Function"
        RH->>DB: "getFunctionCrossReferences(name)"
    else "is Variable"
        RH->>DB: "getLocalVariableReferences(name, class, func)"
    end
    
    DB-->>RH: "List of Reference Data"
    RH->>RD: "show(parent, dbHandler, name, ...)"
    RD-->>U: "Displays Results Table"
    
    U->>RD: "Double-clicks Row"
    RD->>AW: "showFileContent(path)"
    RD->>AW: "navigateToLine(lineNum)"
```

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:26-44](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:154-166]()

## User Interface Integration

### Search Results Dialog

The `SearchResultsDialog` class manages the display of global search results. It uses a `JTable` with a `DefaultTableModel` containing columns for "Type", "Name", "Location", and "Line" [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java:31-37]().

Key behaviors:
- **Loading**: Invokes `dbHandler.searchCodebase` and populates the table [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java:91-101]().
- **Navigation**: The `handleDoubleClick` method translates the selected row back into a tree path (e.g., `Classes/ClassName/FunctionName`) and requests `AnalysisWindow` to display that content [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java:110-144]().

### Keyboard Shortcuts and Menu Access

Users can trigger search and query features through multiple entry points:
- **Search in Code**: `Ctrl+H` (or `Cmd+H`) triggers a global search via `ApplicationMenu` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:133-144]().
- **Xrefs**: `Ctrl+X` (or `Cmd+X`) triggers the reference lookup for the currently selected identifier [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:154-166]().
- **Search Panel**: `Ctrl+F` (or `Cmd+F`) toggles the basic text search panel within the current file [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:126-131]().

## Key Query Methods

| Method | Description | File |
| :--- | :--- | :--- |
| `searchCodebase` | Executes global LIKE queries across Classes, Functions, and Variables. | `SQLiteDBHandler.java` |
| `getFunctionCrossReferences` | Retrieves all callers of a specific function. | `SQLiteDBHandler.java` |
| `getLocalVariableReferences` | Retrieves all usages of a local variable in a function. | `SQLiteDBHandler.java` |
| `getTypeInformation` | Fetches the declared type of a variable at a specific line. | `SQLiteDBHandler.java` |
| `isFunctionName` | Checks if a string exists as a key in the Functions table. | `SQLiteDBHandler.java` |

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:629-702](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:479-507](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:552-579](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:509-532](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:581-595]()

---

# Page: Developer's Guide

# Developer's Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/main/java/com/lauriewired/malimite/Malimite.java](src/main/java/com/lauriewired/malimite/Malimite.java)

</details>



This guide provides essential information for developers who want to build, modify, or extend the Malimite application. It covers the development environment setup, project architecture, and key technical concepts needed to work with the codebase.

For specific instructions on building Malimite from source, see [Building from Source](#7.1). For a detailed breakdown of the codebase organization, see [Project Structure](#7.2). If you're looking to extend Malimite with new features, refer to [Extending Malimite](#7.3).

## Development Environment Requirements

Before working with the Malimite codebase, ensure your development environment meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Java Development Kit | JDK 11 [pom.xml:13-14]() |
| Build System | Maven 4.0.0 [pom.xml:1-2]() |
| IDE | Any Java IDE (IntelliJ IDEA, Eclipse, VS Code) |
| Ghidra | Version 11.3.1 (required at runtime) |

Sources: [pom.xml:1-15]()

## Technology Stack Overview

The following diagram maps the high-level technology stack to the specific libraries defined in the project configuration.

### Technology to Code Entity Mapping
```mermaid
graph TD
    subgraph "Core & Build"
        Java["Java 11"]
        Maven["pom.xml"]
    end
    
    subgraph "UI Framework"
        FlatLaf["com.formdev:flatlaf"]
        RSyntax["com.fifesoft:rsyntaxtextarea"]
        Swing["javax.swing"]
    end
    
    subgraph "Data & Parsing"
        SQLite["org.xerial:sqlite-jdbc"]
        ANTLR["org.antlr:antlr4-maven-plugin"]
        JSON["org.json:json"]
        Plist["com.googlecode.plist:dd-plist"]
    end
    
    subgraph "Security"
        BC["org.bouncycastle:bcprov-jdk15on"]
    end
    
    Java --> Maven
    Maven --> FlatLaf
    Maven --> RSyntax
    FlatLaf --> Swing
    RSyntax --> Swing
    Maven --> SQLite
    Maven --> ANTLR
    Maven --> JSON
    Maven --> Plist
    Maven --> BC
```
Sources: [pom.xml:17-101](), [src/main/java/com/lauriewired/malimite/Malimite.java:3-14]()

## Project Build Configuration

Malimite uses Maven for building and dependency management. The build lifecycle is customized to handle specialized reverse engineering tasks:

1.  **ANTLR Generation**: The `antlr4-maven-plugin` processes grammars in `src/main/antlr4` and outputs Java source code to `com.lauriewired.malimite.decompile.antlr` [pom.xml:79-101]().
2.  **Source Management**: The `build-helper-maven-plugin` ensures the generated ANTLR code is included in the compilation path [pom.xml:103-122]().
3.  **Fat JAR Packaging**: The `maven-shade-plugin` creates an executable JAR. Crucially, it filters out signature files (`META-INF/*.RSA`, `*.SF`) to avoid security exceptions when bundling BouncyCastle and other signed libraries [pom.xml:137-167]().

The application entry point is defined as `com.lauriewired.malimite.Malimite` [pom.xml:161]().

Sources: [pom.xml:76-177]()

## High-Level Architecture

The architecture bridges the gap between the Java-based UI and the external Ghidra decompilation engine.

### System Architecture Diagram
```mermaid
graph TD
    subgraph "com.lauriewired.malimite"
        Main["Malimite.java"]
        UI["ui.AnalysisWindow"]
        Config["configuration.Config"]
    end
    
    subgraph "Decompilation Logic"
        Bridge["decompile.DecompilerBridge"]
        Parser["decompile.SyntaxParser"]
        DB["database.SQLiteDBHandler"]
    end
    
    subgraph "External Resources"
        Ghidra["Ghidra Headless"]
        Scripts["DumpClassData.java"]
    end

    Main --> UI
    UI --> Bridge
    Bridge --> Ghidra
    Ghidra --> Scripts
    Scripts --> DB
    UI --> DB
    UI --> Config
```
Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:34-55](), [src/main/java/com/lauriewired/malimite/Malimite.java:81-93]()

## Key Component Interactions

The application initialization sequence is handled in `Malimite.java`. It loads the `Config` object, sets the global look-and-feel using `FlatLaf`, and initializes the main `JFrame` [src/main/java/com/lauriewired/malimite/Malimite.java:34-55]().

*   **Theme Management**: The `updateTheme` method dynamically switches between `FlatDarkLaf` and `FlatLightLaf`, then recursively updates all UI components and reapplies `SyntaxHighlighter` themes to `RSyntaxTextArea` instances [src/main/java/com/lauriewired/malimite/Malimite.java:99-123]().
*   **File Processing**: The `FileProcessing` utility is globally configured with the application's `Config` instance to handle path resolution and preference retrieval [src/main/java/com/lauriewired/malimite/Malimite.java:91]().

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:31-135]()

## Development Workflow

To build Malimite from source:

```bash
# Standard Maven build
mvn clean package
```

The build process:
1.  Generates ANTLR parser code [pom.xml:86]().
2.  Compiles Java 11 sources [pom.xml:130-132]().
3.  Bundles resources from `src/main/resources` [pom.xml:169-176]().
4.  Creates a "shaded" fat JAR with a manifest pointing to the `Malimite` main class [pom.xml:159-163]().

For more details, see [Building from Source](#7.1).

## Conclusion

This Developer's Guide provides an overview of the Malimite development environment and architecture. For deeper technical dives, refer to the subpages on [Project Structure](#7.2) and [Extending Malimite](#7.3).

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pom.xml](pom.xml)

</details>



This page provides detailed technical instructions for building Malimite from source code using Maven. It covers the specific configurations for ANTLR4 grammar compilation, fat JAR packaging via the Maven Shade plugin, and handling generated sources.

## Build Infrastructure Overview

Malimite uses Apache Maven as its primary build and dependency management system. The build process is orchestrated through `pom.xml`, which defines the project lifecycle, external dependencies, and specialized plugins for code generation and packaging.

### Build Lifecycle and Data Flow

The following diagram illustrates how source artifacts move through the Maven lifecycle to produce the final executable.

**Malimite Build Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        [".java Files"] -- "Compile" --> javac["maven-compiler-plugin"]
        [".g4 Grammars"] -- "Generate" --> antlr["antlr4-maven-plugin"]
        ["Resources"] -- "Include" --> jar["maven-shade-plugin"]
    end

    subgraph "Processing Space"
        antlr -- "Generated Java" --> helper["build-helper-maven-plugin"]
        helper -- "Add to Source Path" --> javac
        javac -- "Bytecode (.class)" --> jar
    end

    subgraph "Output Space"
        jar -- "Strip Signatures" --> fatJar["malimite-1.0-SNAPSHOT.jar"]
    end

    [".g4 Grammars"]:::file
    [".java Files"]:::file
    ["Resources"]:::file
    fatJar:::file

    classDef file stroke-dasharray: 5 5
```
Sources: [pom.xml:76-177]()

## Core Dependencies

Malimite relies on several key libraries for its functionality, ranging from UI components to cryptographic utilities.

| Dependency | Purpose | Implementation Detail |
|:---|:---|:---|
| `dd-plist` | Plist Parsing | Processes iOS `Info.plist` and resource files. |
| `sqlite-jdbc` | Database | Provides the backend for storing decompiled code and XREFs. |
| `antlr4-runtime` | Syntax Parsing | Executes the lexer/parser generated from C++ grammars. |
| `rsyntaxtextarea` | Code Viewer | Powers the main decompilation view with syntax highlighting. |
| `flatlaf` | Look & Feel | Provides the modern Dark/Light theme support. |
| `bcprov-jdk15on` | Cryptography | Used for signature handling and secure configuration storage. |

Sources: [pom.xml:17-74]()

## Specialized Build Plugins

### ANTLR4 Grammar Compilation
Malimite uses ANTLR4 to parse decompiled C++ code. The `antlr4-maven-plugin` is configured to run during the `generate-sources` phase.

*   **Source Directory**: `src/main/antlr4` [pom.xml:91]()
*   **Output Directory**: `src/main/java/com/lauriewired/malimite/decompile/antlr` [pom.xml:92]()
*   **Configuration**: The plugin is configured with `-visitor` to generate the visitor pattern classes used by `CrossReferenceVisitor` and `-package` to ensure correct Java namespacing [pom.xml:94-96]().

### Build Helper Plugin
Because ANTLR generates code into a specific subdirectory, the `build-helper-maven-plugin` is utilized to ensure the Maven compiler recognizes these generated files as valid source code during the compilation phase [pom.xml:104-122]().

### Maven Shade Plugin (Fat JAR)
To create a portable, standalone executable, Malimite uses the `maven-shade-plugin`. This merges all dependencies into a single "fat" JAR.

*   **Main Class**: `com.lauriewired.malimite.Malimite` [pom.xml:161]()
*   **Signature Stripping**: A critical step in the build is the removal of security signatures from dependency JARs (specifically BouncyCastle). If these are not stripped, the Java Virtual Machine will throw a `SecurityException` because the combined JAR's signature won't match the original signed artifacts [pom.xml:148-158]().

**Artifact Transformation Flow**
```mermaid
graph LR
    subgraph "Input Artifacts"
        code["Malimite Classes"]
        deps["External JARs"]
        bc["BouncyCastle JARs"]
    end

    subgraph "Shade Transformer"
        direction TB
        merge["Merge Classes"]
        strip["Strip META-INF/*.SF, *.DSA, *.RSA"]
        manifest["Set Main-Class"]
    end

    code --> merge
    deps --> merge
    bc --> strip
    strip --> merge
    merge --> manifest
    manifest --> final["Fat JAR"]

    final:::file
    classDef file stroke-dasharray: 5 5
```
Sources: [pom.xml:137-167]()

## Build Execution

### Prerequisites
*   **JDK 11**: The project is strictly configured for Java 11 compatibility [pom.xml:13-15]().
*   **Maven 3.x**: Required for processing the `pom.xml`.

### Compilation Command
To perform a full build from a clean state:

```bash
mvn clean package
```

This command triggers the following sequence:
1.  **Clean**: Removes the `target/` directory [pom.xml:76]().
2.  **Generate Sources**: Runs `antlr4-maven-plugin` to create the parser [pom.xml:84-86]().
3.  **Compile**: Compiles both manual and generated Java code using `maven-compiler-plugin` [pom.xml:125-134]().
4.  **Package**: Invokes `maven-shade-plugin` to bundle dependencies and strip signatures [pom.xml:141-143]().

The resulting artifact is located at `target/malimite-1.0-SNAPSHOT.jar`.

## Project File Exclusions
The project includes a `.gitignore` to prevent build artifacts and local environment settings from being committed. Key exclusions include:
*   `target/`: Maven build output [ .gitignore:2]().
*   `malimite.properties`: Local user configuration and API keys [ .gitignore:52]().
*   `*.class` and `*.jar`: Compiled bytecode and temporary archives [ .gitignore:25-26]().

Sources: [.gitignore:1-54]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/main/java/com/lauriewired/malimite/Malimite.java](src/main/java/com/lauriewired/malimite/Malimite.java)
- [src/main/resources/icons/app-icon.png](src/main/resources/icons/app-icon.png)

</details>



This page provides a technical breakdown of the Malimite codebase structure, package layout, and the orchestration of its core components. Malimite is a Java-based Maven project designed for the analysis and decompilation of iOS and macOS binaries.

## Project Overview

Malimite is organized as a standard Maven project. The architecture separates the user interface, the decompilation engine (interfacing with Ghidra), the database persistence layer (SQLite), and the AI analysis logic.

```mermaid
flowchart TD
    subgraph "Malimite Root Directory"
        direction TB
        POM["pom.xml"]
        SRC["src/main/java"]
        RES["src/main/resources"]
        ANTLR["src/main/antlr4"]
        DBB["DecompilerBridge/"]
    end

    subgraph "Codebase Layout"
        direction LR
        SRC --> PKG["com.lauriewired.malimite.*"]
        ANTLR --> GRAMMAR["C/C++ Grammars"]
        RES --> ASSETS["Icons, Themes, Scripts"]
    end

    POM -.-> |Configures| SRC
    POM -.-> |Compiles| ANTLR
```

**Key Project Components:**
*   **`pom.xml`**: Defines the project object model, including dependencies like `rsyntaxtextarea`, `flatlaf`, `sqlite-jdbc`, and `antlr4-runtime` [pom.xml:17-74](). It also configures the build pipeline for ANTLR source generation [pom.xml:79-101]().
*   **`src/main/java`**: Contains the core logic divided into functional packages (ui, decompile, database, configuration, utils).
*   **`src/main/antlr4`**: Contains the grammar files used by the `antlr4-maven-plugin` to generate the `SyntaxParser` [pom.xml:91-92]().
*   **`DecompilerBridge/`**: Contains the Ghidra-side scripts (e.g., `DumpClassData.java`) that facilitate the socket-based communication between Malimite and the Ghidra headless analyzer.

Sources: [pom.xml:1-178](), [src/main/java/com/lauriewired/malimite/Malimite.java:1-32]()

## Package Layout and Implementation

The Malimite source code is partitioned into specialized packages to ensure a clean separation of concerns.

### Core Package: `com.lauriewired.malimite`
The root package contains the main entry point, `Malimite.java` [src/main/java/com/lauriewired/malimite/Malimite.java:31-34](). This class initializes the `Config` object, sets the Look and Feel (Laf) using `FlatLaf`, and launches the initial file selection GUI [src/main/java/com/lauriewired/malimite/Malimite.java:36-54]().

### Package Breakdown

| Package Path | Primary Responsibility | Key Classes |
| :--- | :--- | :--- |
| `ui` | Swing-based interface components | `AnalysisWindow`, `ApplicationMenu`, `SyntaxHighlighter` |
| `decompile` | Orchestration of the decompilation lifecycle | `DynamicDecompile`, `GhidraProject`, `SyntaxParser` |
| `database` | SQLite persistence and querying | `SQLiteDBHandler` |
| `configuration` | Global settings and persistence | `Config` |
| `utils` | Binary parsing and file manipulation | `FileProcessing`, `MachoUtils`, `PlistUtils` |
| `tools` | External integrations (AI, Terminal) | `AIBackend`, `TerminalRunner` |
| `security` | Encryption for sensitive keys | `KeyEncryption` |

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:1-12]()

## Data Flow and Component Interaction

The following diagram maps the "Natural Language" functional requirements to the specific "Code Entities" that execute them during a typical analysis session.

```mermaid
sequenceDiagram
    participant U as User
    participant M as Malimite.java
    participant AW as ui.AnalysisWindow
    participant DD as decompile.DynamicDecompile
    participant DB as database.SQLiteDBHandler
    participant AI as tools.AIBackend

    U->>M: Selects IPA/Mach-O
    M->>AW: show(file, config)
    AW->>DD: initiateAnalysis()
    Note over DD: Spawns Ghidra Headless
    DD->>DB: insertClass() / insertFunction()
    AW->>DB: queryFunctions()
    DB-->>AW: ResultSet (Code)
    U->>AW: Click "Function Assist"
    AW->>AI: analyzeFunction(code)
    AI-->>AW: Markdown Summary
```

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:137-172](), [src/main/java/com/lauriewired/malimite/Malimite.java:182-183]()

## Key Subsystems

### 1. UI and Syntax Highlighting
The UI utilizes `RSyntaxTextArea` for code display [src/main/java/com/lauriewired/malimite/Malimite.java:16](). Theme switching is handled by `updateTheme(String theme)`, which recursively updates all window components and reapplies the `SyntaxHighlighter` custom theme [src/main/java/com/lauriewired/malimite/Malimite.java:99-123]().

### 2. Decompiler Orchestration
The system interfaces with Ghidra via the `decompile` package. The `DynamicDecompile` class manages the lifecycle of the `analyzeHeadless` process. Data is streamed from Ghidra into the Malimite database using a custom socket protocol defined in the `DecompilerBridge` directory.

### 3. Build Configuration (Maven)
The `pom.xml` file is critical for managing the complex build requirements of Malimite:
*   **ANTLR Generation**: The `antlr4-maven-plugin` transforms grammars into Java visitors and parsers [pom.xml:79-101]().
*   **Fat JAR Creation**: The `maven-shade-plugin` packages all dependencies into a single executable [pom.xml:137-167](). It specifically excludes BouncyCastle signature files to prevent security provider errors [pom.xml:151-156]().

```mermaid
flowchart LR
    subgraph "Source Processing"
        G[".g4 Grammars"] -->|antlr4-maven-plugin| J["Generated Java Parsers"]
        J -->|build-helper-maven-plugin| CP["Compiler Path"]
    end
    
    subgraph "Packaging"
        CP -->|maven-compiler-plugin| B["Bytecode"]
        B -->|maven-shade-plugin| JAR["malimite-1.0-SNAPSHOT.jar"]
    end
```

Sources: [pom.xml:79-122](), [pom.xml:137-167]()

## Resource Directories

*   **`src/main/resources/icons`**: Contains the application icon (`app-icon.png`) and toolbar icons [src/main/java/com/lauriewired/malimite/Malimite.java:63]().
*   **`src/main/resources/scripts`**: Ghidra Python/Java scripts used during headless analysis.
*   **`src/main/resources/themes`**: XML definitions for code syntax highlighting.

Sources: [pom.xml:169-176](), [src/main/resources/icons/app-icon.png:1-3]()

---

# Page: Extending Malimite

# Extending Malimite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/antlr4/CPP14Lexer.g4](src/main/antlr4/CPP14Lexer.g4)
- [src/main/antlr4/CPP14Parser.g4](src/main/antlr4/CPP14Parser.g4)
- [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java](src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java)
- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java](src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)

</details>



This wiki page provides a guide for developers who want to add new features or modify existing functionality in Malimite. It covers the main extension points, including AI providers, ANTLR4 grammars, library definitions, and UI components.

## Extension Points Overview

Malimite is designed with modularity in mind, providing several well-defined extension points.

```mermaid
flowchart TD
    subgraph "Extension Points"
        UI["UI Extensions"]
        Decompilation["Decompilation Extensions"]
        AI["AI Integration Extensions"]
        Database["Database Extensions"]
    end

    UI --> |"Add Library Configs"| LibConfig["LibraryConfigDialog"]
    UI --> |"Add Search Views"| SearchResults["SearchResultsDialog"]
    
    Decompilation --> |"Extend Grammar"| ANTLR["ANTLR4 CPP14 Parser"]
    Decompilation --> |"Define Frameworks"| LibDefs["LibraryDefinitions"]
    
    AI --> |"Add AI providers"| AIProviders["AIBackend Providers"]
    AI --> |"Add Prompt Actions"| AIAnalysis["AIBackend Prompts"]
    
    Database --> |"Extend Queries"| SQLQueries["SQLiteDBHandler Queries"]
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:38-45](), [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:12-59](), [src/main/antlr4/CPP14Parser.g4:37-39]()

## Extending AI Integration

The `AIBackend` class serves as the orchestration layer for all LLM-based features. Developers can add new providers (e.g., Anthropic Claude) or new analysis actions (e.g., "Deobfuscate").

### Adding New AI Providers
To add a new provider, you must register a new `Model` and implement the request logic in `sendToModel`.

```mermaid
flowchart LR
    subgraph "AIBackend Space"
        SUPPORTED_MODELS["SUPPORTED_MODELS Array"]
        sendToModel["sendToModel() Switch"]
        sendRequest["send[Provider]Request()"]
    end

    SUPPORTED_MODELS --> |"Add new Model()"| sendToModel
    sendToModel --> |"Case 'new_provider'"| sendRequest
```

1.  **Register Model**: Add a new entry to the `SUPPORTED_MODELS` array [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:38-45]().
2.  **Implement Request Logic**: Add a case for the provider in `sendToModel` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:118-141]().
3.  **API URL**: Define the endpoint constant (e.g., `CLAUDE_API_URL`) [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:56-56]().

### Adding New Analysis Actions
New prompts can be added to `getPromptForAction`. Currently, Malimite supports "Auto Fix", "Summarize", and "Find Vulnerabilities" [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:81-95]().

- **Prompts**: Defined as static constants like `SUMMARIZE_PROMPT` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:65-69]().
- **Delimiters**: If adding code-generation features, ensure you use `BEGIN_FUNCTION` and `END_FUNCTION` tags to allow the UI to parse individual methods from the AI response [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:62-62]().

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:21-141]()

## Extending Decompilation Analysis (ANTLR4)

Malimite uses ANTLR4 to parse decompiled C++ code for cross-reference extraction and symbol identification.

### Modifying the C/CPP14 Grammar
The grammar files are located in `src/main/antlr4/`.
- **Lexer**: `CPP14Lexer.g4` defines tokens like `Identifier`, `IntegerLiteral`, and keywords [src/main/antlr4/CPP14Lexer.g4:7-284]().
- **Parser**: `CPP14Parser.g4` defines the language structure, such as `translationUnit` and `postfixExpression` [src/main/antlr4/CPP14Parser.g4:37-126]().

To support custom Ghidra-specific syntax (like specific calling convention attributes), you may need to modify the `unaryExpression` or `declaration` rules.

Sources: [src/main/antlr4/CPP14Parser.g4:26-126](), [src/main/antlr4/CPP14Lexer.g4:5-392]()

## Managing Library Definitions

`LibraryDefinitions` controls which classes are skipped during the intensive decompilation process to save time.

- **Default Libraries**: A static list of common iOS/macOS frameworks (UIKit, Foundation, etc.) is maintained in `DEFAULT_LIBRARIES` [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:12-59]().
- **Dynamic Updates**: Users can add or remove libraries via the `LibraryConfigDialog` [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java:51-76]().
- **Active Filter**: The `getActiveLibraries(Config config)` method merges the default list with user-defined overrides [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:66-79]().

Sources: [src/main/java/com/lauriewired/malimite/configuration/LibraryDefinitions.java:10-79](), [src/main/java/com/lauriewired/malimite/ui/LibraryConfigDialog.java:8-105]()

## Database and Search Extensions

When adding new searchable entities, developers interact with `SQLiteDBHandler` and `SearchResultsDialog`.

```mermaid
sequenceDiagram
    participant UI as SearchResultsDialog
    participant DB as SQLiteDBHandler
    participant SQL as SQLite File

    UI->>DB: searchCodebase(searchTerm)
    DB->>SQL: SELECT from Classes/Functions
    SQL-->>DB: ResultSet
    DB-->>UI: List<Map<String, String>>
    UI->>UI: loadSearchResults()
```

- **Search Logic**: `dbHandler.searchCodebase(searchTerm)` is the primary entry point for querying the decompiler output [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java:67-68]().
- **Navigation**: Double-clicking a search result triggers `handleDoubleClick`, which maps database "container" names back to the file tree path (e.g., `Classes/ContainerName/FunctionName`) [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java:110-144]().

Sources: [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java:11-145]()

## Legacy Context: iPax Codebase

Developers may encounter references to "iPax" in legacy comments or older documentation. Malimite evolved from the iPax project, and certain architectural decisions (such as the specific use of the ANTLR4 C++ grammar for Objective-C analysis) stem from this heritage. When extending the decompiler bridge, ensure compatibility with the existing JSON-based communication protocol used by the legacy Ghidra scripts.

Sources: [src/main/antlr4/CPP14Parser.g4:1-21]() (Copyright/History context)

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java](src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java](src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java)
- [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java](src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java](src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java](src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java)
- [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java](src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java)

</details>



This document provides a high-level overview of advanced techniques and workflows for power users of Malimite. It covers sophisticated features that allow for more efficient and in-depth analysis of iOS and macOS applications, including UI customization, runtime symbol handling, and deep cross-reference navigation.

## Syntax Highlighting and Customization

Malimite utilizes a sophisticated syntax highlighting pipeline based on `RSyntaxTextArea` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:13-13](). Beyond standard C++ highlighting, Malimite implements a `CustomTokenMaker` [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:8-8]() that intercepts the token stream to identify specialized iOS runtime symbols.

### Runtime Symbol Identification
The system specifically targets Swift and Objective-C runtime methods (e.g., `_swift_retain`, `_objc_msgSend`) and assigns them a unique `RUNTIME_METHOD` token type [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:10-10](). These symbols are categorized by the `RuntimeMethodHandler` [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:9-9]() into groups such as "Memory Management", "Dynamic Casting", and "Concurrency" [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:28-42]().

### Theme Integration
The `SyntaxHighlighter` dynamically adjusts color palettes based on the system's dark or light theme [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:54-54](). It applies specific `Style` objects to tokens, ensuring that critical reverse-engineering identifiers remain legible across different UI states [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:64-64]().

For details on the token pipeline and color definitions, see [Syntax Highlighting and Customization](#8.1).

**Syntax Highlighting Logic Flow**
```mermaid
flowchart TD
    subgraph "Code_Entity_Space"
        TM["CustomTokenMaker"]
        RMH["RuntimeMethodHandler"]
        SH["SyntaxHighlighter"]
    end

    subgraph "Natural_Language_Space"
        Text["Decompiled Code Text"]
        Theme["UI Theme (Dark/Light)"]
    end

    Text --> TM
    TM -->|"Check Prefix (_swift_/_objc_)"| RMH
    RMH -->|"Identify Category"| TM
    TM -->|"Assign RUNTIME_METHOD Token"| SH
    Theme --> SH
    SH -->|"Apply Style/Color"| FinalView["Highlighted Editor View"]
```
Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:40-65](), [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:20-29](), [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:8-25]()

## Advanced Cross-Reference Analysis

Malimite enables deep navigation through the binary's call graph and data usage via its cross-reference (XREF) system. This system bridges the gap between static code display and the underlying relational database.

### The References Dialog
The `ReferencesDialog` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:13-13]() serves as the central hub for XREF data. It distinguishes between function calls and local variable usage by querying the `SQLiteDBHandler` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-146](). This allows users to track where a specific method is invoked or where a variable is modified across the entire executable.

### Keyboard Workflows
To facilitate rapid analysis, Malimite binds the `x` key to the XREF action via `KeyboardShortcuts` [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:17-17]() and `ReferenceHandler` [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:19-19](). Pressing `x` while a word is selected or under the cursor triggers a lookup in the `Classes`, `Functions`, or `LocalVariableReferences` tables [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:96-102]().

For details on navigating the call graph and using XREF shortcuts, see [Advanced Cross-Reference Analysis](#8.2).

**Cross-Reference Resolution Path**
```mermaid
flowchart LR
    subgraph "UI_Action_Space"
        KeyX["Press 'x' Key"]
        RightClick["Right-Click -> Find References"]
    end

    subgraph "Code_Entity_Space"
        RH["ReferenceHandler"]
        RD["ReferencesDialog"]
        DB["SQLiteDBHandler"]
    end

    KeyX --> RH
    RightClick --> RD
    RH -->|"getWordAtCursor()"| RD
    RD -->|"isFunctionName() / getLocalVariableReferences()"| DB
    DB -->|"Query SQLite Tables"| RD
    RD -->|"Populate JTable"| UserView["References Table View"]
```
Sources: [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:15-24](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:15-24](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-146]()

## Summary of Advanced Components

| Component | Role | Primary Files |
| :--- | :--- | :--- |
| **Syntax Pipeline** | Customizes code appearance and identifies runtime symbols. | `SyntaxHighlighter.java`, `CustomTokenMaker.java` |
| **Runtime Handler** | Categorizes Objective-C and Swift internal methods. | `RuntimeMethodHandler.java` |
| **XREF Engine** | Manages the discovery and display of code relationships. | `ReferencesDialog.java`, `ReferenceHandler.java` |
| **Shortcut System** | Maps physical user inputs to analysis actions. | `KeyboardShortcuts.java` |

Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:33-40](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:13-19](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:12-15]()

---

# Page: Syntax Highlighting and Customization

# Syntax Highlighting and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java](src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java](src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java)
- [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java](src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java)

</details>



## Purpose and Scope

This document explains Malimite's syntax highlighting system and customization options. It covers how the application implements syntax highlighting for decompiled code, supports different themes, and provides special highlighting for Swift and Objective-C runtime symbols via the `CustomTokenMaker` pipeline.

## Syntax Highlighting System Overview

Malimite uses a customized implementation of the `RSyntaxTextArea` library to provide robust syntax highlighting for decompiled code. The system supports both light and dark themes, automatic word highlighting, and special handling for runtime methods.

### Highlighting Architecture

The system bridges the gap between raw text and semantic code entities by intercepting the tokenization process.

```mermaid
flowchart TD
    subgraph "Natural Language Space (UI Concepts)"
        Theme["Theme (Dark/Light)"]
        WordHighlight["Word Selection Highlight"]
        RuntimeMethod["Runtime Method Recognition"]
    end

    subgraph "Code Entity Space (Implementation)"
        RSyntaxTextArea["RSyntaxTextArea\n[org.fife.ui.rsyntaxtextarea.RSyntaxTextArea]"]
        SyntaxHighlighter["SyntaxHighlighter.java\n[com.lauriewired.malimite.ui.SyntaxHighlighter]"]
        CustomTokenMaker["CustomTokenMaker.java\n[com.lauriewired.malimite.ui.CustomTokenMaker]"]
        RuntimeMethodHandler["RuntimeMethodHandler.java\n[com.lauriewired.malimite.tools.RuntimeMethodHandler]"]
    end

    Theme -->|"applied via"| SyntaxHighlighter
    SyntaxHighlighter -->|"registers"| CustomTokenMaker
    CustomTokenMaker -->|"queries"| RuntimeMethodHandler
    RSyntaxTextArea -->|"uses"| CustomTokenMaker
    RSyntaxTextArea -->|"configured by"| SyntaxHighlighter
```

Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:33-45](), [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:8-15]()

## Theme Support

The syntax highlighting system automatically detects whether a light or dark theme is in use and applies appropriate color schemes for optimal readability.

### Theme Detection

The system determines the current theme based on the background color brightness retrieved from the `UIManager` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:48-54]().

```mermaid
flowchart LR
    UIManager["UIManager.getColor('Panel.background')"] -->|"getBackground()"| Background["Background Color"]
    Background -->|"isDarkTheme()"| Brightness["Brightness Calculation"]
    Brightness -->|"< 0.5"| Dark["Dark Theme Palette"]
    Brightness -->|">= 0.5"| Light["Light Theme Palette"]
```

Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:47-54](), [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:147-152]()

### Color Palettes

The `SyntaxHighlighter.applyCustomTheme` method defines specific hex codes for various token types [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:40-120]().

| Token Type | Dark Theme Hex | Light Theme Hex |
|------------|----------------|-----------------|
| `RESERVED_WORD` | `#569CD6` | `#0000FF` |
| `DATA_TYPE` | `#4EC9B0` | `#267F99` |
| `FUNCTION` | `#DCDCAA` | `#795E26` |
| `LITERAL_NUMBER` | `#D7BA7D` | `#098658` |
| `LITERAL_STRING` | `#CE9178` | `#376E9B` (valueColor) |
| `COMMENT_EOL` | `#57A64A` | `#008000` |
| `IDENTIFIER` | `#9CDCFE` | `#001080` |

Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:75-120]()

## Word Highlighting

Malimite implements a `SmartHighlightPainter` to automatically highlight all occurrences of a word when a user clicks on it or moves the caret [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:18-37]().

1.  **Caret Tracking**: A `CaretListener` is added to the `RSyntaxTextArea` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:162-164]().
2.  **Word Extraction**: The system identifies the word at the current caret position using `getWordAtCaret` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:214-228]().
3.  **Regex Matching**: A `Pattern` is compiled for the selected word, and the `Highlighter` adds a `HIGHLIGHT_COLOR` (Yellow with 70 alpha) to every match [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:36-37](), [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:185-200]().

Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:160-234]()

## Runtime Method Highlighting

A key feature of Malimite is the specialized highlighting for Swift and Objective-C runtime methods, which are often pervasive in iOS decompilation.

### CustomTokenMaker Pipeline

The `CustomTokenMaker` class extends `CPlusPlusTokenMaker` to intercept the token stream [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:8-13]().

```mermaid
sequenceDiagram
    participant TA as RSyntaxTextArea
    participant CTM as CustomTokenMaker
    participant RMH as RuntimeMethodHandler
    
    TA->>CTM: getTokenList(text, startOffset)
    CTM->>CTM: super.getTokenList() (Standard C++ Lexing)
    loop For each Token t
        alt t.getType() == IDENTIFIER
            CTM->>CTM: lexeme = t.getLexeme()
            alt lexeme starts with "_swift_" or "_objc_"
                CTM->>RMH: isSwiftRuntimeMethod(lexeme)
                RMH-->>CTM: true
                CTM->>CTM: t.setType(RUNTIME_METHOD)
            end
        end
    end
    CTM-->>TA: return modified tokenList
```

Sources: [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:12-33]()

### RuntimeMethodHandler Categories

The `RuntimeMethodHandler` maintains a static map of categories and their associated method names [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:9-11]().

| Category | Representative Methods |
|----------|------------------------|
| **Object Retain/Release** | `_swift_retain`, `_swift_release`, `_swift_bridgeObjectRelease` |
| **Dynamic Casting** | `_swift_dynamicCast`, `_swift_dynamicCastClass`, `_swift_getGenericMetadata` |
| **Memory Management** | `_swift_allocObject`, `_swift_slowAlloc`, `_swift_bufferAllocate` |
| **Concurrency** | `_swift_task_create`, `_swift_task_suspend`, `_swift_task_group_add` |
| **Objective-C Messaging** | `_objc_msgSend`, `_objc_msgSendSuper`, `_objc_msgForward` |
| **Objective-C Memory** | `_objc_retain`, `_objc_release`, `_objc_autoreleasePoolPush` |

Sources: [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:13-215]()

### Implementation of RUNTIME_METHOD Token

The `RUNTIME_METHOD` is defined as a custom integer offset from the base `Token.IDENTIFIER` [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:10](). The `SyntaxHighlighter` assigns a specific color to this token type:
*   **Dark Theme**: Very light blue `new Color(210, 240, 255)` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:61-62]().
*   **Light Theme**: Brighter blue `new Color(0, 150, 255)` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:63-64]().

Sources: [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:60-64](), [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:10]()

---

# Page: Advanced Cross-Reference Analysis

# Advanced Cross-Reference Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java](src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java)
- [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java](src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java](src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java](src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java)

</details>



## Purpose and Scope

This document covers advanced techniques for cross-reference (XREF) analysis in Malimite. It details the implementation of function and variable navigation, the keyboard shortcut system, and the underlying data flow between the UI and the SQLite database. These features enable researchers to trace data flow and control flow across decompiled iOS and macOS binaries.

For the initial extraction logic during decompilation, see [3.3. Cross-Reference Analysis]().

## Cross-Reference System Architecture

Malimite's XREF system bridges the gap between static decompiled code and a searchable relational model. The system relies on the `ReferenceHandler` to bridge user input from the `RSyntaxTextArea` to the `ReferencesDialog`.

### System Data Flow

The following diagram illustrates how a user action in the "Natural Language/UI Space" triggers a lookup in the "Code Entity Space" (SQLite schema).

```mermaid
graph TD
    subgraph "UI Space (User Interaction)"
        A["RSyntaxTextArea (Editor)"] -- "Key 'x' Pressed" --> B["KeyboardShortcuts"]
        B -- "getSelectedText() / getWordAtCursor()" --> C["ReferenceHandler"]
    end

    subgraph "Logic Space (Orchestration)"
        C -- "handleReferenceRequest()" --> D["ReferencesDialog.show()"]
        D -- "isLocalVariable()" --> E{"Type Check"}
    end

    subgraph "Code Entity Space (SQLiteDBHandler)"
        E -- "isFunctionName()" --> F[("Functions Table")]
        E -- "getTypeInformation()" --> G[("TypeInformation Table")]
        E -- "getLocalVariableReferences()" --> H[("LocalVariableReferences Table")]
        D -- "loadFunctionReferences()" --> I[("FunctionReferences Table")]
    end

    F --> J["Populate ReferencesDialog Table"]
    G --> J
    H --> J
    I --> J
```

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:15-44](), [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:19-33](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:15-24]()

## Keyboard Shortcut Implementation

The primary entry point for XREF analysis is the `x` key. This is bound via two mechanisms to ensure responsiveness regardless of focus:

1.  **Direct KeyListener**: `ReferenceHandler.attachTo()` adds a `KeyAdapter` to the `RSyntaxTextArea` [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:15-24]().
2.  **ActionMap Binding**: `KeyboardShortcuts.setupShortcuts()` maps the `x` `KeyStroke` to the `showReferences` action [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:16-23]().

### Identifier Extraction
When 'x' is pressed, the system attempts to resolve the "target" identifier:
- If text is selected, it uses `getSelectedText()` [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:27-29]().
- If no selection exists, `getWordAtCursor()` uses a regex `[a-zA-Z_$][a-zA-Z0-9_$]*` to find word boundaries around the caret [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:13-13](), [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:51-78]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferenceHandler.java:12-83](), [src/main/java/com/lauriewired/malimite/ui/KeyboardShortcuts.java:26-56]()

## The References Dialog

The `ReferencesDialog` class manages the display of XREF results in a `JTable`. It dynamically adjusts its schema based on whether the identifier is a function or a local variable.

### Variable vs. Function Detection
The dialog uses `isLocalVariable()` to determine the query strategy [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:125-146]():
1.  **Function Check**: Queries `dbHandler.isFunctionName(name)`.
2.  **Type Check**: Queries `TypeInformation` table for the variable name.
3.  **Ref Check**: Queries `LocalVariableReferences` for existing hits.

### Database Interaction
The dialog retrieves data from the `SQLiteDBHandler` using specific tables:

| Feature | Database Table | Query Method |
| :--- | :--- | :--- |
| **Function Callers** | `FunctionReferences` | `loadFunctionReferences()` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:101-101]() |
| **Variable Usage** | `LocalVariableReferences` | `loadLocalVariableReferences()` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:98-98]() |
| **Type Info** | `TypeInformation` | `getVariableType()` [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:148-154]() |

### Navigation Flow
When a user double-clicks a row in the `referencesTable`, `handleDoubleClick` triggers the `AnalysisWindow` to jump to the specific `lineNumber` and file associated with that reference [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:105-115]().

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:13-176](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:86-117]()

## Call Graph Navigation

Malimite facilitates call graph traversal through recursive XREF lookups.

### Advanced Analysis Workflow
1.  **Identify Sink**: Locate a sensitive function (e.g., `CCCrypt`, `sendToHost`).
2.  **Find Callers**: Press `x` to open `ReferencesDialog`.
3.  **Trace Upward**: Double-click a source function in the table to navigate to the caller's decompilation.
4.  **Repeat**: Press `x` on the new function name to continue moving up the call stack.

```mermaid
sequenceDiagram
    participant U as User
    participant AW as AnalysisWindow
    participant RH as ReferenceHandler
    participant RD as ReferencesDialog
    participant DB as SQLiteDBHandler

    U->>AW: Selects function name "encryptData"
    U->>AW: Presses 'x'
    AW->>RH: handleReferenceRequest()
    RH->>RD: show(..., "encryptData", ...)
    RD->>DB: getFunctionCrossReferences("encryptData")
    DB-->>RD: List of [SourceFunction, LineNumber]
    RD->>U: Displays JTable with 5 callers
    U->>RD: Double-clicks "mainMenuHandler"
    RD->>AW: navigateToFunction("mainMenuHandler")
```

Sources: [src/main/java/com/lauriewired/malimite/ui/ReferencesDialog.java:105-115](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:154-166]()

## Technical Implementation Details

### Database Schema for XREFs
The `SQLiteDBHandler` initializes three critical tables for advanced analysis:
- **`FunctionReferences`**: Maps `sourceFunction` to `targetFunction` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:86-96]().
- **`LocalVariableReferences`**: Tracks `variableName` usage within a `containingFunction` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:98-106]().
- **`TypeInformation`**: Stores the inferred `variableType` from the decompiler [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:108-117]().

### Menu Integration
XREFs are also accessible via the **Windows -> Xrefs** menu item, which invokes `ReferenceHandler.handleReferenceRequest` using the current class and function context from `AnalysisWindow` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:154-166]().

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:58-131](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:122-175]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/malimite_features_github.png](media/malimite_features_github.png)
- [media/malimite_logo.png](media/malimite_logo.png)
- [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java)
- [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java](src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java)
- [src/main/java/com/lauriewired/malimite/files/InfoPlist.java](src/main/java/com/lauriewired/malimite/files/InfoPlist.java)
- [src/main/java/com/lauriewired/malimite/files/Macho.java](src/main/java/com/lauriewired/malimite/files/Macho.java)
- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java](src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java)
- [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java](src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)
- [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java](src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java)

</details>



This page provides definitions for codebase-specific terminology, jargon, and domain concepts used throughout the Malimite project. It serves as a reference for onboarding engineers to understand the mapping between high-level reverse engineering concepts and their specific implementations in the Malimite source code.

## Core System Terms

### DecompilerBridge
The communication layer and protocol used to interface the Java-based Malimite UI with the Ghidra headless analyzer. It utilizes a socket-based architecture to stream decompilation data and metadata from Ghidra scripts to the Malimite database.
*   **Implementation**: Managed by `GhidraProject` which starts a `ServerSocket` on a port (starting at `8765`) to receive data [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:31-68]().
*   **Data Flow**: Ghidra executes `DumpClassData.java` which connects back to Malimite to send class, function, and Mach-O metadata [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:85-159]().

### Mach-O (Universal / Fat Binary)
The executable file format used by iOS and macOS. Malimite handles "Universal" binaries which contain multiple architecture "slices" (e.g., arm64 and x86_64) in a single file.
*   **Implementation**: The `Macho` class parses the magic numbers (`0xcafebabe` or `0xbebafeca`) to detect universal headers [src/main/java/com/lauriewired/malimite/files/Macho.java:18-26]().
*   **Key Function**: `extractSlice` is used to pull a specific architecture out of a fat binary for analysis [src/main/java/com/lauriewired/malimite/files/Macho.java:74-93]().

### Runtime Methods
Specific symbols prefixed with `_swift_` or `_objc_` that represent internal calls to the Swift or Objective-C runtimes. Malimite provides specialized syntax highlighting for these to distinguish them from user-defined logic.
*   **Implementation**: `RuntimeMethodHandler` categorizes these symbols (e.g., "Memory Management", "Dynamic Casting") [src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java:9-25]().
*   **UI Mapping**: `CustomTokenMaker` identifies these lexemes during the syntax parsing phase and assigns them the `RUNTIME_METHOD` token type [src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java:13-32]().

---

## Technical Concept Mapping

The following diagram illustrates how natural language concepts used by reverse engineers map to specific classes and data structures within the Malimite codebase.

### Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Metadata"]
        B["Binary Executable"]
        C["Code Search"]
        D["AI Translation"]
    end

    subgraph "Code Entity Space"
        A --> E["InfoPlist.java"]
        B --> F["Macho.java"]
        C --> G["SQLiteDBHandler.java"]
        D --> H["AIBackend.java"]
    end

    subgraph "Implementation Details"
        E --> E1["extractCFBundleExecutable()"]
        F --> F1["processUniversalMacho()"]
        G --> G1["searchCodebase()"]
        H --> H1["sendToModel()"]
    end
```
**Sources**: [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:63-73](), [src/main/java/com/lauriewired/malimite/files/Macho.java:45-51](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:67-108](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141]()

---

## Domain Vocabulary

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **analyzeHeadless** | The Ghidra utility used to run scripts without a GUI. | [GhidraProject.java:71-95]() |
| **CFBundleExecutable** | The key in `Info.plist` that identifies the main binary. | [InfoPlist.java:63-73]() |
| **CustomTokenMaker** | An extension of `CPlusPlusTokenMaker` for custom syntax. | [CustomTokenMaker.java:8-10]() |
| **Heartbeat** | The initial "HEARTBEAT" string sent by Ghidra to confirm connection. | [GhidraProject.java:127-131]() |
| **WAL Mode** | SQLite "Write-Ahead Logging" used for concurrent database access. | [SQLiteDBHandler.java:47-48]() |
| **Xref (Cross-Reference)** | A link between a calling function and a target function. | [SQLiteDBHandler.java:86-96]() |

---

## System Architecture Overview

This diagram shows the relationship between the different subsystems defined in this glossary and how data flows through the application during a typical analysis session.

### Data Flow Architecture
```mermaid
sequenceDiagram
    participant UI as "AnalysisWindow (UI)"
    participant GP as "GhidraProject"
    participant DB as "SQLiteDBHandler"
    participant AI as "AIBackend"

    UI->>GP: "decompileMacho()"
    GP->>GP: "start ServerSocket"
    GP->>GP: "run analyzeHeadless"
    Note over GP: Ghidra Script connects
    GP->>DB: "insertClass() / insertFunction()"
    DB->>DB: "Commit Transaction"
    UI->>DB: "getAllClassesAndFunctions()"
    UI->>AI: "sendToModel(prompt)"
    AI-->>UI: "Translated/Summarized Code"
```
**Sources**: [src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java:48-159](), [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:42-131](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141]()

---

## AI Specific Terminology

### Prompt Actions
Malimite uses predefined system prompts to guide the LLM behavior based on user selection in the Function Assist panel.
*   **Auto Fix**: Instructs the model to translate decompiled C-style code back into high-level Swift or Objective-C [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:82-86]().
*   **Summarize**: Generates a markdown description of the function's logic [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:87-89]().
*   **Find Vulnerabilities**: Scans for memory safety and logic issues [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:90-92]().

### Delimiters
To parse LLM responses accurately, Malimite expects specific markers:
*   `BEGIN_FUNCTION` / `END_FUNCTION`: Used to wrap individual translated methods so the UI can separate them from conversational text [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-63]().

**Sources**:
* `src/main/java/com/lauriewired/malimite/decompile/GhidraProject.java`
* `src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java`
* `src/main/java/com/lauriewired/malimite/files/Macho.java`
* `src/main/java/com/lauriewired/malimite/files/InfoPlist.java`
* `src/main/java/com/lauriewired/malimite/tools/AIBackend.java`
* `src/main/java/com/lauriewired/malimite/tools/RuntimeMethodHandler.java`
* `src/main/java/com/lauriewired/malimite/ui/CustomTokenMaker.java`
* `src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java`