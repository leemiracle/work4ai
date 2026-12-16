<!-- source: DeepWiki mcp.deepwiki.com · repo google/android-classyshark · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/Main.java](ClassySharkWS/src/com/google/classyshark/Main.java)
- [ClassySharkWS/src/com/google/classyshark/Version.java](ClassySharkWS/src/com/google/classyshark/Version.java)
- [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java](ClassySharkWS/src/com/google/classyshark/cli/CliMode.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java](ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/IDisplayArea.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/IDisplayArea.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/JavaTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/JavaTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/MetaObject.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/MetaObject.java)

</details>



ClassyShark is an advanced binary file explorer designed for analyzing Android APKs, JAR files, DEX files, and native libraries. It provides developers and security researchers with powerful tools to examine the structure, content, and potential security concerns in binary files.

## Purpose and Capabilities

ClassyShark serves as a comprehensive tool for Android application analysis, enabling users to:

- Browse and inspect the contents of various binary archives (APK, JAR, DEX, ELF, etc.)
- View decompiled Java classes with syntax highlighting
- Analyze method counts and package dependencies
- Examine Android manifest files
- Identify potential security concerns in applications
- Export analyzed content for further processing

For detailed information about the system architecture, see [System Architecture](#2).

## System Architecture Overview

ClassyShark is built around several key components that work together to provide its functionality:

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Mode (ClassySharkPanel)"]
        CLI["CLI Mode (CliMode)"]
    end
    
    subgraph "Core Analysis Engine"
        SG["SilverGhost"]
        TR["Translators"]
        CR["ContentReaders"]
    end
    
    subgraph "Visualization Components"
        DA["DisplayArea"]
        FT["FilesTree"]
        RC["RingChartPanel"]
        MC["MethodsCountPanel"]
    end
    
    GUI --> DA
    GUI --> FT
    GUI --> RC
    GUI --> MC
    CLI --> SG
    
    DA --> SG
    FT --> SG
    RC --> SG
    MC --> SG
    
    SG --> TR
    SG --> CR
```

**Figure 1: ClassyShark High-Level Architecture**

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:59-79](), [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:32-47]()

## Main Components

### Core Analysis Engine (SilverGhost)

The SilverGhost system forms the core of ClassyShark's analysis capabilities. It handles reading binary archives, extracting their contents, and coordinating the translation of binary elements into human-readable formats.

### User Interfaces

ClassyShark provides two primary user interfaces:

1. **GUI Mode**: A comprehensive graphical interface with interactive components for examining binary files
2. **CLI Mode**: A command-line interface supporting batch operations and integration with scripts

The application automatically determines which mode to use based on command-line arguments:

```mermaid
flowchart LR
    Start["Main.main()"] --> Check["isGui(args)"]
    Check -- "Yes (empty args or -open)" --> GUI["GuiMode.with()"]
    Check -- "No (other arguments)" --> CLI["CliMode.with()"]
```

**Figure 2: Interface Selection Logic**

Sources: [ClassySharkWS/src/com/google/classyshark/Main.java:34-47]()

### Translation System

The translation system converts various binary formats into human-readable representations. Different translators handle specific file types:

- JavaTranslator: Converts Java class files
- DexTranslator: Handles DEX code
- ApkTranslator: Processes Android application packages
- XmlTranslator: Formats Android manifest files

## Data Flow

When a user opens a file in ClassyShark, the data flows through the system as follows:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant SG as "SilverGhost"
    participant TR as "Translator"
    participant DA as "DisplayArea"
    
    User->>UI: Open Binary File
    UI->>SG: setBinaryArchive(file)
    SG->>SG: readContents()
    SG-->>UI: getAllClassNames()
    
    User->>UI: Select Class
    UI->>SG: translateArchiveElement(className)
    SG->>TR: create appropriate translator
    TR->>TR: apply()
    TR-->>SG: return elements
    SG-->>UI: getArchiveElementTokens()
    UI->>DA: displayClass(tokens)
    DA-->>User: Show formatted class
```

**Figure 3: ClassyShark Data Flow**

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:363-395](), [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java:319-335]()

## GUI Components

The GUI consists of several key components:

1. **ClassySharkPanel**: Main controller for the GUI interface
2. **DisplayArea**: Displays class content with syntax highlighting
3. **FilesTree**: Tree view of archive contents
4. **MethodsCountPanel**: Displays method count information
5. **RingChartPanel**: Visualizes method count proportions

```mermaid
classDiagram
    class ClassySharkPanel {
        -SilverGhost silverGhost
        -DisplayArea displayArea
        -FilesTree filesTree
        -MethodsCountPanel methodsCountPanel
        -RingChartPanel ringChartPanel
        -Toolbar toolbar
    }
    
    class ViewerController {
        <<interface>>
        +onSelectedClassName(String)
        +onSelectedImportFromMouseClick(String)
        +onSelectedTypeClassFromMouseClick(String)
        +onSelectedMethodCount(ClassNode)
    }
    
    class ToolbarController {
        <<interface>>
        +openArchive()
        +onGoBackPressed()
        +onViewTopClassPressed()
        +onExportButtonPressed()
    }
    
    ClassySharkPanel --|> ViewerController : implements
    ClassySharkPanel --|> ToolbarController : implements
    ClassySharkPanel --* DisplayArea : contains
    ClassySharkPanel --* FilesTree : contains
    ClassySharkPanel --* MethodsCountPanel : contains
    ClassySharkPanel --* RingChartPanel : contains
```

**Figure 4: GUI Component Relationships**

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:300-350]()

## Command-Line Interface

The CLI mode supports several operations:

| Command | Description |
|---------|-------------|
| -export | Export archive contents or specific classes from an APK |
| -inspect | Analyze and display APK information |
| -methodcounts | Display method counts for packages |
| -update | Check for and download updates |

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:47-80]()

## Display System

ClassyShark's display system uses tokens with specific tags to render syntax-highlighted code:

```mermaid
classDiagram
    class Translator {
        <<interface>>
        +apply()
        +getElementsList() List~ELEMENT~
    }
    
    class ELEMENT {
        +String text
        +TAG tag
    }
    
    class TAG {
        <<enumeration>>
        MODIFIER
        IDENTIFIER
        ANNOTATION
        DOCUMENT
        XML_TAG
        XML_ATTR_NAME
        XML_ATTR_VALUE
    }
    
    Translator --> ELEMENT : produces
    ELEMENT --> TAG : has
```

**Figure 5: Display Elements System**

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java:337-381](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/JavaTranslator.java:112-114]()

## Current Version

ClassyShark is currently at version 8.2 as defined in the Version class.

Sources: [ClassySharkWS/src/com/google/classyshark/Version.java:24-25]()

## Related Wiki Sections

For more detailed information about specific aspects of ClassyShark, refer to these wiki sections:
- [Core Analysis Engine](#2.1): Details on the SilverGhost system
- [Translators System](#2.2): More about how binary formats are converted to readable text
- [GUI Components](#3.1): In-depth look at the graphical interface
- [Command-Line Interface](#3.4): Comprehensive documentation of CLI capabilities
- [APK Analysis](#4): Detailed information about APK analysis features

---

