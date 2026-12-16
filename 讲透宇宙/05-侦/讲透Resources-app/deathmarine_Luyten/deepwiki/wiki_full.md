# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [license.txt](license.txt)
- [luyten.ico](luyten.ico)

</details>



This document provides a technical overview of Luyten, a Java decompiler GUI application that serves as a front-end for the Procyon decompiler. Luyten enables users to analyze and understand Java bytecode by converting it into readable Java source code through an intuitive graphical interface.

## Purpose and Scope

Luyten is designed to decompile compiled Java class files and JAR archives into human-readable Java source code. It provides a feature-rich user interface with syntax highlighting, search capabilities, and configuration options to customize the decompilation process. This document covers the general architecture, main components, and key features of the Luyten decompiler system.

For detailed instructions on installation and usage, see [Getting Started](#1.1). For specific features information, refer to [Features](#1.2). For implementation details of individual components, see [Architecture](#2) and [Core Components](#3).

Sources: [ReadMe.md](ReadMe.md)

## High-Level Architecture

Luyten follows a modular architecture that separates core functionality, user interface, configuration management, and decompilation processing.

```mermaid
graph TD
    User(["User"]) --- LuytenApp

    subgraph "Luyten Application"
        direction TB
        Core --- UI
        Core --- Configuration
        Core --- Decompilation
        UI --- Configuration
        Decompilation --- Configuration
    end
    
    LuytenApp --- ExternalLibs
    
    subgraph "External Libraries"
        direction TB
        Procyon["Procyon Decompiler"]
        RSyntaxTextArea["RSyntaxTextArea"]
        AppleExtensions["Apple Java Extensions"]
    end
```

**Core Components**: Handle application startup, window management, and coordination between UI and decompilation processes.
**UI Components**: Provide a graphical interface for file selection, code display, and user interaction.
**Configuration**: Manage user preferences and decompiler settings.
**Decompilation**: Interface with Procyon to transform Java bytecode into readable source code.
**External Libraries**: Third-party dependencies that provide essential functionality.

Sources: [ReadMe.md](ReadMe.md)

## Key Components

```mermaid
graph TD
    subgraph "Core System"
        Luyten["Luyten.java"] -->|creates| MainWindow["MainWindow.java"]
        MainWindow -->|uses| Model["Model.java"]
        LuytenOsx["LuytenOsx.java"] -->|extends| Luyten
    end
    
    subgraph "User Interface"
        MainWindow -->|contains| MainMenuBar["MainMenuBar.java"]
        MainWindow -->|uses| FileDialog["FileDialog.java"]
        MainWindow -->|creates| FindBox["FindBox.java"]
        MainWindow -->|creates| FindAllBox["FindAllBox.java"]
        MainWindow -->|manages| OpenFile["OpenFile.java"]
    end
    
    subgraph "Configuration"
        ConfigSaver["ConfigSaver.java"] -->|manages| LuytenPreferences["LuytenPreferences.java"]
        ConfigSaver -->|manages| DecompilerSettings["DecompilerSettings"]
        ConfigSaver -->|manages| WindowPosition["WindowPosition"]
    end
    
    Model -->|interfaces with| Procyon["Procyon Decompiler"]
    OpenFile -->|uses| RSyntaxTextArea["RSyntaxTextArea"]
```

- **Luyten.java**: Application entry point that creates the main window and handles command-line arguments
- **MainWindow.java**: Central UI container that coordinates user interactions and decompilation requests
- **Model.java**: Core logic for loading files and interfacing with the Procyon decompiler
- **OpenFile.java**: Component for displaying decompiled source code with syntax highlighting
- **ConfigSaver.java**: Manages the persistence of user preferences and application settings

Sources: [ReadMe.md](ReadMe.md)

## Decompilation Process

The decompilation process in Luyten follows a well-defined workflow, from file loading to code display:

```mermaid
flowchart TD
    FileSelection["File Selection"] --> LoadFile["Load JAR/Class File"]
    LoadFile --> CreateMetadata["Create Metadata System"]
    CreateMetadata --> ExtractTypes["Extract Type Definitions"]
    ExtractTypes --> ApplySettings["Apply Decompiler Settings"]
    ApplySettings --> DecompileCode["Decompile to Java Code"]
    DecompileCode --> SyntaxHighlight["Apply Syntax Highlighting"]
    SyntaxHighlight --> DisplayCode["Display in UI"]
    
    subgraph "Model.java"
        LoadFile
        CreateMetadata
        ExtractTypes
        ApplySettings
        DecompileCode
    end
    
    subgraph "OpenFile.java"
        SyntaxHighlight
        DisplayCode
    end
```

1. User selects a JAR or class file to decompile
2. Model.java loads the file and creates a Procyon MetadataSystem
3. Type definitions are extracted from the bytecode
4. Decompiler settings are applied based on user preferences
5. Procyon decompiles the bytecode to Java source code
6. RSyntaxTextArea provides syntax highlighting
7. The decompiled code is displayed in the UI

Sources: [ReadMe.md](ReadMe.md)

## External Dependencies

Luyten relies on several external libraries to provide its functionality:

| Library | Purpose | License |
|---------|---------|---------|
| [Procyon](https://bitbucket.org/mstrobel/procyon/overview) | Java decompiler engine that converts bytecode to source code | Apache License 2.0 |
| [RSyntaxTextArea](https://bobbylight.github.io/RSyntaxTextArea/) | Text component providing syntax highlighting and editing features | Modified BSD License |
| Apple Java Extensions | Provides macOS-specific integration for the application | Proprietary |

Sources: [ReadMe.md](ReadMe.md), [license.txt](license.txt)

## Features

### User Interface

- Multi-tabbed interface for viewing multiple decompiled files simultaneously
- Tree view of JAR/class file contents
- Syntax highlighting for decompiled code
- Search functionality (Find/Replace, Find All)
- Copy/save decompiled code

### Decompilation Options

- Type inference options
- Lambda expression handling
- String literal formatting
- Line number preservation
- Variable declaration handling (explicit vs. implicit types)

### Platform Support

- Cross-platform (Windows, macOS, Linux)
- Special integration for macOS via LuytenOsx.java

Sources: [ReadMe.md](ReadMe.md)

## Build and Distribution

Luyten uses Maven for build automation and dependency management:

```mermaid
flowchart LR
    Source["Source Code"] --> Maven["Maven Build System"]
    Maven -->|compile| Bytecode["Compiled Classes"]
    Maven -->|package| UberJAR["Executable JAR"]
    Maven -->|assembly| Distributions["Platform Distributions"]
    
    subgraph "Build Configuration"
        POM["pom.xml"]
        Assembly["assembly.xml"]
    end
    
    Maven --> POM
    POM --> Assembly
    Assembly --> Distributions
```

To build Luyten from source:

1. Install Maven 3
2. Clone the repository
3. Run `mvn clean install`

The build process produces an executable JAR file with all dependencies included.

Sources: [ReadMe.md](ReadMe.md)

## Licensing

Luyten is distributed under the Apache License, Version 2.0, which allows users to freely use, modify, distribute, and sell the software with certain conditions.

The project's dependencies have their own licenses:
- Procyon: Apache License 2.0
- RSyntaxTextArea: Modified BSD License

For detailed license information, see [License Information](#1.3).

Sources: [ReadMe.md](ReadMe.md), [license.txt](license.txt)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [src/us/deathmarine/luyten/Luyten.java](src/us/deathmarine/luyten/Luyten.java)

</details>



This guide provides instructions for installing, configuring, and beginning to use the Luyten Java decompiler. Luyten is a graphical user interface for the Procyon decompiler that allows you to view and analyze Java bytecode in a user-friendly environment. For information about specific features, see [Features](#1.2).

## Installation

Luyten can be installed either by downloading pre-built binaries or by building from source.

### Option 1: Using Pre-built Binaries

1. Visit the [Releases](https://github.com/deathmarine/Luyten/releases/latest) page on GitHub
2. Download the appropriate file for your operating system:
   - Windows: `luyten-XXX.exe` (Windows executable)
   - macOS: `luyten-XXX.app.zip` (macOS application bundle)
   - All platforms: `luyten-XXX.jar` (Java JAR file)
3. For the JAR file, you can run it directly with Java:
   ```
   java -jar luyten-XXX.jar
   ```

Sources: [ReadMe.md:19-20]()

### Option 2: Building from Source

To build Luyten from source:

1. Ensure you have [Maven 3](https://maven.apache.org/download.html) installed
2. Clone the repository from GitHub
3. Navigate to the repository directory
4. Run the Maven build command:
   ```
   mvn clean install
   ```
5. The built application can be found in the `target` directory

Sources: [ReadMe.md:10-14]()

## System Requirements

- Java Runtime Environment (JRE) 8 or later
- Supported operating systems:
  - Windows
  - macOS
  - Linux and other platforms supporting Java

## Starting Luyten

### Basic Startup

Double-click the downloaded executable or JAR file to launch Luyten. You can also start it from the command line:

```
java -jar luyten.jar
```

### Command-line Usage

Luyten accepts a file path as a command-line argument to open a file directly on startup:

```
java -jar luyten.jar path/to/your/file.class
```

or

```
java -jar luyten.jar path/to/your/file.jar
```

Sources: [src/us/deathmarine/luyten/Luyten.java:62-66]()

### Single-Instance Mechanism

Luyten implements a single-instance mechanism to prevent multiple instances from running simultaneously. When you attempt to open a new file while Luyten is already running:

1. The application checks if an instance is already running
2. If an instance exists, it sends the file path to the running instance via a socket connection
3. The running instance then opens the file

This behavior is particularly useful when configuring Luyten as an external viewer in file managers like Total Commander.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "New Instance" as NewInstance
    participant "Running Instance" as RunningInstance
    
    User->>NewInstance: "Launch with file.class"
    NewInstance->>NewInstance: "Check for running instance"
    NewInstance->>RunningInstance: "Connect to port 3456"
    NewInstance->>RunningInstance: "Send file path"
    RunningInstance->>RunningInstance: "Load file"
    NewInstance->>NewInstance: "Exit"
```

Sources: [src/us/deathmarine/luyten/Luyten.java:43-83](), [src/us/deathmarine/luyten/Luyten.java:110-123]()

## Basic Usage

### Opening Files

To open a Java class or JAR file in Luyten:

1. Launch Luyten
2. Go to `File` > `Open File`
3. Browse and select the `.class` or `.jar` file you want to decompile
4. The file will be opened and decompiled in the main window

You can also drag and drop files directly onto the Luyten window.

### User Interface Overview

The Luyten interface consists of several key components:

```mermaid
graph TD
    subgraph "LuytenInterface"
        direction TB
        MainMenu["Main Menu Bar"]
        TreeView["Tree View<br>(Package/Class Structure)"]
        CodeView["Code View<br>(Decompiled Source)"]
        FindBox["Search Box"]
        StatusBar["Status Bar"]
        
        MainMenu --> TreeView
        MainMenu --> CodeView
        MainMenu --> FindBox
        TreeView --> CodeView
    end
```

- **Main Menu Bar**: Contains File, Edit, Themes, Operation, and Settings menus
- **Tree View**: Shows the structure of opened JAR files with packages and classes
- **Code View**: Displays the decompiled Java source code with syntax highlighting
- **Search Box**: Allows searching within the decompiled code
- **Status Bar**: Shows status information and progress indicators

### Navigating Within JAR Files

When you open a JAR file:

1. The tree view on the left shows the packages and classes in the JAR
2. Click on a class to decompile and view it in the code panel
3. Use the search functionality to find specific classes or code fragments

### Customizing the View

Luyten provides several customization options:

1. **Themes**: Change the appearance through `Themes` menu
2. **Font Settings**: Adjust font size and style through `Settings` > `Font`
3. **Decompiler Settings**: Configure decompilation options through `Operation` > `Decompiler Settings`

## Application Architecture

The following diagram illustrates how the Luyten application starts up and processes files:

```mermaid
flowchart TD
    subgraph "Startup Process"
        Main["Luyten.main()"] --> CheckInstance["Check if instance is running"]
        CheckInstance -->|"No instance running"| LaunchMain["Launch main instance"]
        CheckInstance -->|"Instance already running"| SendFile["Send file to running instance"]
        
        LaunchMain --> CreateMainWindow["Create MainWindow"]
        LaunchMain --> StartServer["Start server thread"]
        
        CreateMainWindow --> LoadFile["Load file (if provided)"]
        StartServer --> ListenConnections["Listen for connections"]
        ListenConnections --> ReceiveFile["Receive file paths"]
        ReceiveFile --> ProcessFile["Process pending files"]
        
        SendFile --> Exit["Exit new instance"]
    end
```

Sources: [src/us/deathmarine/luyten/Luyten.java:43-94](), [src/us/deathmarine/luyten/Luyten.java:96-108]()

## Next Steps

After getting started with Luyten, you may want to explore:

- [Features](#1.2) - Full list of Luyten's capabilities
- [Configuration](#7) - How to customize Luyten for your workflow
- [Decompiler Settings](#5.2) - Tailoring the decompilation output to your needs

## Troubleshooting

### Common Issues

- **Cannot open Luyten**: Ensure you have Java installed and properly configured
- **File not opening**: Check if the file is a valid Java class or JAR file
- **UI issues**: Try changing themes or resetting preferences

### Reporting Bugs

If you encounter issues:

1. Click on the error dialog when it appears
2. Copy the full stack trace
3. Submit an issue on the [GitHub issues page](https://github.com/deathmarine/Luyten/issues)

Sources: [src/us/deathmarine/luyten/Luyten.java:195-275]()

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/MainMenuBar.java](src/us/deathmarine/luyten/MainMenuBar.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)

</details>



This page provides a comprehensive overview of Luyten's features and capabilities. Luyten is a graphical user interface for the Procyon decompiler, designed to make Java bytecode decompilation accessible and user-friendly. For information about installation and getting started, see [Getting Started](#1.1).

## Core Decompilation Capabilities

Luyten's primary purpose is to decompile Java bytecode (.class files) into readable Java source code. It leverages the Procyon decompiler to provide high-quality decompilation results.

### Decompilation Output Formats

Luyten supports multiple output formats for viewing decompiled code:

1. **Java Source Code** - The default output format showing decompiled Java source code
2. **Bytecode** - Displays the raw JVM bytecode instructions
3. **Bytecode AST** - Shows the abstract syntax tree representation of the bytecode

```mermaid
flowchart TD
    subgraph "Output Formats"
        direction LR
        classFile["Class File"]
        
        classFile --> java["Java Source"]
        classFile --> bytecode["Bytecode"]
        classFile --> bytecodeAST["Bytecode AST"]
    end
    
    subgraph "Language Selection Menu"
        javaOption["Java Option"] -.-> java
        bytecodeOption["Bytecode Option"] -.-> bytecode
        bytecodeASTOption["Bytecode AST Option"] -.-> bytecodeAST
    end
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:487-516]()

### Configurable Decompilation Settings

Luyten provides numerous settings to customize the decompilation output:

| Setting | Description |
|---------|-------------|
| Flatten Switch Blocks | Simplifies switch statement decompilation |
| Force Explicit Imports | Shows all imports explicitly rather than using wildcards |
| Force Explicit Types | Explicitly shows types for all declarations |
| Show Synthetic Members | Displays compiler-generated members |
| Exclude Nested Types | Omits nested type declarations from output |
| Retain Redundant Casts | Preserves type casts even when they're technically unnecessary |
| Unicode Replacement | Enables Unicode character representation |
| Show Debug Line Numbers | Displays original source line numbers when available |
| Show Line Numbers in Bytecode | Shows line numbers when viewing bytecode |

```mermaid
flowchart TD
    subgraph "Decompilation Configuration Flow"
        direction TB
        settings["DecompilerSettings"]
        menuOptions["Menu Options"] --> settingsMenu["Settings Menu"]
        settingsMenu --> populateSettings["populateSettingsFromSettingsMenu()"]
        populateSettings --> settings
        settings --> decompiler["Procyon Decompiler"]
        decompiler --> output["Decompiled Output"]
    end
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:424-530](), [src/us/deathmarine/luyten/MainMenuBar.java:591-630]()

## User Interface Features

### Multi-tabbed Interface

Luyten provides a tabbed interface allowing multiple JAR or class files to be open simultaneously:

1. Each JAR file opens in its own tab
2. Multiple decompiled classes can be open in tabs within each JAR tab
3. Close individual tabs or entire JAR tabs

```mermaid
flowchart TD
    subgraph "Tab Structure"
        mainWindow["MainWindow"]
        jarsTabbedPane["JarsTabbedPane"]
        mainWindow --> jarsTabbedPane
        
        subgraph "JAR Tab 1"
            model1["Model 1"]
            jarsTabbedPane --> model1
            model1 --> classTabs1["Class Tabs"]
            classTabs1 --> classA["ClassA.java"]
            classTabs1 --> classB["ClassB.java"]
        end
        
        subgraph "JAR Tab 2"
            model2["Model 2"]
            jarsTabbedPane --> model2
            model2 --> classTabs2["Class Tabs"]
        end
    end
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:82-94](), [src/us/deathmarine/luyten/MainWindow.java:160-194]()

### Themes and Syntax Highlighting

Luyten includes multiple visual themes for the editor:

1. Default
2. Default-Alt
3. Dark
4. Eclipse
5. Visual Studio
6. IntelliJ

Syntax highlighting is provided by RSyntaxTextArea, giving clear visual distinction between different elements of Java code.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:345-377]()

### File Tree Navigation

Navigate through JAR contents using a tree-based explorer with two styles:

1. **Package Explorer Style** - Organizes classes by package hierarchy
2. **Standard Style** - Flat listing of all classes

The tree view can also be configured to filter out inner class entries for cleaner navigation.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:379-402]()

## File Operations

### Opening Files

Luyten supports opening:
- Individual .class files
- JAR files
- ZIP files containing Java classes

Files can be opened via:
- File menu
- Drag and drop functionality
- Command-line parameter

```mermaid
flowchart LR
    subgraph "File Opening Methods"
        direction TB
        fileMenu["File Menu"]
        dragDrop["Drag & Drop"]
        commandLine["Command Line"]
        
        fileMenu --> fileDialog["FileDialog"]
        dragDrop --> dropTarget["DropTarget"]
        commandLine --> mainWindow["MainWindow Constructor"]
        
        fileDialog --> loadNewFile["loadNewFile()"]
        dropTarget --> onFileDropped["onFileDropped()"]
        mainWindow --> loadNewFile
        
        loadNewFile --> model["Create Model"]
        model --> loadFile["Model.loadFile()"]
    end
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:152-158](), [src/us/deathmarine/luyten/MainWindow.java:160-194](), [src/us/deathmarine/luyten/MainWindow.java:368-371]()

### Saving Decompiled Code

Two options for saving decompiled code:

1. **Save As** - Saves the currently displayed decompiled class as a Java file
2. **Save All** - Extracts and saves all decompiled classes from a JAR/ZIP file

Sources: [src/us/deathmarine/luyten/MainWindow.java:201-234]()

### Recent Files

Luyten maintains a list of recently opened files for quick access:

1. History persists between application sessions
2. Invalid entries are automatically cleaned up
3. One-click access to previously opened files

Sources: [src/us/deathmarine/luyten/MainWindow.java:143-177](), [src/us/deathmarine/luyten/MainMenuBar.java:234-246]()

## Navigation and Search Features

### Find and Navigation

Luyten provides powerful search functionality:

1. **Find** - Search within the current file
   - Find Next (F3)
   - Find Previous (Shift+F3)

2. **Find All** - Search across all files in the JAR

```mermaid
flowchart TD
    subgraph "Search Features"
        direction LR
        findMenu["Find Menu Option"]
        findAllMenu["Find All Menu Option"]
        
        findMenu --> findBox["FindBox"]
        findAllMenu --> findAllBox["FindAllBox"]
        
        findBox --> textArea["Current Text Area"]
        findAllBox --> allClasses["All Classes in JAR"]
    end
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:299-342](), [src/us/deathmarine/luyten/MainWindow.java:253-275]()

### Text Operations

Standard text operations are supported:
- Copy
- Select All
- Keyboard shortcuts for navigation

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:265-297]()

## Operational Configuration

### User Preferences

Luyten includes several operational preferences:

1. **Package Explorer Style** - Toggle between package hierarchy and flat listing
2. **Filter Out Inner Class Entries** - Hide inner classes in the navigation tree
3. **Single Click Open** - Open files with a single click instead of double-click
4. **Exit By Esc** - Enable/disable exiting the application by pressing Escape

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:379-422]()

### Cross-platform Support

Luyten is designed to work across different operating systems:

1. **Platform Detection** - Automatically adjusts behavior based on the operating system
2. **macOS Integration** - Special handling for macOS menu behavior
3. **Windows Support** - Full functionality on Windows platforms

```mermaid
flowchart TD
    subgraph "Cross Platform Support"
        direction TB
        app["Luyten Application"]
        
        app --> osDetection["OS Detection"]
        
        osDetection --> macos["MacOS Specific"]
        osDetection --> windows["Windows Specific"]
        osDetection --> linux["Linux/Other"]
        
        macos --> macMenuBar["Native Menu Bar"]
        windows --> windowsExit["Alt+F4 Exit"]
        
        macMenuBar -.-> menuNoExit["No Exit Menu Item"]
        windowsExit -.-> menuWithExit["Exit Menu Item"]
    end
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:250-262]()

## Additional Features

### Debug Tools

Luyten includes tools for debugging and development:

1. **List JVM Classes** - Display all loaded Java classes
2. **Debug Settings** - Include error diagnostics in decompilation
3. **Debug Languages** - Additional output formats for debugging

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:538-547](), [src/us/deathmarine/luyten/MainWindow.java:293-311]()

### Legal Information

Access to license information for Luyten and its dependencies:
- Procyon license
- RSyntaxTextArea license

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:528-547](), [src/us/deathmarine/luyten/MainWindow.java:277-291](), [src/us/deathmarine/luyten/MainWindow.java:330-347]()

### About Information

Detailed information about Luyten and its contributors, with links to relevant project sites:
- Luyten version and contributors
- Procyon and RSyntaxTextArea information

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:548-588]()

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [license.txt](license.txt)
- [luyten.ico](luyten.ico)

</details>



This document provides detailed information about the licensing terms that govern the Luyten decompiler project and its dependencies. Understanding these licenses is essential for legal compliance when using, modifying, or distributing Luyten.

## Overview of Luyten's License

Luyten is licensed under the Apache License, Version 2.0. This is a permissive open-source license that allows users significant freedom while providing some protections for contributors.

```mermaid
flowchart TD
    subgraph "Luyten License Structure"
        LuytenProject["Luyten Project"] -->|licensed under| ApacheLicense["Apache License 2.0"]
        ApacheLicense -->|allows| Use["Use"]
        ApacheLicense -->|allows| Modification["Modification"]
        ApacheLicense -->|allows| Distribution["Distribution"]
        ApacheLicense -->|requires| Attribution["Attribution"]
        ApacheLicense -->|requires| NoticePres["Notice Preservation"]
        ApacheLicense -->|offers| PatentGrant["Patent Grant"]
    end
```

Sources: [ReadMe.md:5](), [license.txt:1-6]()

## Apache License 2.0 Details

The Apache License 2.0 is a permissive free software license that allows users to:

- Use the software for any purpose
- Distribute the software
- Modify the software
- Distribute modified versions of the software
- Use patent claims of the software's contributors

While requiring:

- Preservation of copyright notice
- Preservation of license notice
- Disclaimer of warranty
- Limitation of liability

The full text of the Apache License 2.0 can be found in the [license.txt]() file in the project's root directory.

Sources: [license.txt:4-32]()

## Dependency Licenses

Luyten relies on several key dependencies, each with its own licensing terms. Understanding these licenses is crucial for proper usage and distribution of Luyten.

```mermaid
flowchart TD
    subgraph "Dependency License Structure"
        LuytenProject["Luyten Project"]
        LuytenProject -->|depends on| Procyon["Procyon Decompiler"]
        LuytenProject -->|depends on| RSyntaxTextArea["RSyntaxTextArea"]
        
        Procyon -->|licensed under| ProcyonLicense["Apache License"]
        RSyntaxTextArea -->|licensed under| RSyntaxLicense["All Rights Reserved"]
    end
```

Sources: [ReadMe.md:26-38]()

### Procyon

Procyon, the core decompilation engine used by Luyten, is licensed under the Apache License.

- **Copyright:** © 2015 Mike Strobel
- **Website:** [https://bitbucket.org/mstrobel/procyon/overview](https://bitbucket.org/mstrobel/procyon/overview)
- **License Type:** Apache License
- **License Location:** The license file is located at [src/distfiles/Procyon.License.txt]()

Sources: [ReadMe.md:29-32]()

### RSyntaxTextArea

RSyntaxTextArea, used for syntax highlighting in Luyten, is licensed under an "All Rights Reserved" license.

- **Copyright:** © 2012 Robert Futrell
- **Website:** [https://bobbylight.github.io/RSyntaxTextArea/](https://bobbylight.github.io/RSyntaxTextArea/)
- **License Type:** All Rights Reserved
- **License Location:** The license file is located at [src/distfiles/RSyntaxTextArea.License.txt]()

Sources: [ReadMe.md:35-38]()

## License Compliance

When using, modifying, or distributing Luyten, it's important to comply with all applicable licensing terms. The table below outlines key compliance requirements:

| Component | License | Required Actions |
|-----------|---------|------------------|
| Luyten | Apache License 2.0 | Include copyright notice, include license notice, include notice file with attribution |
| Procyon | Apache License | Include copyright notice, include license notice |
| RSyntaxTextArea | All Rights Reserved | Cannot modify or redistribute separately, can only use as part of Luyten |

Sources: [ReadMe.md:5](), [ReadMe.md:29-38](), [license.txt:9-32]()

## How Licensing Affects Users

The licensing terms affect different types of Luyten users in different ways:

### End Users

If you're simply using Luyten as a tool:

- You can use Luyten for any purpose, including commercial use
- No special requirements, though attribution is appreciated

### Developers Contributing to Luyten

If you're modifying Luyten's source code:

- You must retain all copyright, patent, trademark, and attribution notices
- You must document any significant changes made to the source code
- You must include a copy of the license with any distribution

### Redistributors

If you're distributing Luyten (modified or unmodified):

- You must include a copy of the Apache License 2.0
- You must retain all copyright notices in the source code
- You must include the NOTICE file with attributions
- The license status of RSyntaxTextArea means it must be included as an integral part of Luyten and not distributed separately

Sources: [license.txt:9-32]()

## License Compatibility

When integrating Luyten with other software, consider license compatibility:

```mermaid
flowchart TD
    subgraph "License Compatibility"
        Luyten["Luyten (Apache 2.0)"]
        
        Luyten -->|compatible with| Apache["Other Apache Licensed Software"]
        Luyten -->|compatible with| MIT["MIT Licensed Software"]
        Luyten -->|compatible with| BSD["BSD Licensed Software"]
        
        Luyten -->|one-way compatible with| GPL3["GPL v3 Software"]
        GPL3 -.->|not compatible with| Luyten
        
        Luyten -->|caution needed with| Proprietary["Proprietary Software"]
    end
```

Sources: [license.txt:4-32]()

## Disclaimer

This document provides a general overview of the licensing terms that apply to Luyten and its dependencies. It is not legal advice, and you should consult with a legal professional for specific guidance on your use case.

For more information about the features of Luyten, see [Features](#1.2). For information about building the project, see [Building and Deployment](#6).

Sources: [ReadMe.md:5](), [license.txt:1-32]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/Luyten.java](src/us/deathmarine/luyten/Luyten.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Luyten decompiler's system architecture. It covers the major components, their relationships, data flow, and design principles behind the application. This page focuses on the high-level architectural aspects - for details about specific components, see [System Components](#2.1), and for information about the decompilation process itself, see [Decompilation Process](#5.1).

Luyten is a Java decompiler with a graphical user interface that allows users to open, explore, and decompile Java bytecode (`.class` files) and JAR/ZIP archives. It utilizes the Procyon decompiler as its core decompilation engine while providing a user-friendly interface for navigating and viewing the decompiled code.

## High-Level Architecture

### Component Overview Diagram

```mermaid
graph TD
    User([User]) --- LuytenApp

    subgraph LuytenApp["Luyten Application"]
        direction TB
        CoreComponents --- UIComponents
        CoreComponents --- ConfigSystem
        CoreComponents --- DecompSystem
        UIComponents --- ConfigSystem
        DecompSystem --- ConfigSystem
    end
    
    LuytenApp --- ExternalLibs
    
    subgraph ExternalLibs["External Libraries"]
        direction TB
        Procyon["Procyon Decompiler"]
        RSyntax["RSyntaxTextArea"]
        AppleExt["Apple Java Extensions"]
    end
```

Luyten follows a modular architecture with clear separation between its subsystems:

- **Core Components**: Application entry point, main window, and decompilation model
- **UI Components**: User interface elements for interaction and display
- **Configuration System**: Manages user preferences and application settings
- **Decompilation System**: Interfaces with Procyon for bytecode decompilation
- **External Libraries**: Third-party dependencies providing key functionality

Sources: [src/us/deathmarine/luyten/Luyten.java:37-276](), [src/us/deathmarine/luyten/MainWindow.java:30-498](), [src/us/deathmarine/luyten/Model.java:71-1062]()

## Core System Components

### Core Components Diagram

```mermaid
graph TD
    subgraph CoreSystem["Core System Components"]
        Luyten["Luyten.java"] -->|"creates"| MainWindow
        MainWindow["MainWindow.java"] -->|"uses"| Model
        Model["Model.java"] -->|"handles decompilation"| ProcyonBinding
        LuytenOsx["LuytenOsx.java"] -->|"extends"| Luyten
    end
```

The core system consists of:

- **Luyten.java**: The application entry point, responsible for initializing the application, managing the single-instance mechanism, and handling command line arguments.

- **MainWindow.java**: The primary container window that manages tabs for multiple open files, houses the menu bar, and coordinates UI actions.

- **Model.java**: Central component that manages file loading, tree view creation, decompilation process orchestration, and tab management for each open file.

- **LuytenOsx.java**: Extension of the Luyten class that provides macOS-specific functionality.

Sources: [src/us/deathmarine/luyten/Luyten.java:37-156](), [src/us/deathmarine/luyten/MainWindow.java:30-135](), [src/us/deathmarine/luyten/Model.java:71-117]()

## Single-Instance Mechanism

Luyten implements a single-instance architecture that prevents multiple instances of the application from running simultaneously. When launched, it:

```mermaid
sequenceDiagram
    participant NewInstance["New Luyten Instance"]
    participant Socket["Socket (port 3456)"]
    participant RunningInstance["Running Luyten Instance"]
    
    NewInstance->>Socket: Try to bind to port 3456
    alt Port available (first instance)
        Socket-->>NewInstance: Binding successful
        NewInstance->>NewInstance: Start main application
        NewInstance->>NewInstance: Start socket server thread
    else Port already in use (subsequent instance)
        Socket-->>NewInstance: Binding fails
        NewInstance->>RunningInstance: Connect to port 3456
        NewInstance->>RunningInstance: Send file path to open
        NewInstance->>NewInstance: Exit
    end
```

This mechanism ensures that:
1. Only one instance of Luyten runs at a time
2. Files opened from the command line in subsequent launches are sent to the running instance
3. System resources are efficiently utilized

Sources: [src/us/deathmarine/luyten/Luyten.java:43-146]()

## User Interface Architecture

### UI Components Diagram

```mermaid
graph TD
    subgraph UserInterface["User Interface Components"]
        MainWindow["MainWindow.java"] -->|"contains"| MainMenuBar["MainMenuBar.java"]
        MainWindow -->|"uses"| FileDialog["FileDialog.java"]
        MainWindow -->|"creates"| FindBox["FindBox.java"]
        MainWindow -->|"creates"| FindAllBox["FindAllBox.java"]
        MainWindow -->|"manages"| JarsTabbedPane["JarsTabbedPane"]
        JarsTabbedPane -->|"contains"| Model["Model.java"]
        Model -->|"creates"| OpenFile["OpenFile.java"]
        OpenFile -->|"uses"| RSyntaxTextArea["RSyntaxTextArea"]
    end
```

The User Interface consists of:

- **MainWindow**: The primary container that holds all other UI components
- **MainMenuBar**: Application menu with file operations and settings
- **FileDialog**: Handles file open/save operations
- **FindBox/FindAllBox**: Search interfaces for finding text in decompiled code
- **JarsTabbedPane**: A tabbed pane for managing multiple open JAR files
- **Model**: Contains the tree view of JAR contents and manages tabs for open files
- **OpenFile**: Represents a single decompiled file with syntax highlighting

Sources: [src/us/deathmarine/luyten/MainWindow.java:36-135](), [src/us/deathmarine/luyten/Model.java:80-175](), [src/us/deathmarine/luyten/Model.java:591-626]()

## Decompilation Process

### Decompilation Flow Diagram

```mermaid
flowchart TD
    subgraph DecompProcess["Decompilation Process"]
        FileLoad["Load File"] --> TreeBuild["Build Tree View"]
        TreeBuild --> ClassSelect["Select Class"]
        ClassSelect --> TypeResolution["Resolve Type"]
        TypeResolution --> Decompilation["Decompile"]
        Decompilation --> Display["Display Code"]
    end

    subgraph Implementation["Implementation Components"]
        Model["Model.loadFile()"] -.-> FileLoad
        Model["Model.loadTree()"] -.-> TreeBuild
        Model["Model.openEntryByTreePath()"] -.-> ClassSelect
        MetadataSystem["metadataSystem.lookupType()"] -.-> TypeResolution
        ProcyonDecomp["decompilationOptions.getSettings().getLanguage().decompileType()"] -.-> Decompilation
        OpenFile["OpenFile.setContent()"] -.-> Display
    end
```

The decompilation process follows these steps:

1. **File Loading**: The user selects a JAR, ZIP, or class file to open, which is processed by `Model.loadFile()`
2. **Tree Building**: The application scans the file and builds a navigable tree structure in `Model.loadTree()`
3. **Class Selection**: The user selects a class from the tree, triggering `Model.openEntryByTreePath()`
4. **Type Resolution**: The selected class is resolved through Procyon's metadata system
5. **Decompilation**: The resolved type is decompiled using Procyon's decompiler with configured settings
6. **Display**: The decompiled source is displayed in a syntax-highlighted editor tab

Sources: [src/us/deathmarine/luyten/Model.java:673-763](), [src/us/deathmarine/luyten/Model.java:314-391](), [src/us/deathmarine/luyten/Model.java:393-436]()

## Configuration System

```mermaid
graph TD
    subgraph ConfigSystem["Configuration System"]
        ConfigSaver["ConfigSaver.java"] -->|"manages"| LuytenPrefs["LuytenPreferences.java"]
        ConfigSaver -->|"manages"| DecompSettings["DecompilerSettings"]
        ConfigSaver -->|"manages"| WindowPos["WindowPosition"]
        DirPrefs["DirPreferences.java"] -->|"uses"| LuytenPrefs
    end
    
    subgraph Persistence["Persistence Layer"]
        JavaPrefs["Java Preferences API"]
    end
    
    ConfigSaver -->|"uses"| JavaPrefs
```

The configuration system handles:

- **User Preferences**: UI themes, font sizes, tree display options
- **Decompiler Settings**: Controls for the Procyon decompiler (show synthetic members, language level, etc.)
- **Window State**: Position, size, and maximized state of the application window
- **Directory Preferences**: Recently used folders for file operations

Configuration is persisted between sessions using the Java Preferences API, allowing settings to be saved per user.

Sources: [src/us/deathmarine/luyten/Model.java:101-117](), [src/us/deathmarine/luyten/MainWindow.java:50-52]()

## Tab and Document Management

```mermaid
graph TB
    subgraph TabSystem["Tab and Document Management"]
        MainWindow["MainWindow.java"] -->|"contains"| JarsTabs["JarsTabbedPane"]
        JarsTabs -->|"contains"| Model1["Model (JAR 1)"]
        JarsTabs -->|"contains"| Model2["Model (JAR 2)"]
        Model1 -->|"contains"| DocTabs1["house JTabbedPane"]
        DocTabs1 -->|"contains"| OpenFile1["OpenFile (Class 1)"]
        DocTabs1 -->|"contains"| OpenFile2["OpenFile (Class 2)"]
        Model2 -->|"contains"| DocTabs2["house JTabbedPane"]
    end
```

Luyten uses a two-level tabbing system:

1. **Top Level (JarsTabbedPane)**: Each JAR file opens in its own top-level tab managed by MainWindow
2. **Second Level (house JTabbedPane)**: Within each JAR tab, decompiled classes open in individual tabs managed by Model

This system allows users to have multiple JAR files open simultaneously, with multiple decompiled classes open within each JAR context.

Sources: [src/us/deathmarine/luyten/MainWindow.java:82-92](), [src/us/deathmarine/luyten/Model.java:81-81](), [src/us/deathmarine/luyten/Model.java:141-143]()

## External Dependencies Integration

Luyten integrates with several key external libraries:

1. **Procyon Decompiler**
   - Used for the core decompilation functionality
   - Integrated through the `MetadataSystem`, `TypeReference`, and `DecompilerSettings` classes
   - Settings configurable through Luyten's preferences system

2. **RSyntaxTextArea**
   - Provides syntax highlighting and text editing for decompiled code
   - Supports theming through XML theme files
   - Used in OpenFile instances for displaying decompiled source

3. **Apple Java Extensions**
   - Enables macOS-specific integration for better platform experience
   - Used by LuytenOsx for native menu bar integration

Sources: [src/us/deathmarine/luyten/Model.java:56-66](), [src/us/deathmarine/luyten/Model.java:175-177]()

## State Management

```mermaid
flowchart TD
    subgraph StateManagement["State Management"]
        FileOpen["File Open State"] -->|"persisted in"| ModelState["Model.state"]
        UIState["UI State"] -->|"persisted in"| WindowPosition["WindowPosition"]
        TreeState["Tree Expansion State"] -->|"persisted in"| TreeExpansionState["Model.treeExpansionState"]
        ConfigState["Configuration State"] -->|"persisted in"| ConfigSaver["ConfigSaver"]
    end
```

Luyten maintains several types of state:

1. **File State**: Tracks open files, loaded JARs, and decompiler state through Model.state
2. **UI State**: Window position, size, and maximized state saved between sessions
3. **Tree State**: Expansion state of the file tree preserved when switching between tabs
4. **Configuration State**: User preferences and decompiler settings

State is maintained during the application session and, where appropriate, persisted between sessions using the configuration system.

Sources: [src/us/deathmarine/luyten/Model.java:92-92](), [src/us/deathmarine/luyten/Model.java:561-589](), [src/us/deathmarine/luyten/MainWindow.java:456-469]()

## Error Handling

Luyten implements a comprehensive error handling system that:

1. Catches exceptions during decompilation and file operations
2. Displays user-friendly error messages in the status bar
3. Provides detailed exception dialogs with stack traces for troubleshooting
4. Includes a "Submit to GitHub issues" link for easy bug reporting

This approach ensures that errors don't crash the application and provides users with actionable information when problems occur.

Sources: [src/us/deathmarine/luyten/Luyten.java:195-275](), [src/us/deathmarine/luyten/Model.java:379-390]()

## Design Patterns

Luyten uses several design patterns:

1. **Singleton Pattern**: For ConfigSaver to ensure only one instance manages configuration
2. **Model-View-Controller (MVC)**: Separation between data (Model), UI (MainWindow), and control logic
3. **Observer Pattern**: For updating UI when decompilation is complete
4. **Factory Method**: For creating appropriate decompiler instances based on settings

These patterns contribute to a maintainable codebase with clear separation of concerns.

Sources: [src/us/deathmarine/luyten/Model.java:96-143](), [src/us/deathmarine/luyten/MainWindow.java:152-194]()

## Cross-Platform Considerations

Luyten is designed to work across multiple platforms:

1. **Windows**: Standard functionality with Windows-style UI
2. **macOS**: Enhanced with LuytenOsx class for better integration (native menu bar, etc.)
3. **Linux**: Standard functionality with system look and feel

Platform-specific code is isolated to dedicated classes, keeping the core architecture platform-agnostic.

Sources: [src/us/deathmarine/luyten/Luyten.java:56-60]()

## Summary

Luyten's architecture demonstrates several strong design principles:

1. **Modularity**: Clear separation between components
2. **Single Responsibility**: Each class has a well-defined purpose
3. **Extensibility**: Easy to add new features or modify existing ones
4. **User-Centric Design**: Focus on usability and error handling
5. **Resource Efficiency**: Single-instance mechanism and careful resource management

This architecture provides a solid foundation that makes Luyten both powerful and user-friendly while maintaining code that is maintainable and extensible.

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/MainMenuBar.java](src/us/deathmarine/luyten/MainMenuBar.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)

</details>



This page provides an overview of the main architectural components that comprise the Luyten decompiler system and explains how they interact with each other. For a higher-level architectural overview, see [Architecture](#2), and for details about how data flows through the system during decompilation, see [Data Flow](#2.2).

## Core System Components

The Luyten decompiler is built on a well-structured architecture with four main subsystems that work together to provide Java bytecode decompilation functionality with a modern graphical user interface.

```mermaid
graph TD
    subgraph "Core Components"
        MainWindow["MainWindow"]
        Model["Model"]
        MainMenuBar["MainMenuBar"]
        ConfigSaver["ConfigSaver"]
    end

    MainWindow -->|"contains"| Model
    MainWindow -->|"contains"| MainMenuBar
    Model -->|"uses"| ConfigSaver
    MainMenuBar -->|"uses"| ConfigSaver
    MainWindow -->|"uses"| ConfigSaver
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-498](), [src/us/deathmarine/luyten/Model.java:71-1062](), [src/us/deathmarine/luyten/MainMenuBar.java:45-677]()

### MainWindow

The `MainWindow` class serves as the central coordination point for the application. It is responsible for:

- Creating and managing the primary application window
- Coordinating file operations (opening, saving)
- Handling user interface events
- Managing window positioning and state
- Coordinating between UI components and the decompiler model

As the main entry point for user interactions, `MainWindow` maintains references to other core components and delegates actions appropriately.

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-498]()

### Model

The `Model` class is the cornerstone of the decompilation process. Each model instance represents a loaded JAR or class file and provides:

- A file tree for navigating the JAR contents
- Tab management for open decompiled files
- Integration with the Procyon decompiler library
- File content extraction and display
- Class navigation and cross-referencing

The `Model` class extends `JSplitPane` and combines both model logic and UI representation, serving as a container for the file tree and code display panes.

Sources: [src/us/deathmarine/luyten/Model.java:71-1062]()

### MainMenuBar

The `MainMenuBar` class implements the application's menu system, providing user access to all features through:

- File menu (open, close, save operations)
- Edit menu (copy, find, select all)
- Theme menu (visual appearance options)
- Operation menu (tree view style, single-click settings)
- Settings menu (decompiler configuration options)
- Help menu (about, legal information)

This component translates user menu selections into actions on the `MainWindow` and `Model` components.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:45-677]()

## Component Relationships and Interactions

The following diagram illustrates how the main components interact during typical user operations:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as "MainWindow"
    participant MainMenuBar as "MainMenuBar"
    participant Model as "Model"
    participant Procyon as "Procyon Decompiler"
    
    User->>MainWindow: Open File
    MainWindow->>Model: loadFile(file)
    Model->>Model: loadTree()
    Model-->>MainWindow: onFileLoadEnded
    
    User->>MainMenuBar: Change Setting
    MainMenuBar->>Model: updateSettings
    
    User->>MainWindow: Select Class
    MainWindow->>Model: openEntryByTreePath
    Model->>Procyon: decompile
    Procyon-->>Model: decompiled code
    Model-->>MainWindow: display in tab
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:160-194](), [src/us/deathmarine/luyten/Model.java:314-391](), [src/us/deathmarine/luyten/MainMenuBar.java:591-630]()

## Component Structure Detail

### MainWindow Structure

The `MainWindow` class integrates several UI elements and manages the application state:

```mermaid
classDiagram
    class MainWindow {
        -JProgressBar bar
        -JLabel label
        -FindBox findBox
        -FindAllBox findAllBox
        -ConfigSaver configSaver
        -JTabbedPane jarsTabbedPane
        -Map~String, Model~ jarModels
        -MainMenuBar mainMenuBar
        +loadNewFile(File)
        +onOpenFileMenu()
        +onSaveAsMenu()
        +onSettingsChanged()
        +getSelectedModel()
    }
    
    MainWindow --> "1" MainMenuBar: contains
    MainWindow --> "0..*" Model: manages
    MainWindow --> "1" ConfigSaver: uses
    MainWindow --> "1" FileDialog: uses
    MainWindow --> "1" FileSaver: uses
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-498]()

### Model Structure

The `Model` class handles file decompilation and display:

```mermaid
classDiagram
    class Model {
        -JTree tree
        -JTabbedPane house
        -File file
        -DecompilerSettings settings
        -Theme theme
        -MainWindow mainWindow
        -HashSet~OpenFile~ hmap
        -State state
        +openEntryByTreePath(TreePath)
        +extractClassToTextPane(TypeReference, String, String, String)
        +loadFile(File)
        +updateTree()
        +closeFile()
    }
    
    Model --> "1" MainWindow: references
    Model --> "0..*" OpenFile: manages
    Model --> "1" DecompilerSettings: configures
    Model --> "1" MetadataSystem: uses
    Model --> "0..1" State: maintains
    
    class State {
        -String key
        -File file
        -JarFile jarFile
        -ITypeLoader typeLoader
    }
    
    Model --> State: creates
```

Sources: [src/us/deathmarine/luyten/Model.java:71-1062]()

### MainMenuBar Structure

The `MainMenuBar` class defines the application menus and their actions:

```mermaid
classDiagram
    class MainMenuBar {
        -MainWindow mainWindow
        -Map~String, Language~ languageLookup
        -DecompilerSettings settings
        -LuytenPreferences luytenPrefs
        -JMenu recentFiles
        -JCheckBoxMenuItem flattenSwitchBlocks
        -ButtonGroup languagesGroup
        +updateRecentFiles()
        +buildFileMenu(JMenu)
        +buildSettingsMenu(JMenu, ConfigSaver)
        +populateSettingsFromSettingsMenu()
    }
    
    MainMenuBar --> "1" MainWindow: references
    MainMenuBar --> "1" DecompilerSettings: configures
    MainMenuBar --> "1" LuytenPreferences: accesses
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:45-677]()

## Configuration System

The configuration system manages user preferences and decompiler settings:

```mermaid
graph TD
    subgraph "Configuration Components"
        ConfigSaver["ConfigSaver"]
        LuytenPreferences["LuytenPreferences"]
        DecompilerSettings["DecompilerSettings"]
        WindowPosition["WindowPosition"]
    end

    ConfigSaver -->|"manages"| LuytenPreferences
    ConfigSaver -->|"manages"| DecompilerSettings
    ConfigSaver -->|"manages"| WindowPosition
    
    MainWindow -->|"uses"| ConfigSaver
    MainMenuBar -->|"uses"| ConfigSaver
    Model -->|"uses"| ConfigSaver
```

The configuration system provides:

- Persistent storage of user preferences
- Decompiler configuration settings
- Window position and state management
- Theme and UI customization options

Sources: [src/us/deathmarine/luyten/MainWindow.java:50-52](), [src/us/deathmarine/luyten/Model.java:101-103](), [src/us/deathmarine/luyten/MainMenuBar.java:76-78]()

## User Interface Components

The UI subsystem consists of several specialized components:

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| MainWindow | Main application container | Window management, coordination |
| MainMenuBar | Application menus | File, Edit, Themes, Settings menus |
| Model | File view container | Split pane with tree and tabs |
| JTree | File/package navigation | Tree-based navigation structure |
| JTabbedPane | Open file management | Tab-based interface for open files |
| FindBox | Text search | In-file search functionality |
| FindAllBox | Global search | Cross-file search capability |
| FileDialog | File selection | Open/save dialogs |

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-498](), [src/us/deathmarine/luyten/Model.java:71-1062](), [src/us/deathmarine/luyten/MainMenuBar.java:45-677]()

## Decompilation Process

The decompilation process involves several components working together:

```mermaid
graph TD
    subgraph "Decompilation Process"
        Model["Model"]
        OpenFile["OpenFile"]
        MetadataSystem["MetadataSystem"]
        TypeLoader["LuytenTypeLoader"]
        ProcyonDecompiler["Procyon Decompiler"]
    end

    Model -->|"uses"| MetadataSystem
    Model -->|"creates"| OpenFile
    MetadataSystem -->|"uses"| TypeLoader
    OpenFile -->|"uses"| ProcyonDecompiler
    
    subgraph "Input"
        JarFile["JarFile"]
        ClassFile["Class File"]
    end
    
    JarFile -->|"loaded by"| Model
    ClassFile -->|"loaded by"| Model
    
    subgraph "Output"
        DecompiledCode["Decompiled Java Code"]
    end
    
    ProcyonDecompiler -->|"produces"| DecompiledCode
    OpenFile -->|"displays"| DecompiledCode
```

Key aspects of the decompilation process:

1. The `Model` class loads JAR or class files
2. The `MetadataSystem` and `LuytenTypeLoader` load type information
3. The `OpenFile` class manages the decompilation of individual files
4. The Procyon decompiler translates bytecode to Java source
5. Results are displayed in tabs within the UI

Sources: [src/us/deathmarine/luyten/Model.java:314-436]()

## Summary

The Luyten decompiler system is composed of well-defined components that work together to provide Java bytecode decompilation capabilities with a user-friendly interface. The core components (MainWindow, Model, and MainMenuBar) coordinate to manage the UI, handle file operations, and perform decompilation, while supporting components handle configuration, file navigation, and display.

This modular design enables the application to maintain separation of concerns, making it maintainable and extensible. The primary components have clear responsibilities:

- MainWindow: Application container and coordination
- Model: Decompilation logic and file representation
- MainMenuBar: User interaction through menus
- Configuration system: Persistent settings management

Together, these components create a cohesive system for decompiling and exploring Java bytecode.

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



This page documents the data flow within the Luyten decompiler system, explaining how Java bytecode and other files move through the application components from input to decompiled output. It focuses on the runtime flow of data during decompilation operations rather than the overall application architecture (covered in [System Components](#2.1)) or the decompilation algorithm details (covered in [Decompilation Process](#5.1)).

## Overview of Data Flow

Luyten's data flow can be divided into four main phases: file loading, decompilation, code display, and navigation. Each phase involves specific components that transform or process data in some way.

```mermaid
flowchart TD
    User([User])
    BytecodeFile[".class/.jar File"]
    
    subgraph "File Loading"
        MainWindow["MainWindow"] --> Model["Model"]
        Model --> TreeStructure["Tree Structure"]
    end
    
    subgraph "Decompilation"
        Model --> TypeResolver["MetadataSystem\n(Type Resolution)"]
        TypeResolver --> Decompiler["Procyon Decompiler"]
        Decompiler --> JavaCode["Decompiled Java Code"]
    end
    
    subgraph "Display"
        JavaCode --> OpenFile["OpenFile"]
        OpenFile --> SyntaxHighlighter["RSyntaxTextArea\n(Syntax Highlighting)"]
        SyntaxHighlighter --> Tabs["JTabbedPane\n(Display Tabs)"]
    end
    
    subgraph "Navigation"
        OpenFile --> LinkGenerator["Link Generation"]
        LinkGenerator --> NavigationLinks["Navigation Links"]
    end
    
    User --> BytecodeFile
    BytecodeFile --> MainWindow
    NavigationLinks --> Model
```

Sources: [src/us/deathmarine/luyten/Model.java](), [src/us/deathmarine/luyten/MainWindow.java](), [src/us/deathmarine/luyten/OpenFile.java]()

## File Loading Flow

The process begins when a user selects a file to open (.jar, .class, or other supported files). The application handles file loading through a series of coordinated steps.

```mermaid
sequenceDiagram
    actor User
    participant MainWindow
    participant FileDialog
    participant Model
    participant JarFile
    participant TreeBuilder

    User->>MainWindow: Select file to open
    MainWindow->>FileDialog: doOpenDialog()
    FileDialog-->>MainWindow: Return selected file
    
    MainWindow->>Model: loadNewFile(file)
    Model->>Model: loadFile(file)
    Model->>RecentFiles: add(file.getAbsolutePath())
    
    alt is jar/zip file
        Model->>JarFile: new JarFile(file)
        Model->>Model: Add jar type loader
        Model->>Model: State creation
        Model->>TreeBuilder: buildTreeFromMass(entries)
    else is class file
        Model->>Model: Create single node
        Model->>Model: Auto-open file
    end
    
    Model-->>MainWindow: Update UI with loaded file
```

This flow demonstrates how files move from user selection to structured representation in the application. When loading a JAR file, the system:

1. Creates a new JarFile object
2. Adds a type loader to handle class resolution
3. Creates a State object to track the loaded file
4. Builds a tree representation of the JAR contents

For individual class files, the system creates a simplified tree with a single node and automatically opens the file for decompilation.

Sources: [src/us/deathmarine/luyten/MainWindow.java:152-194](), [src/us/deathmarine/luyten/Model.java:673-763]()

## Type Resolution and Class Handling

Before decompilation, Luyten first resolves the type definition from bytecode. This process involves mapping Java bytecode structures to their corresponding type representations.

```mermaid
flowchart TD
    JarFile["JarFile/Class File"]
    
    subgraph "Type Resolution System"
        MetadataSystem["MetadataSystem"]
        TypeLoader["LuytenTypeLoader"]
        JarTypeLoader["JarTypeLoader"]
        InputTypeLoader["InputTypeLoader"]
    end
    
    subgraph "Type Definition"
        TypeReference["TypeReference"]
        TypeDefinition["TypeDefinition"]
    end
    
    JarFile -->|"JAR entries"| JarTypeLoader
    JarTypeLoader -->|"Register"| TypeLoader
    TypeLoader -->|"Provides class data"| MetadataSystem
    
    MetadataSystem -->|"lookupType()"| TypeReference
    TypeReference -->|"resolve()"| TypeDefinition
    
    TypeDefinition -->|"Input for"| DecompilationProcess["Decompilation Process"]
```

The key components in this process are:

1. **MetadataSystem**: The central system for resolving and managing type information
2. **TypeLoader**: Loads bytecode data from various sources
3. **TypeReference**: A reference to a type that hasn't been fully resolved yet
4. **TypeDefinition**: The complete type information needed for decompilation

When a user selects a class to decompile, the system:
- Extracts the class entry from the JAR (if applicable)
- Calls `metadataSystem.lookupType()` to get a TypeReference
- Resolves the TypeReference to get a TypeDefinition
- Passes the TypeDefinition to the decompilation process

Sources: [src/us/deathmarine/luyten/Model.java:76-78](), [src/us/deathmarine/luyten/Model.java:392-435]()

## Decompilation Process Flow

Once a type is resolved, the decompilation process transforms bytecode into readable Java code through multiple steps.

```mermaid
sequenceDiagram
    participant Model
    participant OpenFile
    participant DecompilerSettings
    participant DecompilationOptions
    participant Procyon as "Procyon Decompiler"
    participant LinkProvider as "DecompilerLinkProvider"
    
    Model->>OpenFile: extractClassToTextPane(type, name, path)
    Note over OpenFile: Create or reuse OpenFile instance
    
    OpenFile->>OpenFile: setDecompilerReferences(metadataSystem, settings, options)
    OpenFile->>OpenFile: setType(typeDefinition)
    OpenFile->>OpenFile: decompile()
    
    alt Java language selected
        OpenFile->>OpenFile: decompileWithNavigationLinks()
        OpenFile->>LinkProvider: new DecompilerLinkProvider()
        OpenFile->>LinkProvider: setDecompilerReferences()
        OpenFile->>LinkProvider: setType(typeDefinition)
        OpenFile->>LinkProvider: generateContent()
        LinkProvider->>Procyon: Decompile using Procyon
        LinkProvider-->>OpenFile: Return decompiled text
        OpenFile->>OpenFile: processLinks()
    else Other language selected
        OpenFile->>OpenFile: decompileWithoutLinks()
        OpenFile->>Procyon: Decompile using settings.getLanguage()
        Procyon-->>OpenFile: Return plain text output
    end
    
    OpenFile->>OpenFile: setContentPreserveLastScrollPosition()
```

The key aspects of this flow are:

1. Model creates or reuses an OpenFile instance for the class
2. OpenFile is configured with the necessary decompiler references
3. The actual decompilation is performed by Procyon through DecompilerLinkProvider
4. For Java code, navigation links are generated during decompilation
5. The decompiled content is set in the text area with scroll position preservation

The decompilation configuration is managed through `DecompilerSettings` and `DecompilationOptions`, which control aspects like formatting, variable renaming, and language selection.

Sources: [src/us/deathmarine/luyten/Model.java:392-435](), [src/us/deathmarine/luyten/OpenFile.java:462-495]()

## Code Display and Text Processing

After decompilation, the code is processed for display with syntax highlighting and navigation features.

```mermaid
flowchart TD
    DecompiledCode["Decompiled Java Code"]
    
    subgraph "OpenFile Components"
        TextArea["RSyntaxTextArea"]
        ScrollPane["RTextScrollPane"]
        SyntaxHighlighting["Syntax Highlighting"]
        ThemeApplier["Theme Application"]
    end
    
    subgraph "Display Features"
        CodeFolding["Code Folding"]
        FontManagement["Font Management"]
        ZoomControl["Ctrl+Wheel Zoom"]
        NavigationLinks["Navigation Links"]
    end
    
    DecompiledCode -->|"setText()"| TextArea
    TextArea --> ScrollPane
    
    TextArea -->|"Apply"| SyntaxHighlighting
    ThemeApplier -->|"apply()"| TextArea
    
    TextArea -->|"Enable"| CodeFolding
    TextArea -->|"Configure"| FontManagement
    ScrollPane -->|"Implements"| ZoomControl
    TextArea -->|"setLinkGenerator()"| NavigationLinks
    
    ScrollPane -->|"Add to"| TabManager["JTabbedPane (tabs)"]
```

The display process includes:

1. Setting the decompiled text in an RSyntaxTextArea
2. Applying appropriate syntax highlighting based on file type
3. Configuring the text area with a theme (color scheme)
4. Setting up code folding, font preferences, and zoom controls
5. Establishing navigation links within the code
6. Adding the configured component to a tabbed pane for display

The system also preserves scroll position when refreshing code and handles user preference changes for fonts and themes.

Sources: [src/us/deathmarine/luyten/OpenFile.java:86-172](), [src/us/deathmarine/luyten/OpenFile.java:500-531]()

## Navigation and Link System

Luyten provides a sophisticated code navigation system that allows users to navigate between references and definitions within and across classes.

```mermaid
flowchart TD
    subgraph "Link Generation"
        LinkProvider["DecompilerLinkProvider"]
        DefinitionMap["definitionToSelectionMap"]
        ReferenceMap["referenceToSelectionsMap"]
    end
    
    subgraph "Link Storage"
        SelectionMap["selectionToUniqueStrTreeMap"]
        NavigableCache["isNavigableCache"]
        DescriptionCache["readableLinksCache"]
    end
    
    subgraph "User Interaction"
        MouseOver["Mouse Hover + Ctrl"]
        ClickHandler["Link Click Handler"]
        LocalNav["Local Navigation"]
        ExternalNav["External Navigation"]
    end
    
    LinkProvider -->|"Process links"| DefinitionMap
    LinkProvider -->|"Process links"| ReferenceMap
    
    DefinitionMap -->|"Build map"| SelectionMap
    ReferenceMap -->|"Build map"| SelectionMap
    
    MouseOver -->|"getUniqueStrForOffset()"| SelectionMap
    MouseOver -->|"getLinkDescription()"| DescriptionCache
    
    ClickHandler -->|"onNavigationClicked()"| SelectionMap
    
    SelectionMap -->|"isLocallyNavigable()"| LocalNav
    SelectionMap -->|"!isLocallyNavigable()"| ExternalNav
    
    LocalNav -->|"doLocalNavigation()"| TextArea["Text Area Scroll"]
    ExternalNav -->|"onNavigationRequest()"| MainWindow["MainWindow Navigation"]
```

The navigation system works through these steps:

1. During decompilation, the LinkProvider identifies code definitions and references
2. These are stored in maps that associate text selections with unique identifiers
3. When a user hovers over code with Ctrl pressed, the system:
   - Identifies if there's a navigation link at that position
   - Displays a description of the target in the status bar
4. When a user clicks a link:
   - For local links (within the same class), it scrolls to the definition
   - For external links (to another class), it requests navigation to that class

This system enables intuitive code exploration, allowing users to navigate between related code elements across the codebase.

Sources: [src/us/deathmarine/luyten/OpenFile.java:545-756]()

## UI Update Flow

Changes to the decompiled code display, whether from initial loading or recompilation due to settings changes, follow a specific UI update flow to ensure consistent user experience.

```mermaid
sequenceDiagram
    participant MainWindow
    participant Model
    participant OpenFile
    participant JTabbedPane
    participant RSyntaxTextArea
    
    Note over MainWindow: User triggers update (settings change, etc.)
    MainWindow->>Model: onSettingsChanged()
    Model->>Model: updateOpenClasses()
    
    loop for each open class
        Model->>OpenFile: invalidateContent()
        Model->>OpenFile: decompile()
        OpenFile->>RSyntaxTextArea: setText(decompiled code)
        OpenFile->>RSyntaxTextArea: Apply theme
    end
    
    Model->>JTabbedPane: Update tab content
    
    Note over MainWindow: Tab change event
    JTabbedPane->>Model: stateChanged(event)
    Model->>Model: Find OpenFile for selected tab
    alt content invalid
        Model->>Model: updateOpenClass(open)
        Model->>OpenFile: decompile()
        OpenFile->>RSyntaxTextArea: Update content
    end
```

Key points in this flow:

1. UI updates can be triggered by:
   - Settings changes (decompiler options, theme, etc.)
   - Tab selection changes
   - Manual refresh requests
2. The Model manages invalidation and recompilation of open classes
3. Content is marked invalid but only recompiled when needed
4. Scroll positions are preserved during updates when possible
5. Tab selection triggers validation of content for the selected tab

This lazy-loading approach optimizes performance by only recompiling code when it's actually viewed.

Sources: [src/us/deathmarine/luyten/Model.java:497-553](), [src/us/deathmarine/luyten/MainWindow.java:349-365]()

## Configuration Data Flow

Settings and preferences flow through the application via the ConfigSaver and LuytenPreferences classes, affecting various aspects of the decompilation and display process.

```mermaid
flowchart TD
    User([User])
    
    subgraph "Configuration Storage"
        ConfigSaver["ConfigSaver"]
        LuytenPrefs["LuytenPreferences"]
        DecompilerSettings["DecompilerSettings"]
        WindowPosition["WindowPosition"]
        JavaPrefs["Java Preferences API"]
    end
    
    subgraph "Configuration Consumers"
        Model["Model"]
        OpenFile["OpenFile"]
        MainWindow["MainWindow"]
        ThemeSystem["Theme System"]
    end
    
    User -->|"Change settings"| MainWindow
    MainWindow -->|"Save settings"| ConfigSaver
    
    ConfigSaver -->|"Store"| JavaPrefs
    ConfigSaver -->|"getDecompilerSettings()"| DecompilerSettings
    ConfigSaver -->|"getLuytenPreferences()"| LuytenPrefs
    ConfigSaver -->|"getMainWindowPosition()"| WindowPosition
    
    DecompilerSettings -->|"Configure"| Model
    LuytenPrefs -->|"Configure"| Model
    LuytenPrefs -->|"Configure"| OpenFile
    LuytenPrefs -->|"Configure"| ThemeSystem
    WindowPosition -->|"Configure"| MainWindow
    
    Model -->|"Apply settings"| OpenFile
```

Configuration data flows from user actions to storage and then to the components that implement those settings:

1. Settings are stored centrally in ConfigSaver
2. Components retrieve their configuration at startup
3. When settings change, they're saved to persistent storage
4. Changes flow to affected components through notification methods
5. Components apply the new settings to their behavior

This centralized configuration system ensures consistent application behavior across sessions.

Sources: [src/us/deathmarine/luyten/Model.java:96-103](), [src/us/deathmarine/luyten/MainWindow.java:50-52]()

## Complete Data Flow Sequence

The following diagram illustrates the complete data flow from file selection to displaying navigable decompiled code:

```mermaid
sequenceDiagram
    actor User
    participant MainWindow
    participant Model
    participant JarFile
    participant MetadataSystem
    participant OpenFile
    participant Procyon as "Procyon Decompiler"
    participant RSyntaxTextArea
    
    User->>MainWindow: Open file
    MainWindow->>Model: loadNewFile(file)
    
    alt is jar/zip
        Model->>JarFile: new JarFile(file)
        Model->>MetadataSystem: Register JarTypeLoader
        Model->>Model: Build tree structure
    else is class
        Model->>Model: Create simple tree
    end
    
    User->>Model: Select class in tree
    Model->>JarFile: getJarEntry(path)
    Model->>MetadataSystem: lookupType(internalName)
    MetadataSystem-->>Model: Return TypeReference
    Model->>MetadataSystem: resolve TypeReference
    MetadataSystem-->>Model: Return TypeDefinition
    
    Model->>OpenFile: Create new OpenFile
    Model->>OpenFile: setDecompilerReferences()
    Model->>OpenFile: setType(typeDefinition)
    Model->>OpenFile: decompile()
    
    OpenFile->>Procyon: Decompile using settings
    Procyon-->>OpenFile: Return decompiled text
    
    OpenFile->>OpenFile: Process navigation links
    OpenFile->>RSyntaxTextArea: Set text content
    OpenFile->>RSyntaxTextArea: Configure syntax highlighting
    
    Model->>MainWindow: Add tab with OpenFile
    MainWindow-->>User: Display decompiled code
    
    User->>OpenFile: Click navigation link
    alt local navigation
        OpenFile->>RSyntaxTextArea: Scroll to position
    else external navigation
        OpenFile->>MainWindow: onNavigationRequest()
        MainWindow->>Model: navigateTo(uniqueStr)
        Model->>MetadataSystem: lookupType()
        Note over Model,OpenFile: Repeat decompilation process
    end
```

This sequence shows the complete lifecycle of a decompilation request, from file selection through type resolution, decompilation, display, and navigation.

Sources: [src/us/deathmarine/luyten/MainWindow.java:160-193](), [src/us/deathmarine/luyten/Model.java:314-391](), [src/us/deathmarine/luyten/OpenFile.java:462-756]()

---

# Page: Dependency Structure

# Dependency Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)

</details>



## Purpose

This page documents the external dependencies and libraries used by the Luyten decompiler. It describes how these components are integrated into the system and their roles in the application architecture. For information about how the build system manages these dependencies, see [Build Configuration](#6.1).

## Overview of Dependencies

Luyten relies on several external libraries to provide its core functionality. These dependencies can be categorized into three main groups:

1. **Decompilation Engine** - Procyon libraries for Java bytecode decompilation
2. **User Interface Components** - Text editing and syntax highlighting
3. **Platform Integration** - Platform-specific functionality for different operating systems

```mermaid
flowchart TB
    subgraph "Luyten Application"
        Core["Core Components"]
        UI["User Interface"]
        Decompilation["Decompilation Logic"]
    end

    subgraph "External Dependencies"
        direction TB
        Procyon["Procyon Decompiler"]
        RSyntaxTA["RSyntaxTextArea"]
        AppleExt["Apple Java Extensions"]
    end

    Core --> Procyon
    Core --> RSyntaxTA
    Core --> AppleExt
    UI --> RSyntaxTA
    Decompilation --> Procyon
```

Sources: [pom.xml:6-43]()

## Primary Dependencies

### Procyon Decompiler

Procyon is the core decompilation engine used by Luyten. It provides the functionality to transform Java bytecode back into source code.

| Component | Version | Purpose |
|-----------|---------|---------|
| procyon-core | 0.5.36 | Core library with fundamental functionality |
| procyon-expressions | 0.5.36 | Expression handling and evaluation |
| procyon-reflection | 0.5.36 | Reflection-based metadata access |
| procyon-compilertools | 0.5.36 | Java decompilation functionality |

Luyten integrates Procyon through various classes in the `Model.java` file, where the decompilation process is managed:

```mermaid
classDiagram
    class Model {
        -MetadataSystem metadataSystem
        -DecompilerSettings settings
        -DecompilationOptions decompilationOptions
        +extractClassToTextPane()
        +loadFile()
    }
    
    class MetadataSystem {
        +lookupType()
        +resolve()
    }
    
    class DecompilerSettings {
        -ITypeLoader typeLoader
        +getLanguage()
    }
    
    class DecompilationOptions {
        -DecompilerSettings settings
        +setFullDecompilation()
    }
    
    class TypeDefinition {
        +getName()
    }
    
    class JarTypeLoader {
        +loadType()
    }
    
    Model --> MetadataSystem : uses
    Model --> DecompilerSettings : configures
    Model --> DecompilationOptions : creates
    MetadataSystem --> TypeDefinition : resolves
    DecompilerSettings --> JarTypeLoader : sets
```

Sources: [src/us/deathmarine/luyten/Model.java:57-66](), [pom.xml:17-36]()

#### Key Integration Points

The `Model` class integrates with Procyon through several key mechanisms:

1. `MetadataSystem` - Maintains type information and resolves references
   ```java
   private static LuytenTypeLoader typeLoader = new LuytenTypeLoader();
   public static MetadataSystem metadataSystem = new MetadataSystem(typeLoader);
   ```

2. `DecompilerSettings` - Configures decompilation behavior
   ```java
   private DecompilerSettings settings;
   settings = configSaver.getDecompilerSettings();
   ```

3. Type resolution and decompilation process
   ```java
   TypeReference type = metadataSystem.lookupType(internalName);
   TypeDefinition resolvedType = type.resolve();
   settings.getLanguage().decompileType(resolvedType, plainTextOutput, decompilationOptions);
   ```

Sources: [src/us/deathmarine/luyten/Model.java:77-78](), [src/us/deathmarine/luyten/Model.java:83-84](), [src/us/deathmarine/luyten/Model.java:992-993]()

### RSyntaxTextArea

RSyntaxTextArea provides syntax highlighting and text editing capabilities for displaying decompiled source code.

| Component | Version | Purpose |
|-----------|---------|---------|
| rsyntaxtextarea | 3.0.2 | Text editor with syntax highlighting support |

```mermaid
flowchart TB
    subgraph "UI Components"
        OpenFile["OpenFile"]
        MainWindow["MainWindow"]
        Model["Model"]
    end

    subgraph "RSyntaxTextArea Library"
        RSyntaxTextArea["RSyntaxTextArea"]
        RTextScrollPane["RTextScrollPane"]
        Theme["Theme"]
    end

    OpenFile -->|"contains"| RSyntaxTextArea
    OpenFile -->|"uses"| RTextScrollPane
    Model -->|"applies"| Theme
    MainWindow -->|"displays"| RTextScrollPane
    Theme -->|"styles"| RSyntaxTextArea
```

Sources: [src/us/deathmarine/luyten/Model.java:53-55](), [pom.xml:7-11]()

#### Key Integration Points

RSyntaxTextArea is used extensively in the UI portion of Luyten:

1. In the `Model` class, each open file is represented with an `OpenFile` instance that contains an `RSyntaxTextArea` for displaying code
   ```java
   private HashSet<OpenFile> hmap = new HashSet<OpenFile>();
   ```

2. Themes are applied to customize the appearance of the text areas
   ```java
   setTheme(Theme.load(getClass().getResourceAsStream(LuytenPreferences.THEME_XML_PATH + themeXml)));
   ```

3. Tabs in the UI display `RTextScrollPane` components that contain `RSyntaxTextArea` instances
   ```java
   RTextScrollPane rTextScrollPane = open.scrollPane;
   house.addTab(title, rTextScrollPane);
   ```

Sources: [src/us/deathmarine/luyten/Model.java:89](), [src/us/deathmarine/luyten/Model.java:107](), [src/us/deathmarine/luyten/Model.java:209]()

### Apple Java Extensions

AppleJavaExtensions provides macOS-specific functionality for better integration with the platform.

| Component | Version | Purpose |
|-----------|---------|---------|
| AppleJavaExtensions | 1.4 | macOS platform integration |

This library is primarily used in the `LuytenOsx` class (which extends `Luyten`) to provide macOS-specific behavior such as handling the application menu, document events, and platform-specific UI adjustments.

Sources: [pom.xml:12-16]()

## Build and Packaging Dependencies

Luyten uses several plugins and tools during its build process to create distributable packages for different platforms.

```mermaid
flowchart TB
    subgraph "Build Process"
        Maven["Maven Build System"]
        Java["Java Source Code"]
        Resources["Resources"]
    end

    subgraph "Build Plugins"
        Compiler["maven-compiler-plugin"]
        Shade["maven-shade-plugin"]
        Launch4j["launch4j-maven-plugin"]
        Download["download-maven-plugin"]
        Ant["maven-antrun-plugin"]
        JarBundle["jarbundler-core"]
    end

    subgraph "Output Artifacts"
        Jar["Uber JAR"]
        Exe["Windows EXE"]
        MacApp["macOS App Bundle"]
    end

    Maven -->|"compiles"| Java
    Maven -->|"processes"| Resources
    Maven -->|"uses"| Compiler
    Maven -->|"uses"| Shade
    Maven -->|"uses"| Launch4j
    Maven -->|"uses"| Download
    Maven -->|"uses"| Ant
    
    Ant -->|"uses"| JarBundle
    
    Shade -->|"creates"| Jar
    Launch4j -->|"creates"| Exe
    JarBundle -->|"creates"| MacApp
    Download -->|"fetches"| Resources
```

Sources: [pom.xml:93-258]()

### Key Build Dependencies

1. **maven-shade-plugin** - Creates an uber JAR (fat JAR) that includes all dependencies
   ```xml
   <finalName>${project.artifactId}-${project.version}</finalName>
   <mainClass>${project.groupId}.${project.artifactId}.Luyten</mainClass>
   ```

2. **launch4j-maven-plugin** - Creates a Windows executable
   ```xml
   <outfile>target/${project.artifactId}-${project.version}.exe</outfile>
   <jar>target/${project.artifactId}-${project.version}.jar</jar>
   ```

3. **jarbundler-core** - Creates a macOS application bundle
   ```xml
   <mainclass>${project.groupId}.${project.artifactId}.LuytenOsx</mainclass>
   ```

4. **download-maven-plugin** - Downloads the universalJavaApplicationStub for macOS integration
   ```xml
   <url>https://raw.githubusercontent.com/tofi86/universalJavaApplicationStub/master/src/universalJavaApplicationStub</url>
   ```

Sources: [pom.xml:112-115](), [pom.xml:160-161](), [pom.xml:228](), [pom.xml:200]()

## Dependency Management

Luyten uses Maven for dependency management, with all dependencies declared in the project's `pom.xml` file. The central Maven repository is used as the primary source for dependencies:

```xml
<repositories>
    <repository>
        <snapshots>
            <enabled>false</enabled>
        </snapshots>
        <id>central</id>
        <name>Central Repository</name>
        <url>https://repo.maven.apache.org/maven2</url>
    </repository>
</repositories>
```

Dependencies are resolved at build time and packaged together into the distribution artifacts using the maven-shade-plugin, which creates a self-contained executable JAR file.

Sources: [pom.xml:45-54](), [pom.xml:101-121]()

## Runtime Dependency Resolution

At runtime, Luyten operates as a self-contained application with all dependencies included in the distributable package. This approach eliminates the need for users to install additional libraries or manage dependencies themselves.

The application initializes its dependencies in a specific order:

1. Core system components
2. UI framework components
3. Decompiler engine initialization

This is especially evident in the `Model` class constructor, where the decompilation system is set up:

```java
decompilationOptions = new DecompilationOptions();
decompilationOptions.setSettings(settings);
decompilationOptions.setFullDecompilation(true);
```

Sources: [src/us/deathmarine/luyten/Model.java:175-177]()

## Relationship to Other System Components

The dependency structure directly influences other parts of the Luyten architecture:

1. **Core Components** - The main entry point and window management rely on these dependencies for basic functionality
2. **UI System** - Built around RSyntaxTextArea for code display and editing
3. **Decompilation System** - Heavily dependent on Procyon for the actual bytecode decompilation
4. **Configuration System** - Manages settings that affect dependency behavior, particularly decompiler settings

For more details on these relationships, see [Data Flow](#2.2) and [System Components](#2.1).

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/Luyten.java](src/us/deathmarine/luyten/Luyten.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)

</details>



This page documents the primary components that form the backbone of the Luyten decompiler application. These core components are responsible for application initialization, window management, and the decompilation process. For information about the user interface specifically, see [User Interface](#4) or for detailed information about the decompilation process, see [Decompilation](#5).

## 1. Overview of Core Components

Luyten's core architecture is built around three main components that work together to provide the application's functionality:

```mermaid
graph TD
    subgraph "Core Components"
        Luyten["Luyten.java\n(Entry Point)"]
        MainWindow["MainWindow.java\n(Window Controller)"]
        Model["Model.java\n(Decompilation Core)"]
        
        Luyten -->|"creates"| MainWindow
        MainWindow -->|"contains"| Model
        Model -->|"performs\ndecompilation"| DecompilationProcess
    end
    
    subgraph "External Systems"
        Configuration["Configuration System"]
        UI["User Interface Components"]
        DecompilationProcess["Procyon Decompiler"]
    end
    
    MainWindow -->|"uses"| Configuration
    MainWindow -->|"manages"| UI
```

Sources: [src/us/deathmarine/luyten/Luyten.java:37-276](), [src/us/deathmarine/luyten/MainWindow.java:30-498](), [src/us/deathmarine/luyten/Model.java:71-1061]()

## 2. Application Entry Point (Luyten.java)

The `Luyten` class serves as the entry point for the application and includes several key functionalities:

1. Single-instance mechanism
2. Command-line file handling
3. Exception handling utilities
4. Version information

### 2.1 Single-Instance Mechanism

Luyten implements a single-instance architecture to prevent multiple instances from running simultaneously:

```mermaid
sequenceDiagram
    participant User
    participant Luyten as "Luyten (Main)"
    participant Socket as "Socket (Port 3456)"
    participant Instance as "Running Instance"
    
    User->>Luyten: Launch with file
    
    alt First launch
        Luyten->>Socket: Try to create server socket
        Socket-->>Luyten: Success (no existing instance)
        Luyten->>Luyten: Create main window
        Luyten->>Socket: Start listening thread
    else Instance already running
        Luyten->>Socket: Try to create server socket
        Socket-->>Luyten: Fails (port in use)
        Luyten->>Instance: Connect to running instance
        Luyten->>Instance: Send file path
        Instance->>Instance: Open file
    end
```

The application tries to create a server socket on port 3456. If successful, it initializes as the main instance. If the port is already in use, it assumes another instance is running and sends the file path to the running instance.

Sources: [src/us/deathmarine/luyten/Luyten.java:43-123]()

### 2.2 File Handling

The `Luyten` class processes files from the command line and manages pending files:

```java
// Open files from command line arguments
File fileFromCommandLine = getFileFromCommandLine(args);

// Maintain list of pending files when multiple files are opened
private static final List<File> pendingFiles = new ArrayList<>();

// Process pending files when main window is ready
public static void processPendingFiles() {
    final MainWindow mainWindow = mainWindowRef.get();
    if (mainWindow != null) {
        synchronized (pendingFiles) {
            for (File f : pendingFiles) {
                mainWindow.loadNewFile(f);
            }
            pendingFiles.clear();
        }
    }
}
```

Sources: [src/us/deathmarine/luyten/Luyten.java:125-147]()

## 3. Main Window (MainWindow.java)

The `MainWindow` class is responsible for creating and managing the application's user interface. It serves as the controller that coordinates between user input and the underlying model.

### 3.1 Window Structure

```mermaid
classDiagram
    class MainWindow {
        -JProgressBar bar
        -JLabel label
        -FindBox findBox
        -FindAllBox findAllBox
        -ConfigSaver configSaver
        -WindowPosition windowPosition
        -LuytenPreferences luytenPrefs
        -FileDialog fileDialog
        -FileSaver fileSaver
        -JTabbedPane jarsTabbedPane
        -Map~String, Model~ jarModels
        -MainMenuBar mainMenuBar
        +onOpenFileMenu()
        +loadNewFile(File file)
        +onCloseFileMenu()
        +onSaveAsMenu()
        +onSaveAllMenu()
        +onExitMenu()
        +getSelectedModel()
    }
```

Key components of the MainWindow:

1. `jarsTabbedPane` - Main tabbed pane that holds multiple JAR files
2. `jarModels` - Map of file paths to Model instances
3. `mainMenuBar` - Main application menu
4. Multiple dialog components (FindBox, FileDialog, etc.)

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-45]()

### 3.2 File Management

The MainWindow manages multiple open files through a tabbed interface:

```mermaid
graph TD
    MainWindow["MainWindow"]
    JarsTabbedPane["jarsTabbedPane\n(JTabbedPane)"]
    JarModelsMap["jarModels\n(Map&lt;String, Model&gt;)"]
    
    MainWindow -->|"contains"| JarsTabbedPane
    MainWindow -->|"maintains"| JarModelsMap
    
    subgraph "For each open JAR/file"
        Model1["Model for file1"]
        Model2["Model for file2"]
        ModelN["Model for fileN"]
    end
    
    JarsTabbedPane -->|"tab 1"| Model1
    JarsTabbedPane -->|"tab 2"| Model2
    JarsTabbedPane -->|"tab N"| ModelN
    
    JarModelsMap -->|"maps path to"| Model1
    JarModelsMap -->|"maps path to"| Model2
    JarModelsMap -->|"maps path to"| ModelN
```

Each open file (JAR or class) is represented by a `Model` instance and displayed in its own tab. The `loadNewFile` method creates a new `Model` and adds it to both the tabbed pane and the models map:

```java
public Model loadNewFile(final File file) {
    // Check if file is already open
    if (jarModels.containsKey(file.getAbsolutePath())) {
        jarModels.remove(file.getAbsolutePath());
        int index = jarsTabbedPane.indexOfTab(file.getName());
        jarsTabbedPane.remove(index);
    }

    // Create new model and load file
    Model jarModel = new Model(this);
    jarModel.loadFile(file);
    jarModels.put(file.getAbsolutePath(), jarModel);
    jarsTabbedPane.addTab(file.getName(), jarModel);
    jarsTabbedPane.setSelectedComponent(jarModel);
    
    // Add tab close button
    // ...
    
    return jarModel;
}
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:160-194]()

## 4. Decompilation Model (Model.java)

The `Model` class is the core component responsible for decompilation and file content display. It extends `JSplitPane` and contains a tree view of the JAR structure on the left and a tabbed pane for decompiled files on the right.

### 4.1 Model Structure

```mermaid
classDiagram
    class Model {
        -JTree tree
        -JTabbedPane house
        -File file
        -DecompilerSettings settings
        -DecompilationOptions decompilationOptions
        -Theme theme
        -MainWindow mainWindow
        -HashSet~OpenFile~ hmap
        -State state
        +loadFile(File file)
        +updateTree()
        +closeFile()
        +extractClassToTextPane()
        +navigateTo(String uniqueStr)
    }
    
    class State {
        -String key
        -File file
        -JarFile jarFile
        -ITypeLoader typeLoader
        +close()
    }
    
    class OpenFile {
        -String name
        -String path
        -RSyntaxTextArea textArea
        -TypeDefinition type
        +decompile()
        +close()
    }
    
    Model --> State : "contains"
    Model --> "many" OpenFile : "manages"
```

The `Model` class manages:
1. File structure display (`tree`)
2. Decompiled content display (`house` - a JTabbedPane)
3. Open files tracking (`hmap` - a set of `OpenFile` instances)
4. Decompilation state and settings

Sources: [src/us/deathmarine/luyten/Model.java:71-94]()

### 4.2 Decompilation Process

The decompilation process handled by the `Model` class flows as follows:

```mermaid
flowchart TD
    A["loadFile(File file)"] --> B["Load JarFile/Class File"]
    B --> C["Create Tree Structure"]
    C --> D["Create metadataSystem"]
    
    Click["User clicks on class in tree"] --> E["openEntryByTreePath()"]
    E --> F{"Is file a .class?"}
    
    F -->|"Yes"| G["Extract TypeDefinition"]
    G --> H["extractClassToTextPane()"]
    H --> I["Decompile using Procyon"]
    I --> J["Display in OpenFile tab"]
    
    F -->|"No"| K["Read as text/binary"]
    K --> L["extractSimpleFileEntryToTextPane()"]
    L --> J
```

The `extractClassToTextPane` method is responsible for decompiling a Java class and displaying it in a tab:

```java
void extractClassToTextPane(TypeReference type, String tabTitle, String path, String navigatonLink)
        throws Exception {
    // Check if already open
    OpenFile sameTitledOpen = null;
    for (OpenFile nextOpen : hmap) {
        if (tabTitle.equals(nextOpen.name) && path.equals(nextOpen.path) && type.equals(nextOpen.getType())) {
            sameTitledOpen = nextOpen;
            break;
        }
    }
    
    // If already open and valid, just switch to it
    if (sameTitledOpen != null && sameTitledOpen.isContentValid()) {
        sameTitledOpen.setInitialNavigationLink(navigatonLink);
        addOrSwitchToTab(sameTitledOpen);
        return;
    }

    // Resolve type
    TypeDefinition resolvedType = null;
    if (type == null || ((resolvedType = type.resolve()) == null)) {
        throw new Exception("Unable to resolve type.");
    }

    // Open tab and start decompilation
    if (sameTitledOpen != null) {
        // Update existing tab
        sameTitledOpen.path = path;
        sameTitledOpen.invalidateContent();
        sameTitledOpen.setDecompilerReferences(metadataSystem, settings, decompilationOptions);
        sameTitledOpen.setType(resolvedType);
        sameTitledOpen.setInitialNavigationLink(navigatonLink);
        sameTitledOpen.resetScrollPosition();
        sameTitledOpen.decompile();
        addOrSwitchToTab(sameTitledOpen);
    } else {
        // Create new tab
        OpenFile open = new OpenFile(tabTitle, path, getTheme(), mainWindow);
        open.setDecompilerReferences(metadataSystem, settings, decompilationOptions);
        open.setType(resolvedType);
        open.setInitialNavigationLink(navigatonLink);
        open.decompile();
        hmap.add(open);
        addOrSwitchToTab(open);
    }
}
```

Sources: [src/us/deathmarine/luyten/Model.java:393-435]()

### 4.3 File Tree Construction

The `Model` class builds a tree representation of the JAR file structure using different strategies based on user preferences:

1. **Directory Tree Style** - Represents the JAR contents as a folder hierarchy
2. **Package Explorer Style** - Groups classes by Java package structure

```mermaid
flowchart TD
    A["loadTree()"] --> B["Load JAR file"]
    B --> C["Extract file entries"]
    C --> D{"Is package explorer\nstyle enabled?"}
    D -->|"Yes"| E["buildFlatTreeFromMass()"]
    D -->|"No"| F["buildDirectoryTreeFromMass()"]
    E --> G["Create TreeModel"]
    F --> G
    G --> H["Display tree"]
```

The tree construction process:
1. Opens JAR file and extracts entries
2. Filters entries based on user preferences (e.g., filter out inner classes)
3. Builds a tree structure based on selected style
4. Applies the tree model to the JTree component

Sources: [src/us/deathmarine/luyten/Model.java:673-763](), [src/us/deathmarine/luyten/Model.java:765-893]()

## 5. Key Interactions Between Components

The core components interact in several important ways:

### 5.1 Application Initialization Flow

```mermaid
sequenceDiagram
    participant Luyten
    participant MainWindow
    participant Model
    
    Luyten->>Luyten: main()
    Luyten->>Luyten: Check for existing instance
    Luyten->>Luyten: launchMainInstance()
    Luyten->>Luyten: launchSession()
    Luyten->>MainWindow: new MainWindow(fileFromCommandLine)
    MainWindow->>MainWindow: Initialize UI components
    MainWindow->>Model: new Model(this)
    Model->>Model: Initialize decompiler settings
    
    alt File provided on command line
        MainWindow->>MainWindow: loadNewFile(fileFromCommandLine)
        MainWindow->>Model: loadFile(file)
        Model->>Model: loadTree()
    end
    
    Luyten->>Luyten: Start server thread
    Luyten->>MainWindow: setVisible(true)
```

Sources: [src/us/deathmarine/luyten/Luyten.java:43-108](), [src/us/deathmarine/luyten/MainWindow.java:49-142]()

### 5.2 File Opening Process

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant MainWindow
    participant Model
    participant Procyon as "Procyon Decompiler"
    
    UI->>MainWindow: Open file request
    MainWindow->>MainWindow: onOpenFileMenu()
    MainWindow->>MainWindow: fileDialog.doOpenDialog()
    MainWindow->>MainWindow: loadNewFile(selectedFile)
    MainWindow->>Model: new Model(this)
    MainWindow->>Model: loadFile(file)
    Model->>Model: closeFile() if needed
    Model->>Model: loadTree()
    Model->>Model: Read JAR entries
    Model->>Model: Build tree structure
    Model->>Model: Display tree
    
    UI->>Model: Click on class in tree
    Model->>Model: openEntryByTreePath()
    Model->>Model: extractClassToTextPane()
    Model->>Procyon: Decompile class
    Procyon-->>Model: Decompiled source
    Model->>Model: Display in tab
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:152-194](), [src/us/deathmarine/luyten/Model.java:673-763](), [src/us/deathmarine/luyten/Model.java:393-435]()

## 6. Resource Management

The core components implement resource management to ensure proper cleanup of files and system resources:

### 6.1 State Management

The `Model` class uses an inner `State` class to manage the lifecycle of JAR file resources:

```java
final class State implements AutoCloseable {
    private final String key;
    private final File file;
    final JarFile jarFile;
    final ITypeLoader typeLoader;

    private State(String key, File file, JarFile jarFile, ITypeLoader typeLoader) {
        this.key = VerifyArgument.notNull(key, "key");
        this.file = VerifyArgument.notNull(file, "file");
        this.jarFile = jarFile;
        this.typeLoader = typeLoader;
    }

    @Override
    public void close() {
        if (typeLoader != null) {
            Model.typeLoader.getTypeLoaders().remove(typeLoader);
        }
        Closer.tryClose(jarFile);
    }
}
```

The `State` class implements `AutoCloseable` to ensure that JAR files and type loaders are properly closed when no longer needed.

Sources: [src/us/deathmarine/luyten/Model.java:561-589]()

### 6.2 File Closing Process

When a file is closed or the application exits, the `Model` class ensures proper cleanup:

```java
public void closeFile() {
    // Close all open files
    for (OpenFile co : hmap) {
        int pos = house.indexOfTab(co.name);
        if (pos >= 0)
            house.remove(pos);
        co.close();
    }

    // Close state (JAR file and type loader)
    final State oldState = state;
    Model.this.state = null;
    if (oldState != null) {
        Closer.tryClose(oldState);
    }

    // Clear data structures
    hmap.clear();
    tree.setModel(new DefaultTreeModel(null));
    metadataSystem = new MetadataSystem(typeLoader);
    file = null;
    treeExpansionState = null;
    open = false;
    mainWindow.onFileLoadEnded(file, open);
}
```

Sources: [src/us/deathmarine/luyten/Model.java:895-916]()

## 7. Summary

The core components of Luyten work together to provide:

1. **Application Lifecycle Management** - Startup, inter-instance communication, and shutdown
2. **Window and UI Management** - File tabs, tree view, and decompiled code display
3. **Decompilation Process** - Loading JAR files, extracting classes, and decompiling bytecode
4. **Resource Management** - Proper handling of file resources and cleanup

These components form the foundation for the entire application, with the `Luyten` class serving as the entry point, `MainWindow` managing the UI and user interactions, and `Model` handling the core decompilation functionality.

---

# Page: Main Entry Point

# Main Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/Keymap.java](src/us/deathmarine/luyten/Keymap.java)
- [src/us/deathmarine/luyten/Luyten.java](src/us/deathmarine/luyten/Luyten.java)
- [src/us/deathmarine/luyten/LuytenOsx.java](src/us/deathmarine/luyten/LuytenOsx.java)
- [src/us/deathmarine/luyten/SystemInfo.java](src/us/deathmarine/luyten/SystemInfo.java)

</details>



## Purpose and Scope

This document details the main entry point of the Luyten decompiler application, focusing on the startup process and single-instance mechanism. It explains how the application initializes, ensures only one instance runs at a time, and handles files passed through command-line arguments or drag-and-drop operations. For information about the main window after startup, see [Main Window](#3.2).

## Overview

Luyten's startup process is managed through two primary classes:
- `Luyten.java` - The primary entry point for all platforms
- `LuytenOsx.java` - Extends the main class with macOS-specific functionality

The application uses a socket-based mechanism to ensure only one instance runs at a time, redirecting file open requests to the running instance when necessary.

```mermaid
graph TD
    subgraph "Entry Points"
        LuytenMain["Luyten.main()"]
        LuytenOsxMain["LuytenOsx.main()"]
    end

    subgraph "Platform Detection"
        SystemInfo["SystemInfo"]
    end

    subgraph "Initialization"
        LaunchMainInstance["launchMainInstance()"]
        LaunchSession["launchSession()"]
        LaunchServer["launchServer()"]
    end

    subgraph "Main Application Window"
        MainWindow["MainWindow"]
    end

    LuytenMain -->|"Standard startup"| LaunchMainInstance
    LuytenOsxMain -->|"For macOS"| LuytenMain
    LaunchMainInstance -->|"Create socket"| LaunchSession
    LaunchMainInstance -->|"Start server thread"| LaunchServer
    LaunchSession -->|"Create GUI"| MainWindow
    SystemInfo -->|"Detects OS"| LuytenOsxMain
```

Sources: [src/us/deathmarine/luyten/Luyten.java:37-276](), [src/us/deathmarine/luyten/LuytenOsx.java:11-31](), [src/us/deathmarine/luyten/SystemInfo.java:1-11]()

## Main Entry Classes

### Luyten Class

The `Luyten` class serves as the primary entry point for the application, containing the `main` method and core initialization logic. It manages the single-instance mechanism and handles command-line arguments.

Key components:
- `mainWindowRef` - Atomic reference to the main window instance
- `pendingFiles` - List of files pending to be opened
- `lockSocket` - Socket used to enforce single-instance behavior

### LuytenOsx Class

The `LuytenOsx` class extends `Luyten` and provides macOS-specific initialization for features like drag-and-drop file handling and proper application lifecycle integration.

```mermaid
classDiagram
    class Luyten {
        -AtomicReference~MainWindow~ mainWindowRef
        -List~File~ pendingFiles
        -ServerSocket lockSocket
        +main(String[] args)
        +launchMainInstance(File file)
        +launchSession(File file)
        +launchServer()
        +processPendingFiles()
        +addToPendingFiles(File file)
        +quitInstance()
    }
    
    class LuytenOsx {
        +main(String[] args)
    }
    
    class SystemInfo {
        +boolean IS_MAC
    }
    
    LuytenOsx --|> Luyten : extends
    SystemInfo --> Luyten : used by
    SystemInfo --> LuytenOsx : used by
```

Sources: [src/us/deathmarine/luyten/Luyten.java:37-42](), [src/us/deathmarine/luyten/LuytenOsx.java:11-31](), [src/us/deathmarine/luyten/SystemInfo.java:1-11]()

## Startup Process

### Standard Startup Flow

1. The application startup begins in the `main()` method, which:
   - Adds a shutdown hook to close any open sockets when the application exits
   - Sets the application's look and feel to match the system
   - Processes any command-line arguments to extract file paths
   - Attempts to launch the main instance

2. If this is the first instance:
   - A server socket is created on port 3456
   - The main window is initialized
   - A server thread is started to listen for commands from other instances

3. If another instance is already running:
   - The application connects to the running instance via socket
   - It passes the file path to be opened to the running instance
   - The new instance then exits

```mermaid
flowchart TD
    Start["Application Start"] --> CheckArgs["Process Command Line Arguments"]
    CheckArgs --> TryLaunch["Try to Launch Main Instance"]
    
    TryLaunch -->|"Success (First Instance)"| CreateSocket["Create Server Socket"]
    TryLaunch -->|"Failure (Another Instance Running)"| ConnectSocket["Connect to Running Instance"]
    
    CreateSocket --> CreateMainWindow["Create Main Window"]
    CreateSocket --> StartServerThread["Start Server Thread"]
    
    ConnectSocket --> SendFilePath["Send File Path to Running Instance"]
    SendFilePath --> Exit["Exit Application"]
    
    CreateMainWindow --> ShowWindow["Show Main Window"]
    StartServerThread --> ListenForRequests["Listen for Requests from Other Instances"]
    
    ListenForRequests -->|"Receive File Path"| AddToPending["Add to Pending Files"]
    AddToPending --> ProcessPending["Process Pending Files"]
```

Sources: [src/us/deathmarine/luyten/Luyten.java:43-83](), [src/us/deathmarine/luyten/Luyten.java:85-94]()

### Single-Instance Mechanism

Luyten enforces a single-instance policy using a socket-based approach:

1. When the application starts, it attempts to create a `ServerSocket` on port 3456
2. If the socket creation succeeds, this is the first instance:
   - The main window is created
   - A server thread starts to listen for commands
3. If the socket creation fails (port already in use), another instance is running:
   - The new instance connects to the running instance via a client socket
   - It sends the file path to be opened
   - The new instance then exits

This mechanism ensures that only one instance of Luyten runs at a time while still allowing users to open multiple files by passing them to the running instance.

```mermaid
sequenceDiagram
    participant User
    participant NewInstance as "New Luyten Instance"
    participant RunningInstance as "Running Luyten Instance"
    
    User->>NewInstance: Launch with file.jar
    NewInstance->>NewInstance: Try to bind to port 3456
    
    alt First Instance
        NewInstance->>NewInstance: Bind succeeds
        NewInstance->>NewInstance: Create MainWindow
        NewInstance->>NewInstance: Start server thread
        NewInstance->>User: Show application UI
    else Another Instance Running
        NewInstance->>NewInstance: Bind fails (port in use)
        NewInstance->>RunningInstance: Connect via socket
        NewInstance->>RunningInstance: Send file path
        RunningInstance->>RunningInstance: Add to pending files
        RunningInstance->>RunningInstance: Process pending files
        RunningInstance->>User: Open file in existing window
        NewInstance->>NewInstance: Exit
    end
```

Sources: [src/us/deathmarine/luyten/Luyten.java:85-94](), [src/us/deathmarine/luyten/Luyten.java:110-123]()

## File Handling

### Command Line Arguments

When Luyten is launched with command line arguments, the application extracts a file path from these arguments:

1. The `getFileFromCommandLine()` method processes the arguments
2. It attempts to get the canonical path of the provided file argument
3. If successful, the file is either:
   - Opened directly in the new instance (if it's the first instance)
   - Sent to the running instance (if another instance is already running)

### Pending Files Mechanism

Luyten maintains a list of files pending to be opened:

1. Files are added to the pending list via `addToPendingFiles()`
2. The `processPendingFiles()` method processes all pending files
3. Each file is loaded into the main window via `loadNewFile()`
4. After processing, the pending list is cleared

This mechanism helps manage file open requests from multiple sources, including:
- Command line arguments
- Drag-and-drop operations (especially on macOS)
- Requests from other instances

```mermaid
flowchart TD
    subgraph "File Sources"
        CommandLine["Command Line Arguments"]
        DragDrop["Drag and Drop (macOS)"]
        OtherInstance["Other Luyten Instance"]
    end
    
    subgraph "Processing"
        AddToPending["addToPendingFiles()"]
        Process["processPendingFiles()"]
    end
    
    subgraph "Main Window"
        LoadFile["loadNewFile()"]
    end
    
    CommandLine -->|"getFileFromCommandLine()"| AddToPending
    DragDrop -->|"handleOpenFile()"| AddToPending
    OtherInstance -->|"via socket"| AddToPending
    
    AddToPending --> Process
    Process -->|"For each file"| LoadFile
```

Sources: [src/us/deathmarine/luyten/Luyten.java:125-147](), [src/us/deathmarine/luyten/Luyten.java:157-168]()

## Platform-Specific Features

### macOS Integration

For macOS, the application provides enhanced integration through the `LuytenOsx` class:

1. The `LuytenOsx` class extends `Luyten` and provides its own `main()` method
2. It integrates with the Apple-specific `Application` API
3. It adds an `ApplicationAdapter` to handle:
   - Files dragged onto the application icon (`handleOpenFile`)
   - Application quit events (`handleQuit`)
4. Files opened via drag-and-drop are added to the pending files list
5. After setup, it calls the parent class's `main()` method for normal startup

```mermaid
sequenceDiagram
    participant User
    participant MacOS as "macOS System"
    participant LuytenOsx as "LuytenOsx"
    participant Luyten as "Luyten"
    
    User->>MacOS: Drag file to app icon
    MacOS->>LuytenOsx: handleOpenFile() event
    LuytenOsx->>Luyten: addToPendingFiles()
    LuytenOsx->>Luyten: processPendingFiles()
    
    User->>MacOS: Quit application
    MacOS->>LuytenOsx: handleQuit() event
    LuytenOsx->>Luyten: quitInstance()
    
    LuytenOsx->>Luyten: main()
    Luyten->>User: Start application normally
```

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:11-31](), [src/us/deathmarine/luyten/SystemInfo.java:1-11]()

## Exception Handling

The main entry point includes comprehensive exception handling:

1. If an exception occurs during startup, it's caught and displayed
2. The `showExceptionDialog()` method creates a detailed dialog showing:
   - The exception message
   - A stack trace that can be copied
   - A link to the GitHub issues page for reporting bugs

This ensures that startup errors are properly communicated to the user and facilitates troubleshooting.

Sources: [src/us/deathmarine/luyten/Luyten.java:195-275]()

## Utility Components

### SystemInfo

The `SystemInfo` class provides information about the operating system:
- Detects macOS using the `os.name` system property
- Provides the `IS_MAC` boolean flag for platform-specific behavior

### Keymap

The `Keymap` class uses `SystemInfo` to provide platform-appropriate keyboard shortcuts:
- On macOS, it uses `META_DOWN_MASK` (Command key)
- On other platforms, it uses `CTRL_DOWN_MASK` (Control key)

These utility classes help the application provide consistent behavior across different operating systems.

Sources: [src/us/deathmarine/luyten/SystemInfo.java:1-11](), [src/us/deathmarine/luyten/Keymap.java:1-15]()

---

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)

</details>



## Purpose and Scope

This document provides technical documentation for the `MainWindow` class, which serves as the primary container for the Luyten decompiler's user interface. The `MainWindow` class is a central dispatcher that coordinates the application's UI components, file operations, and decompilation processes. For information about the application's entry point, see [Main Entry Point](#3.1), and for details about the decompilation core, see [Model and Decompilation Core](#3.3).

## Class Overview

The `MainWindow` class extends `JFrame` and implements the main application window that users interact with. It serves as the central hub for all UI operations, coordinating between various components and managing the application's state.

```mermaid
classDiagram
    class MainWindow {
        -static final String TITLE
        -static final String DEFAULT_TAB
        -JProgressBar bar
        -JLabel label
        -FindBox findBox
        -FindAllBox findAllBox
        -ConfigSaver configSaver
        -WindowPosition windowPosition
        -LuytenPreferences luytenPrefs
        -FileDialog fileDialog
        -FileSaver fileSaver
        -JTabbedPane jarsTabbedPane
        -Map~String, Model~ jarModels
        +MainMenuBar mainMenuBar
        +MainWindow(File fileFromCommandLine)
        +Model loadNewFile(File file)
        +void onOpenFileMenu()
        +void onCloseFileMenu()
        +void onSaveAsMenu()
        +void onSaveAllMenu()
        +void onExitMenu()
        +Model getSelectedModel()
    }
    
    JFrame <|-- MainWindow
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-498]()

## Component Architecture

The `MainWindow` coordinates multiple components that together form the application's UI and functionality. The diagram below illustrates these relationships:

```mermaid
graph TD
    subgraph "MainWindow"
        MainFrame["JFrame Container"]
        MenuBar["MainMenuBar"]
        TabPane["jarsTabbedPane\n(JTabbedPane)"]
        StatusBar["Status Panel"]
        
        MainFrame --> MenuBar
        MainFrame --> TabPane
        MainFrame --> StatusBar
        
        StatusBar --> ProgressBar["bar\n(JProgressBar)"]
        StatusBar --> StatusLabel["label\n(JLabel)"]
    end
    
    subgraph "Contained Models"
        Model1["Model (File 1)"]
        Model2["Model (File 2)"]
        ModelN["Model (File N)"]
        
        TabPane --> Model1
        TabPane --> Model2
        TabPane --> ModelN
    end
    
    subgraph "Dialogs"
        FindDialog["findBox\n(FindBox)"]
        FindAllDialog["findAllBox\n(FindAllBox)"]
        FileOpenDialog["fileDialog\n(FileDialog)"]
    end
    
    subgraph "Configuration"
        ConfigSaver["configSaver"]
        WindowPos["windowPosition"]
        Preferences["luytenPrefs"]
    end
    
    MainWindow --> FindDialog
    MainWindow --> FindAllDialog
    MainWindow --> FileOpenDialog
    MainWindow --> ConfigSaver
    ConfigSaver --> WindowPos
    ConfigSaver --> Preferences
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:36-47](), [src/us/deathmarine/luyten/MainWindow.java:50-53]()

## Initialization and Setup

The `MainWindow` is initialized through its constructor, which:

1. Loads saved configuration and preferences
2. Sets up the main window's position and appearance
3. Initializes UI components (menu bar, tabs, status bar)
4. Configures event handlers for window events
5. Sets up file drag and drop functionality
6. Optionally loads a file specified from the command line

### Constructor Flow

```mermaid
sequenceDiagram
    participant Constructor as "MainWindow Constructor"
    participant Config as "ConfigSaver"
    participant UI as "UI Components"
    participant FileSystem as "File System"
    
    Constructor->>Config: Get loaded instance
    Config-->>Constructor: Return configSaver
    Constructor->>Config: Get window position
    Config-->>Constructor: Return windowPosition
    Constructor->>Config: Get preferences
    Config-->>Constructor: Return luytenPrefs
    
    Constructor->>UI: Initialize jarModels map
    Constructor->>UI: Create MainMenuBar
    Constructor->>UI: Set JMenuBar
    
    Constructor->>UI: Adjust window position
    Constructor->>UI: Set up window event handlers
    Constructor->>UI: Set window title and icon
    Constructor->>UI: Create status panels
    Constructor->>UI: Create tabbed pane
    Constructor->>UI: Add default tab with new Model
    
    alt File provided from command line
        Constructor->>FileSystem: Load file
        FileSystem-->>Constructor: Return file model
    end
    
    Constructor->>UI: Set up drag-and-drop
    Constructor->>UI: Initialize FileDialog
    Constructor->>UI: Initialize FileSaver
    
    Constructor->>UI: Load recent files
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:49-142]()

## Tab Management

The `MainWindow` manages tabs through the `jarsTabbedPane` component, with each tab representing a loaded file. Key tab management operations include:

1. Creating a default tab when no files are open
2. Loading files into new tabs
3. Closing tabs when files are closed
4. Handling tab selection changes

### Tab Management Logic

```mermaid
flowchart TD
    Start["Start"]
    -->HasDefaultTab{"Does default\ntab exist?"}
    
    HasDefaultTab-->|"Yes"| HasOtherTabs{"Are other\ntabs open?"}
    HasOtherTabs-->|"Yes"| RemoveDefault["Remove default tab"]
    HasOtherTabs-->|"No"| KeepDefault["Keep default tab"]
    
    HasDefaultTab-->|"No"| NoTabs{"Are there\nany tabs?"}
    NoTabs-->|"No"| CreateDefault["Create default tab"]
    NoTabs-->|"Yes"| Continue["Continue"]
    
    RemoveDefault-->Continue
    KeepDefault-->Continue
    CreateDefault-->Continue
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:144-150](), [src/us/deathmarine/luyten/MainWindow.java:190-193]()

## File Operations

The `MainWindow` handles various file operations, including:

1. **Loading Files**: Through menu actions, command line arguments, or drag-and-drop
2. **Closing Files**: Removing the associated model and tab
3. **Saving Decompiled Code**: Saving individual files or entire JAR/class files

### File Loading Process

```mermaid
flowchart TD
    Start["loadNewFile(File file)"]
    -->FileExists{"Is file already\nloaded?"}
    
    FileExists-->|"Yes"| RemoveExisting["Remove existing model and tab"]
    FileExists-->|"No"| CreateModel["Create new Model"]
    
    RemoveExisting-->CreateModel
    CreateModel-->LoadFile["Call model.loadFile(file)"]
    LoadFile-->StoreModel["Store model in jarModels map"]
    StoreModel-->CreateTab["Create new tab for file"]
    CreateTab-->SetTabComponent["Set tab component with close button"]
    SetTabComponent-->CheckDefault{"Does default\ntab exist?"}
    
    CheckDefault-->|"Yes"| HasOtherTabs{"Are there\nother tabs?"}
    HasOtherTabs-->|"Yes"| RemoveDefault["Remove default tab"]
    HasOtherTabs-->|"No"| KeepDefault["Keep default tab"]
    
    CheckDefault-->|"No"| Return["Return model"]
    RemoveDefault-->Return
    KeepDefault-->Return
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:160-194]()

## Status Bar

The `MainWindow` includes a status bar at the bottom with two main components:

1. **Status Label**: Displays text messages about operations
2. **Progress Bar**: Shows progress for long-running operations

The status bar is implemented as a split pane with fixed position:

```mermaid
graph LR
    subgraph "Status Bar"
        direction LR
        StatusPanel1["Left Panel\n(label)"]
        Divider["Fixed Divider"]
        StatusPanel2["Right Panel\n(progress bar)"]
        
        StatusPanel1 --- Divider --- StatusPanel2
    end
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:66-115]()

## Menu Actions

The `MainWindow` implements handlers for various menu actions, including:

| Method | Description | Source Lines |
|--------|-------------|--------------|
| `onOpenFileMenu()` | Opens file selection dialog and loads selected file | 152-158 |
| `onCloseFileMenu()` | Closes the currently selected file | 196-199 |
| `onSaveAsMenu()` | Saves the current decompiled file | 201-214 |
| `onSaveAllMenu()` | Saves all decompiled files from a JAR/class file | 216-234 |
| `onExitMenu()` | Exits the application | 236-238 |
| `onSelectAllMenu()` | Selects all text in the current editor | 240-251 |
| `onFindMenu()` | Shows the find dialog | 253-264 |
| `onFindAllMenu()` | Shows the find all dialog | 266-275 |
| `onLegalMenu()` | Shows legal information | 277-291 |
| `onThemesChanged()` | Updates theme settings | 349-354 |

Sources: [src/us/deathmarine/luyten/MainWindow.java:152-366]()

## Window Position Management

The `MainWindow` manages window positioning through the `WindowPosition` class, with the following behaviors:

1. **Saved Position**: Restores window to previously saved position if available
2. **Default Position**: Centers window at 75% screen size if no saved position exists
3. **Full Screen**: Handles full screen state and restoration

### Window Position Logic

```mermaid
flowchart TD
    Start["adjustWindowPositionBySavedState()"]
    -->ValidPosition{"Is saved position\nvalid?"}
    
    ValidPosition-->|"No"| CenterWindow["Set window to 75% of screen\ncentered position"]
    ValidPosition-->|"Yes"| IsFullScreen{"Is full screen?"}
    
    IsFullScreen-->|"Yes"| SetFullScreen["Set window to full screen"]
    IsFullScreen-->|"No"| RestorePosition["Restore saved position"]
    
    SetFullScreen-->AddListener["Add component listener\nto handle un-maximizing"]
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:390-423]()

## Event Handling

The `MainWindow` sets up event handlers for various events:

1. **Window Events**: Focus, closing, and component resizing
2. **Keyboard Shortcuts**: ESC key for exit
3. **File Events**: File loading completion and navigation requests

### Event Handlers Setup

```mermaid
graph TD
    subgraph "Window Event Handlers"
        WindowFocus["Window Focus Listener\n(Hide find boxes)"]
        WindowClosing["Window Closing Listener\n(Save config and exit)"]
        ComponentResize["Component Resize Listener\n(Update window state)"]
    end
    
    subgraph "Key Event Handlers"
        EscapeKey["Escape Key Handler\n(Exit when enabled)"]
    end
    
    subgraph "File Event Handlers"
        FileDropped["File Drop Listener\n(Load dropped file)"]
        FileLoadEnd["File Load End Handler\n(Update window title)"]
    end
    
    subgraph "Navigation Event Handlers"
        NavigationRequest["Navigation Request Handler\n(Navigate to element)"]
    end
    
    MainWindow --> WindowFocus
    MainWindow --> WindowClosing
    MainWindow --> ComponentResize
    MainWindow --> EscapeKey
    MainWindow --> FileDropped
    MainWindow --> FileLoadEnd
    MainWindow --> NavigationRequest
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:425-445](), [src/us/deathmarine/luyten/MainWindow.java:447-454](), [src/us/deathmarine/luyten/MainWindow.java:471-485]()

## Configuration Management

The `MainWindow` interacts with several configuration-related classes:

1. **ConfigSaver**: Central configuration management
2. **WindowPosition**: Tracks window position and state
3. **LuytenPreferences**: User preferences for the application

When the application exits, the window position is saved and all configurations are persisted:

```mermaid
sequenceDiagram
    participant Window as "MainWindow"
    participant WindowPos as "windowPosition"
    participant Config as "configSaver"
    participant System as "System"
    
    Window->>Window: quit()
    Window->>WindowPos: readPositionFromWindow(this)
    Window->>Config: saveConfig()
    Window->>Window: dispose()
    Window->>System: exit(0)
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:456-469]()

## Model Interaction

The `MainWindow` manages multiple `Model` instances, one for each open file:

```mermaid
graph TD
    subgraph "MainWindow"
        JarsTabbedPane["jarsTabbedPane\n(JTabbedPane)"]
        JarModels["jarModels\n(Map<String, Model>)"]
    end
    
    subgraph "Model Instances"
        DefaultModel["Default Model\n(when no file is open)"]
        FileModel1["File Model 1"]
        FileModel2["File Model 2"]
    end
    
    JarsTabbedPane -->|"Tabs contain"| DefaultModel
    JarsTabbedPane -->|"Tabs contain"| FileModel1
    JarsTabbedPane -->|"Tabs contain"| FileModel2
    
    JarModels -->|"Maps file paths to"| FileModel1
    JarModels -->|"Maps file paths to"| FileModel2
    
    MainWindow -->|"getSelectedModel() returns\ncurrent tab's model"| JarsTabbedPane
```

Sources: [src/us/deathmarine/luyten/MainWindow.java:45-46](), [src/us/deathmarine/luyten/MainWindow.java:487-489]()

## Key Methods Summary

| Method | Purpose | Description |
|--------|---------|-------------|
| `loadNewFile(File file)` | File loading | Loads a file into a new model and tab |
| `onFileLoadEnded(File file, boolean isSuccess)` | Event handling | Updates UI after file load completes |
| `onNavigationRequest(String uniqueStr)` | Navigation | Handles navigation to specific elements |
| `onThemesChanged()` | Theme management | Updates all models when theme changes |
| `onSettingsChanged()` | Settings | Updates all open classes when settings change |
| `onTreeSettingsChanged()` | Tree settings | Updates tree display when settings change |
| `getSelectedModel()` | Model access | Returns the currently selected model |
| `quit()` | Application exit | Saves state and exits the application |

Sources: [src/us/deathmarine/luyten/MainWindow.java:160-194](), [src/us/deathmarine/luyten/MainWindow.java:374-384](), [src/us/deathmarine/luyten/MainWindow.java:386-388](), [src/us/deathmarine/luyten/MainWindow.java:349-366](), [src/us/deathmarine/luyten/MainWindow.java:456-469](), [src/us/deathmarine/luyten/MainWindow.java:487-489]()

---

# Page: Model and Decompilation Core

# Model and Decompilation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/FileSaver.java](src/us/deathmarine/luyten/FileSaver.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)

</details>



## Overview

The Model and Decompilation Core represents the central subsystem of Luyten that handles file loading, decompilation, and code presentation. This component bridges the user interface with the underlying Procyon decompiler library, providing the core functionality that transforms Java bytecode into readable source code.

For information about how files are opened and saved, see [File Handling](#3.4). For details about the decompilation process itself, see [Decompilation Process](#5.1).

## Model Architecture

The `Model` class is the main implementation of this subsystem, functioning as both a data model and a UI container. It extends `JSplitPane` to present a tree view of file contents on the left and decompiled code on the right.

### Class Structure Diagram

```mermaid
classDiagram
    class Model {
        -JTree tree
        -JTabbedPane house
        -File file
        -DecompilerSettings settings
        -DecompilationOptions decompilationOptions
        -HashSet~OpenFile~ hmap
        -State state
        +loadFile(File file)
        +closeFile()
        +updateTree()
        +loadTree()
        +extractClassToTextPane()
        +extractSimpleFileEntryToTextPane()
        +openEntryByTreePath()
        +navigateTo(String uniqueStr)
    }
    
    class State {
        -String key
        -File file
        -JarFile jarFile
        -ITypeLoader typeLoader
        +close()
        +getFile()
        +getKey()
    }
    
    class TreeNodeUserObject {
        -String originalName
        -String displayName
        +getOriginalName()
        +getDisplayName()
    }
    
    class OpenFile {
        -String name
        -String path
        -RSyntaxTextArea textArea
        -RTextScrollPane scrollPane
        -TypeDefinition type
        +decompile()
        +setContent()
        +isContentValid()
    }
    
    Model *-- State : contains
    Model o-- OpenFile : manages
    Model --> TreeNodeUserObject : uses
    Model --> "Procyon" : interfaces with
```

Sources: [src/us/deathmarine/luyten/Model.java:71-1062]()

## Core Components

### Static Components

The `Model` class maintains several critical static components that enable decompilation:

- `typeLoader`: A singleton `LuytenTypeLoader` used to resolve Java types
- `metadataSystem`: A Procyon `MetadataSystem` that manages type metadata

Additionally, it contains important instance variables:

- `settings`: DecompilerSettings configured for the current session
- `decompilationOptions`: Configuration options for decompilation
- `state`: Encapsulates the current file state, including the JarFile and TypeLoader
- `hmap`: A set of currently open files

```mermaid
flowchart TD
    subgraph "Model Static Components"
        typeLoader["typeLoader: LuytenTypeLoader"]
        metadataSystem["metadataSystem: MetadataSystem"]
    end
    
    subgraph "Model Instance Components"
        settings["settings: DecompilerSettings"]
        decompilationOptions["decompilationOptions: DecompilationOptions"]
        state["state: State"]
        hmap["hmap: HashSet~OpenFile~"]
    end
    
    typeLoader --> metadataSystem
    metadataSystem --> Decompilation
    settings --> decompilationOptions
    decompilationOptions --> Decompilation
    
    subgraph "Decompilation"
        loadFile --> loadTree
        loadTree --> openEntryByTreePath
        openEntryByTreePath --> extractClassToTextPane
        openEntryByTreePath --> extractSimpleFileEntryToTextPane
    end
    
    state --> loadTree
    hmap --> extractClassToTextPane
```

Sources: [src/us/deathmarine/luyten/Model.java:76-94]()

### UI Components

The `Model` class integrates several UI components:

- `tree`: A JTree displaying the file hierarchy
- `house`: A JTabbedPane containing open file tabs
- Progress indicators (`bar` and `label`) to show decompilation status

These UI components are initialized in the constructor and arranged in a JSplitPane layout.

Sources: [src/us/deathmarine/luyten/Model.java:119-178]()

## Decompilation Process

The decompilation process is a multi-stage workflow that transforms Java bytecode into readable source code.

### Decompilation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant Model
    participant FileSystem
    participant Procyon as "Procyon Decompiler"
    participant OpenFile
    
    User->>MainWindow: Select file to open
    MainWindow->>Model: loadFile(file)
    Model->>FileSystem: Read file
    Model->>Model: loadTree()
    Note over Model: Builds tree structure from file
    User->>Model: Select class in tree
    Model->>Model: openEntryByTreePath()
    
    alt Class File
        Model->>Procyon: lookup type
        Procyon->>Model: Return TypeReference
        Model->>Model: extractClassToTextPane()
        Model->>OpenFile: create with type
        OpenFile->>Procyon: decompile()
        Procyon->>OpenFile: Return decompiled code
    else Non-Class File
        Model->>FileSystem: Read file content
        Model->>Model: extractSimpleFileEntryToTextPane()
        Model->>OpenFile: create with content
    end
    
    Model->>MainWindow: addOrSwitchToTab(openFile)
    MainWindow->>User: Display decompiled code
```

Sources: [src/us/deathmarine/luyten/Model.java:313-495]()

### Key Decompilation Methods

The following methods form the core of the decompilation process:

1. **openEntryByTreePath** - Entry point for decompilation when a user selects a file in the tree
   - Determines file type (class, jar entry, etc.)
   - Calls appropriate extraction method

2. **extractClassToTextPane** - Handles decompilation of class files
   - Resolves the type using Procyon's MetadataSystem
   - Creates or reuses an OpenFile instance
   - Initiates the decompilation process
   - Adds the result to the tabbed pane

3. **extractSimpleFileEntryToTextPane** - Handles non-class files
   - Reads the file content
   - Determines if it's text or binary
   - Creates an OpenFile to display content

Sources: [src/us/deathmarine/luyten/Model.java:314-495]()

## File Loading Process

### Loading JAR/ZIP Files

When a JAR or ZIP file is loaded, the `Model` class performs these steps:

1. Clears any previously loaded file
2. Creates a JarFile instance
3. Creates a JarTypeLoader for class resolution
4. Builds a tree structure from the JAR entries
5. Maintains the file state for further operations

```mermaid
flowchart TD
    loadFile["loadFile(File file)"] --> closeFile["closeFile()"]
    closeFile --> loadTree["loadTree()"]
    loadTree --> createJarFile["Create JarFile"]
    createJarFile --> createJarTypeLoader["Create JarTypeLoader"]
    createJarTypeLoader --> registerTypeLoader["Register with typeLoader"]
    registerTypeLoader --> createState["Create State object"]
    createState --> buildTree["Build tree structure"]
    buildTree --> completeLoad["Complete loading"]
    
    subgraph "JAR Entry Processing"
        buildTree --> filterEntries["Filter entries"]
        filterEntries --> buildTreeFromMass["buildTreeFromMass()"]
        buildTreeFromMass -->|Package explorer style| buildFlatTreeFromMass["buildFlatTreeFromMass()"]
        buildTreeFromMass -->|Directory style| buildDirectoryTreeFromMass["buildDirectoryTreeFromMass()"]
    end
```

Sources: [src/us/deathmarine/luyten/Model.java:673-763](), [src/us/deathmarine/luyten/Model.java:765-893]()

### File State Management

The `Model` class manages the state of loaded files through an internal `State` class, which keeps track of:

- The loaded file
- A JarFile instance for JAR/ZIP files
- A type loader specific to the current file
- A unique key for identification

When a file is closed, the state is properly disposed of, ensuring resources are released.

Sources: [src/us/deathmarine/luyten/Model.java:561-589](), [src/us/deathmarine/luyten/Model.java:895-916]()

## Type Resolution and Decompilation

The actual decompilation process relies heavily on Procyon, with the `Model` class acting as the integration layer.

### Type Resolution Process

1. The `LuytenTypeLoader` (static field) maintains a collection of type loaders
2. For JAR files, a `JarTypeLoader` is added to this collection
3. The `MetadataSystem` uses the type loader to look up types by name
4. When a type is found, it's resolved to a `TypeDefinition`
5. The `TypeDefinition` is passed to Procyon for decompilation

The actual decompilation is delegated to an `OpenFile` instance, which:

1. Receives the type definition and decompilation settings
2. Uses Procyon's decompiler to generate source code
3. Displays the result in a syntax-highlighted text area

Sources: [src/us/deathmarine/luyten/Model.java:393-436]()

## Navigation System

The `Model` class implements a navigation system that allows jumping between related classes.

### Navigation Flow

```mermaid
flowchart LR
    OpenFile -->|"Click on reference"| NavigationLink["Navigation Link\n(format: type|destination|line)"]
    NavigationLink --> Model["Model.navigateTo()"]
    Model --> LookupType["metadataSystem.lookupType()"]
    LookupType --> ResolveType["type.resolve()"]
    ResolveType --> ExtractClass["extractClassToTextPane()\nwith navigation link"]
    ExtractClass --> OpenNewTab["Open in new tab or\nswitch to existing tab"]
```

The navigation mechanism works by:

1. Capturing a navigation link string in the format `type|destination|line`
2. Looking up the destination type using the MetadataSystem
3. Decompiling the type and displaying it in a tab
4. Optionally positioning the cursor at the specified line

Sources: [src/us/deathmarine/luyten/Model.java:1007-1040]()

## Integration with File Saving

While the `Model` class handles decompilation for display, the `FileSaver` class implements similar functionality for saving decompiled code to disk.

The FileSaver uses the same core Procyon integration to:
- Save individual decompiled classes
- Save all decompiled classes from a JAR
- Preserve non-class files during save operations

Sources: [src/us/deathmarine/luyten/FileSaver.java:42-334]()

## Relationship to Other Subsystems

The Model and Decompilation Core interacts with several other subsystems:

| Subsystem | Interaction |
|-----------|-------------|
| Main Entry Point | Receives the initial file to load |
| Main Window | Provides UI components (progress bar, label) |
| Configuration | Receives decompiler settings |
| User Interface | Presents tree view and decompiled code tabs |
| File Handling | Processes files for decompilation |

The Model class functions as a bridge between the UI and the decompilation engine, translating user actions into decompilation requests and presenting the results.

Sources: [src/us/deathmarine/luyten/Model.java:71-1062]()

## Conclusion

The Model and Decompilation Core represents the central component of Luyten, responsible for loading Java bytecode, interfacing with the Procyon decompiler, and displaying the resulting source code. Its design allows for efficient handling of JAR files, class files, and other resources, providing a seamless decompilation experience through the user interface.

---

# Page: File Handling

# File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/DirPreferences.java](src/us/deathmarine/luyten/DirPreferences.java)
- [src/us/deathmarine/luyten/FileDialog.java](src/us/deathmarine/luyten/FileDialog.java)
- [src/us/deathmarine/luyten/FileSaver.java](src/us/deathmarine/luyten/FileSaver.java)
- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



## 1. Purpose and Scope

This document details Luyten's file handling subsystem, which manages all operations related to opening, displaying, and saving files including Java class files, JAR archives, and other supported file types. The file handling subsystem provides file selection dialogs, manages file content display with syntax highlighting, and handles the saving of decompiled files.

For information about the actual decompilation process, see [Model and Decompilation Core](#3.3).

## 2. File Handling Architecture

The file handling subsystem consists of four main components that work together to provide a complete file handling experience:

```mermaid
classDiagram
    direction LR
    class FileDialog {
        -JFileChooser fcOpen
        -JFileChooser fcSave
        -JFileChooser fcSaveAll
        +doOpenDialog() File
        +doSaveDialog() File
        +doSaveAllDialog() File
    }

    class OpenFile {
        -RSyntaxTextArea textArea
        -RTextScrollPane scrollPane
        -String name
        -String path
        +setContent(String)
        +decompile()
    }

    class FileSaver {
        -JProgressBar bar
        -JLabel label
        -boolean cancel
        -boolean extracting
        +saveText(String, File)
        +saveAllDecompiled(File, File)
    }

    class DirPreferences {
        -LuytenPreferences luytenPrefs
        +retrieveOpenDialogDir(JFileChooser)
        +saveOpenDialogDir(JFileChooser)
        +retrieveSaveDialogDir(JFileChooser)
        +saveSaveDialogDir(JFileChooser)
    }

    FileDialog --> DirPreferences : uses
    OpenFile --> JFontChooser : uses
    FileSaver --> LuytenTypeLoader : uses
```

Sources: [src/us/deathmarine/luyten/FileDialog.java:1-135](), [src/us/deathmarine/luyten/OpenFile.java:1-844](), [src/us/deathmarine/luyten/FileSaver.java:1-334](), [src/us/deathmarine/luyten/DirPreferences.java:1-62]()

## 3. File Dialog System

The `FileDialog` class manages the file selection dialogs for opening and saving files:

```mermaid
flowchart TB
    subgraph "FileDialog System"
        direction TB
        FileDialog["FileDialog Class"]
        OpenDialog["fcOpen JFileChooser"]
        SaveDialog["fcSave JFileChooser"]
        SaveAllDialog["fcSaveAll JFileChooser"]
        
        FileDialog -->|creates| OpenDialog
        FileDialog -->|creates| SaveDialog
        FileDialog -->|creates| SaveAllDialog
        
        DirPrefs["DirPreferences Class"]
        LuytenPrefs["LuytenPreferences"]
        
        FileDialog -->|uses| DirPrefs
        DirPrefs -->|stores in| LuytenPrefs
        
        OpenDialog -->|"*.jar, *.zip, *.class"| FileFilters1["File Filters"]
        SaveDialog -->|"*.txt, *.java"| FileFilters2["File Filters"]
        SaveAllDialog -->|"*.jar, *.zip"| FileFilters3["File Filters"]
    end
```

The `FileDialog` class provides three main methods for file operations:

1. `doOpenDialog()` - Shows a dialog for opening JAR, ZIP, or CLASS files
2. `doSaveDialog()` - Shows a dialog for saving individual decompiled files
3. `doSaveAllDialog()` - Shows a dialog for saving entire decompiled JARs or ZIPs

Each file chooser is initialized with appropriate file filters and maintains directory preferences between sessions.

Sources: [src/us/deathmarine/luyten/FileDialog.java:11-113](), [src/us/deathmarine/luyten/DirPreferences.java:6-62]()

## 4. File Opening Process

When a user selects a file to open in Luyten, the following workflow is executed:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant FileDialog
    participant Model
    participant OpenFile
    
    User->>MainWindow: Select File > Open
    MainWindow->>FileDialog: doOpenDialog()
    FileDialog->>User: Show file selection dialog
    User->>FileDialog: Select file
    FileDialog->>MainWindow: Return selected File
    MainWindow->>Model: loadFile(File)
    Model->>Model: Process file
    Model->>OpenFile: create
    OpenFile->>OpenFile: Initialize text area
    OpenFile->>OpenFile: Set syntax highlighting
    OpenFile->>MainWindow: Return OpenFile
    MainWindow->>MainWindow: Add to tabbed pane
    MainWindow->>User: Display decompiled content
```

The file opening process involves:

1. `FileDialog` displaying the appropriate file chooser
2. `Model` processing the selected file (either a JAR, ZIP, or CLASS file)
3. `OpenFile` being created to display the decompiled content with syntax highlighting
4. The `OpenFile` being added to the MainWindow's tabbed pane

Sources: [src/us/deathmarine/luyten/FileDialog.java:40-52](), [src/us/deathmarine/luyten/OpenFile.java:86-172]()

## 5. File Display Component

### 5.1 OpenFile Structure

The `OpenFile` class is responsible for displaying file content with appropriate formatting and syntax highlighting:

```mermaid
classDiagram
    direction TB
    class OpenFile {
        -RTextScrollPane scrollPane
        -RSyntaxTextArea textArea
        -String name
        -String path
        -boolean isContentValid
        -TreeMap<Selection, String> selectionToUniqueStrTreeMap
        -DecompilerSettings settings
        -TypeDefinition type
        +setContent(String)
        +decompile()
        +setDecompilerReferences()
        +getType()
        +setType()
        +close()
    }
    
    class RSyntaxTextArea {
        +setSyntaxEditingStyle()
        +setHyperlinksEnabled()
        +setCodeFoldingEnabled()
    }
    
    class RTextScrollPane {
        +setIconRowHeaderEnabled()
    }
    
    OpenFile *-- RSyntaxTextArea : contains
    OpenFile *-- RTextScrollPane : contains
    OpenFile --> JFontChooser : uses for\nfont selection
    OpenFile --> DecompilerLinkProvider : uses for\ncode navigation
```

The `OpenFile` class provides:

1. Display of decompiled source code with syntax highlighting
2. Code navigation through hyperlinks
3. Font selection and zoom functionality
4. Preservation of scroll position when content changes

Sources: [src/us/deathmarine/luyten/OpenFile.java:49-457]()

### 5.2 Syntax Highlighting

`OpenFile` uses RSyntaxTextArea to provide syntax highlighting based on file extension. The class automatically detects file types and sets the appropriate syntax style:

```
Java (.java, .class) → SYNTAX_STYLE_JAVA
XML (.xml, .rss, etc.) → SYNTAX_STYLE_XML
C (.h, .c) → SYNTAX_STYLE_C
C++ (.cpp) → SYNTAX_STYLE_CPLUSPLUS
...and many others
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:103-147]()

### 5.3 Font and Display Customization

`OpenFile` provides font customization through a popup menu. Users can select font family, style, and size using the `JFontChooser` component. The class also supports Ctrl+Wheel zoom functionality for text size adjustment.

Sources: [src/us/deathmarine/luyten/OpenFile.java:154-172](), [src/us/deathmarine/luyten/OpenFile.java:225-402](), [src/us/deathmarine/luyten/JFontChooser.java:51-771]()

### 5.4 Code Navigation

`OpenFile` implements code navigation through hyperlinks, allowing users to:

1. Navigate to method definitions and references within the same file
2. Navigate to external types in other files
3. Show navigation information when hovering over links with Ctrl key pressed

Sources: [src/us/deathmarine/luyten/OpenFile.java:195-222](), [src/us/deathmarine/luyten/OpenFile.java:405-456]()

## 6. File Saving System

The `FileSaver` class handles saving decompiled content to files:

```mermaid
flowchart TD
    subgraph "FileSaver System"
        direction TB
        FileSaver["FileSaver Class"]
        SaveText["saveText(String, File)"]
        SaveAll["saveAllDecompiled(File, File)"]
        
        FileSaver -->|"Single File\nSaving"| SaveText
        FileSaver -->|"Multiple File\nSaving"| SaveAll
        
        SaveAll -->|JAR/ZIP| SaveJar["doSaveJarDecompiled()"]
        SaveAll -->|CLASS| SaveClass["doSaveClassDecompiled()"]
        SaveAll -->|Other| SaveUnknown["doSaveUnknownFile()"]
        
        SaveJar -->|"For each\nentry"| ProcessEntry["Process JAR Entry"]
        ProcessEntry -->|"Class File"| Decompile["Decompile to Java"]
        ProcessEntry -->|"Other File"| Copy["Copy File"]
        
        SaveClass -->|"Single Class"| DecompileClass["Decompile Class to Java"]
    end
    
    UI["User Interface"] -->|"Progress\nUpdates"| ProgressBar["JProgressBar"]
    UI -->|"Status\nUpdates"| StatusLabel["JLabel"]
    FileSaver -->|"Updates"| ProgressBar
    FileSaver -->|"Updates"| StatusLabel
```

The `FileSaver` class provides two main methods:

1. `saveText(String text, File file)` - Saves a single text file (e.g., a decompiled class)
2. `saveAllDecompiled(File inFile, File outFile)` - Handles bulk operations:
   - For JAR/ZIP files: Decompiles all classes and preserves resources
   - For CLASS files: Decompiles the single class
   - For other files: Performs a direct copy

All save operations are executed in background threads to prevent UI freezing, with progress and status updates shown through a progress bar and status label.

Sources: [src/us/deathmarine/luyten/FileSaver.java:45-134]()

### 6.1 Saving JAR Files

When saving a decompiled JAR file, `FileSaver` performs these steps:

1. Creates a new JAR file at the destination
2. Lists all entries in the source JAR
3. For each class file:
   - Decompiles it using Procyon
   - Writes the Java source to the destination JAR
4. For non-class files:
   - Copies them directly to the destination JAR
5. Updates the progress bar and status label throughout the process

Sources: [src/us/deathmarine/luyten/FileSaver.java:136-232]()

### 6.2 Saving Individual Files

When saving an individual decompiled file, `FileSaver` performs these steps:

1. Determines if Unicode output is enabled
2. Creates appropriate output streams
3. Writes the decompiled content to the file
4. Updates the status label with completion information

Sources: [src/us/deathmarine/luyten/FileSaver.java:72-97]()

## 7. Directory Preferences Management

The `DirPreferences` class maintains directory preferences between sessions:

```mermaid
classDiagram
    direction TB
    class DirPreferences {
        -LuytenPreferences luytenPrefs
        +retrieveOpenDialogDir(JFileChooser)
        +saveOpenDialogDir(JFileChooser)
        +retrieveSaveDialogDir(JFileChooser)
        +saveSaveDialogDir(JFileChooser)
    }
    
    class LuytenPreferences {
        +getFileOpenCurrentDirectory() String
        +setFileOpenCurrentDirectory(String)
        +getFileSaveCurrentDirectory() String
        +setFileSaveCurrentDirectory(String)
    }
    
    class ConfigSaver {
        +getLuytenPreferences() LuytenPreferences
    }
    
    DirPreferences --> LuytenPreferences : uses
    FileDialog --> DirPreferences : uses
    ConfigSaver --> LuytenPreferences : provides
```

The directory preferences system:

1. Remembers the last directory used for file open operations
2. Remembers the last directory used for file save operations
3. Persists these preferences between application sessions
4. Restores the appropriate directory when file choosers are displayed

Sources: [src/us/deathmarine/luyten/DirPreferences.java:6-62](), [src/us/deathmarine/luyten/FileDialog.java:22-23](), [src/us/deathmarine/luyten/FileDialog.java:43-47](), [src/us/deathmarine/luyten/FileDialog.java:58-62](), [src/us/deathmarine/luyten/FileDialog.java:73-77]()

## 8. Integration with Decompilation System

The file handling system integrates with the decompilation system as follows:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant OpenFile
    participant Model
    participant Procyon as "Procyon Decompiler"
    
    User->>MainWindow: Open file
    MainWindow->>Model: loadFile(File)
    Model->>Procyon: Create MetadataSystem
    Model->>Procyon: Load TypeDefinition
    Model->>OpenFile: create(name, path)
    OpenFile->>MainWindow: Added to UI
    MainWindow->>OpenFile: setDecompilerReferences()
    MainWindow->>OpenFile: setType()
    MainWindow->>OpenFile: decompile()
    OpenFile->>Procyon: Request decompilation
    Procyon->>OpenFile: Return decompiled code
    OpenFile->>OpenFile: setContent()
    OpenFile->>User: Display to user
    
    User->>MainWindow: Save file
    MainWindow->>FileSaver: saveText() or saveAllDecompiled()
    FileSaver->>FileSaver: Clone settings
    FileSaver->>Procyon: Decompile (if needed)
    FileSaver->>File: Write content
    FileSaver->>User: Update progress/status
```

When files are opened or saved, the file handling subsystem coordinates with the decompilation core to ensure that:

1. The appropriate decompiler settings are used
2. Type metadata is properly loaded and processed
3. Decompiled content is correctly displayed and saved
4. User interface elements reflect the current state of operations

Sources: [src/us/deathmarine/luyten/OpenFile.java:462-485](), [src/us/deathmarine/luyten/FileSaver.java:72-97](), [src/us/deathmarine/luyten/FileSaver.java:136-263]()

## 9. Text File Support

In addition to handling compiled Java files (CLASS and JAR), Luyten also supports viewing and syntax highlighting of various text file formats:

```mermaid
flowchart LR
    subgraph "Text File Support"
        direction TB
        TextFile["Text File Recognition"]
        
        TextFile -->|"Check Extension"| Extensions["WELL_KNOWN_TEXT_FILE_EXTENSIONS"]
        
        Extensions --> Java["Java (.java)"]
        Extensions --> XML["XML (.xml, .rss)"]
        Extensions --> HTML["HTML (.html, .htm)"]
        Extensions --> CSS["CSS (.css)"]
        Extensions --> JS["JavaScript (.js)"]
        Extensions --> JSON["JSON (.json)"]
        Extensions --> Other["Many Others..."]
        
        Java -->|"SYNTAX_STYLE_JAVA"| Highlight["Syntax Highlighting"]
        XML -->|"SYNTAX_STYLE_XML"| Highlight
        HTML -->|"SYNTAX_STYLE_HTML"| Highlight
        CSS -->|"SYNTAX_STYLE_CSS"| Highlight
        JS -->|"SYNTAX_STYLE_JAVASCRIPT"| Highlight
        JSON -->|"SYNTAX_STYLE_JSON"| Highlight
        Other -->|"Appropriate Style"| Highlight
    end
```

Luyten maintains a list of recognized text file extensions and applies the appropriate syntax highlighting style when such files are opened.

Sources: [src/us/deathmarine/luyten/OpenFile.java:51-54](), [src/us/deathmarine/luyten/OpenFile.java:103-147]()

## 10. Summary

The File Handling subsystem in Luyten provides a comprehensive solution for:

1. Opening Java class files, JAR archives, and text files
2. Displaying decompiled source code with syntax highlighting
3. Navigating through code via hyperlinks
4. Customizing display fonts and text size
5. Saving individual files and bulk-decompiling JAR archives
6. Persisting user directory preferences

This subsystem works closely with the Decompilation Core to process Java bytecode and present readable source code to the user, while maintaining a responsive user interface through background processing for long-running operations.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/resources/Luyten.png](src/resources/Luyten.png)
- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/MainMenuBar.java](src/us/deathmarine/luyten/MainMenuBar.java)
- [src/us/deathmarine/luyten/MainWindow.java](src/us/deathmarine/luyten/MainWindow.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



## Purpose and Scope

This document provides a detailed overview of the Luyten decompiler's user interface components and their interactions. It covers the main application window, menu system, file display mechanisms, search functionality, and dialog boxes. For information about the decompilation process itself, see [Decompilation](#5), and for details about configuration settings, see [Configuration](#7).

## UI Architecture Overview

The Luyten decompiler features a modern Java Swing interface with a multi-document interface (MDI) design, allowing users to view multiple decompiled files simultaneously through a tabbed interface.

```mermaid
flowchart TD
    User(("User"))
    
    subgraph "Luyten UI"
        MW["MainWindow"]
        MMB["MainMenuBar"]
        JTP["JTabbedPane"]
        OpenFiles["OpenFile instances"]
        Dialogs["Dialog Boxes"]
        
        MW --> MMB
        MW --> JTP
        JTP --> OpenFiles
        MW --> Dialogs
    end
    
    User -- "Interacts with" --> MW
    
    subgraph "External Components"
        RSyntaxTextArea["RSyntaxTextArea"]
        DecompilerCore["Decompiler Core"]
    end
    
    OpenFiles -- "Uses" --> RSyntaxTextArea
    MW -- "Calls" --> DecompilerCore
```

The UI is built around several key components:
- `MainWindow`: The primary container and entry point for user interaction
- `MainMenuBar`: Provides access to all application functions
- `OpenFile`: Handles the display of decompiled code with syntax highlighting
- Various dialog boxes for specific functions (find, font selection, etc.)

Sources: [src/us/deathmarine/luyten/MainWindow.java:30-135](), [src/us/deathmarine/luyten/MainMenuBar.java:45-77]()

## Main Window

The `MainWindow` class serves as the application's primary container, managing the overall layout and coordination between components.

```mermaid
classDiagram
    class MainWindow {
        -JProgressBar bar
        -JLabel label
        -FindBox findBox
        -FindAllBox findAllBox
        -ConfigSaver configSaver
        -JTabbedPane jarsTabbedPane
        -Map~String, Model~ jarModels
        -MainMenuBar mainMenuBar
        +onOpenFileMenu()
        +loadNewFile(File)
        +onCloseFileMenu()
        +onSaveAsMenu()
        +onSaveAllMenu()
        +onFindMenu()
        +onFindAllMenu()
    }
```

Key features of the main window include:
- A tabbed interface (`jarsTabbedPane`) that allows multiple files to be open simultaneously
- Status bar with progress indicator for long-running operations
- Support for drag-and-drop file opening
- Management of file loading, closing, and saving operations

The main window initializes with either a default empty tab or a file specified from the command line. When a JAR or class file is loaded, a new tab is created to display its content.

Sources: [src/us/deathmarine/luyten/MainWindow.java:49-142](), [src/us/deathmarine/luyten/MainWindow.java:160-194]()

## Menu System

The menu system is implemented through the `MainMenuBar` class, providing access to all application functionality through a hierarchical menu structure.

```mermaid
flowchart TD
    subgraph "MainMenuBar"
        direction LR
        FileMenu["File Menu"]
        EditMenu["Edit Menu"]
        ThemesMenu["Themes Menu"]
        OperationMenu["Operation Menu"]
        SettingsMenu["Settings Menu"]
        HelpMenu["Help Menu"]
    end
    
    FileMenu --> Open["Open File"]
    FileMenu --> Close["Close File"]
    FileMenu --> Save["Save As..."]
    FileMenu --> SaveAll["Save All..."]
    FileMenu --> Recent["Recent Files"]
    FileMenu --> Exit["Exit"]
    
    EditMenu --> Cut["Cut"]
    EditMenu --> Copy["Copy"]
    EditMenu --> Paste["Paste"]
    EditMenu --> SelectAll["Select All"]
    EditMenu --> Find["Find..."]
    EditMenu --> FindNext["Find Next"]
    EditMenu --> FindPrev["Find Previous"]
    EditMenu --> FindAll["Find All"]
    
    ThemesMenu --> Default["Default Theme"]
    ThemesMenu --> DefaultAlt["Default-Alt Theme"]
    ThemesMenu --> Dark["Dark Theme"]
    ThemesMenu --> Eclipse["Eclipse Theme"]
    ThemesMenu --> VS["Visual Studio Theme"]
    ThemesMenu --> IntelliJ["IntelliJ Theme"]
    
    OperationMenu --> PackageExplorer["Package Explorer Style"]
    OperationMenu --> FilterInner["Filter Out Inner Class Entries"]
    OperationMenu --> SingleClick["Single Click Open"]
    OperationMenu --> ExitByEsc["Exit By Esc"]
    
    SettingsMenu --> DecompilerOptions["Decompiler Options"]
    SettingsMenu --> Languages["Output Languages"]
    
    HelpMenu --> Legal["Legal"]
    HelpMenu --> Debug["Debug"]
    HelpMenu --> About["About"]
```

The menu system is constructed lazily in a background thread to improve application startup time. Each menu provides a specific category of functionality:

1. **File Menu**: File operations (open, close, save)
2. **Edit Menu**: Text editing and search functions
3. **Themes Menu**: UI theme selection
4. **Operation Menu**: Tree view and UI behavior settings
5. **Settings Menu**: Decompiler configuration options
6. **Help Menu**: Information and documentation

The menus are highly configurable, with options that can be enabled or disabled based on the current application state and user preferences.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:74-141](), [src/us/deathmarine/luyten/MainMenuBar.java:179-262](), [src/us/deathmarine/luyten/MainMenuBar.java:345-376]()

## File Display

The `OpenFile` class is responsible for displaying decompiled code with syntax highlighting and navigation capabilities.

```mermaid
classDiagram
    class OpenFile {
        -RSyntaxTextArea textArea
        -RTextScrollPane scrollPane
        -String name
        -String path
        -LinkProvider linkProvider
        -TreeMap selectionToUniqueStrTreeMap
        -Map isNavigableCache
        -Map readableLinksCache
        +setContent(String)
        +decompile()
        +enableLinks()
        +onNavigationClicked(String)
    }
```

Key features of the file display include:

1. **Syntax Highlighting**: Uses `RSyntaxTextArea` to provide syntax highlighting for various file types, not just Java code
2. **Navigation Links**: Enables clicking on identifiers to navigate to their definitions
3. **Font Customization**: Allows changing the font and size through a context menu
4. **Multiple File Type Support**: Can display and highlight syntax for various file types including Java, XML, HTML, CSS, JavaScript, etc.
5. **Scrolling with Position Memory**: Remembers scroll position when switching between files

The class implements sophisticated hyperlinking functionality that allows users to navigate through code by Ctrl+clicking on identifiers. It maintains caches of navigation links for performance and provides visual feedback when hovering over navigable elements.

Sources: [src/us/deathmarine/luyten/OpenFile.java:49-150](), [src/us/deathmarine/luyten/OpenFile.java:195-223]()

## Font Selection

Luyten provides a dedicated font chooser dialog to customize the text display.

```mermaid
flowchart TD
    JFontChooser["JFontChooser"]
    FamilyPanel["Font Family Panel"]
    StylePanel["Font Style Panel"]
    SizePanel["Font Size Panel"]
    SamplePanel["Sample Panel"]
    
    JFontChooser --> FamilyPanel
    JFontChooser --> StylePanel
    JFontChooser --> SizePanel
    JFontChooser --> SamplePanel
    
    FamilyPanel --> FamilyList["JList of Font Families"]
    StylePanel --> StyleList["JList of Styles\n(Plain, Bold, Italic, BoldItalic)"]
    SizePanel --> SizeList["JList of Font Sizes"]
    SamplePanel --> SampleText["Sample Text Display"]
```

The `JFontChooser` provides an intuitive interface for selecting fonts:
- Font family selection from all system-installed fonts
- Style selection (Plain, Bold, Italic, Bold+Italic)
- Size selection with common preset sizes
- Live preview of the selected font

This component is accessible through the context menu of the code display area, allowing users to customize the reading experience to their preferences.

Sources: [src/us/deathmarine/luyten/JFontChooser.java:51-771](), [src/us/deathmarine/luyten/OpenFile.java:156-170]()

## Search Functionality

Luyten offers comprehensive search capabilities through dedicated dialog boxes.

```mermaid
flowchart TD
    MainWindow["MainWindow"] --> FindBox["FindBox"]
    MainWindow --> FindAllBox["FindAllBox"]
    
    FindBox --> TextArea["Current RSyntaxTextArea"]
    FindAllBox --> AllModels["All Open Models"]
    
    FindBox -- "Find Next" --> NextMatch["Navigate to Next Match"]
    FindBox -- "Find Previous" --> PrevMatch["Navigate to Previous Match"]
    
    FindAllBox -- "Search Results" --> ResultsList["List of Matches"]
    ResultsList -- "Select Result" --> OpenMatch["Open File & Navigate to Match"]
```

The search functionality includes:

1. **Find in Current File**: Accessible through Edit menu or Ctrl+F keyboard shortcut
2. **Find Next/Previous**: Navigate through matches with F3/Shift+F3
3. **Find All**: Search across all open files with Ctrl+G

Both find dialogs are modal windows that automatically hide when the main window regains focus, providing a clean interface while maintaining search state.

Sources: [src/us/deathmarine/luyten/MainWindow.java:253-275](), [src/us/deathmarine/luyten/MainMenuBar.java:299-342]()

## UI Workflow

The typical workflow in Luyten follows a pattern of file opening, decompilation, navigation, and optionally saving the decompiled code.

```mermaid
sequenceDiagram
    actor User
    participant MainWindow
    participant FileDialog
    participant Model
    participant OpenFile
    
    User->>MainWindow: Open File (Menu/Drag-Drop)
    MainWindow->>FileDialog: doOpenDialog()
    FileDialog-->>MainWindow: selectedFile
    MainWindow->>Model: loadFile(selectedFile)
    Model->>Model: processFile()
    Model-->>MainWindow: updateTreeView()
    
    User->>MainWindow: Select class in tree
    MainWindow->>Model: navigateTo(className)
    Model->>OpenFile: setType(typeDefinition)
    Model->>OpenFile: decompile()
    OpenFile-->>MainWindow: Display decompiled code
    
    User->>OpenFile: Click on code reference
    OpenFile->>OpenFile: onNavigationClicked(reference)
    alt Internal navigation
        OpenFile->>OpenFile: doLocalNavigation()
    else External navigation
        OpenFile->>MainWindow: onNavigationRequest(reference)
        MainWindow->>Model: navigateTo(reference)
    end
    
    opt Save decompiled code
        User->>MainWindow: Save As (Menu)
        MainWindow->>FileDialog: doSaveDialog()
        FileDialog-->>MainWindow: targetFile
        MainWindow->>FileSaver: saveText(content, targetFile)
    end
```

This workflow illustrates how users interact with Luyten to open files, navigate through decompiled code, and save results when needed.

Sources: [src/us/deathmarine/luyten/MainWindow.java:152-158](), [src/us/deathmarine/luyten/MainWindow.java:201-214](), [src/us/deathmarine/luyten/OpenFile.java:677-756]()

## UI Component Hierarchy

The Luyten interface is organized in a hierarchical structure of Swing components:

```mermaid
flowchart TD
    subgraph "UI Component Hierarchy"
        direction TB
        MainWindow["MainWindow (JFrame)"] --> MainMenuBar["MainMenuBar (JMenuBar)"]
        MainWindow --> JarsTabbedPane["jarsTabbedPane (JTabbedPane)"]
        MainWindow --> StatusPanel["Status Panel (JSplitPane)"]
        
        JarsTabbedPane --> ModelTabs["Model Tabs"]
        
        ModelTabs --> TreeView["Tree View (JTree)"]
        ModelTabs --> ContentTabs["Content Tabs (JTabbedPane)"]
        
        ContentTabs --> OpenFiles["OpenFile instances"]
        
        OpenFiles --> RSyntaxTextArea["RSyntaxTextArea"]
        OpenFiles --> RTextScrollPane["RTextScrollPane"]
        
        StatusPanel --> StatusLabel["Status Label (JLabel)"]
        StatusPanel --> ProgressBar["Progress Bar (JProgressBar)"]
    end
```

This hierarchy shows how the UI components are nested within the application:
1. The `MainWindow` contains the menu bar, a tabbed pane for open files, and a status panel
2. Each tab in the jar tabbed pane contains a `Model` instance
3. Each `Model` has a tree view for navigation and a tabbed pane for content
4. Each content tab contains an `OpenFile` instance
5. Each `OpenFile` uses `RSyntaxTextArea` for code display

This structure enables the multi-document interface while maintaining a clean separation of concerns between components.

Sources: [src/us/deathmarine/luyten/MainWindow.java:66-115](), [src/us/deathmarine/luyten/OpenFile.java:86-172]()

## Keyboard Shortcuts

Luyten provides numerous keyboard shortcuts for efficient operation:

| Action | Shortcut (Windows/Linux) | Shortcut (macOS) |
|--------|--------------------------|------------------|
| Open File | Ctrl+O | ⌘+O |
| Close File | Ctrl+W | ⌘+W |
| Save As | Ctrl+E | ⌘+E |
| Save All | Ctrl+E | ⌘+E |
| Exit | Alt+F4 | ⌘+Q (handled by macOS) |
| Copy | Ctrl+C | ⌘+C |
| Select All | Ctrl+A | ⌘+A |
| Find | Ctrl+F | ⌘+F |
| Find Next | F3 | F3 |
| Find Previous | Shift+F3 | Shift+F3 |
| Find All | Ctrl+G | ⌘+G |
| Zoom In | Ctrl+Mouse Wheel Up | ⌘+Mouse Wheel Up |
| Zoom Out | Ctrl+Mouse Wheel Down | ⌘+Mouse Wheel Down |

These shortcuts provide convenient access to frequently used functions without requiring menu navigation.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:182-184](), [src/us/deathmarine/luyten/MainMenuBar.java:193-195](), [src/us/deathmarine/luyten/MainMenuBar.java:211-214](), [src/us/deathmarine/luyten/MainMenuBar.java:222-225](), [src/us/deathmarine/luyten/MainMenuBar.java:273-276](), [src/us/deathmarine/luyten/MainMenuBar.java:300-302](), [src/us/deathmarine/luyten/MainMenuBar.java:311-312](), [src/us/deathmarine/luyten/MainMenuBar.java:321-323](), [src/us/deathmarine/luyten/MainMenuBar.java:333-334](), [src/us/deathmarine/luyten/OpenFile.java:246-250]()

## Theme System

Luyten supports multiple UI themes that affect the appearance of the code display area:

```mermaid
flowchart LR
    ThemeXml["Theme XML Files"] --> ThemeAction["ThemeAction Class"]
    ThemeAction --> RSyntaxTheme["RSyntaxTextArea Theme"]
    RSyntaxTheme --> TextArea["Code Display"]
    
    ThemeXml -- "Selected via" --> MainMenuBar["Theme Menu"]
    MainMenuBar -- "Applies to" --> OpenFiles["All Open Files"]
```

The themes available include:
- Default
- Default-Alt
- Dark
- Eclipse
- Visual Studio
- IntelliJ

The theme system uses XML configuration files from RSyntaxTextArea to define syntax highlighting colors, background, and other visual elements. Themes can be selected through the Themes menu and are applied instantly to all open files.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:345-376](), [src/us/deathmarine/luyten/MainMenuBar.java:632-646](), [src/us/deathmarine/luyten/MainWindow.java:349-354]()

## Platform-Specific UI Features

Luyten provides special handling for different platforms to ensure a native look and feel:

- **macOS**: Uses Apple Java extensions for better integration with the macOS user interface guidelines
  - Menu bar appears at the top of the screen
  - No explicit Exit menu item (handled by macOS)
  - Support for macOS keyboard shortcuts

- **Windows/Linux**: Standard window management
  - Exit menu item included
  - Standard keyboard shortcuts

This platform-specific handling ensures that Luyten feels native on each operating system while maintaining consistent functionality.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:252-262]()

## Conclusion

The Luyten user interface provides a comprehensive set of features for decompiling and exploring Java bytecode. Its multi-document interface, syntax highlighting, navigation capabilities, and customization options make it a powerful tool for developers working with compiled Java code. The clean separation of UI components and logical organization of menus ensure that all functionality is readily accessible, while keyboard shortcuts provide efficient operation for experienced users.

---

# Page: Menu System

# Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/MainMenuBar.java](src/us/deathmarine/luyten/MainMenuBar.java)

</details>



The Menu System in Luyten provides the primary user interface for accessing the application's features and configuring its behavior. This page documents the menu structure, its components, and how they interact with the rest of the application.

For information about the file display implementation, see [File Display](#4.2). For information about search functionality accessible from the menus, see [Search Functionality](#4.3).

## Overview

The Luyten menu system is implemented as a standard Java Swing menu bar that offers access to all application functionality through logically organized menu categories. The implementation prioritizes asynchronous loading to ensure responsive application startup.

```mermaid
graph TD
    MainMenuBar["MainMenuBar"] -->|"contains"| FileMenu["File Menu"]
    MainMenuBar -->|"contains"| EditMenu["Edit Menu"]
    MainMenuBar -->|"contains"| ThemesMenu["Themes Menu"]
    MainMenuBar -->|"contains"| OperationMenu["Operation Menu"]
    MainMenuBar -->|"contains"| SettingsMenu["Settings Menu"]
    MainMenuBar -->|"contains"| HelpMenu["Help Menu"]
    
    MainMenuBar -->|"updates"| ConfigSaver["ConfigSaver"]
    MainMenuBar -->|"notifies"| MainWindow["MainWindow"]
    
    ConfigSaver -->|"stores"| DecompilerSettings["DecompilerSettings"]
    ConfigSaver -->|"stores"| LuytenPreferences["LuytenPreferences"]
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:42-677]()

## Menu Structure

The `MainMenuBar` class creates six main menus, each with specific responsibilities:

1. **File Menu**: File operations such as open, close, save
2. **Edit Menu**: Text editing operations and search functionality
3. **Themes Menu**: Visual theme selection
4. **Operation Menu**: Tree view and UI behavior settings
5. **Settings Menu**: Decompiler configuration options
6. **Help Menu**: About information, legal notices, and debug options

### Menu Initialization

The menu bar initializes menu placeholders on construction and then populates the actual menu content asynchronously to ensure responsive application startup.

```mermaid
sequenceDiagram
    participant MW as "MainWindow"
    participant MMB as "MainMenuBar"
    participant CS as "ConfigSaver"
    
    MW->>MMB: "new MainMenuBar(mainWindow)"
    MMB->>CS: "getLoadedInstance()"
    CS-->>MMB: "return instance"
    MMB->>CS: "getDecompilerSettings()"
    CS-->>MMB: "return settings"
    MMB->>CS: "getLuytenPreferences()"
    CS-->>MMB: "return preferences"
    
    Note over MMB: Create menu placeholders
    
    MMB->>MMB: "Start async thread"
    Note over MMB: "buildFileMenu()"
    Note over MMB: "buildEditMenu()"
    Note over MMB: "buildThemesMenu()"
    Note over MMB: "buildOperationMenu()"
    Note over MMB: "buildSettingsMenu()"
    Note over MMB: "buildHelpMenu()"
    Note over MMB: "updateRecentFiles()"
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:74-141]()

## File Menu

The File menu handles core file operations including opening, closing, and saving files. It also maintains a list of recently opened files.

### Menu Items

- **Open File...**: Opens a file selection dialog
- **Close File**: Closes the currently active file
- **Save As...**: Saves the currently displayed content
- **Save All...**: Saves all opened files
- **Recent Files**: Submenu with dynamically updated list of recently opened files
- **Clear Recent Files**: Removes all entries from the recent files list
- **Exit**: Closes the application (not displayed on macOS)

### Recent Files Management

The menu system tracks recently opened files through the `RecentFiles` class and updates the menu dynamically when files are opened or closed.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:143-262]()

## Edit Menu

The Edit menu provides standard text editing functions and search capabilities.

### Menu Items

- **Cut**: Standard cut operation (disabled by default)
- **Copy**: Standard copy operation
- **Paste**: Standard paste operation (disabled by default)
- **Select All**: Selects all text in the current view
- **Find...**: Opens the search dialog
- **Find Next**: Continues search in forward direction
- **Find Previous**: Continues search in backward direction
- **Find All**: Searches for all occurrences

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:265-342]()

## Themes Menu

The Themes menu allows users to change the visual appearance of the code editor.

### Available Themes

- **Default**: Standard theme
- **Default-Alt**: Alternative standard theme
- **Dark**: Dark theme for low-light environments
- **Eclipse**: Theme matching Eclipse IDE style
- **Visual Studio**: Theme matching Visual Studio style
- **IntelliJ**: Theme matching IntelliJ IDEA style

Theme selection is implemented using radio button menu items within a button group to ensure only one theme is active at a time.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:345-376]()

## Operation Menu

The Operation menu controls user interface behavior settings.

### Menu Items

- **Package Explorer Style**: Toggles between package view and flat file list
- **Filter Out Inner Class Entries**: Hides inner classes from the file tree
- **Single Click Open**: Enables opening files with a single click instead of double-click
- **Exit By Esc**: Enables application exit using the Escape key

These settings are persisted across application restarts using the `LuytenPreferences` system.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:379-422]()

## Settings Menu

The Settings menu provides configuration options for the decompiler engine.

```mermaid
graph TD
    SettingsMenu["Settings Menu"] --> DecompilerOptions["Decompiler Options"]
    SettingsMenu --> LanguageSelection["Language Selection"]
    SettingsMenu --> DebugOptions["Debug Options"]
    
    DecompilerOptions --> FlattenSwitchBlocks["Flatten Switch Blocks"]
    DecompilerOptions --> ForceExplicitImports["Force Explicit Imports"]
    DecompilerOptions --> ForceExplicitTypes["Force Explicit Types"]
    DecompilerOptions --> ShowSyntheticMembers["Show Synthetic Members"]
    DecompilerOptions --> ExcludeNestedTypes["Exclude Nested Types"]
    DecompilerOptions --> RetainRedundantCasts["Retain Redundant Casts"]
    DecompilerOptions --> UnicodeReplacement["Enable Unicode Replacement"]
    DecompilerOptions --> DebugLineNumbers["Show Debug Line Numbers"]
    
    LanguageSelection --> Java["Java"]
    LanguageSelection --> Bytecode["Bytecode"]
    LanguageSelection --> BytecodeAST["Bytecode AST"]
    LanguageSelection --> DebugLanguages["Debug Languages"]
    
    DebugOptions --> IncludeErrorDiagnostics["Include Error Diagnostics"]
    DebugOptions --> BytecodeLineNumbers["Show Line Numbers In Bytecode"]
```

When a setting is changed, the menu populates the `DecompilerSettings` object with the new values and notifies the main window to refresh the current view.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:424-629]()

## Help Menu

The Help menu provides access to information about the application and debugging tools.

### Menu Items

- **Legal**: Displays legal information
- **Debug**
  - **List JVM Classes**: Diagnostic function to list loaded Java classes
- **About**: Displays version information and credits

The About dialog includes links to the project repository, as well as information about the libraries used by Luyten.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:528-588]()

## Menu Action Handling

Menu actions follow a consistent pattern where each menu item has an associated `ActionListener` that either performs direct actions or delegates to methods in the `MainWindow` class.

```mermaid
sequenceDiagram
    participant User
    participant MenuItem as "Menu Item"
    participant ActionListener
    participant MainMenuBar
    participant MainWindow
    
    User->>MenuItem: "click"
    MenuItem->>ActionListener: "actionPerformed(event)"
    
    alt Direct Action
        ActionListener->>MainMenuBar: "update internal state"
    else Delegated Action
        ActionListener->>MainWindow: "call appropriate method"
        MainWindow->>MainWindow: "perform requested operation"
    end
    
    alt Settings Changed
        MainMenuBar->>MainMenuBar: "populateSettingsFromSettingsMenu()"
        MainMenuBar->>MainWindow: "onSettingsChanged()"
        MainWindow->>MainWindow: "refresh display"
    end
```

For settings that affect the decompiler, changes are synchronized to prevent conflicts during active decompilation operations.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:591-629]()

## Integration with Configuration System

The menu system interacts closely with the configuration system, both reading initial settings and writing changes back.

```mermaid
graph TD
    MainMenuBar["MainMenuBar"] -->|"reads from"| ConfigSaver["ConfigSaver"]
    MainMenuBar -->|"updates"| ConfigSaver
    
    ConfigSaver -->|"stores"| DecompilerSettings["DecompilerSettings"]
    ConfigSaver -->|"stores"| LuytenPreferences["LuytenPreferences"]
    
    DecompilerSettings -->|"configures"| Procyon["Procyon Decompiler"]
    LuytenPreferences -->|"configures"| UIBehavior["UI Behavior"]
```

When settings are changed through the menu, the `populateSettingsFromSettingsMenu()` method synchronizes those changes to the `DecompilerSettings` object, which is used by the decompiler engine to control its behavior.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:591-629]()

## Special Implementation Details

### Asynchronous Menu Building

To improve application startup time, the menu structure is built asynchronously in a separate thread, initially displaying placeholder menu items and then replacing them with the fully functional menus once they're built.

```java
// Start quicker
new Thread() {
    public void run() {
        try {
            // build menu later
            buildFileMenu(fileMenu);
            refreshMenuPopup(fileMenu);
            // ... other menus ...
        } catch (Exception e) {
            Luyten.showExceptionDialog("Exception!", e);
        }
    }
}.start();
```

This approach allows the main application window to appear quickly while the more complex menu initialization happens in the background.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:100-140]()

### Theme Actions

Theme selection is implemented using a custom `ThemeAction` class that changes the application theme when activated.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:632-646]()

### Hyperlink Support

The About dialog includes clickable hyperlinks implemented with the `LinkListener` class, which opens the default browser when clicked.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:648-676]()

---

# Page: File Display

# File Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/CellRenderer.java](src/us/deathmarine/luyten/CellRenderer.java)
- [src/us/deathmarine/luyten/Closer.java](src/us/deathmarine/luyten/Closer.java)
- [src/us/deathmarine/luyten/FileEntryNotFoundException.java](src/us/deathmarine/luyten/FileEntryNotFoundException.java)
- [src/us/deathmarine/luyten/FileIsBinaryException.java](src/us/deathmarine/luyten/FileIsBinaryException.java)
- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/JarEntryFilter.java](src/us/deathmarine/luyten/JarEntryFilter.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



## Introduction

The File Display subsystem in Luyten handles the visualization and interaction with decompiled code and other file types. It is responsible for rendering text content with appropriate syntax highlighting, managing navigation between code elements, and providing user interface controls for customizing the display of files.

This page focuses on how files are displayed once they have been decompiled. For information about the decompilation process itself, see [Decompilation Process](#5.1), and for details about file handling and loading, see [File Handling](#3.4).

Sources: [src/us/deathmarine/luyten/OpenFile.java:49-50]()

## Architecture Overview

The File Display subsystem centers around the `OpenFile` class, which integrates with the RSyntaxTextArea library to provide syntax highlighting and manages the display of decompiled code. It also handles user interactions such as navigation, scrolling, and font customization.

```mermaid
graph TD
    subgraph "File Display System"
        OpenFile["OpenFile"]
        RSyntaxTextArea["RSyntaxTextArea"]
        RTextScrollPane["RTextScrollPane"]
        JFontChooser["JFontChooser"]
        
        OpenFile -->|"contains"| RSyntaxTextArea
        OpenFile -->|"wraps with"| RTextScrollPane
        OpenFile -->|"uses for font selection"| JFontChooser
    end
    
    subgraph "External Components"
        MainWindow["MainWindow"]
        DecompilerSettings["DecompilerSettings"]
        TypeDefinition["TypeDefinition"]
        Theme["Theme"]
    end
    
    MainWindow -->|"creates/manages"| OpenFile
    DecompilerSettings -->|"configures display"| OpenFile
    TypeDefinition -->|"provides type info"| OpenFile
    Theme -->|"styles"| RSyntaxTextArea
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:70-84](), [src/us/deathmarine/luyten/OpenFile.java:94-104]()

## Core Components

### OpenFile Class

The `OpenFile` class is the central component of the File Display subsystem. It encapsulates:

1. A text area for displaying file content with syntax highlighting
2. Scrolling functionality for navigating through files
3. Navigation links for jumping between code elements
4. File type detection for appropriate syntax highlighting
5. Font customization options

Each instance of `OpenFile` represents a single file being displayed in the UI.

Sources: [src/us/deathmarine/luyten/OpenFile.java:86-176]()

### Syntax-Highlighted Text Area

Luyten uses the RSyntaxTextArea library for displaying code with syntax highlighting. The `OpenFile` class sets up and configures the text area:

```mermaid
graph TD
    subgraph "Text Area Setup"
        FileOpened["File Opened"]
        DetectType["Detect File Type"]
        ApplySyntaxStyle["Apply Syntax Style"]
        ConfigureTextArea["Configure Text Area"]
        
        FileOpened --> DetectType
        DetectType --> ApplySyntaxStyle
        ApplySyntaxStyle --> ConfigureTextArea
    end
    
    subgraph "File Type Detection"
        ExtensionCheck["File Extension Check"]
        ClassFile[".class Files"]
        JavaFile[".java Files"]
        XMLFile[".xml Files"]
        OtherFile["Other File Types"]
        
        ExtensionCheck --> ClassFile
        ExtensionCheck --> JavaFile
        ExtensionCheck --> XMLFile
        ExtensionCheck --> OtherFile
    end
    
    FileOpened -->|"initiates"| ExtensionCheck
    ClassFile -->|"SYNTAX_STYLE_JAVA"| ApplySyntaxStyle
    JavaFile -->|"SYNTAX_STYLE_JAVA"| ApplySyntaxStyle
    XMLFile -->|"SYNTAX_STYLE_XML"| ApplySyntaxStyle
    OtherFile -->|"various styles"| ApplySyntaxStyle
```

The system supports syntax highlighting for numerous file types including:
- Java (.java, .class)
- XML (.xml, .rss, .project, .classpath)
- HTML (.html, .htm, .xhtml)
- JavaScript (.js)
- CSS (.css)
- YAML (.yaml, .yml)
- JSON (.json)
- Various other languages like Python, Ruby, Lua, etc.

Sources: [src/us/deathmarine/luyten/OpenFile.java:103-147]()

## Navigation System

### Code Navigation Links

One of the key features of the File Display subsystem is its ability to create navigable links within code. These links enable users to click on references to classes, methods, or fields and jump to their definitions.

```mermaid
flowchart TD
    subgraph "Navigation Link System"
        EnableLinks["Enable Links"]
        ProcessLinks["Process Links"]
        BuildLinkMap["Build Selection-to-String Map"]
        CacheLinks["Cache Links"]
        
        EnableLinks --> ProcessLinks
        ProcessLinks --> BuildLinkMap
        BuildLinkMap --> CacheLinks
    end
    
    subgraph "Link Interaction"
        MouseHover["Mouse Hover"]
        CtrlKey["Ctrl Key Press"]
        LinkClick["Link Click"]
        NavigateTo["Navigate To Target"]
        
        MouseHover -->|"with"| CtrlKey
        CtrlKey --> LinkClick
        LinkClick --> NavigateTo
    end
    
    subgraph "Navigation Types"
        LocalNavigation["Local Navigation\n(same file)"]
        OutboundNavigation["Outbound Navigation\n(different file)"]
        
        NavigateTo --> LocalNavigation
        NavigateTo --> OutboundNavigation
    end
    
    CacheLinks -->|"enables"| MouseHover
```

The navigation system works by:
1. Generating navigation links during decompilation
2. Building a map of selectable text to target locations
3. Detecting when the user hovers over potential links with Ctrl key pressed
4. Changing the cursor and showing link information
5. Handling navigation requests when links are clicked

Sources: [src/us/deathmarine/luyten/OpenFile.java:533-569](), [src/us/deathmarine/luyten/OpenFile.java:676-756]()

### Scroll Position Management

The File Display system maintains scroll position state between operations to ensure a consistent user experience:

- Preserves scroll position during content refresh
- Automatically scrolls to relevant sections when navigating
- Provides custom mouse wheel handling for both scrolling and zooming

Sources: [src/us/deathmarine/luyten/OpenFile.java:500-531](), [src/us/deathmarine/luyten/OpenFile.java:725-752]()

## Display Customization

### Font Selection

Luyten allows users to customize the font used for displaying code through a font chooser dialog:

```mermaid
flowchart TD
    subgraph "Font Customization"
        OpenFileMenu["Right-click Menu"]
        FontOption["Font Option"]
        JFontChooser["JFontChooser Dialog"]
        FontSelection["Font Selection"]
        ApplyFont["Apply Font to Text Area"]
        SavePreference["Save Font Preference"]
        
        OpenFileMenu --> FontOption
        FontOption --> JFontChooser
        JFontChooser --> FontSelection
        FontSelection --> ApplyFont
        ApplyFont --> SavePreference
    end
```

The font chooser dialog (`JFontChooser`) provides options for:
- Font family selection
- Font style (plain, bold, italic, bold italic)
- Font size selection
- Live preview of the selected font

Sources: [src/us/deathmarine/luyten/OpenFile.java:156-171](), [src/us/deathmarine/luyten/JFontChooser.java:51-77]()

### Zoom Functionality

The File Display subsystem implements custom zoom functionality using Ctrl+Wheel combinations:

- Ctrl+Scroll Up: Increase font size
- Ctrl+Scroll Down: Decrease font size (minimum size of 8)

The zoom settings are preserved in the user preferences.

Sources: [src/us/deathmarine/luyten/OpenFile.java:224-252]()

## Content Management

### Content Decompilation and Display

When displaying decompiled content, the OpenFile class manages:

1. Invalidating previous content
2. Decompiling the source based on current settings
3. Generating navigation links (when appropriate)
4. Setting the content while preserving scroll position
5. Enabling hyperlink navigation

```mermaid
flowchart TD
    subgraph "Content Display Process"
        Decompile["Decompile()"]
        CheckLanguage["Check Language"]
        
        Decompile --> CheckLanguage
        
        subgraph "Java Language"
            DecompileWithLinks["Decompile With Navigation Links"]
            GenerateLinks["Generate Navigation Links"]
            EnableLinks["Enable Links"]
        end
        
        subgraph "Other Languages"
            DecompileWithoutLinks["Decompile Without Links"]
            DisableLinks["Disable Links"]
        end
        
        CheckLanguage -->|"Java"| DecompileWithLinks
        CheckLanguage -->|"Other"| DecompileWithoutLinks
        
        DecompileWithLinks --> GenerateLinks
        GenerateLinks --> EnableLinks
        
        subgraph "Common Steps"
            SetContent["Set Content"]
            PreserveScroll["Preserve Scroll Position"]
        end
        
        DecompileWithLinks --> SetContent
        DecompileWithoutLinks --> SetContent
        SetContent --> PreserveScroll
    end
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:462-513]()

### File Type Detection and Display

The File Display system detects file types based on file extensions and applies appropriate syntax highlighting:

| File Extension | Syntax Style |
|----------------|--------------|
| .java, .class | SYNTAX_STYLE_JAVA |
| .xml, .rss, .project, .classpath | SYNTAX_STYLE_XML |
| .h, .c | SYNTAX_STYLE_C |
| .cpp | SYNTAX_STYLE_CPLUSPLUS |
| .html, .htm, .xhtml | SYNTAX_STYLE_HTML |
| .js | SYNTAX_STYLE_JAVASCRIPT |
| .css | SYNTAX_STYLE_CSS |
| .json | SYNTAX_STYLE_JSON |
| .yaml, .yml | SYNTAX_STYLE_YAML |
| .py | SYNTAX_STYLE_PYTHON |
| .rb | SYNTAX_STYLE_RUBY |
| ... | ... |

Sources: [src/us/deathmarine/luyten/OpenFile.java:103-147]()

### Lifecycle Management

The `OpenFile` class manages the lifecycle of displayed files:

1. **Initialization**: Sets up text area and scroll pane with appropriate settings
2. **Content Setting**: Handles setting and refreshing content
3. **Content Validation**: Tracks whether content is valid or needs refreshing
4. **Cleanup**: Properly releases resources when files are closed

Sources: [src/us/deathmarine/luyten/OpenFile.java:773-805](), [src/us/deathmarine/luyten/OpenFile.java:808-817]()

## Integration with Other Subsystems

### Main Window Integration

The `OpenFile` class is tightly integrated with the `MainWindow` class:

- `MainWindow` creates and manages `OpenFile` instances
- `OpenFile` reports navigation requests back to `MainWindow`
- Status information is displayed in labels managed by `MainWindow`

Sources: [src/us/deathmarine/luyten/OpenFile.java:70-70](), [src/us/deathmarine/luyten/OpenFile.java:755-755]()

### Configuration Integration

The File Display subsystem integrates with Luyten's configuration system:

- Retrieves font size preferences from `LuytenPreferences`
- Persists user font size settings through `ConfigSaver`
- Applies decompiler settings from `DecompilerSettings`

Sources: [src/us/deathmarine/luyten/OpenFile.java:77-78](), [src/us/deathmarine/luyten/OpenFile.java:91-92]()

## Summary

The File Display subsystem in Luyten provides a rich, interactive environment for viewing decompiled Java code and other file types. It combines syntax highlighting, navigation links, and customization options to deliver an effective code browsing experience. Through tight integration with other components of Luyten, it forms a crucial part of the overall decompiler user interface.

---

# Page: Search Functionality

# Search Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/FindAllBox.java](src/us/deathmarine/luyten/FindAllBox.java)
- [src/us/deathmarine/luyten/FindBox.java](src/us/deathmarine/luyten/FindBox.java)

</details>



This document details the search capabilities in Luyten, which enable users to find specific text within individual files or across the entire decompiled codebase. Luyten provides two distinct search mechanisms:

1. In-file search: For finding text within the currently displayed decompiled file
2. Global search: For finding text across all files in the loaded JAR/CLASS

For information about displaying the decompiled files, see [File Display](#4.2).

## 1. Search Components Overview

Luyten implements two separate search interfaces, each serving a different purpose in the application.

```mermaid
graph TD
    subgraph "Search System Components"
        FindBox["FindBox\n(In-file search)"]
        FindAllBox["FindAllBox\n(Global search)"]
        MainWindow["MainWindow"]
        RSyntaxTextArea["RSyntaxTextArea\n(current text view)"]
        JarFile["JarFile\n(loaded JAR)"]
        
        MainWindow -->|"creates/owns"| FindBox
        MainWindow -->|"creates/owns"| FindAllBox
        FindBox -->|"searches within"| RSyntaxTextArea
        FindAllBox -->|"searches all entries in"| JarFile
    end
```

Sources: [src/us/deathmarine/luyten/FindBox.java:27-231](), [src/us/deathmarine/luyten/FindAllBox.java:47-371]()

## 2. In-file Search (FindBox)

The in-file search functionality allows users to search within the currently displayed decompiled file.

### 2.1. User Interface and Options

The FindBox dialog provides the following features:

- Text input field for the search term
- Case sensitivity toggle
- Regular expression search toggle
- Whole word matching toggle
- Search direction control (forward/backward)
- Search wrapping toggle

```mermaid
classDiagram
    class FindBox {
        -JTextField textField
        -JCheckBox mcase
        -JCheckBox regex
        -JCheckBox wholew
        -JCheckBox reverse
        -JCheckBox wrap
        -JButton findButton
        -MainWindow mainWindow
        +showFindBox()
        +hideFindBox()
        +fireExploreAction(boolean)
    }
    
    class FindButton {
        +actionPerformed(ActionEvent)
    }
    
    class FindExploreAction {
        -boolean direction
        +actionPerformed(ActionEvent)
    }
    
    FindBox --> FindButton : contains
    FindBox --> FindExploreAction : contains
```

Sources: [src/us/deathmarine/luyten/FindBox.java:30-35](), [src/us/deathmarine/luyten/FindBox.java:127-230]()

### 2.2. Search Process

The in-file search utilizes the SearchEngine from the RSyntaxTextArea library:

```mermaid
sequenceDiagram
    participant User
    participant FindBox
    participant SearchContext
    participant SearchEngine
    participant RSyntaxTextArea

    User->>FindBox: Enter search term
    User->>FindBox: Configure options
    User->>FindBox: Click Find or press F3
    FindBox->>SearchContext: Create with search parameters
    FindBox->>SearchEngine: find(pane, context)
    SearchEngine->>RSyntaxTextArea: Perform search
    RSyntaxTextArea-->>FindBox: Return search result
    
    alt Text found
        FindBox->>RSyntaxTextArea: Highlight match
    else Text not found and wrap enabled
        FindBox->>RSyntaxTextArea: Reset cursor to beginning
    else Text not found
        FindBox->>MainWindow: Display "Search Complete"
    end
```

The search process:

1. User enters a search term and sets search options
2. Upon clicking Find (or pressing F3), a SearchContext is created with these parameters
3. The SearchEngine performs the search within the current RSyntaxTextArea
4. Matching text is highlighted, or a message is displayed if no matches are found

Sources: [src/us/deathmarine/luyten/FindBox.java:131-154](), [src/us/deathmarine/luyten/FindBox.java:207-227]()

### 2.3. Keyboard Navigation

FindBox implements keyboard shortcuts for efficient navigation:

| Shortcut | Action |
|----------|--------|
| F3 | Find next match |
| Shift+F3 | Find previous match |
| Escape | Close find dialog |

Sources: [src/us/deathmarine/luyten/FindBox.java:71-77](), [src/us/deathmarine/luyten/FindBox.java:158-171]()

## 3. Global Search (FindAllBox)

The global search functionality provides a powerful way to search across all files in the loaded JAR/CLASS file.

### 3.1. User Interface and Options

The FindAllBox dialog includes:

- Text input field for the search term
- Case sensitivity toggle
- Regular expression search toggle
- Whole word matching toggle
- Option to search in class names only
- Results list showing matching files
- Progress bar showing search progress
- Stop button to interrupt a search in progress

```mermaid
classDiagram
    class FindAllBox {
        -JTextField textField
        -JCheckBox mcase
        -JCheckBox regex
        -JCheckBox wholew
        -JCheckBox classname
        -JList<String> list
        -JProgressBar progressBar
        -JButton findButton
        -DefaultListModel<String> classesList
        -MainWindow mainWindow
        -boolean searching
        -boolean locked
        +showFindBox()
        +hideFindBox()
        +setStatus(String)
        +addClassName(String)
        +initProgressBar(Integer)
    }
    
    class FindButton {
        +actionPerformed(ActionEvent)
    }
    
    FindAllBox --> FindButton : contains
```

Sources: [src/us/deathmarine/luyten/FindAllBox.java:50-63](), [src/us/deathmarine/luyten/FindAllBox.java:184-285]()

### 3.2. Global Search Process

The global search process is more complex than the in-file search, as it involves:

1. Iterating through all entries in the JAR file
2. Decompiling class files to search their content
3. Reading and analyzing non-class files
4. Building a list of matching files

```mermaid
sequenceDiagram
    participant User
    participant FindAllBox
    participant Thread
    participant JarFile
    participant Decompiler
    participant Model

    User->>FindAllBox: Enter search term
    User->>FindAllBox: Configure options
    User->>FindAllBox: Click Find
    FindAllBox->>Thread: Start search thread
    Thread->>JarFile: Open JAR file
    Thread->>FindAllBox: Initialize progress bar
    
    loop For each entry in JAR
        Thread->>FindAllBox: Update status
        
        alt If searching classnames only
            Thread->>Thread: Search in entry name
        else If entry is a class file
            Thread->>Model: Get TypeReference
            Model->>Decompiler: Decompile class
            Decompiler-->>Thread: Return decompiled code
            Thread->>Thread: Search in decompiled code
        else If entry is a regular file
            Thread->>JarFile: Read file content
            Thread->>Thread: Search in file content
        end
        
        alt If match found
            Thread->>FindAllBox: Add to results list
        end
    end
    
    Thread->>FindAllBox: Complete search
```

Sources: [src/us/deathmarine/luyten/FindAllBox.java:189-279]()

### 3.3. Search Algorithm

The search functionality can operate in several modes:

```java
private boolean search(String bulk) {
    String a = textField.getText();
    String b = bulk;
    if (regex.isSelected())
        return Pattern.matches(a, b);
    if (wholew.isSelected())
        a = " " + a + " ";
    if (!mcase.isSelected()) {
        a = a.toLowerCase();
        b = b.toLowerCase();
    }
    if (b.contains(a))
        return true;
    return false;
}
```

This method implements:
- Regular expression matching (using Java's Pattern.matches)
- Whole word matching (by adding spaces around the search term)
- Case-insensitive matching (by converting to lowercase)
- Simple substring matching

Sources: [src/us/deathmarine/luyten/FindAllBox.java:287-301]()

### 3.4. Result Navigation

Double-clicking on a result in the FindAllBox will:

1. For class files: Decompile and display the selected class
2. For non-class files: Display the file content

This allows for quick navigation to files of interest within the JAR.

Sources: [src/us/deathmarine/luyten/FindAllBox.java:93-127]()

## 4. Integration with MainWindow

Both search dialogs are created and owned by the MainWindow, which provides them with access to:

- The current text area for in-file searching
- The model containing the loaded JAR file for global searching
- UI components for displaying status messages

```mermaid
graph TD
    subgraph "MainWindow"
        FindBox["FindBox instance"]
        FindAllBox["FindAllBox instance"]
        Model["Model instance"]
        TextAreas["RSyntaxTextArea instances"]
        
        FindBox -->|"searches in"| TextAreas
        FindAllBox -->|"uses"| Model
        Model -->|"contains"| "JarFile"
    end
```

When a match is found in FindAllBox, it uses the MainWindow to:
1. Get a reference to the current Model (`mainWindow.getSelectedModel()`)
2. Extract and display the relevant class or file

Sources: [src/us/deathmarine/luyten/FindBox.java:135-136](), [src/us/deathmarine/luyten/FindAllBox.java:104-107]()

## 5. Configuration Persistence

Both search dialogs remember their screen positions between sessions using the WindowPosition class managed by ConfigSaver:

```mermaid
graph TD
    FindBox["FindBox"] -->|"saves position via"| ConfigSaver
    FindAllBox["FindAllBox"] -->|"saves position via"| ConfigSaver
    ConfigSaver -->|"stores"| WindowPosition["WindowPosition (for Find dialogs)"]
    WindowPosition -->|"persists in"| "Java Preferences API"
```

This provides a more convenient user experience as dialogs appear in their last used positions.

Sources: [src/us/deathmarine/luyten/FindBox.java:173-189](), [src/us/deathmarine/luyten/FindAllBox.java:318-334]()

## 6. Summary

Luyten's search functionality provides two complementary capabilities:

| Feature | FindBox | FindAllBox |
|---------|---------|------------|
| Search scope | Current file | All files in JAR |
| Search targets | Decompiled code | Decompiled code, filenames, resources |
| UI complexity | Simple | Complex with results list |
| Performance | Fast (single file) | Slower (all files) |
| Key shortcuts | F3, Shift+F3 | None |
| Result display | In-place highlighting | List of matching files |

These search capabilities are essential for navigating and understanding decompiled code, especially in large projects with many classes.

Sources: [src/us/deathmarine/luyten/FindBox.java:27-231](), [src/us/deathmarine/luyten/FindAllBox.java:47-371]()

---

# Page: Dialog Boxes

# Dialog Boxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/DirPreferences.java](src/us/deathmarine/luyten/DirPreferences.java)
- [src/us/deathmarine/luyten/FileDialog.java](src/us/deathmarine/luyten/FileDialog.java)
- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



## Purpose and Scope

This page documents the various dialog boxes used throughout the Luyten decompiler for user interaction. Dialog boxes in Luyten provide interfaces for file operations, configuration changes, and displaying information to the user. For information about other user interface components, see [User Interface](#4) and [Menu System](#4.1).

## Overview of Dialog Boxes

Luyten employs several dialog boxes to facilitate user interaction with the application. These dialog boxes handle operations such as opening and saving files, selecting fonts, and displaying errors.

```mermaid
flowchart TD
    subgraph "Dialog Box Types"
        FileDialogs["File Dialogs"]
        FontChooser["Font Chooser"]
        OtherDialogs["Other Dialogs"]
    end
    
    FileDialogs --> OpenFileDialog["Open File Dialog"]
    FileDialogs --> SaveFileDialog["Save File Dialog"]
    FileDialogs --> SaveAllDialog["Save All Dialog"]
    
    FontChooser --> FontFamily["Font Family Selection"]
    FontChooser --> FontStyle["Font Style Selection"]
    FontChooser --> FontSize["Font Size Selection"]
    
    OtherDialogs --> ExceptionDialog["Exception Dialog"]
    OtherDialogs --> WaitCursor["Wait Cursor State"]
```

Sources: [src/us/deathmarine/luyten/FileDialog.java:11-134](), [src/us/deathmarine/luyten/JFontChooser.java:51-772](), [src/us/deathmarine/luyten/OpenFile.java:157-167]()

## File Dialogs

File dialogs in Luyten are handled by the `FileDialog` class, which provides interfaces for opening files, saving individual files, and saving all decompiled files.

### Dialog Types and Interactions

```mermaid
classDiagram
    class FileDialog {
        -JFileChooser fcOpen
        -JFileChooser fcSave
        -JFileChooser fcSaveAll
        -DirPreferences dirPreferences
        +doOpenDialog()
        +doSaveDialog(String)
        +doSaveAllDialog(String)
    }
    
    class DirPreferences {
        +retrieveOpenDialogDir(JFileChooser)
        +saveOpenDialogDir(JFileChooser)
        +retrieveSaveDialogDir(JFileChooser)
        +saveSaveDialogDir(JFileChooser)
    }
    
    class MainWindow {
        +onOpenFileMenu()
        +onSaveAsMenu()
        +onSaveAllMenu()
    }
    
    class LuytenPreferences {
        -String fileOpenCurrentDirectory
        -String fileSaveCurrentDirectory
    }
    
    MainWindow --> FileDialog : uses
    FileDialog --> DirPreferences : uses
    DirPreferences --> LuytenPreferences : reads/writes
```

Sources: [src/us/deathmarine/luyten/FileDialog.java:11-134](), [src/us/deathmarine/luyten/DirPreferences.java:1-62]()

### Open File Dialog

The Open File Dialog is used for selecting JAR, ZIP, or CLASS files to decompile. Key features include:

- File filter for `.jar`, `.zip`, and `.class` files
- Persistence of the last directory location between application sessions
- Single file selection mode

```java
File selectedFile = null;
initOpenDialog();
dirPreferences.retrieveOpenDialogDir(fcOpen);
int returnVal = fcOpen.showOpenDialog(parent);
dirPreferences.saveOpenDialogDir(fcOpen);
```

Sources: [src/us/deathmarine/luyten/FileDialog.java:40-52](), [src/us/deathmarine/luyten/FileDialog.java:84-88]()

### Save File Dialog

The Save File Dialog is used for saving decompiled code to a file. Key features include:

- File filter for `.txt` and `.java` files
- Suggested filename based on the class being decompiled
- Persistence of the last save directory

```java
File selectedFile = null;
initSaveDialog();
dirPreferences.retrieveSaveDialogDir(fcSave);
fcSave.setSelectedFile(new File(recommendedFileName));
int returnVal = fcSave.showSaveDialog(parent);
dirPreferences.saveSaveDialogDir(fcSave);
```

Sources: [src/us/deathmarine/luyten/FileDialog.java:54-67](), [src/us/deathmarine/luyten/FileDialog.java:91-96]()

### Save All Dialog

The Save All Dialog allows users to save all decompiled classes to a JAR or ZIP file:

- File filter for `.jar` and `.zip` files
- Suggested filename for the output archive
- Persistence of the last save directory

```java
File selectedFile = null;
initSaveAllDialog();
dirPreferences.retrieveSaveDialogDir(fcSaveAll);
fcSaveAll.setSelectedFile(new File(recommendedFileName));
int returnVal = fcSaveAll.showSaveDialog(parent);
dirPreferences.saveSaveDialogDir(fcSaveAll);
```

Sources: [src/us/deathmarine/luyten/FileDialog.java:69-82](), [src/us/deathmarine/luyten/FileDialog.java:98-103]()

### Directory Preferences

The `DirPreferences` class manages the persistence of directory paths between sessions:

- Stores the last used directory for opening files
- Stores the last used directory for saving files
- Saves preferences using the `LuytenPreferences` system

```java
void retrieveOpenDialogDir(JFileChooser fc) {
    String currentDirStr = luytenPrefs.getFileOpenCurrentDirectory();
    if (currentDirStr != null && currentDirStr.trim().length() > 0) {
        File currentDir = new File(currentDirStr);
        if (currentDir.exists() && currentDir.isDirectory()) {
            fc.setCurrentDirectory(currentDir);
        }
    }
}
```

Sources: [src/us/deathmarine/luyten/DirPreferences.java:13-25](), [src/us/deathmarine/luyten/DirPreferences.java:38-50]()

## Font Chooser Dialog

The `JFontChooser` class implements a dialog box for selecting fonts within the application. This dialog is used for changing the font of the decompiled code display.

```mermaid
flowchart TD
    subgraph "JFontChooser"
        FontFamily["Font Family Selection"] --> FontFamilyList["List of Available Fonts"]
        FontStyle["Font Style Selection"] --> StyleList["Plain/Bold/Italic/BoldItalic"]
        FontSize["Font Size Selection"] --> SizeList["Font Size Options"]
        
        FontFamilyList --> Sample["Sample Text Preview"]
        StyleList --> Sample
        SizeList --> Sample
        
        Sample --> DialogButtons["OK/Cancel Buttons"]
    end
    
    OpenFile["OpenFile Class"] -- "Font menu item" --> JFontChooser
    JFontChooser -- "Returns selected font" --> OpenFile
```

Sources: [src/us/deathmarine/luyten/JFontChooser.java:51-772](), [src/us/deathmarine/luyten/OpenFile.java:157-167]()

### Font Chooser Implementation

The font chooser dialog is invoked from the `OpenFile` class via a popup menu item:

```java
JMenuItem item = new JMenuItem("Font");
item.addActionListener(new ActionListener() {
    @Override
    public void actionPerformed(ActionEvent e) {
        JFontChooser fontChooser = new JFontChooser();
        fontChooser.setSelectedFont(textArea.getFont());
        fontChooser.setSelectedFontSize(textArea.getFont().getSize());
        int result = fontChooser.showDialog(mainWindow);
        if (result == JFontChooser.OK_OPTION) {
            textArea.setFont(fontChooser.getSelectedFont());
            luytenPrefs.setFont_size(fontChooser.getSelectedFontSize());
        }
    }
});
```

Key features of the font chooser:
- Lists all available font families on the system
- Provides font style options (Plain, Bold, Italic, Bold+Italic)
- Offers standard font size selection
- Shows a real-time sample of the selected font
- Uses OK/Cancel buttons with standard dialog result codes (OK_OPTION, CANCEL_OPTION)

Sources: [src/us/deathmarine/luyten/OpenFile.java:156-170](), [src/us/deathmarine/luyten/JFontChooser.java:412-426]()

### Font Chooser Dialog Structure

The `JFontChooser` dialog consists of several key components:

1. **Font Family Panel**: Lists available font families with a search field
2. **Font Style Panel**: Provides style options (Plain, Bold, Italic, Bold+Italic)
3. **Font Size Panel**: Offers standard font sizes with a custom input option
4. **Sample Panel**: Shows sample text with the currently selected font
5. **Control Buttons**: OK and Cancel buttons for accepting or rejecting the selection

```java
JPanel selectPanel = new JPanel();
selectPanel.setLayout(new BoxLayout(selectPanel, BoxLayout.X_AXIS));
selectPanel.add(getFontFamilyPanel());
selectPanel.add(getFontStylePanel());
selectPanel.add(getFontSizePanel());

JPanel contentsPanel = new JPanel();
contentsPanel.setLayout(new GridLayout(2, 1));
contentsPanel.add(selectPanel, BorderLayout.NORTH);
contentsPanel.add(getSamplePanel(), BorderLayout.CENTER);
```

Sources: [src/us/deathmarine/luyten/JFontChooser.java:121-134](), [src/us/deathmarine/luyten/JFontChooser.java:636-672]()

## Font Chooser Usage Context

The font chooser dialog appears in the context menu of the code display area:

```mermaid
sequenceDiagram
    participant User
    participant OpenFile as "OpenFile Class"
    participant TextArea as "RSyntaxTextArea"
    participant PopupMenu as "JPopupMenu"
    participant FontChooser as "JFontChooser Dialog"
    participant Prefs as "LuytenPreferences"
    
    User->>TextArea: Right-click on code
    TextArea->>PopupMenu: Show context menu
    User->>PopupMenu: Select "Font" option
    PopupMenu->>FontChooser: Create and show dialog
    FontChooser->>FontChooser: User selects font
    FontChooser-->>OpenFile: Return selected font (OK_OPTION)
    OpenFile->>TextArea: Apply new font
    OpenFile->>Prefs: Save font size preference
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:154-170](), [src/us/deathmarine/luyten/JFontChooser.java:412-426]()

## Other Dialog Interactions

### Exception Dialog

Luyten includes an exception dialog for displaying errors to users. This dialog is used throughout the application to show exceptions in a user-friendly format:

```java
Luyten.showExceptionDialog("Exception!", e);
```

This method is called in various places to handle exceptions and display error information to users.

Sources: [src/us/deathmarine/luyten/OpenFile.java:583](), [src/us/deathmarine/luyten/OpenFile.java:655](), [src/us/deathmarine/luyten/FileDialog.java:34]()

### Wait Cursor State

The application implements a wait cursor state to indicate when it's processing operations that might take time, particularly during link generation in decompiled code:

```java
if (isCtrlDown && isWaitForLinksCursor) {
    textArea.setCursor(new Cursor(Cursor.WAIT_CURSOR));
} else if (textArea.getCursor().getType() == Cursor.WAIT_CURSOR) {
    textArea.setCursor(new Cursor(Cursor.DEFAULT_CURSOR));
}
```

The wait cursor is managed by the following methods:
- `enableLinks()` - Sets the wait cursor flag
- `doEnableLinks()` - Processes links with wait cursor active
- `resetCursor()` - Resets to the default cursor when processing is complete

Sources: [src/us/deathmarine/luyten/OpenFile.java:418-422](), [src/us/deathmarine/luyten/OpenFile.java:541-546]()

## Dialog Box Integration with MainWindow

Dialog boxes in Luyten are integrated with the main application window through the MainWindow class, which acts as a parent component for these dialogs:

```mermaid
flowchart TD
    subgraph "Dialog Relationship to MainWindow"
        MainWindow["MainWindow Class"]
        FileDialog["FileDialog Class"]
        JFontChooser["JFontChooser Class"]
        OpenFile["OpenFile Class"]
        
        MainWindow --> FileDialog : creates
        MainWindow --> OpenFile : manages
        OpenFile --> JFontChooser : shows
        
        FileDialog -- "returns selected files" --> MainWindow
        JFontChooser -- "returns selected font" --> OpenFile
    end
```

Key integration points include:
- The `MainWindow` class creates and uses `FileDialog` instances for file operations
- `OpenFile` instances, managed by `MainWindow`, display font chooser dialogs
- Dialog boxes use `MainWindow` as their parent component for proper modal behavior

Sources: [src/us/deathmarine/luyten/OpenFile.java:70](), [src/us/deathmarine/luyten/OpenFile.java:163](), [src/us/deathmarine/luyten/FileDialog.java:19-23]()

## Dialog Configuration and Persistence

Dialog configurations in Luyten are persisted between application sessions through the preference system:

| Dialog Type | Persisted Settings | Storage Mechanism |
|-------------|-------------------|-------------------|
| File Dialogs | Last used directories | `LuytenPreferences` |
| Font Chooser | Font size | `LuytenPreferences` |
| All Dialogs | Window positioning | `ConfigSaver` system |

The persistence is managed by the configuration system, which saves these settings to the Java Preferences API:

```java
// Saving font size preference
luytenPrefs.setFont_size(fontChooser.getSelectedFontSize());

// Saving directory preference
luytenPrefs.setFileOpenCurrentDirectory(currentDir.getAbsolutePath());
```

This ensures that user preferences for dialog boxes are maintained across application restarts.

Sources: [src/us/deathmarine/luyten/OpenFile.java:166](), [src/us/deathmarine/luyten/DirPreferences.java:31](), [src/us/deathmarine/luyten/OpenFile.java:77-78]()

---

# Page: Decompilation

# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



## Purpose and Scope

This document provides a technical overview of the decompilation process in Luyten. It explains how the system transforms Java bytecode (.class files) back into human-readable source code, the underlying components involved, and the various options available to customize the decompilation output. For information about the UI components that display the decompiled code, see [User Interface](#4).

## Overview of Decompilation in Luyten

Luyten performs Java bytecode decompilation using the Procyon decompiler as its backend. The decompilation process involves loading a Java class file (either directly or from within a JAR/ZIP archive), resolving its metadata, decompiling it to human-readable source code, and finally displaying it in the user interface with syntax highlighting and optional navigation links.

```mermaid
flowchart TB
    subgraph "Decompilation Process"
        direction TB
        input["Input (.class or .jar)"] --> load["Load File"]
        load --> resolve["Resolve Type Definition"]
        resolve --> decompile["Decompile Bytecode"]
        decompile --> display["Display Source Code"]
    end

    subgraph "Components"
        direction TB
        model["Model"] --- openFile["OpenFile"]
        openFile --- procyon["Procyon Decompiler"]
        openFile --- rsyntax["RSyntaxTextArea"]
    end

    input -.-> model
    model -.-> resolve
    openFile -.-> decompile
    rsyntax -.-> display
```

Sources: [src/us/deathmarine/luyten/Model.java:1-1063](), [src/us/deathmarine/luyten/OpenFile.java:1-845]()

## Core Decompilation Components

### Key Classes and Their Responsibilities

```mermaid
classDiagram
    class Model {
        -MetadataSystem metadataSystem
        -DecompilerSettings settings
        -DecompilationOptions decompilationOptions
        +extractClassToTextPane()
        +loadFile()
        +openEntryByTreePath()
    }
    class OpenFile {
        -TypeDefinition type
        -DecompilerSettings settings
        -DecompilationOptions decompilationOptions
        +decompile()
        +decompileWithNavigationLinks()
        +decompileWithoutLinks()
    }
    class TypeDefinition {
        <<Procyon>>
    }
    class DecompilerSettings {
        <<Procyon>>
    }
    Model --> OpenFile : creates
    OpenFile --> TypeDefinition : uses
    OpenFile --> DecompilerSettings : uses
    Model --> TypeDefinition : resolves
    Model --> DecompilerSettings : configures
```

Sources: [src/us/deathmarine/luyten/Model.java:68-95](), [src/us/deathmarine/luyten/OpenFile.java:75-95]()

1. **Model**: Handles file loading, type resolution, and coordination of the decompilation process.
2. **OpenFile**: Represents an opened file tab and manages the actual decompilation and display of source code.
3. **TypeDefinition** (from Procyon): Represents the metadata of a Java class.
4. **DecompilerSettings** (from Procyon): Configures decompilation options.

## Decompilation Process in Detail

### 1. File Loading

When a user opens a JAR or class file, the `Model` class loads it:

```mermaid
flowchart TB
    start("User selects file") --> check{"File type?"}
    check -->|".jar/.zip"| loadJar["Load JAR/ZIP file"]
    check -->|".class"| loadClass["Load class file directly"]
    
    loadJar --> createTypeLoader["Create JarTypeLoader"]
    createTypeLoader --> metadataSystem["Initialize MetadataSystem"]
    
    loadClass --> inputLoader["Create InputTypeLoader"]
    inputLoader --> metadataSystem
    
    metadataSystem --> ready("Ready for decompilation")
```

Sources: [src/us/deathmarine/luyten/Model.java:673-763](), [src/us/deathmarine/luyten/Model.java:314-376]()

The `Model.loadFile()` method initializes the system for decompilation by:
- Creating the appropriate type loader for the file format
- Setting up the metadata system
- Building a tree representation of the file's contents

### 2. Type Resolution and Decompilation

When a user selects a class to decompile:

```mermaid
sequenceDiagram
    participant User
    participant Tree as Tree View
    participant Model
    participant MetadataSystem
    participant OpenFile
    participant Procyon as Procyon Decompiler
    
    User->>Tree: Click on class node
    Tree->>Model: openEntryByTreePath()
    Model->>MetadataSystem: lookupType(path)
    MetadataSystem-->>Model: Return TypeReference
    Model->>MetadataSystem: resolve TypeReference
    MetadataSystem-->>Model: Return TypeDefinition
    Model->>OpenFile: new OpenFile(tabTitle, path, theme, mainWindow)
    Model->>OpenFile: setDecompilerReferences(metadataSystem, settings, options)
    Model->>OpenFile: setType(resolvedType)
    Model->>OpenFile: decompile()
    OpenFile->>Procyon: decompileType(type, output, options)
    Procyon-->>OpenFile: Return decompiled source
    OpenFile->>OpenFile: setContent(source)
    OpenFile-->>Model: Complete
    Model-->>User: Display decompiled source
```

Sources: [src/us/deathmarine/luyten/Model.java:393-436](), [src/us/deathmarine/luyten/OpenFile.java:462-473]()

The key steps in the process are:
1. `Model.extractClassToTextPane()` is called when a user selects a class
2. The method resolves the TypeDefinition using Procyon's MetadataSystem
3. It creates or reuses an OpenFile instance
4. The OpenFile's `decompile()` method is called to perform the actual decompilation
5. The decompiled source is then displayed in a tab

### 3. Decompilation Modes

Luyten supports two decompilation modes:

1. **With Navigation Links**: When Java is the output language, navigation links are generated to allow clicking on types, methods, and fields to navigate to their definitions.

2. **Without Navigation Links**: For other output languages or when Java navigation links are not needed.

```mermaid
flowchart TB
    start("OpenFile.decompile()") --> checkLang{"Java output?"}
    checkLang -->|"Yes"| withLinks["decompileWithNavigationLinks()"]
    checkLang -->|"No"| withoutLinks["decompileWithoutLinks()"]
    
    withLinks --> generateLinks["Generate navigation links"]
    withLinks --> decompile1["Decompile using Procyon"]
    generateLinks --> enableLinks["Enable hyperlinks in text area"]
    
    withoutLinks --> disableLinks["Disable hyperlinks"]
    withoutLinks --> decompile2["Decompile using Procyon"]
    
    decompile1 --> display1["Display with links"]
    decompile2 --> display2["Display without links"]
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:462-473](), [src/us/deathmarine/luyten/OpenFile.java:474-486](), [src/us/deathmarine/luyten/OpenFile.java:487-498]()

## Decompiler Settings

Luyten allows customization of the decompilation process through Procyon's `DecompilerSettings`. These settings affect how the bytecode is translated into source code.

### Key Settings and Their Effects

| Setting | Description | Effect on Output |
|---------|-------------|-----------------|
| Language | Decompilation language | Determines output language (Java, Bytecode, etc.) |
| Formatting Options | Code style settings | Affects indentation, braces, etc. |
| Type Inference | Type analysis level | Improves variable typing accuracy |
| Unicode Output | Unicode character handling | Determines handling of non-ASCII characters |
| Show Synthetic Members | Compiler-generated code visibility | Shows/hides compiler-generated members |

Sources: [src/us/deathmarine/luyten/Model.java:84](), [src/us/deathmarine/luyten/OpenFile.java:758-763]()

The settings are stored in the `Model` and passed to `OpenFile` during decompilation:

```java
decompilationOptions = new DecompilationOptions();
decompilationOptions.setSettings(settings);
decompilationOptions.setFullDecompilation(true);
```

## Navigation Links

For Java output, Luyten generates navigation links in the decompiled code that allow users to click on types, methods, and fields to navigate to their definitions.

```mermaid
flowchart TB
    subgraph "Navigation Links System"
        decompile["OpenFile.decompileWithNavigationLinks()"] --> linkProvider["Create DecompilerLinkProvider"]
        linkProvider --> generateContent["Generate content"]
        generateContent --> processLinks["Process links"]
        processLinks --> buildMap["Build selection-to-link map"]
        buildMap --> enableHyperlinks["Enable hyperlinks in text area"]
    end
    
    subgraph "Link Navigation"
        click["User clicks link"] --> getLink["Get link from offset"]
        getLink --> checkType{"Link type?"}
        checkType -->|"Local"| localNav["Navigate to local definition"]
        checkType -->|"External"| externalNav["Navigate to external class"]
    end
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:487-498](), [src/us/deathmarine/luyten/OpenFile.java:532-569](), [src/us/deathmarine/luyten/OpenFile.java:677-756]()

The navigation link system:

1. Generates links during decompilation
2. Builds a map of text selections to link targets
3. Enables RSyntaxTextArea's hyperlink feature
4. Handles link clicks by navigating locally or to external files

## Content Display and Syntax Highlighting

After decompilation, the source code is displayed in a `RSyntaxTextArea` with syntax highlighting appropriate for the file type.

```mermaid
flowchart LR
    subgraph "Content Display"
        decompile["Decompile"] --> content["Get text content"]
        content --> setText["Set text in RSyntaxTextArea"]
        setText --> syntax["Apply syntax highlighting"]
        syntax --> scroll["Restore scroll position"]
    end
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:458-461](), [src/us/deathmarine/luyten/OpenFile.java:500-531]()

The `OpenFile` class:
1. Sets the decompiled text content
2. Applies the appropriate syntax highlighting style based on file type
3. Restores the scroll position if the file was previously viewed
4. Handles font settings and customization

## Interacting with External Components

The decompilation system interacts with several other components of Luyten:

```mermaid
flowchart TB
    subgraph "Decompilation System"
        model["Model"]
        openFile["OpenFile"]
    end
    
    subgraph "External Systems"
        ui["UI Components"]
        config["Configuration System"]
        procyon["Procyon Decompiler"]
    end
    
    model <--> ui : "File selection & display"
    model --> openFile : "Creates & manages"
    openFile <--> ui : "Displays content"
    config --> model : "Provides settings"
    config --> openFile : "Applies preferences"
    model <--> procyon : "Type resolution"
    openFile <--> procyon : "Decompilation"
```

Sources: [src/us/deathmarine/luyten/Model.java:96-177](), [src/us/deathmarine/luyten/OpenFile.java:86-176]()

Key interactions:
1. Model receives file selections from the UI
2. Configuration system provides decompiler settings
3. Procyon performs type resolution and decompilation
4. UI components display the decompiled content

## Handling Special Cases

### Large Files

Luyten has built-in handling for very large files:

```java
private static final long MAX_JAR_FILE_SIZE_BYTES = 10_000_000_000L;
private static final long MAX_UNPACKED_FILE_SIZE_BYTES = 10_000_000L;
```

Sources: [src/us/deathmarine/luyten/Model.java:74-75]()

The system will prevent loading files larger than these thresholds to avoid performance issues or out of memory errors.

### Binary Files

Luyten attempts to detect binary files to avoid displaying them as text:

```java
boolean isTextFile = (OpenFile.WELL_KNOWN_TEXT_FILE_EXTENSIONS.contains(extension)
        || nonprintableCharactersCount < sb.length() / 5);
if (!isTextFile) {
    throw new FileIsBinaryException();
}
```

Sources: [src/us/deathmarine/luyten/Model.java:474-478](), [src/us/deathmarine/luyten/OpenFile.java:51-54]()

The system uses both file extension matching and content analysis to determine if a file should be treated as text or binary.

## Conclusion

The decompilation system in Luyten provides a robust way to convert Java bytecode back into human-readable source code. It leverages the Procyon decompiler for the actual decompilation work while adding user-friendly features like syntax highlighting, navigation links, and customizable display options.

The system is designed to handle a variety of inputs, from individual class files to complex JAR archives, and provides users with options to customize the decompilation process according to their needs.

---

# Page: Decompilation Process

# Decompilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/FileSaver.java](src/us/deathmarine/luyten/FileSaver.java)
- [src/us/deathmarine/luyten/Model.java](src/us/deathmarine/luyten/Model.java)

</details>



This document details the bytecode decompilation process implemented in Luyten. It explains how Java bytecode files (.class) and archives (.jar/.zip) are loaded, decompiled, and displayed in the UI. For information about configuring the decompiler settings, see [Decompiler Settings](#5.2).

## 1. Decompilation Workflow Overview

The decompilation process in Luyten follows a well-defined workflow from file loading to displaying decompiled code. This process integrates with the Procyon decompiler library to transform bytecode back into readable Java source code.

```mermaid
flowchart TD
    subgraph "User Interaction"
        User[/"User"/] -->|"Select file"| LoadFile["loadFile()"]
        User -->|"Click class in tree"| OpenClass["openEntryByTreePath()"]
    end
    
    subgraph "File Loading"
        LoadFile -->|"JAR/ZIP file"| LoadTree["loadTree()"]
        LoadTree --> BuildTree["buildTreeFromMass()"]
    end
    
    subgraph "Decompilation"
        OpenClass -->|".class file"| Extract["extractClassToTextPane()"]
        OpenClass -->|"other file"| ExtractSimple["extractSimpleFileEntryToTextPane()"]
        Extract --> TypeResolution["Resolve TypeDefinition"]
        TypeResolution --> CreateOpenFile["Create OpenFile"]
        CreateOpenFile --> Decompile["OpenFile.decompile()"]
    end
    
    subgraph "Display"
        Decompile --> AddTab["addOrSwitchToTab()"]
        ExtractSimple --> AddTab
        AddTab --> ShowCode["Display in RSyntaxTextArea"]
    end
    
    class LoadFile,OpenClass,Extract,Decompile emphasis;
```

Sources: [src/us/deathmarine/luyten/Model.java:673-680](), [src/us/deathmarine/luyten/Model.java:314-391](), [src/us/deathmarine/luyten/Model.java:393-436]()

## 2. Core Decompilation Components

The decompilation process relies on several key components that interact with each other to transform bytecode into readable Java code.

```mermaid
classDiagram
    class Model {
        -MetadataSystem metadataSystem
        -DecompilerSettings settings
        -DecompilationOptions decompilationOptions
        +extractClassToTextPane()
        +extractSimpleFileEntryToTextPane()
        +openEntryByTreePath()
    }
    
    class OpenFile {
        -TypeDefinition type
        -RSyntaxTextArea textArea
        +decompile()
        +setContent()
    }
    
    class LuytenTypeLoader {
        +List~ITypeLoader~ typeLoaders
    }
    
    class MetadataSystem {
        +TypeReference lookupType()
        +TypeDefinition resolve()
    }
    
    class DecompilerSettings {
        +Language language
        +boolean isUnicodeOutputEnabled
    }
    
    Model --> OpenFile : creates
    Model --> MetadataSystem : uses
    Model --> DecompilerSettings : configures
    LuytenTypeLoader --> MetadataSystem : used by
    OpenFile --> TypeDefinition : holds
    OpenFile --> DecompilerSettings : uses
```

Sources: [src/us/deathmarine/luyten/Model.java:71-95]()

## 3. File Loading Process

Before decompilation can begin, Luyten must load the target file and prepare it for processing.

### 3.1. JAR/ZIP File Loading

When loading a JAR or ZIP file, Luyten creates a tree representation of its contents.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant Model
    participant JarFile
    participant TypeLoader
    
    User->>MainWindow: Select JAR/ZIP file
    MainWindow->>Model: loadFile(file)
    activate Model
    Model->>Model: closeFile() if open
    Model->>Model: loadTree()
    activate Model
    Model->>JarFile: new JarFile(file)
    JarFile-->>Model: jarFile
    Model->>JarFile: getJarEntryFilter()
    JarFile-->>Model: entries list
    Model->>Model: buildTreeFromMass(entries)
    Model->>TypeLoader: create JarTypeLoader
    Model->>Model: create State object
    deactivate Model
    Model-->>MainWindow: Tree view populated
    deactivate Model
```

Sources: [src/us/deathmarine/luyten/Model.java:673-680](), [src/us/deathmarine/luyten/Model.java:688-763]()

### 3.2. Building the Tree View

Luyten can build the tree view in two styles: directory-based or package explorer style.

```mermaid
flowchart TD
    subgraph "Tree Building"
        LoadTree["loadTree()"] --> CheckPref["Check preferences"]
        CheckPref -->|"Package explorer style"| FlatTree["buildFlatTreeFromMass()"]
        CheckPref -->|"Directory style"| DirTree["buildDirectoryTreeFromMass()"]
        FlatTree --> SetModel["Set tree model"]
        DirTree --> SetModel
    end
```

Sources: [src/us/deathmarine/luyten/Model.java:765-771](), [src/us/deathmarine/luyten/Model.java:773-893]()

## 4. Decompilation Process Details

When a user selects a class file from the tree view, Luyten initiates the decompilation process.

### 4.1. Opening a File from Tree

```mermaid
flowchart TD
    subgraph "File Opening Process"
        OpenEntry["openEntryByTreePath()"] --> BuildPath["Build file path"]
        BuildPath --> CheckType{".class file?"}
        CheckType -->|"Yes"| PrepDecomp["Prepare for decompilation"]
        CheckType -->|"No"| ExtractSimple["Extract as simple file"]
        
        PrepDecomp --> GetEntry["Get JarEntry"]
        GetEntry --> ExtractClass["Extract as class"]
        ExtractClass --> LookupType["TypeReference lookup"]
        LookupType --> ExtractToPane["extractClassToTextPane()"]
        
        ExtractSimple --> ReadFile["Read file content"]
        ReadFile --> Display["Display content"]
    end
```

Sources: [src/us/deathmarine/luyten/Model.java:314-391]()

### 4.2. Class Decompilation

The actual decompilation happens in the `extractClassToTextPane()` method and is performed within the `OpenFile` class's `decompile()` method.

```mermaid
sequenceDiagram
    participant Model
    participant OpenFile
    participant MetadataSystem
    participant ProcyonDecompiler as "Procyon Decompiler"
    participant RSyntaxTextArea
    
    Model->>MetadataSystem: lookupType(internalName)
    MetadataSystem-->>Model: TypeReference
    Model->>MetadataSystem: type.resolve()
    MetadataSystem-->>Model: TypeDefinition
    
    Model->>OpenFile: new OpenFile(title, path, theme, mainWindow)
    Model->>OpenFile: setDecompilerReferences(metadataSystem, settings, options)
    Model->>OpenFile: setType(resolvedType)
    Model->>OpenFile: decompile()
    
    activate OpenFile
    OpenFile->>ProcyonDecompiler: decompileType(resolvedType, output, options)
    ProcyonDecompiler-->>OpenFile: decompiled source code
    OpenFile->>RSyntaxTextArea: setText(source)
    OpenFile->>OpenFile: Apply syntax highlighting
    deactivate OpenFile
    
    Model->>Model: addOrSwitchToTab(openFile)
```

Sources: [src/us/deathmarine/luyten/Model.java:393-436]()

### 4.3. Simple File Extraction

For non-class files, Luyten reads the file content directly and displays it.

```mermaid
flowchart TD
    subgraph "Simple File Extraction"
        ExtractSimple["extractSimpleFileEntryToTextPane()"] --> OpenStream["Open InputStream"]
        OpenStream --> ReadContent["Read file content"]
        ReadContent --> DetectBinary["Detect if binary file"]
        DetectBinary -->|"Text file"| CreateOpenFile["Create OpenFile"]
        DetectBinary -->|"Binary file"| ThrowError["Throw FileIsBinaryException"]
        CreateOpenFile --> SetContent["Set content to OpenFile"]
        SetContent --> AddTab["Add or switch to tab"]
    end
```

Sources: [src/us/deathmarine/luyten/Model.java:438-495]()

## 5. Integration with Procyon Decompiler

Luyten uses the Procyon decompiler library to perform the actual decompilation. This integration is managed through several key classes.

### 5.1. Decompiler Configuration

```mermaid
classDiagram
    class DecompilerSettings {
        +boolean excludeNestedTypes
        +boolean flattenSwitchBlocks
        +boolean forceExplicitImports
        +boolean showSyntheticMembers
        +Language language
        +getSettings()
    }
    
    class DecompilationOptions {
        +DecompilerSettings settings
        +boolean fullDecompilation
        +setSettings()
    }
    
    class MetadataSystem {
        +lookupType()
        +resolve()
    }
    
    DecompilationOptions --> DecompilerSettings : contains
    Model --> DecompilerSettings : configures
    Model --> DecompilationOptions : creates
    Model --> MetadataSystem : uses
```

Sources: [src/us/deathmarine/luyten/Model.java:175-177]()

### 5.2. Type Resolution Process

```mermaid
flowchart TD
    subgraph "Type Resolution"
        LookupType["metadataSystem.lookupType()"] --> GetType["Get TypeReference"]
        GetType --> Resolve["type.resolve()"]
        Resolve --> TypeDef["TypeDefinition"]
        TypeDef --> Decompile["Decompile TypeDefinition"]
    end
```

Sources: [src/us/deathmarine/luyten/Model.java:393-436]()

## 6. Saving Decompiled Code

Luyten allows users to save decompiled files either individually or as a complete JAR with all files decompiled.

### 6.1. Saving Individual Files

```mermaid
flowchart TD
    subgraph "Single File Saving"
        SaveText["saveText()"] --> CreateThread["Create new Thread"]
        CreateThread --> OpenFile["Open FileOutputStream"]
        OpenFile --> CheckUnicode["Check Unicode setting"]
        CheckUnicode --> WriteContent["Write content to file"]
        WriteContent --> CloseFile["Close file"]
    end
```

Sources: [src/us/deathmarine/luyten/FileSaver.java:72-97]()

### 6.2. Saving All Decompiled Files

```mermaid
flowchart TD
    subgraph "Save All Process"
        SaveAll["saveAllDecompiled()"] --> CreateThread["Create new Thread"]
        CreateThread --> CheckType{"Check file type"}
        CheckType -->|"JAR/ZIP"| SaveJar["doSaveJarDecompiled()"]
        CheckType -->|".class"| SaveClass["doSaveClassDecompiled()"]
        CheckType -->|"other"| SaveUnknown["doSaveUnknownFile()"]
        
        SaveJar --> ProcessEntries["Process JAR entries"]
        ProcessEntries -->|".class file"| DecompileEntry["Decompile class file"]
        ProcessEntries -->|"other file"| CopyEntry["Copy file directly"]
        
        SaveClass --> ResolveType["Resolve type"]
        ResolveType --> DecompileClass["Decompile class"]
        DecompileClass --> SaveToFile["Save to file"]
        
        SaveUnknown --> CopyFile["Copy file directly"]
    end
```

Sources: [src/us/deathmarine/luyten/FileSaver.java:99-134](), [src/us/deathmarine/luyten/FileSaver.java:136-275]()

## 7. Technical Implementation Details

### 7.1. Procyon Decompiler Integration

Luyten tightly integrates with the Procyon decompiler, which provides the core decompilation functionality.

Key integration points:
- TypeLoader system for loading class definitions
- MetadataSystem for resolving types
- Language and DecompilerSettings for controlling decompilation behavior
- PlainTextOutput for capturing decompiled source code

Sources: [src/us/deathmarine/luyten/Model.java:57-66]()

### 7.2. Thread Management

Decompilation operations are executed in separate threads to prevent blocking the UI:

| Operation | Method | Thread Creation |
|---|---|---|
| Loading tree | `loadTree()` | New thread [Model.java:690-762]() |
| Opening class | `openEntryByTreePath()` | Called from thread [Model.java:277-281]() |
| Updating class | `updateOpenClass()` | New thread [Model.java:537-552]() |
| Saving file | `saveText()` | New thread [FileSaver.java:73-96]() |
| Saving all files | `saveAllDecompiled()` | New thread [FileSaver.java:100-133]() |

Sources: [src/us/deathmarine/luyten/Model.java:277-281](), [src/us/deathmarine/luyten/Model.java:537-552](), [src/us/deathmarine/luyten/FileSaver.java:73-96]()

### 7.3. File Size Limitations

Luyten implements file size checks to prevent processing extremely large files:

```java
private static final long MAX_JAR_FILE_SIZE_BYTES = 10_000_000_000L;
private static final long MAX_UNPACKED_FILE_SIZE_BYTES = 10_000_000L;
```

If a file exceeds these limits, Luyten throws a `TooLargeFileException`.

Sources: [src/us/deathmarine/luyten/Model.java:74-75]()

## 8. Decompilation Process Summary

```mermaid
flowchart TB
    subgraph "Complete Decompilation Process"
        Start["User selects file"] --> Load["Load file"]
        Load --> BuildTree["Build tree view"]
        BuildTree --> SelectClass["User selects class"]
        SelectClass --> OpenEntry["openEntryByTreePath()"]
        OpenEntry --> IsClass{".class file?"}
        
        IsClass -->|"Yes"| Extract["extractClassToTextPane()"]
        IsClass -->|"No"| ExtractSimple["extractSimpleFileEntryToTextPane()"]
        
        Extract --> ResType["Resolve TypeDefinition"]
        ResType --> CreateOpenFile["Create OpenFile"]
        CreateOpenFile --> Decompile["OpenFile.decompile()"]
        Decompile --> Display["Display in tab"]
        
        ExtractSimple --> ReadContent["Read file content"]
        ReadContent --> IsBinary{"Is binary?"}
        IsBinary -->|"No"| DisplayText["Display as text"]
        IsBinary -->|"Yes"| ShowError["Show binary file error"]
        
        DisplayText --> Display
    end
```

Sources: [src/us/deathmarine/luyten/Model.java:314-495]()

The decompilation process in Luyten represents a sophisticated workflow that combines file handling, metadata resolution, bytecode analysis, and code presentation to deliver a seamless Java decompiler application. By integrating with the Procyon decompiler library, Luyten provides robust decompilation capabilities while maintaining a responsive user interface through strategic thread management.

---

# Page: Decompiler Settings

# Decompiler Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/ConfigSaver.java](src/us/deathmarine/luyten/ConfigSaver.java)
- [src/us/deathmarine/luyten/MainMenuBar.java](src/us/deathmarine/luyten/MainMenuBar.java)

</details>



## Purpose and Scope

This page documents the configurable settings in Luyten that affect the decompilation process and output. These settings allow users to customize how Java bytecode is transformed into readable source code. For information about the overall decompilation process, see [Decompilation Process](#5.1), and for details on output formats, see [Output Formats](#5.3).

## Overview of Decompiler Settings

Luyten provides numerous configuration options that control how the Procyon decompiler behaves when converting Java bytecode back to source code. These settings are accessible via the "Settings" menu in the main application window and are persisted between sessions.

```mermaid
flowchart TD
    subgraph "Decompiler Settings System"
        direction TB
        UI["UI Components"]
        Storage["Settings Storage"]
        Procyon["Procyon Decompiler"]
        
        UI --> |"User changes settings"| Storage
        Storage --> |"Load/Save"| OS["OS Preferences"]
        Storage --> |"Configure"| Procyon
        Procyon --> |"Apply during decompilation"| Output["Decompiled Output"]
    end
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:424-526](), [src/us/deathmarine/luyten/ConfigSaver.java:135-157]()

## Settings Categories

The decompiler settings in Luyten can be categorized into four main groups:

```mermaid
flowchart LR
    root["Decompiler Settings"]
    code["Code Structure Settings"]
    lang["Language Settings"]
    dbg["Debug Information Settings"]
    type["Type System Settings"]
    
    root --> code
    root --> lang
    root --> dbg
    root --> type
    
    code --> flatten["Flatten Switch Blocks"]
    code --> imports["Force Explicit Imports"]
    
    type --> explicit["Force Explicit Types"]
    type --> casts["Retain Redundant Casts"]
    
    dbg --> linenum["Show Debug Line Numbers"]
    dbg --> diagnost["Include Error Diagnostics"]
    dbg --> bytecode["Show Line Numbers In Bytecode"]
    
    lang --> java["Java"]
    lang --> bytecode2["Bytecode"]
    lang --> ast["Bytecode AST"]
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:438-526]()

## Available Settings

### Code Structure Settings

| Setting | Description | Default |
|---------|-------------|---------|
| Flatten Switch Blocks | Transforms complex switch statement patterns into simpler, flattened structures | Disabled |
| Force Explicit Imports | Always uses explicit import statements rather than using fully qualified names | Disabled |
| Show Synthetic Members | Displays compiler-generated members (methods and fields) | Disabled |
| Exclude Nested Types | Prevents nested types from being decompiled with their parent class | Disabled |
| Unicode Replacement | Replaces Unicode escape sequences with actual Unicode characters | Disabled |

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:438-471]()

### Type System Settings

| Setting | Description | Default |
|---------|-------------|---------|
| Force Explicit Types | Always displays full type information even when it could be inferred | Disabled |
| Retain Redundant Casts | Preserves type casts even when they are not strictly necessary | Disabled |

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:448-466]()

### Debug Information Settings

| Setting | Description | Default |
|---------|-------------|---------|
| Show Debug Line Numbers | Displays original source line numbers if available in the bytecode | Disabled |
| Include Error Diagnostics | Shows detailed error information when decompilation problems occur | Disabled |
| Show Line Numbers In Bytecode | Includes line number information when displaying bytecode | Disabled |

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:473-525]()

### Output Language Settings

Luyten supports multiple output languages or representations, each offering a different view of the bytecode:

| Language | Description |
|----------|-------------|
| Java | Standard Java source code output (default) |
| Bytecode | Raw JVM bytecode instructions in a readable format |
| Bytecode AST | Abstract Syntax Tree representation of the bytecode |

Additionally, there are debug languages available in a submenu for more specialized analysis.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:487-520]()

## Settings Management Architecture

The settings system in Luyten follows a well-defined architecture that connects the UI with the storage mechanism and the Procyon decompiler:

```mermaid
classDiagram
    class MainMenuBar {
        -DecompilerSettings settings
        -buildSettingsMenu()
        -populateSettingsFromSettingsMenu()
    }
    
    class ConfigSaver {
        -DecompilerSettings decompilerSettings
        +loadConfig()
        +saveConfig()
        +getDecompilerSettings()
    }
    
    class DecompilerSettings {
        -boolean flattenSwitchBlocks
        -boolean forceExplicitImports
        -boolean showSyntheticMembers
        -boolean excludeNestedTypes
        -boolean forceExplicitTypeArguments
        -boolean retainRedundantCasts
        -boolean includeErrorDiagnostics
        -boolean unicodeOutputEnabled
        -Language language
    }
    
    MainMenuBar --> ConfigSaver: uses
    ConfigSaver --> DecompilerSettings: manages
    MainMenuBar --> DecompilerSettings: configures
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:71-73](), [src/us/deathmarine/luyten/ConfigSaver.java:31-32](), [src/us/deathmarine/luyten/ConfigSaver.java:208-210]()

## Settings Persistence

Decompiler settings are stored persistently using the Java Preferences API. This allows user configurations to be preserved between application sessions.

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant CS as "ConfigSaver"
    participant Prefs as "Java Preferences API"
    participant OS as "OS Registry/Preferences"
    
    Note over UI, OS: Settings Loading (Application Start)
    CS->>Prefs: Request settings
    Prefs->>OS: Read from system storage
    OS-->>Prefs: Return saved values
    Prefs-->>CS: Return preferences
    CS-->>UI: Apply loaded settings
    
    Note over UI, OS: Settings Saving
    UI->>CS: User changes setting
    CS->>Prefs: Save updated settings
    Prefs->>OS: Store in system location
```

On Windows, settings are stored in the registry under `HKEY_CURRENT_USER/Software/JavaSoft/Prefs/us/deathmarine/luyten`. On other platforms, they are stored in platform-specific preference locations.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:135-157](), [src/us/deathmarine/luyten/ConfigSaver.java:59-97]()

## Effect on Decompiled Output

Different settings combinations can significantly alter the appearance and structure of the decompiled code. Here are some examples of how specific settings affect the output:

### Force Explicit Imports

When enabled, this setting ensures all used classes are explicitly imported, rather than using fully qualified names within the code.

With explicit imports disabled:
```java
public class Example {
    public java.util.List<java.lang.String> getItems() {
        return new java.util.ArrayList<java.lang.String>();
    }
}
```

With explicit imports enabled:
```java
import java.util.ArrayList;
import java.util.List;

public class Example {
    public List<String> getItems() {
        return new ArrayList<String>();
    }
}
```

### Force Explicit Types

When enabled, type arguments are always explicitly specified, even when they could be inferred by the compiler.

With explicit types disabled:
```java
Map<String, Integer> map = new HashMap<>();
```

With explicit types enabled:
```java
Map<String, Integer> map = new HashMap<String, Integer>();
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:448-451]()

## Settings UI Implementation

The decompiler settings are exposed to users through checkbox menu items in the Settings menu. When a user changes a setting, the new value is immediately applied to the `DecompilerSettings` object and saved to persistent storage.

The settings menu is built dynamically when the application starts, and each menu item is connected to an action listener that updates the corresponding setting:

```mermaid
flowchart TD
    MenuItem["Settings Menu Item"] -->|"Action Event"| Listener["Action Listener"]
    Listener -->|"Update"| Settings["DecompilerSettings Object"]
    Listener -->|"Trigger"| Refresh["Refresh Decompiled View"]
    Settings -->|"Configure"| Decompiler["Procyon Decompiler"]
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:424-436](), [src/us/deathmarine/luyten/MainMenuBar.java:591-630]()

## Conclusion

The decompiler settings in Luyten provide a powerful way to customize how Java bytecode is transformed into readable source code. By adjusting these settings, users can optimize the output for different purposes, whether that's making the code more readable, preserving more details from the original bytecode, or examining the low-level structure of compiled Java classes.

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/FileSaver.java](src/us/deathmarine/luyten/FileSaver.java)
- [src/us/deathmarine/luyten/JFontChooser.java](src/us/deathmarine/luyten/JFontChooser.java)
- [src/us/deathmarine/luyten/OpenFile.java](src/us/deathmarine/luyten/OpenFile.java)

</details>



## Purpose and Scope

This document describes the various output formats and display options available in the Luyten decompiler. It covers how Luyten displays and formats decompiled code in the user interface, the syntax highlighting capabilities for different file types, and how code can be exported to files. For information about configurable decompiler settings that affect the output content, see [Decompiler Settings](#5.2).

## Supported File Types and Syntax Highlighting

Luyten supports a wide variety of file types with appropriate syntax highlighting. When a file is opened, Luyten determines the appropriate syntax highlighting mode based on the file extension.

```mermaid
flowchart TD
    F["File"] --> E["File Extension Detection"]
    
    E --> Java["Java Files
    .java, .class"]
    E --> Markup["Markup Files
    .xml, .html, .htm"]
    E --> Script["Script Files
    .js, .php, .py, .rb, .lua"]
    E --> Config["Config Files
    .properties, .json, .yaml"]
    E --> Other["Other Files
    .c, .cpp, .css, etc."]
    
    Java --> SH["Syntax Highlighting Engine
    RSyntaxTextArea"]
    Markup --> SH
    Script --> SH
    Config --> SH
    Other --> SH
    
    SH --> Display["Display in UI"]
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:103-147]()

The table below shows the file extensions supported by Luyten and their corresponding syntax highlighting mode:

| File Extension | Syntax Highlighting Mode |
|----------------|--------------------------|
| .java, .class | Java |
| .xml, .rss, .project, .classpath | XML |
| .h, .c | C |
| .cpp | C++ |
| .sql | SQL |
| .js | JavaScript |
| .php, .php5, .phtml | PHP |
| .html, .htm, .xhtm, .xhtml | HTML |
| .lua | Lua |
| .bat | Windows Batch |
| .pl | Perl |
| .sh | Unix Shell |
| .css | CSS |
| .json | JSON |
| .ini | INI |
| .yaml, .yml | YAML |
| .rb | Ruby |
| .make, .mak | Makefile |
| .py | Python |
| .properties, .prop | Properties |
| Others | Plain Text |

Sources: [src/us/deathmarine/luyten/OpenFile.java:103-147]()

## Display Formats

### Syntax Highlighting

Luyten uses the RSyntaxTextArea library to provide syntax highlighting for various programming languages. The syntax highlighting enhances code readability by coloring different code elements (keywords, comments, strings, etc.) according to their type.

The highlighting mode is automatically set based on the file extension when a file is opened:

```mermaid
sequenceDiagram
    participant "MainWindow" as MW
    participant "OpenFile" as OF
    participant "RSyntaxTextArea" as RSTA
    
    MW->>OF: "new OpenFile(name, path, theme, mainWindow)"
    Note over OF: Determine file type from extension
    alt Java file
        OF->>RSTA: "setSyntaxEditingStyle(SYNTAX_STYLE_JAVA)"
    else XML file
        OF->>RSTA: "setSyntaxEditingStyle(SYNTAX_STYLE_XML)"
    else JavaScript file
        OF->>RSTA: "setSyntaxEditingStyle(SYNTAX_STYLE_JAVASCRIPT)"
    else Other formats
        OF->>RSTA: "setSyntaxEditingStyle(appropriate_style)"
    end
    OF->>RSTA: "apply theme"
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:86-147]()

### Font Customization

Luyten allows users to customize the font used for displaying code. This is handled through the `JFontChooser` component, which provides a dialog for selecting font family, style, and size.

```mermaid
flowchart TD
    UI["User Interface"] --> FC["Font Chooser Dialog"]
    FC --> FF["Font Family Selection"]
    FC --> FS["Font Style Selection"]
    FC --> FSZ["Font Size Selection"]
    
    FF --> APPLY["Apply Font Settings"]
    FS --> APPLY
    FSZ --> APPLY
    
    APPLY --> TA["Text Area Display"]
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:154-170](), [src/us/deathmarine/luyten/JFontChooser.java]()

### Navigation Links in Java Code

When decompiling Java classes, Luyten can generate clickable navigation links in the code, which allow users to navigate between related types and members.

```mermaid
flowchart TD
    User["User"] -->|"Opens class file"| Decompile["Decompilation Process"]
    
    Decompile -->|"With navigation links"| Links["Enable Navigation Links
    decompileWithNavigationLinks()"]
    
    Decompile -->|"Without navigation links"| NoLinks["Disable Navigation Links
    decompileWithoutLinks()"]
    
    Links --> LP["LinkProvider processes links"]
    LP --> Build["Build selection to unique string map"]
    Build --> Cache["Clear links cache"]
    Cache --> Enable["Enable hyperlinks in text area"]
    
    NoLinks --> Plain["Plain text output
    without clickable elements"]
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:462-498]()

## Export Formats

Luyten provides functionality to save decompiled code to disk in various formats.

### Single File Export

Individual files can be saved directly to disk with their original format preserved:

```mermaid
flowchart TD
    UI["User Interface"] -->|"Save current file"| ST["saveText()"]
    
    ST --> UNI["Check Unicode setting"]
    UNI --> Create["Create file output stream"]
    Create --> Write["Write text content"]
    Write --> Close["Close stream"]
```

Sources: [src/us/deathmarine/luyten/FileSaver.java:72-97]()

### Bulk Export (JAR/ZIP files)

Luyten can also decompile and save all classes from a JAR or ZIP file:

```mermaid
flowchart TD
    UI["User Interface"] -->|"Save All"| SAD["saveAllDecompiled()"]
    
    SAD -->|"JAR/ZIP file"| JAR["doSaveJarDecompiled()"]
    SAD -->|"Class file"| CLASS["doSaveClassDecompiled()"]
    SAD -->|"Other file"| UNK["doSaveUnknownFile()"]
    
    JAR --> Create["Create output ZIP stream"]
    JAR --> Process["Process each entry"]
    Process -->|"Class file"| DecClass["Decompile class to Java"]
    Process -->|"Other file"| CopyFile["Copy file as-is"]
    DecClass --> Add["Add to output ZIP"]
    CopyFile --> Add
    
    CLASS --> Decomp["Decompile using Procyon"]
    Decomp --> Save["Save to file"]
    
    UNK --> Copy["Copy file content"]
```

Sources: [src/us/deathmarine/luyten/FileSaver.java:99-275]()

### Unicode Support

Luyten supports Unicode in exported files, which can be enabled through decompiler settings:

```mermaid
flowchart TD
    Settings["Decompiler Settings"] --> Unicode["Unicode Output Setting"]
    
    Unicode -->|"Enabled"| UTF8["Create UTF-8 Writer"]
    Unicode -->|"Disabled"| Default["Create Default Writer"]
    
    UTF8 --> Output["Write to Output"]
    Default --> Output
```

Sources: [src/us/deathmarine/luyten/FileSaver.java:80-81](), [src/us/deathmarine/luyten/FileSaver.java:188-189](), [src/us/deathmarine/luyten/FileSaver.java:257-258]()

## Decompilation Options Affecting Output

The output of the decompiler is influenced by various settings in the `DecompilerSettings` class. These settings are cloned when saving files to ensure consistent output:

```mermaid
flowchart TD
    Save["File Save Process"] --> Clone["Clone current DecompilerSettings"]
    
    Clone --> Settings["Apply settings to decompilation"]
    Settings --> Options["Various Output Options"]
    
    Options --> Nested["Exclude Nested Types"]
    Options --> Flatten["Flatten Switch Blocks"]
    Options --> Imports["Force Explicit Imports"]
    Options --> TypeArgs["Force Explicit Type Arguments"]
    Options --> Header["Output File Header Text"]
    Options --> Language["Output Language"]
    Options --> Unicode["Unicode Output"]
    Options --> LineNums["Show Debug Line Numbers"]
    
    Settings --> Export["Export with applied settings"]
```

Sources: [src/us/deathmarine/luyten/FileSaver.java:277-304]()

## Technical Implementation

### Output Format Selection

The Luyten decompiler determines how to display content based on the file extension and decompiler settings. The primary class responsible for this is `OpenFile`, which configures the display based on file type:

```mermaid
classDiagram
    class OpenFile {
        +RSyntaxTextArea textArea
        +RTextScrollPane scrollPane
        +String name
        +String path
        +DecompilerSettings settings
        +TypeDefinition type
        +decompile()
        +decompileWithNavigationLinks()
        +decompileWithoutLinks()
        +setContent(String)
    }
    
    class FileSaver {
        +saveText(String, File)
        +saveAllDecompiled(File, File)
        +doSaveJarDecompiled(File, File)
        +doSaveClassDecompiled(File, File)
        +doSaveUnknownFile(File, File)
        +cloneSettings()
    }
    
    OpenFile --> FileSaver: uses for export
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:49-844](), [src/us/deathmarine/luyten/FileSaver.java:45-334]()

### Display Pipeline

The following diagram illustrates how content flows through the Luyten display pipeline:

```mermaid
flowchart LR
    Input["Input File"] --> Model["Model.java"]
    Model --> TypeDef["TypeDefinition"]
    
    TypeDef --> Decompiler["Procyon Decompiler"]
    Decompiler --> Mode{{"Output Mode"}}
    
    Mode -->|"Java with links"| Links["DecompilerLinkProvider"]
    Mode -->|"Plain text"| Plain["PlainTextOutput"]
    
    Links --> NavLinks["Process Navigation Links"]
    NavLinks --> Content["Set Content in TextArea"]
    
    Plain --> Content
    
    Content --> Highlight["Apply Syntax Highlighting"]
    Highlight --> Display["Display in UI"]
```

Sources: [src/us/deathmarine/luyten/OpenFile.java:462-498]()

### Export Pipeline

The export process follows a similar pipeline but writes to files instead of displaying in the UI:

```mermaid
flowchart LR
    Input["Input File"] --> Type{{"File Type"}}
    
    Type -->|"JAR/ZIP"| JAR["Process JAR/ZIP"]
    Type -->|"Class File"| Class["Process Class"]
    Type -->|"Other"| Other["Copy File"]
    
    JAR --> Entry["For Each Entry"]
    Entry -->|"Class File"| Decompile["Decompile to Java"]
    Entry -->|"Other File"| Copy["Copy File"]
    
    Decompile --> OutputJAR["Add to Output JAR"]
    Copy --> OutputJAR
    
    Class --> SingleDecompile["Decompile Class"]
    SingleDecompile --> SaveFile["Save to File"]
    
    Other --> CopyFile["Copy to File"]
```

Sources: [src/us/deathmarine/luyten/FileSaver.java:99-275]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [pom.xml](pom.xml)

</details>



This document provides detailed information about the build system, packaging process, and deployment options for the Luyten decompiler. It covers how to build the application from source code using Maven and explains the cross-platform packaging mechanisms.

For information about dependencies and external libraries, see [Dependency Structure](#2.3). For platform-specific features, see [Platform-specific Features](#8).

## Overview of Build System

Luyten uses Maven as its build system to manage dependencies, compile the source code, and create deployable artifacts for multiple platforms. The build process is configured to produce platform-specific executables for Windows and macOS, as well as a cross-platform JAR file.

```mermaid
flowchart TD
    subgraph "Build Process"
        direction TB
        source["Source Code"]
        compile["Compilation"]
        package["Packaging"]
        artifacts["Build Artifacts"]
        
        source --> compile
        compile --> package
        package --> artifacts
    end
    
    subgraph "Artifacts"
        direction TB
        jar["JAR File
        luyten-{version}.jar"]
        exe["Windows Executable
        luyten-{version}.exe"]
        app["macOS Application Bundle
        Luyten.app"]
        zip["macOS ZIP Archive
        luyten-OSX-{version}.zip"]
    end
    
    artifacts --> jar
    artifacts --> exe
    artifacts --> app
    artifacts --> zip
```

Sources: [pom.xml:55-316](), [ReadMe.md:8-14]()

## Building from Source

### Prerequisites

To build Luyten from source, you need:

1. Java Development Kit (JDK) 7 or higher
2. Maven 3.x
3. Git (to clone the repository)

### Build Process

1. Clone the repository:
   ```
   git clone https://github.com/deathmarine/Luyten.git
   ```

2. Navigate to the project directory:
   ```
   cd Luyten
   ```

3. Build using Maven:
   ```
   mvn clean install
   ```

This will compile the code and create all deployment artifacts in the `target` directory.

Sources: [ReadMe.md:8-14](), [pom.xml:55-316]()

## Maven Configuration

The Maven configuration for Luyten is defined in the `pom.xml` file. Key settings include:

```mermaid
flowchart TB
    subgraph "Maven POM Structure"
        direction TB
        projectInfo["Project Information
        - GroupId: us.deathmarine
        - ArtifactId: luyten
        - Version: 0.7.0"]
        
        dependencies["Dependencies"]
        buildConfig["Build Configuration"]
        plugins["Build Plugins"]
        
        projectInfo --> dependencies
        projectInfo --> buildConfig
        buildConfig --> plugins
    end
    
    subgraph "Build Phases"
        direction LR
        compile["compile"]
        process["process-resources"]
        package["package"]
        
        compile --> process
        process --> package
    end
    
    plugins --> compile
    plugins --> process
    plugins --> package
```

Sources: [pom.xml:1-5](), [pom.xml:55-316]()

### Project Configuration

The project is configured with the following parameters:

| Parameter | Value |
|-----------|-------|
| Group ID | us.deathmarine |
| Artifact ID | luyten |
| Version | 0.7.0 |
| Source Directory | src |
| Java Version | 1.7 |

Sources: [pom.xml:1-5](), [pom.xml:56-57](), [pom.xml:96-99]()

### Maven Plugins

The build process uses several Maven plugins to handle different aspects of compilation and packaging:

| Plugin | Purpose |
|--------|---------|
| maven-compiler-plugin | Compiles Java source code with JDK 1.7 compatibility |
| maven-shade-plugin | Creates an uber JAR containing all dependencies |
| launch4j-maven-plugin | Creates a Windows executable (.exe) file |
| download-maven-plugin | Downloads universalJavaApplicationStub for macOS app support |
| maven-antrun-plugin | Builds the macOS application bundle (.app) |

Sources: [pom.xml:93-258]()

## Packaging Process

Luyten is packaged into several formats to support different platforms and distribution methods.

```mermaid
flowchart TD
    subgraph "Main Build"
        mavenCompile["Maven Compile Phase"] -->
        jarPackaging["JAR Packaging"]
    end
    
    jarPackaging --> uberJar["Uber JAR Creation
    (maven-shade-plugin)"]
    
    uberJar --> winExe["Windows EXE Creation
    (launch4j-maven-plugin)"]
    
    uberJar --> macDownload["Download macOS Application Stub
    (download-maven-plugin)"]
    
    macDownload --> macBundle["macOS App Bundle Creation
    (maven-antrun-plugin + jarbundler)"]
    
    macBundle --> macZip["macOS ZIP Archive Creation"]
```

Sources: [pom.xml:101-258]()

### JAR Packaging

The primary artifact is a Java Archive (JAR) file that contains all necessary dependencies (an "uber JAR"):

- The Maven Shade Plugin is used to create the JAR file with all dependencies embedded
- The main class is set to `us.deathmarine.luyten.Luyten`
- The JAR file is named `luyten-{version}.jar`

Sources: [pom.xml:101-121]()

### Windows Executable

For Windows users, a native executable (.exe) file is created:

- The Launch4j Maven plugin is used to wrap the JAR file into an executable
- Configuration includes:
  - Icon file (`luyten.ico`)
  - JRE requirements (versions 1.7.0 to 1.8.0)
  - Memory settings (128MB initial, 1024MB maximum heap)
  - Application metadata (version info, description, etc.)
- The exe file is named `luyten-{version}.exe`

Sources: [pom.xml:147-187]()

### macOS Application Bundle

For macOS users, a native application bundle (.app) is created:

```mermaid
flowchart TD
    subgraph "macOS App Bundle Creation"
        universalStub["Download universalJavaApplicationStub"] -->
        jarbundler["Create .app Bundle with JarBundler"]
        
        jarbundler --> bundleContents["Bundle Contents:
        - JAR file
        - Application stub
        - Icon file (luyten.icns)
        - Document type associations
        - Metadata"]
        
        bundleContents --> zipArchive["Create ZIP Archive"]
    end
    
    subgraph "Document Type Associations"
        classFile["Class File (.class)"]
        javaFile["Java File (.java)"]
        jarFile["JAR File (.jar)"]
        warFile["WAR File (.war)"]
        earFile["EAR File (.ear)"]
        zipFile["ZIP File (.zip)"]
    end
    
    bundleContents --- classFile
    bundleContents --- javaFile
    bundleContents --- jarFile
    bundleContents --- warFile
    bundleContents --- earFile
    bundleContents --- zipFile
```

The macOS packaging process:

1. Downloads the universalJavaApplicationStub for macOS compatibility
2. Uses JarBundler via the Maven Antrun plugin to create the .app package
3. Sets the main class to `us.deathmarine.luyten.LuytenOsx` (macOS-specific entry point)
4. Configures document type associations for various file types (.class, .java, .jar, etc.)
5. Creates a ZIP archive of the .app bundle for distribution

Sources: [pom.xml:188-258]()

## Dependency Management

Maven handles all dependency management for Luyten. The key dependencies are:

```mermaid
flowchart TD
    subgraph "Luyten Dependencies"
        procyon["Procyon Components
        - procyon-core (0.5.36)
        - procyon-expressions (0.5.36)
        - procyon-reflection (0.5.36)
        - procyon-compilertools (0.5.36)"]
        
        rsyntaxtextarea["RSyntaxTextArea
        (3.0.2)"]
        
        appleExt["AppleJavaExtensions
        (1.4)"]
        
        buildDeps["Build-time Dependencies
        - jarbundler-core (3.3.0)"]
    end
    
    procyon -->|"Decompilation Engine"| luyten
    rsyntaxtextarea -->|"Syntax Highlighting"| luyten
    appleExt -->|"macOS Integration"| luyten
    buildDeps -->|"macOS Packaging"| luyten
    
    luyten["Luyten Application"]
```

Sources: [pom.xml:6-44](), [pom.xml:251-257]()

### Main Runtime Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| procyon-core | 0.5.36 | Core functionality of the Procyon decompiler |
| procyon-expressions | 0.5.36 | Expression handling for the decompiler |
| procyon-reflection | 0.5.36 | Reflection support for the decompiler |
| procyon-compilertools | 0.5.36 | Compiler tools for bytecode analysis |
| RSyntaxTextArea | 3.0.2 | Syntax highlighting and text editing component |
| AppleJavaExtensions | 1.4 | Support for macOS-specific functionality |

Sources: [pom.xml:6-44]()

### Build-time Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| jarbundler-core | 3.3.0 | Creation of macOS application bundles |

Sources: [pom.xml:251-257]()

## Build Artifacts

The build process generates several artifacts for distribution:

| Artifact | Filename | Description |
|----------|----------|-------------|
| Library JAR | luyten-{version}-lib.jar | JAR containing only Luyten code (without dependencies) |
| Uber JAR | luyten-{version}.jar | Self-contained executable JAR with all dependencies |
| Windows Executable | luyten-{version}.exe | Native Windows executable |
| macOS App Bundle | Luyten.app | Native macOS application bundle |
| macOS Archive | luyten-OSX-{version}.zip | ZIP archive of the macOS application |

Sources: [pom.xml:57](), [pom.xml:112](), [pom.xml:160](), [pom.xml:223](), [pom.xml:241-246]()

## Java Version Compatibility

Luyten is built to be compatible with Java 7 and 8:

- Source and target compatibility is set to Java 7
- Windows executable targets JRE versions 1.7.0 to 1.8.0
- macOS application requires Java 7 or newer ("1.7+")

Sources: [pom.xml:96-99](), [pom.xml:168-169](), [pom.xml:231]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)

</details>



## Purpose and Scope

This document details the Maven build configuration for the Luyten decompiler project. It covers the project's dependencies, build plugins, cross-platform packaging options, and the overall build process. For information about how the packaged applications work on different operating systems, see [Cross-platform Packaging](#6.2).

## Overview of Build System

Luyten uses Apache Maven as its build system. The entire build configuration is defined in the project's `pom.xml` file, which specifies project metadata, dependencies, build plugins, and packaging instructions.

```mermaid
flowchart TB
    subgraph "Maven Build Process"
        SRC["Source Code<br>(Java 1.7)"]
        POM["Maven POM<br>(pom.xml)"]
        COMP["Compilation"]
        PACK["Packaging"]
        
        SRC --> COMP
        POM --> COMP
        COMP --> PACK
        
        subgraph "Build Artifacts"
            JAR["JAR File<br>(luyten-0.7.0.jar)"]
            EXE["Windows Executable<br>(luyten-0.7.0.exe)"]
            APP["macOS App Bundle<br>(Luyten.app)"]
            ZIP["macOS App Zip<br>(luyten-OSX-0.7.0.zip)"]
        end
        
        PACK --> JAR
        PACK --> EXE
        PACK --> APP
        APP --> ZIP
    end
```

Sources: [pom.xml:55-316]()

## Project Configuration

The basic project configuration defines the project's identity, version, and sets up the source directory structure.

| Element | Value | Description |
|---------|-------|-------------|
| Group ID | `us.deathmarine` | Project's namespace |
| Artifact ID | `luyten` | Project's name |
| Version | `0.7.0` | Current version |
| Source Directory | `src` | Main source code location |
| Java Version | 1.7 | Source and target compatibility |

Sources: [pom.xml:1-5](), [pom.xml:56-57](), [pom.xml:93-100]()

## Dependencies

Luyten relies on several external libraries to provide its functionality. These dependencies are automatically downloaded and included in the build process.

```mermaid
flowchart LR
    LUYTEN["Luyten"]
    
    subgraph "UI Components"
        RSYNTAX["RSyntaxTextArea<br>v3.0.2"]
        APPLE["AppleJavaExtensions<br>v1.4"]
    end
    
    subgraph "Decompilation Engine"
        CORE["procyon-core<br>v0.5.36"]
        EXPR["procyon-expressions<br>v0.5.36"]
        REFL["procyon-reflection<br>v0.5.36"]
        COMP["procyon-compilertools<br>v0.5.36"]
    end
    
    LUYTEN --> RSYNTAX
    LUYTEN --> APPLE
    LUYTEN --> CORE
    LUYTEN --> EXPR
    LUYTEN --> REFL
    LUYTEN --> COMP
```

### Primary Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| RSyntaxTextArea | 3.0.2 | Provides syntax highlighting for the decompiled Java code |
| AppleJavaExtensions | 1.4 | Enables macOS-specific integration features |
| Procyon (multiple artifacts) | 0.5.36 | Provides the core decompilation functionality |

Sources: [pom.xml:6-43]()

## Build Plugins

Maven plugins extend the build process to handle compilation, packaging, and platform-specific executable creation.

### Core Build Plugins

1. **Maven Compiler Plugin**
   - Configures Java compilation with source and target compatibility of Java 1.7

2. **Maven Shade Plugin**
   - Creates an uber-JAR that includes all dependencies
   - Sets the main class to `us.deathmarine.luyten.Luyten` for direct execution
   - Produces the final JAR named `luyten-0.7.0.jar`

Sources: [pom.xml:93-121]()

### Cross-platform Packaging Plugins

```mermaid
flowchart TB
    JAR["Uber JAR<br>(luyten-0.7.0.jar)"]
    
    subgraph "Windows Packaging"
        LAUNCH4J["Launch4j Maven Plugin"]
        EXE["Windows Executable<br>(luyten-0.7.0.exe)"]
    end
    
    subgraph "macOS Packaging"
        DOWNLOAD["Download Maven Plugin"]
        ANTRUN["Maven Antrun Plugin"]
        JARBUNDLER["JarBundler"]
        STUB["universalJavaApplicationStub"]
        APP["macOS App Bundle<br>(Luyten.app)"]
        ZIP["macOS App Zip<br>(luyten-OSX-0.7.0.zip)"]
    end
    
    JAR --> LAUNCH4J
    LAUNCH4J --> EXE
    
    JAR --> JARBUNDLER
    DOWNLOAD --> STUB
    STUB --> JARBUNDLER
    ANTRUN --> JARBUNDLER
    JARBUNDLER --> APP
    APP --> ZIP
```

1. **Launch4j Maven Plugin**
   - Creates a Windows executable (.exe) file
   - Configures application metadata, icon, and JRE requirements
   - Specifies memory allocation (128MB initial, 1024MB max)
   - JRE version range: 1.7.0 - 1.8.0

2. **macOS Application Bundle Creation**
   - **Download Maven Plugin**: Downloads the universalJavaApplicationStub script
   - **Maven Antrun Plugin with JarBundler**: 
     - Creates a macOS application bundle (.app)
     - Configures application metadata, icon, and document types
     - Sets the main class to `us.deathmarine.luyten.LuytenOsx` for macOS-specific features
     - Creates a zip archive of the app bundle for distribution

Sources: [pom.xml:147-258]()

## Eclipse IDE Integration

The POM includes configuration to support development in Eclipse IDE through the M2E (Maven to Eclipse) plugin. This configuration prevents Eclipse from displaying certain Maven plugin execution warnings.

Sources: [pom.xml:261-314]()

## Building the Project

### Requirements

- Java Development Kit (JDK) 1.7 or higher
- Apache Maven 3.x
- Internet connection (for downloading dependencies)

### Build Process

When Maven builds the project, it follows these steps:

1. Compiles the Java source files
2. Downloads and includes dependencies
3. Creates the main uber-JAR file with all dependencies
4. Creates platform-specific executables:
   - Windows .exe file
   - macOS .app bundle and zip archive

### Build Commands

Standard Maven commands can be used to build the project:

```
mvn clean         # Clean previous build artifacts
mvn compile       # Compile source code
mvn package       # Create JAR and platform-specific packages
mvn install       # Install artifacts to local Maven repository
```

Sources: [pom.xml:55-316]()

## Legacy Build Configuration

The POM file contains commented-out sections that represent previous build approaches:

1. A commented Maven Assembly Plugin configuration that was replaced by the Maven Shade Plugin for creating the uber-JAR
2. A commented Maven Install Plugin configuration for manually installing the Procyon decompiler JAR

These sections are maintained for reference but are not active in the current build process.

Sources: [pom.xml:72-92](), [pom.xml:122-146]()

---

# Page: Cross-platform Packaging

# Cross-platform Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/resources/Luyten.icns](src/resources/Luyten.icns)

</details>



## Purpose and Scope

This page documents how Luyten is packaged for distribution across different operating systems. It covers the Maven-based build system used to create platform-specific packages from a single codebase. For information about the overall build configuration, see [Build Configuration](#6.1), and for details about dependencies, see [Dependencies](#6.3).

## Overview of Cross-platform Packaging

Luyten employs a multi-stage build process that creates platform-specific application packages from a single Java codebase. The packaging process is managed entirely through Maven plugins configured in the project's POM file.

```mermaid
flowchart TD
    subgraph "Cross-platform Packaging Process"
        direction TB
        SourceCode["Source Code"] --> JavaCompilation["Java Compilation"]
        JavaCompilation --> UberJar["Uber JAR Creation \n(maven-shade-plugin)"]
        
        UberJar --> WindowsExe["Windows EXE Packaging \n(launch4j-maven-plugin)"]
        UberJar --> MacOSApp["macOS App Packaging \n(jarbundler)"]
    end
```

Sources: [pom.xml:101-121](), [pom.xml:147-187](), [pom.xml:208-258]()

## Base Package: Uber JAR

The foundation of Luyten's cross-platform packaging is an "uber JAR" (also known as a fat JAR or shadow JAR) that contains all dependencies embedded within a single JAR file. This approach eliminates the need for external libraries when distributing the application.

### Maven Shade Plugin Configuration

The Maven Shade Plugin is responsible for creating this self-contained JAR:

```mermaid
flowchart LR
    subgraph "Uber JAR Creation"
        direction TB
        App["Luyten Classes"] --> |"bundled into"| UberJar["luyten-0.7.0.jar"]
        Deps["Dependencies"] --> |"embedded in"| UberJar
        
        subgraph "Dependencies"
            direction TB
            Procyon["Procyon Decompiler"]
            RSyntax["RSyntaxTextArea"]
            AppleExt["AppleJavaExtensions"]
        end
    end
```

The plugin is configured to:
1. Run during the `package` phase of the Maven build lifecycle
2. Create a final JAR named `luyten-0.7.0.jar`
3. Set the main class to `us.deathmarine.luyten.Luyten` in the manifest

Sources: [pom.xml:101-121]()

## Windows Packaging

For Windows distribution, Luyten is packaged as a native executable (.exe) file using the Launch4j Maven Plugin.

### Launch4j Maven Plugin Configuration

```mermaid
flowchart LR
    subgraph "Windows EXE Packaging"
        direction TB
        UberJar["luyten-0.7.0.jar"] --> |"packaged as"| WindowsExe["luyten-0.7.0.exe"]
        
        subgraph "Launch4j Configuration"
            direction TB
            Icon["luyten.ico"] --> WindowsExe
            JREConfig["JRE Configuration \n(1.7.0-1.8.0)"] --> WindowsExe
            VersionInfo["Version Information"] --> WindowsExe
        end
    end
```

The Launch4j configuration includes:

1. **Header Type**: GUI application
2. **Output File**: `luyten-0.7.0.exe`
3. **Icon**: Custom application icon (`luyten.ico`)
4. **JRE Requirements**:
   - Minimum version: 1.7.0
   - Maximum version: 1.8.0
   - Initial heap size: 128MB
   - Maximum heap size: 1024MB
5. **Version Information**:
   - File/Product version
   - Application description
   - Copyright information

Sources: [pom.xml:147-187]()

## macOS Packaging

For macOS distribution, Luyten is packaged as a native application bundle (.app) using the Maven Antrun Plugin with JarBundler.

### macOS App Bundle Creation

```mermaid
flowchart TB
    subgraph "macOS App Packaging"
        direction TB
        UberJar["luyten-0.7.0.jar"] --> |"packaged as"| MacApp["Luyten.app"]
        
        subgraph "Process Steps"
            direction TB
            UniversalStub["universalJavaApplicationStub"] --> |"included in"| MacApp
            Icns["luyten.icns"] --> |"used as icon"| MacApp
            DocTypes["Document Types Registration"] --> MacApp
            ZipPack["ZIP Packaging"] --> LuytenOSXZip["luyten-OSX-0.7.0.zip"]
        end
        
        MacApp --> |"archived in"| LuytenOSXZip
    end
```

The macOS packaging process involves:

1. **Download Phase**: First, the `universalJavaApplicationStub` is downloaded using the Maven Download Plugin
   - This script enables Java applications to run properly on modern macOS versions
   - The file is downloaded and made executable (`chmod +x`)

2. **JarBundler Configuration**:
   - Creates a macOS application bundle named `Luyten.app`
   - Uses `universalJavaApplicationStub.sh` as the stub file
   - Sets `us.deathmarine.luyten.LuytenOsx` as the main class (note the OSX-specific main class)
   - Includes a custom application icon (`luyten.icns`)
   - Registers document types (.class, .java, .jar, .war, .ear, .zip files)
   - Enables macOS-specific features (screen menu, high-resolution support)

3. **ZIP Packaging**:
   - The complete app bundle is compressed into a ZIP archive (`luyten-OSX-0.7.0.zip`)
   - File permissions are preserved in the archive

Sources: [pom.xml:188-207](), [pom.xml:208-258]()

## Packaging Process Integration

The entire packaging process is integrated into the Maven build lifecycle, specifically in the `package` phase. This allows all platform-specific packages to be created with a single command:

```
mvn package
```

```mermaid
sequenceDiagram
    participant Developer
    participant Maven
    participant Shade as "Maven Shade Plugin"
    participant Launch4j as "Launch4j Plugin"
    participant Download as "Download Plugin"
    participant JarBundler as "JarBundler (Antrun)"
    
    Developer->>Maven: mvn package
    
    Maven->>Shade: Create uber JAR
    Shade-->>Maven: luyten-0.7.0.jar
    
    Maven->>Launch4j: Package Windows EXE
    Launch4j-->>Maven: luyten-0.7.0.exe
    
    Maven->>Download: Download universalJavaApplicationStub
    Download-->>Maven: universalJavaApplicationStub.sh
    
    Maven->>JarBundler: Create macOS app bundle
    JarBundler-->>Maven: Luyten.app
    JarBundler-->>Maven: luyten-OSX-0.7.0.zip
```

Sources: [pom.xml:101-121](), [pom.xml:147-187](), [pom.xml:188-207](), [pom.xml:208-258]()

## Build Outputs

The packaging process produces the following artifacts in the `target` directory:

| Artifact | File Name | Platform | Description |
|----------|-----------|----------|-------------|
| Uber JAR | `luyten-0.7.0.jar` | Cross-platform | Self-contained JAR with all dependencies |
| Windows Executable | `luyten-0.7.0.exe` | Windows | Native Windows application |
| macOS App Bundle | `Luyten.app` | macOS | Native macOS application bundle |
| macOS ZIP Archive | `luyten-OSX-0.7.0.zip` | macOS | Compressed macOS application for distribution |

Sources: [pom.xml:112-113](), [pom.xml:160](), [pom.xml:223](), [pom.xml:241]()

## Platform-Specific Considerations

### Windows Specifics

The Windows executable:
- Requires Java 7-8 to be installed on the target system
- Includes memory allocation settings (initial and maximum heap size)
- Contains embedded version information visible in Windows Explorer
- Uses a custom application icon

Sources: [pom.xml:158-183]()

### macOS Specifics

The macOS application bundle:
- Uses a specialized main class (`LuytenOsx` instead of `Luyten`)
- Registers file associations to open supported file types with Luyten
- Integrates with macOS features (screen menu, Retina display support)
- Uses the `universalJavaApplicationStub` to ensure compatibility with modern macOS versions

Sources: [pom.xml:223-239]()

## Code-to-Package Mapping

```mermaid
flowchart TD
    subgraph "Luyten Codebase Structure"
        direction TB
        MainClass["us.deathmarine.luyten.Luyten"] --> |"Windows & JAR\nentry point"| UberJar
        OsxClass["us.deathmarine.luyten.LuytenOsx"] --> |"macOS\nentry point"| MacApp
        
        Resources["src/resources/"]
        Resources --> |"luyten.icns"| MacApp
        Resources --> |"luyten.ico"| WindowsExe
    end
    
    UberJar["luyten-0.7.0.jar"] --> WindowsExe["luyten-0.7.0.exe"]
    UberJar --> MacApp["Luyten.app"]
```

Sources: [pom.xml:115](), [pom.xml:164](), [pom.xml:228](), [pom.xml:166](), [pom.xml:230]()

This packaging system enables Luyten to be distributed as a native application for multiple platforms while maintaining a single codebase, providing users with a seamless experience regardless of their operating system.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [pom.xml](pom.xml)

</details>



## Overview and Scope

This document details the external libraries and dependencies required by the Luyten decompiler. It covers both runtime dependencies needed for Luyten's operation and build-time dependencies used during the compilation and packaging process. For information about the build configuration, see [Build Configuration](#6.1), and for cross-platform packaging details, see [Cross-platform Packaging](#6.2).

## Core Runtime Dependencies

Luyten relies on several key external libraries to provide its core functionality.

```mermaid
graph TD
    subgraph "Luyten Application"
        MainApp["Luyten Main Application"]
    end
    
    subgraph "Core Dependencies"
        Procyon["Procyon Decompiler Suite"]
        RSyntax["RSyntaxTextArea"]
        AppleExt["AppleJavaExtensions"]
    end
    
    MainApp -->|"Uses for decompilation"| Procyon
    MainApp -->|"Uses for syntax highlighting"| RSyntax
    MainApp -->|"Uses for macOS integration"| AppleExt
```

Sources: [pom.xml:6-44]()

### Procyon Decompiler Suite

Procyon is the core decompilation engine used by Luyten. It's responsible for transforming Java bytecode back into readable Java source code.

```mermaid
graph TD
    subgraph "Procyon Decompiler Suite"
        Core["procyon-core (0.5.36)"]
        Expressions["procyon-expressions (0.5.36)"]
        Reflection["procyon-reflection (0.5.36)"]
        CompilerTools["procyon-compilertools (0.5.36)"]
    end
    
    CompilerTools -->|"depends on"| Core
    CompilerTools -->|"depends on"| Expressions
    CompilerTools -->|"depends on"| Reflection
    Expressions -->|"depends on"| Core
    Reflection -->|"depends on"| Core
    
    Luyten -->|"primarily uses"| CompilerTools
```

Procyon is structured as multiple coordinated libraries:

| Component | Version | Purpose |
|-----------|---------|---------|
| procyon-core | 0.5.36 | Core utilities and base functionality |
| procyon-expressions | 0.5.36 | Expression evaluation and manipulation |
| procyon-reflection | 0.5.36 | Reflection-based utilities |
| procyon-compilertools | 0.5.36 | Main decompilation engine |

Sources: [pom.xml:17-36](), [ReadMe.md:29-33]()

### RSyntaxTextArea

RSyntaxTextArea provides the syntax highlighting and code display capabilities in Luyten's user interface. It's a highly customizable text component specifically designed for source code editing.

- **Version**: 3.0.2
- **License**: All Rights Reserved
- **Purpose**: Handles syntax highlighting, code folding, and text display for decompiled code

Sources: [pom.xml:7-11](), [ReadMe.md:35-38]()

### Apple Java Extensions

The Apple Java Extensions library facilitates integration with macOS-specific features.

- **Version**: 1.4
- **Purpose**: Enables macOS-specific functionality and user experience enhancements
- **Used by**: The `LuytenOsx` class extends `Luyten` to provide platform-specific integration

Sources: [pom.xml:12-16]()

## Dependency Management and Build System

Luyten uses Maven for dependency management and build automation. The dependencies are declared in the project's `pom.xml` file.

```mermaid
flowchart TD
    subgraph "Maven Build System"
        POM["pom.xml"]
        Central["Maven Central Repository"]
    end
    
    subgraph "Dependencies"
        Runtime["Runtime Dependencies"]
        Build["Build Dependencies"]
    end
    
    subgraph "Build Plugins"
        Compiler["maven-compiler-plugin"]
        Shade["maven-shade-plugin"]
        Launch4j["launch4j-maven-plugin"]
        Download["download-maven-plugin"]
        AntRun["maven-antrun-plugin"]
        JarBundle["jarbundler-core"]
    end
    
    POM -->|"defines"| Runtime
    POM -->|"defines"| Build
    POM -->|"configures"| Build
    Central -->|"provides"| Runtime
    Central -->|"provides"| Build
    
    Build -->|"includes"| Compiler
    Build -->|"includes"| Shade
    Build -->|"includes"| Launch4j
    Build -->|"includes"| Download
    Build -->|"includes"| AntRun
    
    AntRun -->|"uses"| JarBundle
```

Sources: [pom.xml:45-315]()

### Repository Configuration

Luyten uses the Maven Central Repository as its primary source for dependencies:

```xml
<repositories>
    <repository>
        <snapshots>
            <enabled>false</enabled>
        </snapshots>
        <id>central</id>
        <name>Central Repository</name>
        <url>https://repo.maven.apache.org/maven2</url>
    </repository>
</repositories>
```

Sources: [pom.xml:45-54]()

### Dependency Version Matrix

A complete list of all dependencies used by Luyten:

| Type | Dependency | Version | Purpose |
|------|------------|---------|---------|
| Runtime | org.bitbucket.mstrobel:procyon-core | 0.5.36 | Core decompiler functionality |
| Runtime | org.bitbucket.mstrobel:procyon-expressions | 0.5.36 | Expression handling for decompiler |
| Runtime | org.bitbucket.mstrobel:procyon-reflection | 0.5.36 | Reflection support for decompiler |
| Runtime | org.bitbucket.mstrobel:procyon-compilertools | 0.5.36 | Main decompilation engine |
| Runtime | com.fifesoft:rsyntaxtextarea | 3.0.2 | Syntax highlighting and text display |
| Runtime | com.apple:AppleJavaExtensions | 1.4 | macOS integration |
| Build | org.apache.maven.plugins:maven-compiler-plugin | 3.1 | Java compilation |
| Build | org.apache.maven.plugins:maven-shade-plugin | 2.4.2 | Creates uber JAR with dependencies |
| Build | com.akathist.maven.plugins.launch4j:launch4j-maven-plugin | 1.7.4 | Creates Windows executable |
| Build | com.googlecode.maven-download-plugin:download-maven-plugin | 1.3.0 | Downloads resources during build |
| Build | org.apache.maven.plugins:maven-antrun-plugin | 1.7 | Runs Ant tasks for macOS app bundling |
| Build | com.ultramixer.jarbundler:jarbundler-core | 3.3.0 | Creates macOS application bundles |

Sources: [pom.xml:6-257]()

## Maven Packaging System

Luyten uses Maven's packaging system to create various deployable artifacts, including:

1. A JAR file with all dependencies included (uber JAR)
2. A Windows executable (.exe)
3. A macOS application bundle (.app)

```mermaid
flowchart LR
    subgraph "Maven Build"
        Compile["Compilation"]
        Package["Packaging"]
    end
    
    subgraph "Maven Plugins"
        Shade["maven-shade-plugin"]
        Launch4j["launch4j-maven-plugin"]
        AntRun["maven-antrun-plugin with jarbundler"]
    end
    
    subgraph "Artifacts"
        JAR["luyten-0.7.0.jar (Uber JAR)"]
        EXE["luyten-0.7.0.exe (Windows)"]
        APP["Luyten.app (macOS)"]
        ZIP["luyten-OSX-0.7.0.zip (macOS Package)"]
    end
    
    Compile --> Package
    
    Package -->|"uses"| Shade
    Package -->|"uses"| Launch4j
    Package -->|"uses"| AntRun
    
    Shade -->|"creates"| JAR
    Launch4j -->|"creates"| EXE
    AntRun -->|"creates"| APP
    AntRun -->|"creates"| ZIP
```

Sources: [pom.xml:93-258]()

### Maven Shade Plugin

The Maven Shade Plugin is used to create an uber JAR that includes all dependencies:

```xml
<plugin>
  <groupId>org.apache.maven.plugins</groupId>
  <artifactId>maven-shade-plugin</artifactId>
  <version>2.4.2</version>
  <executions>
    <execution>
      <phase>package</phase>
      <goals>
        <goal>shade</goal>
      </goals>
      <configuration>
        <finalName>${project.artifactId}-${project.version}</finalName>
        <transformers>
          <transformer implementation="org.apache.maven.plugins.shade.resource.ManifestResourceTransformer">
            <mainClass>${project.groupId}.${project.artifactId}.Luyten</mainClass>
          </transformer>
        </transformers>
      </configuration>
    </execution>
  </executions>
</plugin>
```

Sources: [pom.xml:101-121]()

### Launch4j Plugin

The Launch4j Maven Plugin is used to create a Windows executable:

```xml
<plugin>
    <groupId>com.akathist.maven.plugins.launch4j</groupId>
    <artifactId>launch4j-maven-plugin</artifactId>
    <version>1.7.4</version>
    <!-- Configuration omitted for brevity -->
</plugin>
```

Sources: [pom.xml:147-187]()

### macOS App Bundling

For macOS, the application is bundled using a combination of the download-maven-plugin and maven-antrun-plugin with jarbundler:

```xml
<plugin>
    <groupId>com.googlecode.maven-download-plugin</groupId>
    <artifactId>download-maven-plugin</artifactId>
    <version>1.3.0</version>
    <!-- Configuration omitted for brevity -->
</plugin>
<plugin>
    <artifactId>maven-antrun-plugin</artifactId>
    <version>1.7</version>
    <!-- Configuration omitted for brevity -->
    <dependencies>
        <dependency>
            <groupId>com.ultramixer.jarbundler</groupId>
            <artifactId>jarbundler-core</artifactId>
            <version>3.3.0</version>
        </dependency>
    </dependencies>
</plugin>
```

Sources: [pom.xml:188-258]()

## Dependency Impact on Functionality

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["MainWindow"]
        FindBox["FindBox"]
        MenuBar["MainMenuBar"]
    end
    
    subgraph "Core Layer"
        Model["Model"]
        Controller["Luyten"]
    end
    
    subgraph "External Dependencies"
        RSyntax["RSyntaxTextArea (3.0.2)"]
        Procyon["Procyon (0.5.36)"]
        AppleExt["AppleJavaExtensions (1.4)"]
    end
    
    UI -->|"uses"| RSyntax
    Model -->|"uses"| Procyon
    Controller -->|"macOS only"| AppleExt
    
    UI -->|"processes decompiled code"| Model
    Controller -->|"creates"| UI
```

The dependencies have the following impacts on Luyten's functionality:

1. **Procyon**: Core decompilation capability; without it, Luyten would be unable to convert bytecode to Java source
2. **RSyntaxTextArea**: User interface enhancement; provides syntax highlighting and code navigation
3. **AppleJavaExtensions**: Platform-specific integration; enables macOS-specific features

Sources: [pom.xml:6-44](), [ReadMe.md:26-38]()

## Licensing Information

All dependencies used by Luyten have compatible licensing terms:

| Dependency | License |
|------------|---------|
| Procyon | Apache License 2.0 |
| RSyntaxTextArea | All Rights Reserved (Custom License) |
| AppleJavaExtensions | Apple License |
| Luyten | Apache License 2.0 |

For detailed licensing information, see [License Information](#1.3).

Sources: [ReadMe.md:5](), [ReadMe.md:29-38]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/ConfigSaver.java](src/us/deathmarine/luyten/ConfigSaver.java)
- [src/us/deathmarine/luyten/LuytenPreferences.java](src/us/deathmarine/luyten/LuytenPreferences.java)

</details>



This page provides a comprehensive overview of Luyten's configuration system, detailing how user preferences and decompiler settings are managed, stored, and retrieved. For information about specific decompiler settings, see [Decompiler Settings](#5.2).

## Overview

Luyten's configuration system manages various aspects of the application, including decompiler behavior, UI preferences, and window positioning. The system uses Java's Preferences API to persist settings between application sessions, storing them in platform-specific locations (Windows registry, macOS plist files, or appropriate Linux locations).

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigSaver["ConfigSaver"]
        LuytenPreferences["LuytenPreferences"]
        WindowPosition["WindowPosition"]
        DecompilerSettings["DecompilerSettings"]
        
        ConfigSaver -->|manages| LuytenPreferences
        ConfigSaver -->|manages| WindowPosition
        ConfigSaver -->|manages| DecompilerSettings
    end
    
    subgraph "Storage Backend"
        JavaPrefs["Java Preferences API"]
    end
    
    ConfigSaver -->|persists to/loads from| JavaPrefs
    
    subgraph "Application Components"
        UI["User Interface"]
        Decompiler["Decompilation Process"]
    end
    
    LuytenPreferences -->|configures| UI
    DecompilerSettings -->|configures| Decompiler
    WindowPosition -->|configures| UI
```

**Diagram: Configuration System Overview**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:1-223]()

## Configuration Components

Luyten's configuration system consists of three main components, all managed by the `ConfigSaver` class:

1. **Decompiler Settings** - Control how Java bytecode is decompiled
2. **Window Positions** - Store the size and location of application windows
3. **Luyten Preferences** - Manage application-specific settings like themes and UI behavior

```mermaid
classDiagram
    ConfigSaver "1" --> "1" DecompilerSettings : manages
    ConfigSaver "1" --> "2" WindowPosition : manages
    ConfigSaver "1" --> "1" LuytenPreferences : manages
    
    class ConfigSaver {
        -DecompilerSettings decompilerSettings
        -WindowPosition mainWindowPosition
        -WindowPosition findWindowPosition
        -LuytenPreferences luytenPreferences
        +getLoadedInstance()
        -loadConfig()
        +saveConfig()
        +getDecompilerSettings()
        +getMainWindowPosition()
        +getFindWindowPosition()
        +getLuytenPreferences()
    }
    
    class DecompilerSettings {
        +flattenSwitchBlocks
        +forceExplicitImports
        +showSyntheticMembers
        +excludeNestedTypes
        +forceExplicitTypeArguments
        +retainRedundantCasts
        +includeErrorDiagnostics
        +unicodeOutputEnabled
        +language
    }
    
    class WindowPosition {
        +isFullScreen
        +windowWidth
        +windowHeight
        +windowX
        +windowY
    }
    
    class LuytenPreferences {
        +themeXml
        +fileOpenCurrentDirectory
        +fileSaveCurrentDirectory
        +font_size
        +isPackageExplorerStyle
        +isFilterOutInnerClassEntries
        +isSingleClickOpenEnabled
        +isExitByEscEnabled
    }
```

**Diagram: Configuration Class Structure**

Sources: 
- [src/us/deathmarine/luyten/ConfigSaver.java:11-223]()
- [src/us/deathmarine/luyten/LuytenPreferences.java:10-87]()

## Singleton Configuration Pattern

Luyten uses a singleton pattern for its configuration management to ensure that all parts of the application use the same configuration instance.

### Implementation

The `ConfigSaver` class implements a thread-safe singleton pattern:

1. Private constructor prevents direct instantiation
2. Static `getLoadedInstance()` method provides access to the single instance
3. Double-checked locking pattern ensures thread safety

```mermaid
sequenceDiagram
    participant Application as "Application Component"
    participant ConfigSaver as "ConfigSaver"
    participant JavaPrefs as "Java Preferences API"
    
    Application->>ConfigSaver: getLoadedInstance()
    alt First call
        ConfigSaver->>ConfigSaver: new ConfigSaver()
        ConfigSaver->>ConfigSaver: loadConfig()
        ConfigSaver->>JavaPrefs: Read preferences
        JavaPrefs-->>ConfigSaver: Return stored values
    else Subsequent calls
        ConfigSaver-->>Application: Return existing instance
    end
    Application->>ConfigSaver: getDecompilerSettings()/getLuytenPreferences()/etc.
    ConfigSaver-->>Application: Return requested configuration
```

**Diagram: Configuration Loading Sequence**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:36-54](), [src/us/deathmarine/luyten/ConfigSaver.java:59-97]()

## Configuration Persistence

Luyten persists configuration using the Java Preferences API, which handles platform-specific storage:

- Windows: Registry under `HKEY_CURRENT_USER/Software/JavaSoft/Prefs/us/deathmarine/luyten`
- macOS: Property list files in user's preferences directory
- Linux: Typically in `~/.java/.userPrefs`

### Saving and Loading Process

The configuration system uses reflection to dynamically handle the `LuytenPreferences` fields, making it extensible for future preferences:

1. **Loading**: Reads values from Java Preferences API and populates configuration objects
2. **Saving**: Iterates through configuration objects and writes values to Java Preferences API

Sources: 
- [src/us/deathmarine/luyten/ConfigSaver.java:135-157]()
- [src/us/deathmarine/luyten/ConfigSaver.java:109-133]()
- [src/us/deathmarine/luyten/ConfigSaver.java:168-186]()

## Decompiler Settings

The `ConfigSaver` manages Procyon decompiler settings that control the output of the decompilation process. These include:

| Setting | Description | Default |
|---------|-------------|---------|
| flattenSwitchBlocks | Simplifies switch statement structure | false |
| forceExplicitImports | Always use explicit import statements | false |
| showSyntheticMembers | Show compiler-generated members | false |
| excludeNestedTypes | Exclude nested type declarations | false |
| forceExplicitTypeArguments | Always use explicit type arguments | false |
| retainRedundantCasts | Keep casts that aren't necessary | false |
| includeErrorDiagnostics | Include error diagnostic information | false |
| unicodeOutputEnabled | Enable Unicode output | false |
| language | Decompilation output language | Java |

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:13-21](), [src/us/deathmarine/luyten/ConfigSaver.java:73-89]()

## Luyten Preferences

The `LuytenPreferences` class manages application-specific settings that control UI behavior and appearance:

| Preference | Description | Default |
|------------|-------------|---------|
| themeXml | Theme file for syntax highlighting | "eclipse.xml" |
| fileOpenCurrentDirectory | Last directory used for opening files | "" |
| fileSaveCurrentDirectory | Last directory used for saving files | "" |
| font_size | Font size for code display | 10 |
| isPackageExplorerStyle | Use package explorer style navigation | true |
| isFilterOutInnerClassEntries | Hide inner class entries in navigation | true |
| isSingleClickOpenEnabled | Open files with single click | true |
| isExitByEscEnabled | Exit application with Escape key | false |

Sources: [src/us/deathmarine/luyten/LuytenPreferences.java:14-22]()

## Window Position Management

Luyten tracks window positions for both the main window and find dialog to restore them between sessions:

| Position Property | Description |
|-------------------|-------------|
| isFullScreen | Whether the window is in full-screen mode |
| windowWidth | Width of the window |
| windowHeight | Height of the window |
| windowX | X-coordinate of the window position |
| windowY | Y-coordinate of the window position |

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:23-29](), [src/us/deathmarine/luyten/ConfigSaver.java:99-107](), [src/us/deathmarine/luyten/ConfigSaver.java:159-165]()

## Configuration Access Pattern

Application components access configuration through a consistent pattern:

```mermaid
sequenceDiagram
    participant Component as "Application Component"
    participant ConfigSaver as "ConfigSaver"
    
    Component->>ConfigSaver: getLoadedInstance()
    ConfigSaver-->>Component: Return singleton instance
    Component->>ConfigSaver: getLuytenPreferences()
    ConfigSaver-->>Component: Return LuytenPreferences
    Component->>ConfigSaver: getDecompilerSettings()
    ConfigSaver-->>Component: Return DecompilerSettings
    
    Note over Component,ConfigSaver: After updating settings
    
    Component->>ConfigSaver: saveConfig()
    ConfigSaver->>JavaPrefs: Store changes
```

**Diagram: Configuration Access Pattern**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:44-54](), [src/us/deathmarine/luyten/ConfigSaver.java:135-157]()

## Implementation Details

### Reflection-Based Preference Handling

The `ConfigSaver` uses Java reflection to dynamically handle `LuytenPreferences` properties, making it easy to add new preferences without modifying the saving/loading code:

1. Iterates through all non-static fields in `LuytenPreferences`
2. Uses field name as the preference key
3. Handles different data types (String, boolean, int) appropriately
4. Gets default values from a newly instantiated `LuytenPreferences` object

This approach simplifies maintenance and extension of preferences.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:109-133](), [src/us/deathmarine/luyten/ConfigSaver.java:168-186](), [src/us/deathmarine/luyten/LuytenPreferences.java:3-9]()

## Relationship with Other System Components

The configuration system interacts with several other components of Luyten:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigSaver["ConfigSaver"]
        LuytenPreferences["LuytenPreferences"]
        DecompilerSettings["DecompilerSettings"]
    end
    
    subgraph "UI Components"
        MainWindow["MainWindow"]
        OpenFile["OpenFile"]
        MainMenuBar["MainMenuBar"]
    end
    
    subgraph "Decompilation"
        Model["Model"]
        Procyon["Procyon Decompiler"]
    end
    
    ConfigSaver -->|provides settings to| MainWindow
    ConfigSaver -->|provides preferences to| MainMenuBar
    LuytenPreferences -->|configures| OpenFile
    DecompilerSettings -->|configures| Model
    Model -->|uses| Procyon
```

**Diagram: Configuration Integration with System Components**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:208-222]()

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/ConfigSaver.java](src/us/deathmarine/luyten/ConfigSaver.java)
- [src/us/deathmarine/luyten/LuytenPreferences.java](src/us/deathmarine/luyten/LuytenPreferences.java)

</details>



## Purpose and Scope

The Preferences System in Luyten manages user preferences and application settings, ensuring they persist between application sessions. This system handles all configurable aspects of the application, from UI appearance to decompiler behavior settings. For information about theme-specific configuration, see [Theme Configuration](#7.2), and for details on how window state is saved, see [State Persistence](#7.3).

## System Architecture

The Preferences System consists of several key components that work together to load, store, and provide access to user preferences.

```mermaid
classDiagram
    class ConfigSaver {
        -DecompilerSettings decompilerSettings
        -WindowPosition mainWindowPosition
        -WindowPosition findWindowPosition
        -LuytenPreferences luytenPreferences
        -static ConfigSaver theLoadedInstance
        +static getLoadedInstance()
        -loadConfig()
        +saveConfig()
        -loadWindowPosition()
        -saveLuytenPreferences()
        +getDecompilerSettings()
        +getMainWindowPosition()
        +getFindWindowPosition()
        +getLuytenPreferences()
    }
    
    class LuytenPreferences {
        +static THEME_XML_PATH
        +static DEFAULT_THEME_XML
        -String themeXml
        -String fileOpenCurrentDirectory
        -String fileSaveCurrentDirectory
        -int font_size
        -boolean isPackageExplorerStyle
        -boolean isFilterOutInnerClassEntries
        -boolean isSingleClickOpenEnabled
        -boolean isExitByEscEnabled
        +getters/setters
    }
    
    class WindowPosition {
        -boolean isFullScreen
        -int windowWidth
        -int windowHeight
        -int windowX
        -int windowY
        +getters/setters
    }
    
    class DecompilerSettings {
        -boolean flattenSwitchBlocks
        -boolean forceExplicitImports
        -boolean showSyntheticMembers
        -boolean excludeNestedTypes
        -boolean forceExplicitTypeArguments
        -boolean retainRedundantCasts
        -boolean includeErrorDiagnostics
        -boolean unicodeOutputEnabled
        -Language language
        +getters/setters
    }
    
    class JavaPreferencesAPI["java.util.prefs.Preferences"] {
        +put()
        +get()
        +putBoolean()
        +getBoolean()
        +putInt()
        +getInt()
    }
    
    ConfigSaver "1" -- "1" LuytenPreferences : manages
    ConfigSaver "1" -- "2" WindowPosition : manages
    ConfigSaver "1" -- "1" DecompilerSettings : manages
    ConfigSaver ..> JavaPreferencesAPI : uses
```

**Diagram: Preferences System Class Structure**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:11-223](), [src/us/deathmarine/luyten/LuytenPreferences.java:10-87]()

## Core Components

### ConfigSaver

The `ConfigSaver` class is the central component of the Preferences System. It follows the Singleton pattern to ensure only one instance exists throughout the application.

Key responsibilities:

- Loading preferences from persistent storage at application startup
- Saving updated preferences to persistent storage
- Providing access to different types of settings through getter methods
- Managing the lifecycle of preferences objects

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:11-223]()

### LuytenPreferences

The `LuytenPreferences` class stores UI-related preferences that affect how the user interacts with the application.

Key stored preferences:

- Theme selection (`themeXml`)
- File operation directories
- Font size
- Package explorer display style
- Inner class filtering preferences
- Navigation behavior (single-click opening, ESC key behavior)

Sources: [src/us/deathmarine/luyten/LuytenPreferences.java:10-87]()

### WindowPosition

The `WindowPosition` class encapsulates window size and position information to restore windows to their previous state when the application is restarted.

Properties:

- Full-screen state
- Window width and height
- Window X and Y coordinates

Luyten maintains separate instances for different windows:
- Main application window
- Find dialog window

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:99-107](), [src/us/deathmarine/luyten/ConfigSaver.java:159-165]()

### DecompilerSettings

The `DecompilerSettings` class from the Procyon library contains settings that control the decompilation process.

Key settings:

- Code formatting options (switch block flattening, explicit imports, etc.)
- Type handling options
- Error diagnostics inclusion
- Unicode output preferences
- Decompilation language selection

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:73-89](), [src/us/deathmarine/luyten/ConfigSaver.java:141-149]()

## Preference Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CS as "ConfigSaver"
    participant LP as "LuytenPreferences"
    participant WP as "WindowPosition"
    participant DS as "DecompilerSettings"
    participant Prefs as "Java Preferences API"
    
    Note over App,Prefs: Application Startup
    App->>CS: getLoadedInstance()
    activate CS
    CS->>CS: new ConfigSaver()
    CS->>CS: loadConfig()
    CS->>DS: new DecompilerSettings()
    CS->>LP: new LuytenPreferences()
    CS->>WP: new WindowPosition() (main)
    CS->>WP: new WindowPosition() (find)
    CS->>Prefs: userNodeForPackage()
    activate Prefs
    Prefs-->>CS: Preferences instance
    
    loop For each setting
        CS->>Prefs: get/getBoolean/getInt
        Prefs-->>CS: stored values
    end
    
    CS->>DS: apply decompiler settings
    CS->>WP: apply window positions
    CS->>LP: apply preferences
    deactivate Prefs
    CS-->>App: ConfigSaver instance
    deactivate CS
    
    Note over App,Prefs: During Operation
    App->>LP: update preference
    
    Note over App,Prefs: Save Preferences
    App->>CS: saveConfig()
    activate CS
    CS->>Prefs: userNodeForPackage()
    activate Prefs
    Prefs-->>CS: Preferences instance
    
    loop For each setting
        CS->>Prefs: put/putBoolean/putInt
        CS->>DS: get current settings
        DS-->>CS: current values
        CS->>LP: get current preferences
        LP-->>CS: current values
        CS->>WP: get current positions
        WP-->>CS: current values
    end
    
    deactivate Prefs
    deactivate CS
```

**Diagram: Preferences Lifecycle**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:44-54](), [src/us/deathmarine/luyten/ConfigSaver.java:59-97](), [src/us/deathmarine/luyten/ConfigSaver.java:135-186]()

## Persistence Mechanism

Luyten uses the Java Preferences API (`java.util.prefs.Preferences`) to store settings persistently:

- On Windows, settings are stored in the registry under `HKEY_CURRENT_USER/Software/JavaSoft/Prefs/us/deathmarine/luyten`
- On other platforms, the API uses platform-specific mechanisms for storage

This approach provides cross-platform compatibility without requiring the application to manage storage files directly.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:136-138]()

## Reflection-Based Configuration

A notable feature of the Preferences System is its use of reflection to automatically process and persist all non-static fields in the `LuytenPreferences` class:

```mermaid
flowchart TD
    subgraph "Reflection-Based Configuration"
        direction TB
        A["ConfigSaver.saveLuytenPreferences()"] --> B["Get all declared fields"]
        B --> C["For each non-static field"]
        C --> D["Get field name as preference ID"]
        D --> E["Get field value"]
        E --> F{{"Field type?"}}
        F --> |"String"| G["prefs.put(id, value)"]
        F --> |"boolean"| H["prefs.putBoolean(id, value)"]
        F --> |"int"| I["prefs.putInt(id, value)"]
    end
```

**Diagram: Reflection-Based Configuration Processing**

This design allows for easy addition of new preferences:

1. Add a new field to the `LuytenPreferences` class with appropriate default value
2. Add getter/setter methods
3. No changes needed to the loading/saving logic

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:168-186](), [src/us/deathmarine/luyten/ConfigSaver.java:110-133](), [src/us/deathmarine/luyten/LuytenPreferences.java:3-9]()

## Preference Categories

The Preferences System manages several categories of settings:

| Category | Example Settings | Storage Class |
|----------|------------------|---------------|
| UI Preferences | Theme, font size, explorer style | `LuytenPreferences` |
| Window State | Position, size, full-screen state | `WindowPosition` |
| Decompiler Settings | Formatting options, type handling | `DecompilerSettings` |
| File Operations | Open/save directories | `LuytenPreferences` |
| Navigation | Single-click behavior, ESC to exit | `LuytenPreferences` |

Sources: [src/us/deathmarine/luyten/LuytenPreferences.java:14-22](), [src/us/deathmarine/luyten/ConfigSaver.java:13-21]()

## Integration with Other Systems

The Preferences System integrates with multiple components in the Luyten application:

```mermaid
flowchart TD
    subgraph "Preferences System"
        ConfigSaver["ConfigSaver"]
        LuytenPrefs["LuytenPreferences"]
        WindowPos["WindowPosition"]
        DecompilerSettings["DecompilerSettings"]
    end
    
    subgraph "UI System"
        MainWindow["MainWindow"]
        Theme["Theme Management"]
        FileDialogs["File Dialogs"]
    end
    
    subgraph "Decompilation System"
        Model["Model"]
        Procyon["Procyon Decompiler"]
    end
    
    ConfigSaver --> LuytenPrefs
    ConfigSaver --> WindowPos
    ConfigSaver --> DecompilerSettings
    
    LuytenPrefs --> Theme
    LuytenPrefs --> FileDialogs
    WindowPos --> MainWindow
    DecompilerSettings --> Model
    Model --> Procyon
```

**Diagram: Preferences System Integration**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:208-222]()

## Usage Pattern

The Preferences System follows a Singleton pattern for access:

1. Components access settings through `ConfigSaver.getLoadedInstance()` method
2. They retrieve specific preferences objects via getter methods
3. When preferences change, components call `saveConfig()` to persist changes

This centralized approach ensures consistency across the application and simplifies preference management.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:44-54]()

---

# Page: Theme Configuration

# Theme Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReadMe.md](ReadMe.md)
- [src/us/deathmarine/luyten/LuytenPreferences.java](src/us/deathmarine/luyten/LuytenPreferences.java)
- [src/us/deathmarine/luyten/MainMenuBar.java](src/us/deathmarine/luyten/MainMenuBar.java)

</details>



This page documents the theme configuration system in Luyten. It describes how themes are defined, how they can be switched by users, and the underlying implementation that handles theme management. For information about other configuration aspects, see [Preferences System](#7.1) and [State Persistence](#7.3).

## Overview of Theme System

Luyten provides a theming system that allows users to customize the appearance of the code displayed in the editor. Themes primarily affect syntax highlighting colors, background colors, and text rendering styles in the decompiled code view.

The theming system leverages the RSyntaxTextArea library's theming capabilities. Themes are defined in XML files and managed through the application's configuration system.

Sources: [src/us/deathmarine/luyten/LuytenPreferences.java:11-14](), [src/us/deathmarine/luyten/MainMenuBar.java:345-377]()

## Theme System Architecture

The theme configuration system integrates with both the UI components and configuration persistence system of Luyten. The following diagram illustrates this relationship:

```mermaid
flowchart TD
    User(["User"])
    
    subgraph "Theme Configuration System"
        ThemeMenu["Themes Menu"]
        ThemeAction["ThemeAction"]
        LuytenPrefs["LuytenPreferences"]
    end
    
    subgraph "UI Components"
        MainWindow["MainWindow"]
        OpenFile["OpenFile"]
        RSyntaxArea["RSyntaxTextArea"]
    end
    
    subgraph "Configuration"
        ConfigSaver["ConfigSaver"]
        JavaPrefs["Java Preferences API"]
    end
    
    User -->|"Selects theme"| ThemeMenu
    ThemeMenu -->|"Triggers"| ThemeAction
    ThemeAction -->|"setThemeXml()"| LuytenPrefs
    ThemeAction -->|"onThemesChanged()"| MainWindow
    MainWindow -->|"Applies theme to"| OpenFile
    OpenFile -->|"Updates"| RSyntaxArea
    LuytenPrefs <-->|"Saves/loads"| ConfigSaver
    ConfigSaver <-->|"Persists"| JavaPrefs
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:632-646](), [src/us/deathmarine/luyten/LuytenPreferences.java:24-30]()

## Available Themes

Luyten offers several built-in themes for code display. Each theme is defined by an XML file that specifies syntax highlighting colors and text styles. The following themes are available:

| Theme Name | XML File | Description |
|------------|----------|-------------|
| Default | default.xml | Standard light theme |
| Default-Alt | default-alt.xml | Alternative light theme |
| Dark | dark.xml | Dark background with light text |
| Eclipse | eclipse.xml | Mimics Eclipse IDE's color scheme |
| Visual Studio | vs.xml | Mimics Visual Studio IDE's color scheme |
| IntelliJ | idea.xml | Mimics IntelliJ IDEA's color scheme |

The Eclipse theme is set as the default theme when Luyten is first launched.

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:348-376](), [src/us/deathmarine/luyten/LuytenPreferences.java:12-14]()

## Theme Selection Process

The following diagram illustrates how theme selection works in the application:

```mermaid
sequenceDiagram
    actor User
    participant MainMenuBar
    participant ThemeAction
    participant LuytenPreferences
    participant MainWindow
    participant ConfigSaver
    
    User->>MainMenuBar: Select theme from menu
    MainMenuBar->>ThemeAction: actionPerformed(event)
    ThemeAction->>LuytenPreferences: setThemeXml(themeFile)
    ThemeAction->>MainWindow: onThemesChanged()
    MainWindow->>ConfigSaver: saveConfig()
    ConfigSaver->>LuytenPreferences: save()
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:345-377](), [src/us/deathmarine/luyten/MainMenuBar.java:632-646]()

## Implementation Details

### Theme Menu Construction

The Themes menu is constructed in the `MainMenuBar` class, specifically in the `buildThemesMenu()` method. This method:

1. Creates a button group to ensure only one theme can be selected at a time
2. Populates the menu with radio button menu items, each linked to a specific theme XML file
3. Sets the currently selected theme based on the stored preference
4. Assigns a `ThemeAction` to each menu item to handle theme changes

```mermaid
classDiagram
    class MainMenuBar {
        -ButtonGroup themesGroup
        -LuytenPreferences luytenPrefs
        +buildThemesMenu(JMenu themesMenu)
    }

    class ThemeAction {
        -String xml
        +actionPerformed(ActionEvent e)
    }

    class LuytenPreferences {
        -String themeXml
        +getThemeXml()
        +setThemeXml(String themeXml)
    }

    MainMenuBar --> ThemeAction: creates
    MainMenuBar --> LuytenPreferences: references
    ThemeAction --> LuytenPreferences: updates
```

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:345-377](), [src/us/deathmarine/luyten/MainMenuBar.java:632-646]()

### Theme Action Implementation

When a user selects a theme, the `ThemeAction` class handles the change:

1. It updates the theme preference by calling `luytenPrefs.setThemeXml(xml)` with the selected theme file name
2. It notifies the main window about the theme change by calling `mainWindow.onThemesChanged()`
3. The main window then applies the theme to all open files and ensures the theme is saved to the preferences

Sources: [src/us/deathmarine/luyten/MainMenuBar.java:632-646]()

### Theme Preferences Storage

The selected theme is stored in the `LuytenPreferences` class:

1. The theme XML filename is stored in the `themeXml` field
2. The default theme is set to "eclipse.xml"
3. The actual theme XML files are located in the RSyntaxTextArea library's themes directory at path `/org/fife/ui/rsyntaxtextarea/themes/`

Sources: [src/us/deathmarine/luyten/LuytenPreferences.java:11-14](), [src/us/deathmarine/luyten/LuytenPreferences.java:24-30]()

## RSyntaxTextArea Integration

Luyten leverages the RSyntaxTextArea library for code display and syntax highlighting. This library provides:

1. The XML-based theme system that Luyten uses
2. Syntax highlighting for Java and other languages
3. Text editing capabilities with customizable appearance

The theme XML files are loaded from the RSyntaxTextArea library's resources and applied to the text areas in the Luyten application.

```mermaid
flowchart LR
    subgraph "Luyten Theme System"
        LuytenPreferences["LuytenPreferences"]
        ThemeAction["ThemeAction"]
    end
    
    subgraph "RSyntaxTextArea Library"
        ThemeXML["Theme XML Files"]
        RSyntaxTheme["RSyntaxTextArea Theme API"]
    end
    
    subgraph "Luyten UI"
        OpenFile["OpenFile class"]
        TextArea["RSyntaxTextArea instances"]
    end
    
    LuytenPreferences -->|"stores theme filename"| ThemeAction
    ThemeAction -->|"triggers theme load"| OpenFile
    OpenFile -->|"loads theme from"| ThemeXML
    OpenFile -->|"applies theme via"| RSyntaxTheme
    RSyntaxTheme -->|"styles"| TextArea
```

Sources: [src/us/deathmarine/luyten/LuytenPreferences.java:11-12](), [ReadMe.md:35-38]()

## Conclusion

The theme configuration system in Luyten provides a flexible way to customize the appearance of decompiled code. It leverages the RSyntaxTextArea library's theming capabilities and integrates with Luyten's configuration system to persist user preferences.

Users can easily switch between themes using the Themes menu, and developers can potentially add new themes by creating additional XML theme files in the appropriate format.

---

# Page: State Persistence

# State Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/ConfigSaver.java](src/us/deathmarine/luyten/ConfigSaver.java)
- [src/us/deathmarine/luyten/DirPreferences.java](src/us/deathmarine/luyten/DirPreferences.java)
- [src/us/deathmarine/luyten/FileDialog.java](src/us/deathmarine/luyten/FileDialog.java)

</details>



## Purpose and Scope

This page documents how Luyten preserves application state between sessions. State persistence ensures that user preferences, window positions, decompiler settings, and other configurations are maintained when the application is closed and reopened. This functionality provides a seamless user experience by remembering user-specific settings.

For information about the general preferences system, see [Preferences System](#7.1). For theme-specific configuration, see [Theme Configuration](#7.2).

## State Persistence Architecture

Luyten implements state persistence using the Java Preferences API, a platform-independent mechanism for storing user preference data. This API stores settings in platform-specific locations (Windows Registry or filesystem-based storage on other platforms).

```mermaid
classDiagram
    direction TB
    class "ConfigSaver" {
        -DecompilerSettings decompilerSettings
        -WindowPosition mainWindowPosition
        -WindowPosition findWindowPosition
        -LuytenPreferences luytenPreferences
        -static ConfigSaver theLoadedInstance
        +getLoadedInstance() ConfigSaver
        -loadConfig()
        +saveConfig()
    }
    
    class "Preferences" {
        <<Java API>>
        +put(String key, String value)
        +get(String key, String defaultValue)
        +putBoolean(String key, boolean value)
        +getBoolean(String key, boolean defaultValue)
        +putInt(String key, int value)
        +getInt(String key, int defaultValue)
    }
    
    class "DirPreferences" {
        -LuytenPreferences luytenPrefs
        +retrieveOpenDialogDir(JFileChooser fc)
        +saveOpenDialogDir(JFileChooser fc)
        +retrieveSaveDialogDir(JFileChooser fc)
        +saveSaveDialogDir(JFileChooser fc)
    }
    
    class "LuytenPreferences" {
        +String fileOpenCurrentDirectory
        +String fileSaveCurrentDirectory
        [other preference fields]
    }
    
    class "WindowPosition" {
        -boolean isFullScreen
        -int windowWidth
        -int windowHeight
        -int windowX
        -int windowY
    }
    
    class "FileDialog" {
        -DirPreferences dirPreferences
        -ConfigSaver configSaver
    }
    
    ConfigSaver --> Preferences : uses
    ConfigSaver --> "LuytenPreferences" : manages
    ConfigSaver --> "WindowPosition" : manages
    DirPreferences --> "LuytenPreferences" : uses
    FileDialog --> "DirPreferences" : uses
    FileDialog --> "ConfigSaver" : references
```

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:1-223](), [src/us/deathmarine/luyten/DirPreferences.java:1-62](), [src/us/deathmarine/luyten/FileDialog.java:1-135]()

## Core Persistence Components

### ConfigSaver

The `ConfigSaver` class serves as the primary mechanism for state persistence in Luyten. It follows the Singleton pattern to ensure only one instance manages the application's state.

Key responsibilities:
- Loading saved settings at application startup
- Saving updated settings when requested
- Managing different types of persisted state (decompiler settings, window positions, user preferences)

```mermaid
sequenceDiagram
    participant "Client Code" as Client
    participant "ConfigSaver" as CS
    participant "Java Preferences API" as Prefs

    Client->>CS: getLoadedInstance()
    alt First call
        CS->>CS: new ConfigSaver()
        CS->>CS: loadConfig()
        CS->>Prefs: userNodeForPackage(ConfigSaver.class)
        Prefs-->>CS: preferences
        CS->>Prefs: get/getBoolean/getInt(keys, defaults)
        Prefs-->>CS: stored values
    end
    CS-->>Client: singleton instance

    Note over Client,CS: Later when settings change
    Client->>CS: saveConfig()
    CS->>Prefs: userNodeForPackage(ConfigSaver.class)  
    Prefs-->>CS: preferences
    CS->>Prefs: put/putBoolean/putInt(keys, values)
```

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:11-157]()

### Types of Persisted State

Luyten preserves several categories of application state:

| Category | Class | Description | Storage Keys |
|----------|-------|-------------|-------------|
| Decompiler Settings | `DecompilerSettings` | Controls how Java bytecode is decompiled | `flattenSwitchBlocks`, `forceExplicitImports`, etc. |
| Window Positions | `WindowPosition` | Stores size and location of application windows | `main.WindowWidth`, `main.WindowHeight`, etc. |
| User Preferences | `LuytenPreferences` | General application preferences | Various based on field names |
| File Dialog Directories | (via `LuytenPreferences`) | Last used directories for file operations | `fileOpenCurrentDirectory`, `fileSaveCurrentDirectory` |

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:13-29](), [src/us/deathmarine/luyten/ConfigSaver.java:135-186]()

## Decompiler Settings Persistence

Luyten persists all Procyon decompiler settings, allowing users to maintain their preferred decompilation style across sessions.

Persisted settings include:
- Language selection (Java, bytecode, bytecode AST)
- Code formatting options (switch blocks, imports, type arguments)
- Display options (synthetic members, nested types)
- Diagnostic options (error diagnostics)
- Unicode output

When loaded, these settings are applied to the Procyon decompiler to control how Java bytecode is converted to source code.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:73-89](), [src/us/deathmarine/luyten/ConfigSaver.java:141-149]()

## Window Position Persistence

Luyten preserves the position and size of its windows between sessions, ensuring that users can continue with their preferred workspace layout.

Two main windows have their positions saved:
1. Main application window
2. Find dialog window

For each window, the following attributes are persisted:
- Width and height
- X and Y coordinates
- Full-screen state

The persistence logic uses prefixes (`main` and `find`) to distinguish between different windows' positions.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:99-107](), [src/us/deathmarine/luyten/ConfigSaver.java:159-165]()

## User Preferences Persistence

The `LuytenPreferences` class holds various user-configurable options. The `ConfigSaver` uses reflection to dynamically save and load all fields from this class, making it extensible for future preferences without modifying the persistence code.

```mermaid
flowchart TD
    subgraph "Saving Preferences"
        A["saveConfig()"] --> B["saveLuytenPreferences()"]
        B --> C["For each field in LuytenPreferences"]
        C --> D{"What is field type?"}
        D -->|"String"| E["prefs.put(fieldName, value)"]
        D -->|"Boolean"| F["prefs.putBoolean(fieldName, value)"]
        D -->|"Integer"| G["prefs.putInt(fieldName, value)"]
    end
    
    subgraph "Loading Preferences"
        H["loadConfig()"] --> I["loadLuytenPreferences()"]
        I --> J["For each field in LuytenPreferences"]
        J --> K{"What is field type?"}
        K -->|"String"| L["field.set(prefs.get(fieldName, default))"]
        K -->|"Boolean"| M["field.setBoolean(prefs.getBoolean(fieldName, default))"]
        K -->|"Integer"| N["field.setInt(prefs.getInt(fieldName, default))"]
    end
```

The reflective approach:
1. Iterates through all non-static fields in `LuytenPreferences`
2. Uses the field name as the preference key
3. Handles different types (String, Boolean, Integer) appropriately
4. Provides default values when loading if preferences don't exist

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:110-133](), [src/us/deathmarine/luyten/ConfigSaver.java:167-186]()

## File Dialog Directory Persistence

Luyten remembers the last directories used for file operations, making it easier for users to work with files in the same locations across sessions.

The `DirPreferences` class specifically handles:
- Open dialog directories (for loading JAR/class files)
- Save dialog directories (for saving decompiled source)

```mermaid
sequenceDiagram
    participant "FileDialog" as FD
    participant "DirPreferences" as DP
    participant "LuytenPreferences" as LP
    participant "JFileChooser" as JFC
    
    Note over FD: User opens file dialog
    FD->>DP: retrieveOpenDialogDir(fileChooser)
    DP->>LP: getFileOpenCurrentDirectory()
    LP-->>DP: lastDirectory
    DP->>JFC: setCurrentDirectory(lastDirectory)
    
    Note over FD: User selects file and confirms
    FD->>DP: saveOpenDialogDir(fileChooser)
    DP->>JFC: getCurrentDirectory()
    JFC-->>DP: currentDirectory
    DP->>LP: setFileOpenCurrentDirectory(currentDirectory)
```

This persistence improves user experience by reducing navigation effort when working with files in common locations.

Sources: [src/us/deathmarine/luyten/DirPreferences.java:14-61](), [src/us/deathmarine/luyten/FileDialog.java:40-82]()

## Persistence Storage Location

The Java Preferences API stores settings in platform-specific locations:

- **Windows**: Registry under `HKEY_CURRENT_USER\Software\JavaSoft\Prefs\us\deathmarine\luyten`
- **macOS**: XML files in `~/Library/Preferences/us.deathmarine.luyten.plist`
- **Linux**: Files in `~/.java/.userPrefs/us/deathmarine/luyten`

This approach ensures cross-platform compatibility while leveraging native storage mechanisms.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:135-138]()

## Initialization and Persistence Flow

The state persistence system follows a specific flow for initialization and saving:

1. **Application Startup**:
   - `ConfigSaver.getLoadedInstance()` is called
   - If this is the first call, a new instance is created and `loadConfig()` is invoked
   - Configuration values are loaded from the Java Preferences API
   - Default values are used for any settings not found

2. **Runtime Usage**:
   - Components access settings through `ConfigSaver.getLoadedInstance()`
   - Changes to settings are made to objects held by the ConfigSaver instance

3. **Saving Changes**:
   - `ConfigSaver.saveConfig()` is called when settings change (typically from UI actions)
   - All current settings are written to the Java Preferences API

This pattern ensures settings are loaded once at startup and saved promptly when changed.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:44-54](), [src/us/deathmarine/luyten/ConfigSaver.java:135-157]()

---

# Page: Platform-specific Features

# Platform-specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/us/deathmarine/luyten/Keymap.java](src/us/deathmarine/luyten/Keymap.java)
- [src/us/deathmarine/luyten/LuytenOsx.java](src/us/deathmarine/luyten/LuytenOsx.java)
- [src/us/deathmarine/luyten/SystemInfo.java](src/us/deathmarine/luyten/SystemInfo.java)

</details>



## Purpose and Scope

This document outlines the platform-specific features and adaptations in the Luyten decompiler. While Luyten is primarily a Java application with cross-platform compatibility, it includes specialized functionality and optimizations for different operating systems, particularly macOS and Windows. For general application architecture information, see [Architecture](#2).

## Overview

Luyten implements several platform-specific features to provide a native-like experience across different operating systems. These adaptations include:

- Custom application lifecycle handling
- Platform-appropriate keyboard shortcuts
- Native file associations
- Platform-specific packaging and distribution

```mermaid
flowchart TD
    subgraph "Platform-specific Components"
        direction TB
        Base["Base Application (Luyten.java)"]
        MacOS["macOS Support (LuytenOsx.java)"]
        Windows["Windows Support (EXE Packaging)"]
        CrossPlatform["Cross-platform Utilities (SystemInfo.java, Keymap.java)"]
        
        Base --- MacOS
        Base --- Windows
        Base --- CrossPlatform
    end
    
    subgraph "Platform Build Outputs"
        direction TB
        JAR["JAR File (All Platforms)"]
        EXE["Windows Executable (.exe)"]
        APP["macOS App Bundle (.app)"]
        
        JAR --- EXE
        JAR --- APP
    end

    Base --> JAR
    MacOS --> APP
    Windows --> EXE
```

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:1-31](), [src/us/deathmarine/luyten/SystemInfo.java:1-11](), [src/us/deathmarine/luyten/Keymap.java:1-15](), [pom.xml:147-187](), [pom.xml:188-258]()

## Operating System Detection

Luyten implements a simple but effective system to detect the operating system. The `SystemInfo` class contains platform detection logic that other parts of the application use to adapt their behavior.

```java
public class SystemInfo {
    private static final String OS_NAME = System.getProperty("os.name");
    private static final String OS_NAME_LOWER = OS_NAME.toLowerCase(Locale.US);

    public static boolean IS_MAC = OS_NAME_LOWER.startsWith("mac");
}
```

This flag is used throughout the application to conditionally apply platform-specific behavior.

Sources: [src/us/deathmarine/luyten/SystemInfo.java:1-11]()

## Platform-specific Input Handling

### Keyboard Shortcuts

Luyten adjusts keyboard shortcuts based on the detected platform. On macOS, the Command key (⌘) is typically used for keyboard shortcuts instead of the Control key used on Windows and Linux. The `Keymap` class provides a method to determine the appropriate modifier key based on the current platform:

```java
public static int ctrlDownModifier() {
    return SystemInfo.IS_MAC ? InputEvent.META_DOWN_MASK : InputEvent.CTRL_DOWN_MASK;
}
```

This ensures that keyboard shortcuts feel native on each platform.

Sources: [src/us/deathmarine/luyten/Keymap.java:1-15]()

## macOS Integration

Luyten provides enhanced integration with macOS through the `LuytenOsx` class, which extends the main `Luyten` class to add macOS-specific functionality.

```mermaid
classDiagram
    class Luyten {
        +main(String[] args)
        +addToPendingFiles(File)
        +processPendingFiles()
        +quitInstance()
    }
    
    class LuytenOsx {
        +main(String[] args)
    }
    
    class Application {
        +addApplicationListener()
    }
    
    class ApplicationAdapter {
        +handleOpenFile(ApplicationEvent)
        +handleQuit(ApplicationEvent)
    }
    
    Luyten <|-- LuytenOsx : extends
    LuytenOsx --> Application : uses
    Application --> ApplicationAdapter : uses
```

### macOS Application Lifecycle

The `LuytenOsx` class uses the Apple Java Extensions API to integrate with macOS system events:

1. **Custom Event Handling**: It registers listeners for macOS-specific events like file opening and application quitting.
2. **Drag and Drop Support**: Files dropped onto the application icon are handled by the `handleOpenFile` method.
3. **Quit Handling**: The macOS-standard Quit command (⌘Q) is properly handled by the `handleQuit` method.

```java
Application app = new Application();
app.addApplicationListener(new ApplicationAdapter() {
    public void handleOpenFile(ApplicationEvent e) {
        Luyten.addToPendingFiles(new File(e.getFilename()));
        Luyten.processPendingFiles();
    }

    public void handleQuit(ApplicationEvent e) {
        Luyten.quitInstance();
    }
});
```

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:1-31]()

## Platform-specific Build and Packaging

Luyten's build system is configured to produce platform-specific packages for different operating systems.

### macOS App Bundle

For macOS, Luyten uses a combination of Maven plugins to create a proper macOS `.app` bundle:

1. The `download-maven-plugin` fetches the `universalJavaApplicationStub` script, which allows the app to work with different JVM versions on macOS.
2. The `maven-antrun-plugin` with `jarbundler` creates the `.app` bundle structure.
3. The resulting app includes:
   - File type associations for common Java-related file formats (.class, .java, .jar, .war, .ear, .zip)
   - High-resolution icon support
   - macOS integration through `LuytenOsx` as the main class

```
Luyten.app/
├── Contents/
│   ├── Info.plist           # Application metadata
│   ├── MacOS/
│   │   └── universalJavaApplicationStub.sh  # Java launcher
│   ├── Resources/
│   │   └── luyten.icns      # macOS icon file
│   └── Java/
│       └── luyten-x.x.x.jar # Application JAR
```

The build process also creates a ZIP archive of the application bundle for distribution.

Sources: [pom.xml:188-258]()

### Windows Executable

For Windows, Luyten uses the `launch4j-maven-plugin` to create a Windows executable (.exe) file:

1. The plugin wraps the JAR file into a Windows executable
2. Configuration includes:
   - Application icon
   - JRE requirements (version 1.7-1.8)
   - Memory settings (128MB initial, 1024MB maximum)
   - Version information and metadata

The Windows executable provides the following advantages:
- Native look and feel on Windows
- Ability to associate file types at the OS level
- Proper application icon in the taskbar and file explorer

Sources: [pom.xml:147-187]()

## Cross-platform Considerations

While Luyten includes platform-specific features, its core functionality remains consistent across all supported platforms. The application uses:

1. **Java's platform independence**: The majority of the code runs identically on all platforms
2. **Conditional adaptations**: Only specific UI and system integration features adapt to the platform
3. **Maven build system**: Produces compatible artifacts for all target platforms from a single codebase

This approach ensures users get a familiar experience regardless of platform while still benefiting from native platform integration where appropriate.

## Platform-specific Dependencies

The table below outlines the platform-specific dependencies in Luyten:

| Platform | Dependency | Purpose |
|----------|------------|---------|
| macOS | AppleJavaExtensions (1.4) | Provides API for macOS integration |
| macOS | universalJavaApplicationStub | Launcher script for macOS .app bundles |
| macOS | jarbundler-core (3.3.0) | Tool for creating macOS .app bundles |
| Windows | launch4j-maven-plugin (1.7.4) | Tool for creating Windows executables |
| All Platforms | Maven Shade Plugin (2.4.2) | Creates uber-JAR with all dependencies |

Sources: [pom.xml:12-16](), [pom.xml:188-258](), [pom.xml:147-187](), [pom.xml:101-121]()

## Platform Feature Comparison

| Feature | macOS | Windows | Linux/Other |
|---------|-------|---------|-------------|
| Native executable format | .app bundle | .exe | JAR |
| System integration | Apple Event handling | - | - |
| Drag & drop to icon | ✓ | - | - |
| File associations | ✓ | ✓ | - |
| Keyboard shortcuts | ⌘ (Command) | Ctrl | Ctrl |
| Packaging | ZIP archive | EXE installer | JAR |

---

# Page: macOS Integration

# macOS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/us/deathmarine/luyten/Keymap.java](src/us/deathmarine/luyten/Keymap.java)
- [src/us/deathmarine/luyten/LuytenOsx.java](src/us/deathmarine/luyten/LuytenOsx.java)
- [src/us/deathmarine/luyten/SystemInfo.java](src/us/deathmarine/luyten/SystemInfo.java)

</details>



## Purpose and Scope

This page documents the macOS-specific features and integration points in the Luyten decompiler. It covers how Luyten adapts to the macOS environment, including application lifecycle events, file handling, keyboard shortcuts, and how the project is packaged as a native macOS application.

For information about general application architecture, see [Architecture](#2). For platform-specific features on Windows, see [Windows Features](#8.2).

## Overview of macOS Integration

Luyten provides specialized integration with macOS through platform-specific code to ensure the application behaves according to macOS conventions. This integration includes:

1. Native application bundle (.app) packaging
2. macOS application lifecycle management
3. Support for opening files via drag-and-drop to the dock icon
4. macOS-specific keyboard shortcuts
5. Registration of supported file types with the operating system

```mermaid
flowchart TB
    subgraph "macOS Integration"
        direction TB
        LuytenOsx["LuytenOsx"]
        AppleAPI["Apple Java Extensions API"]
        SystemInfo["SystemInfo"]
        Keymap["Keymap"]
    end

    subgraph "Core Application"
        direction TB
        Luyten["Luyten (Main Class)"]
    end

    subgraph "macOS Platform"
        direction TB
        AppEvents["Application Events"]
        FileOpen["File Open Events"]
        QuitEvent["Quit Events"]
    end

    LuytenOsx -->|"extends"| Luyten
    LuytenOsx -->|"uses"| AppleAPI
    SystemInfo -->|"detects platform"| Luyten
    Keymap -->|"adapts shortcuts"| Luyten
    
    AppEvents -->|"triggers"| LuytenOsx
    FileOpen -->|"handleOpenFile()"| LuytenOsx
    QuitEvent -->|"handleQuit()"| LuytenOsx
```

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:1-31](), [src/us/deathmarine/luyten/SystemInfo.java:1-11](), [src/us/deathmarine/luyten/Keymap.java:1-15]()

## `LuytenOsx` Class - macOS Application Integration

The `LuytenOsx` class extends the main `Luyten` class to add macOS-specific functionality. It primarily integrates with Apple's Application event system to handle events like file opening and application quit requests.

```mermaid
classDiagram
    class Luyten {
        +main(String[] args)
        +addToPendingFiles(File)
        +processPendingFiles()
        +quitInstance()
    }
    
    class LuytenOsx {
        +main(String[] args)
    }
    
    class ApplicationAdapter {
        +handleOpenFile(ApplicationEvent)
        +handleQuit(ApplicationEvent)
    }
    
    LuytenOsx --|> Luyten: extends
    LuytenOsx ..> ApplicationAdapter: uses
    
    note for LuytenOsx "Main entry point for macOS"
    note for ApplicationAdapter "Apple Java Extensions API"
```

When Luyten is launched on macOS, the entry point is `LuytenOsx.main()` rather than `Luyten.main()`. The `LuytenOsx` class:

1. Creates a new instance of Apple's `Application` class
2. Registers an `ApplicationAdapter` to handle macOS-specific events
3. Defines handlers for file open events (e.g., when files are dropped on the dock icon)
4. Defines a handler for application quit events
5. Calls the parent `Luyten.main()` to continue normal application initialization

Key event handlers:

- `handleOpenFile(ApplicationEvent)`: Opens files when they're dropped on the Luyten dock icon
- `handleQuit(ApplicationEvent)`: Handles the macOS Quit menu action properly

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:1-31]()

## Platform Detection

Luyten uses the `SystemInfo` class to determine whether it's running on macOS. This affects several aspects of the application's behavior:

```java
public class SystemInfo {
    private static final String OS_NAME = System.getProperty("os.name");
    private static final String OS_NAME_LOWER = OS_NAME.toLowerCase(Locale.US);

    public static boolean IS_MAC = OS_NAME_LOWER.startsWith("mac");
}
```

The `IS_MAC` flag is used throughout the codebase to adapt functionality for macOS.

Sources: [src/us/deathmarine/luyten/SystemInfo.java:1-11]()

## macOS Keyboard Mapping

Keyboard shortcuts in macOS differ from other platforms. In particular, on macOS:

- The Command (⌘) key is used for most shortcuts instead of Ctrl
- Ctrl+click is mapped to the context menu by default

The `Keymap` class accommodates these differences:

```java
public static int ctrlDownModifier() {
    return SystemInfo.IS_MAC ? InputEvent.META_DOWN_MASK : InputEvent.CTRL_DOWN_MASK;
}
```

This method returns the appropriate modifier key constant based on the platform:
- `InputEvent.META_DOWN_MASK` (Command key) for macOS
- `InputEvent.CTRL_DOWN_MASK` (Ctrl key) for all other platforms

This ensures that keyboard shortcuts work naturally on each platform according to user expectations.

Sources: [src/us/deathmarine/luyten/Keymap.java:1-15]()

## Building for macOS

Luyten includes a comprehensive build process to create a native macOS application bundle (.app) with proper integration. The build process is defined in the project's `pom.xml` file.

```mermaid
flowchart TD
    Maven["Maven Build Process"]
    
    subgraph "Download Phase"
        Universal["Download universalJavaApplicationStub"]
    end
    
    subgraph "Package Phase"
        Jar["Create Uber JAR"]
        JarBundler["JarBundler Ant Task"]
        FilePerms["Set Execute Permissions"]
        Zip["Create ZIP Archive"]
    end
    
    subgraph "Output"
        AppBundle["Luyten.app Bundle"]
        ZipFile["Luyten-OSX-{version}.zip"]
    end
    
    Maven -->|"process-resources phase"| Universal
    Maven -->|"package phase"| Jar
    Jar --> JarBundler
    Universal --> FilePerms
    FilePerms --> JarBundler
    JarBundler -->|"creates"| AppBundle
    AppBundle -->|"packaged into"| Zip
    Zip -->|"creates"| ZipFile
    
    class AppBundle,ZipFile emphasis
```

The build process involves several steps:

1. **Download universalJavaApplicationStub** - A script that properly handles Java application launching on macOS
   - Uses the download-maven-plugin
   - Downloaded during the process-resources phase

2. **Create the application bundle** using JarBundler
   - Sets up file permissions for the stub script
   - Configures the application with macOS-specific metadata
   - Registers file types that Luyten can open
   - Sets up proper icons and other resources

3. **Create a ZIP archive** of the application bundle for distribution

### Application Bundle Configuration

The JarBundler Ant task configures several macOS-specific properties:

| Property | Value | Purpose |
|----------|-------|---------|
| Main Class | `us.deathmarine.luyten.LuytenOsx` | Entry point for macOS |
| Stub File | `universalJavaApplicationStub.sh` | Handles Java launching across macOS versions |
| Screen Menu | true | Places menus in macOS menu bar |
| High Resolution | true | Supports Retina displays |
| Document Types | class, java, jar, war, ear, zip | Associates file types with Luyten |
| JVM Version | 1.7+ | Required Java version |
| Icon | luyten.icns | Application icon in macOS format |

Sources: [pom.xml:188-258]()

### File Type Registration

The macOS application bundle registers the following file types that Luyten can open:

| Document Type | Extensions | Role |
|---------------|------------|------|
| Class File | .class | Viewer |
| Java File | .java | Viewer |
| Jar File | .jar | Viewer |
| War File | .war | Viewer |
| Ear File | .ear | Viewer |
| Zip File | .zip | Viewer |

This registration enables macOS to associate these file types with Luyten, allowing files to be opened by double-clicking or dragging to the Luyten icon.

Sources: [pom.xml:233-238]()

## Technical Dependencies

Luyten's macOS integration depends on:

1. **Apple Java Extensions API**
   - Provides interfaces to macOS application events
   - Defined as a Maven dependency in pom.xml
   - Used by `LuytenOsx` class

2. **universalJavaApplicationStub**
   - External script downloaded during build
   - Handles launching Java applications on various macOS versions
   - Adapts to changes in macOS Java support

3. **JarBundler**
   - Maven plugin that creates macOS .app bundles
   - Configures application metadata and file associations

Sources: [pom.xml:12-16](), [pom.xml:188-207](), [pom.xml:251-257]()

---

# Page: Windows Features

# Windows Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/us/deathmarine/luyten/Keymap.java](src/us/deathmarine/luyten/Keymap.java)
- [src/us/deathmarine/luyten/LuytenOsx.java](src/us/deathmarine/luyten/LuytenOsx.java)
- [src/us/deathmarine/luyten/SystemInfo.java](src/us/deathmarine/luyten/SystemInfo.java)

</details>



This page documents the Windows-specific features, build configuration, and runtime behaviors of the Luyten decompiler. For information about macOS-specific features, please see [macOS Integration](#8.1).

## Windows Executable Packaging

Luyten provides a native Windows executable (.exe) format that allows users to run the application like any other Windows program, without needing to manually execute a JAR file.

### Launch4j Configuration

The Windows executable is built using the Launch4j Maven plugin, which wraps the Java application in a native Windows executable with the following features:

- Custom application icon
- Pre-configured JRE requirements
- Windows-specific version information and metadata
- Proper file associations for class and JAR files

```mermaid
flowchart TD
    subgraph "Windows Build Process"
        direction TB
        jar["Luyten JAR File"] -->|"launch4j-maven-plugin"| exe["Windows EXE"]
        icon["luyten.ico"] -->|"Provides icon"| exe
        jreConfig["JRE Configuration"] -->|"Sets Java requirements"| exe
        versionInfo["Windows Version Info"] -->|"Sets metadata"| exe
    end

    subgraph "Launch4j Configuration"
        direction TB
        headerType["headerType: gui"]
        mainClass["mainClass: us.deathmarine.luyten.Luyten"]
        jreSettings["JRE: 1.7.0 - 1.8.0"]
        heapSettings["Initial heap: 128MB\nMax heap: 1024MB"]
    end
    
    launch4j["launch4j-maven-plugin"] -->|"configured by"| Launch4j
```

Sources: [pom.xml:147-187]()

### Windows Executable Properties

The Windows executable includes the following metadata and configuration properties:

| Property | Value | Description |
|----------|-------|-------------|
| Icon | luyten.ico | Custom application icon |
| Main Class | us.deathmarine.luyten.Luyten | Entry point class |
| Min JRE Version | 1.7.0 | Minimum required Java version |
| Max JRE Version | 1.8.0 | Maximum supported Java version |
| Initial Heap Size | 128MB | Starting memory allocation |
| Max Heap Size | 1024MB | Maximum memory allocation |
| File Description | Java Decompiler | Windows Explorer description |
| Product Name | luyten | Product name in Windows |

Sources: [pom.xml:158-183]()

## Windows Runtime Behavior

Unlike macOS, which requires a special `LuytenOsx` class extending the main `Luyten` class, Windows uses the default implementation. This approach follows the "code to the common case" design pattern, where Windows-specific behaviors are integrated into the main application flow.

```mermaid
classDiagram
    class Luyten {
        +main(String[] args)
        +quitInstance()
        +addToPendingFiles(File)
        +processPendingFiles()
    }
    
    class LuytenOsx {
        +main(String[] args)
    }
    
    Luyten <|-- LuytenOsx
    
    class SystemInfo {
        +IS_MAC: boolean
    }
    
    class Keymap {
        +ctrlDownModifier(): int
    }
    
    Keymap --> SystemInfo: uses
```

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:11-31](), [src/us/deathmarine/luyten/SystemInfo.java:5-10]()

### Platform Detection

Luyten uses the `SystemInfo` class to detect the operating system and adjust behavior accordingly. Windows is identified as any non-macOS platform:

```mermaid
flowchart TD
    start["OS Detection"] --> isOsMac{"SystemInfo.IS_MAC?"}
    isOsMac -->|"Yes"| macBehavior["Use macOS-specific behavior"]
    isOsMac -->|"No"| winBehavior["Use Windows/default behavior"]
    
    subgraph "System Info Implementation"
        direction TB
        osCheck["Check os.name property"]
        setFlag["Set IS_MAC flag"]
    end
```

Sources: [src/us/deathmarine/luyten/SystemInfo.java:5-10]()

### Keyboard and Mouse Mappings

Windows uses the CTRL key as its primary modifier key for keyboard shortcuts and context menu activation, whereas macOS uses the META (Command) key. The `Keymap` class handles this platform-specific behavior:

| Action | Windows Modifier | macOS Modifier |
|--------|------------------|----------------|
| Context Menu | CTRL+click | META+click |
| Copy | CTRL+C | META+C |
| Find | CTRL+F | META+F |
| Save | CTRL+S | META+S |

Sources: [src/us/deathmarine/luyten/Keymap.java:5-14]()

## Windows-specific Build Configuration

The Maven build system creates Windows-specific artifacts as part of the build process. The key components involved in Windows packaging are:

1. The `maven-shade-plugin` creates a standalone JAR with all dependencies included
2. The `launch4j-maven-plugin` converts the JAR to a Windows executable (.exe)

```mermaid
flowchart LR
    subgraph "Maven Build Process"
        direction TB
        compileStep["Compile Java sources"]
        packageJar["Create JAR\n(maven-shade-plugin)"]
        createExe["Create Windows EXE\n(launch4j-maven-plugin)"]
        
        compileStep --> packageJar
        packageJar --> createExe
    end
    
    subgraph "Artifacts"
        direction TB
        jarFile["luyten-0.7.0.jar"]
        exeFile["luyten-0.7.0.exe"]
    end
    
    createExe -->|"produces"| exeFile
    packageJar -->|"produces"| jarFile
```

Sources: [pom.xml:101-187]()

### Windows Executable File Structure

The Windows executable created by Launch4j has the following internal structure:

1. Launch4j native wrapper code
2. Bundled Luyten JAR file
3. JRE configuration
4. Windows resource metadata (icon, version info)

When the executable is launched on Windows:

1. Launch4j checks for an appropriate JRE installation
2. If found, it launches the application using the configured main class
3. If not found, it displays an error message about the missing JRE

Sources: [pom.xml:158-183]()

## Windows Compatibility Considerations

### JRE Requirements

The Windows build is configured to:
- Require minimum Java 7 (1.7.0)
- Support maximum Java 8 (1.8.0)
- Allocate between 128MB and 1024MB of heap memory

These constraints ensure the application runs reliably on a wide range of Windows systems while maintaining compatibility with the libraries it depends on.

Sources: [pom.xml:167-172]()

### File Associations

While the macOS version explicitly defines document type associations in its bundle configuration, the Windows version does not include automatic file associations in the build. To associate JAR, class, and other files with Luyten on Windows, users must manually set file associations through Windows Explorer.

The application does support opening files via command-line arguments regardless of file associations:

```
luyten-0.7.0.exe path/to/file.jar
```

Sources: [pom.xml:147-187]()