# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/Shark.java](ClassySharkWS/src/com/google/classyshark/Shark.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java](ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java](ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/Translator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/Translator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/elf/ElfTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/elf/ElfTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/jar/JarInfoTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/jar/JarInfoTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/MetaObjectWithMapper.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/MetaObjectWithMapper.java)
- [CommandLine.pdf](CommandLine.pdf)

</details>



This document provides an overview of ClassyShark's system architecture, describing its major components and how they interact. It covers the high-level design, core analysis engine, translators system, and data flow within the application. For information about user interfaces, see [User Interfaces](#3).

## High-Level Architecture

ClassyShark is designed around a modular architecture centered on the "SilverGhost" core analysis engine, with separate user interfaces and visualization components for maximum flexibility. This design enables both interactive GUI usage and automated CLI processing of binary files.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Mode"]
        CLI["CLI Mode"]
    end
    
    subgraph "Core Analysis Engine"
        SG["SilverGhost"]
        SGF["SilverGhostFacade"]
        CR["ContentReader"]
        RD["Reducer"]
    end
    
    subgraph "Translation System"
        TF["TranslatorFactory"]
        TR["Translators"]
        APK["APK Translator"]
        JAR["JAR Translator"]
        DEX["DEX Translator"]
        ELF["ELF Translator"]
        JAVA["Java Translator"]
        XML["XML Translator"]
    end
    
    subgraph "Support Systems"
        TH["Theme System"]
        UP["Update System"]
    end
    
    GUI --> SG
    CLI --> SGF
    SGF --> SG
    SG --> CR
    SG --> RD
    SG --> TF
    TF --> TR
    
    TR --> APK
    TR --> JAR
    TR --> DEX
    TR --> ELF
    TR --> JAVA
    TR --> XML
    
    GUI --> TH
    GUI --> UP
    CLI --> UP
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:1-196](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:1-217]()

## Core Analysis Engine

The core analysis engine is built around the SilverGhost system, which serves as the central component for binary file analysis.

### SilverGhost

SilverGhost is the main API class for ClassyShark's analysis functionality. It coordinates:
1. Reading binary archive contents
2. Filtering class names
3. Translating archive elements to human-readable formats
4. Applying mappings (for de-obfuscation)

```mermaid
classDiagram
    class SilverGhost {
        -File binaryArchive
        -Reducer reducer
        -Translator translator
        -ContentReader contentReader
        -String manifestStr
        -static TokensMapper tokensMapper
        -static FullArchiveReader fullArchiveReader
        +setBinaryArchive(File)
        +readContents()
        +getBinaryArchive()
        +getComponents()
        +getAllClassNames()
        +getAutoCompleteClassName()
        +initClassNameFiltering()
        +filter(String)
        +isArchiveError()
        +readMappingFile(File)
        +addMappings(TokensMapper)
        +translateArchiveElement(String)
        +getArchiveElementTokens()
        +getImportsForCurrentClass()
        +getCurrentClassName()
        +getCurrentClassContent()
        +getManifestMatches(String)
    }
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:34-196]()

### SilverGhostFacade

The SilverGhostFacade provides a simpler API for common operations, abstracting away the complexity of the SilverGhost engine. It's primarily used by the CLI mode and the public API exposed through the `Shark` class.

```mermaid
classDiagram
    class SilverGhostFacade {
        <<utility>>
        +getAllClassNames(File) List~String~
        +exportClassFromApk(List~String~) void
        +getGeneratedClassString(String, File) String
        +inspectApk(List~String~) void
        +getManifest(File) String
        +getAllMethods(File) List~String~
        +inspectPackages(List~String~) void
        +getAllStrings(File) List~String~
        +exportArchive(List~String~) void
        +isMultiDex(File) boolean
        +isCustomMultiDex(File) boolean
    }

    class Shark {
        -File archiveFile
        +with(File) Shark
        +getGeneratedClass(String) String
        +getAllClassNames() List~String~
        +getManifest() String
        +getAllMethods() List~String~
        +getAllStrings() List~String~
        +isMultiDex() boolean
        +isCustomMultiDex() boolean
    }

    Shark --> SilverGhostFacade : uses
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:39-216](), [ClassySharkWS/src/com/google/classyshark/Shark.java:30-104]()

### ContentReader

The ContentReader extracts all contents from binary archives (APK, JAR, etc.) and provides access to:
- All class names
- Components (native libraries, resources, etc.)
- Archive structure

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:60-64]()

### Reducer

The Reducer processes class names and provides filtering capabilities for the user interface, enabling:
- Class name autocompletion
- Filtering class names based on user input
- Quick navigation to specific classes

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:64-105]()

## Data Flow

The following diagram illustrates how data flows through ClassyShark when analyzing a binary file:

```mermaid
flowchart LR
    subgraph "Input"
        BF["Binary File (APK/JAR/DEX/ELF)"]
    end
    
    subgraph "Processing"
        SG["SilverGhost"]
        CR["ContentReader"]
        RD["Reducer"]
        TF["TranslatorFactory"]
        TR["Translator"]
    end
    
    subgraph "Output"
        UI["User Interface"]
        DF["Display Format"]
    end
    
    BF --> SG
    SG --> CR
    CR --> SG
    SG --> RD
    
    SG --> TF
    TF --> TR
    TR --> BF
    TR --> SG
    
    SG --> UI
    UI --> DF
```

The data flow process follows these steps:

1. A binary file (APK, JAR, DEX, ELF) is provided to SilverGhost
2. SilverGhost uses ContentReader to extract all contents
3. The Reducer processes and filters class names
4. When a specific element is selected, SilverGhost uses TranslatorFactory to create an appropriate Translator
5. The Translator analyzes the element and returns structured data
6. SilverGhost formats the output for display by the user interface

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:60-130]()

## Translators System

The translation system is responsible for converting binary formats into human-readable representations. This is a critical part of ClassyShark that enables users to inspect the contents of binary files.

### Translator Interface

All translators implement the `Translator` interface, which defines methods for:
- Getting the class name
- Adding a mapper (for de-obfuscation)
- Applying the translation
- Getting elements list and dependencies

```mermaid
classDiagram
    class Translator {
        <<interface>>
        +TAG enum
        +ELEMENT class
        +getClassName() String
        +addMapper(TokensMapper) void
        +apply() void
        +getElementsList() List~ELEMENT~
        +getDependencies() List~String~
    }

    class ELEMENT {
        +String text
        +TAG tag
        +ELEMENT(String, TAG)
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
        XML_CDATA
        XML_COMMENT
        XML_DEFAULT
        SELECTION
    }

    Translator ..> ELEMENT
    ELEMENT --> TAG
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/Translator.java:17-58]()

### TranslatorFactory

The TranslatorFactory is responsible for creating the appropriate translator for a specific file type:

```mermaid
flowchart TD
    TF["TranslatorFactory"]
    
    subgraph "File Types"
        APK["APK file"]
        DEX["DEX file"]
        CLASS["CLASS file"]
        JAR["JAR file"]
        ELF["ELF file (native)"]
        XML["XML file"]
    end
    
    subgraph "Translators"
        APK_T["ApkTranslator"]
        DEX_T["DexTranslator"]
        JAVA_T["JavaTranslator"]
        JAR_T["JarInfoTranslator"]
        ELF_T["ElfTranslator"]
        XML_T["XmlHighlighter"]
    end
    
    TF --> APK
    TF --> DEX
    TF --> CLASS
    TF --> JAR
    TF --> ELF
    TF --> XML
    
    APK --> APK_T
    DEX --> DEX_T
    CLASS --> JAVA_T
    JAR --> JAR_T
    ELF --> ELF_T
    XML --> XML_T
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:121-129]()

### Specific Translators

Several specialized translators handle different file types:

1. **JAR Translator**: Provides information about JAR files, including class count and file size
   ```java
   public class JarInfoTranslator implements Translator {
       // Extracts information about JAR files
       // Provides class count and file size
   }
   ```

2. **ELF Translator**: Analyzes native libraries (.so files)
   ```java
   public class ElfTranslator implements Translator {
       // Extracts information from ELF binary format
       // Shows dependencies and dynamic symbols
   }
   ```

3. **APK Translator**: Comprehensive analysis of Android APKs
4. **DEX Translator**: Extracts information from DEX files
5. **Java Translator**: Decompiles and formats Java classes
6. **XML Translator**: Formats and highlights XML files (like AndroidManifest.xml)

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/jar/JarInfoTranslator.java:31-77](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/elf/ElfTranslator.java:37-132]()

## API Interfaces

ClassyShark provides two main API interfaces for external tools:

1. **SilverGhostFacade**: Lower-level API with individual function calls
2. **Shark**: High-level API for build and continuous integration tools

```mermaid
classDiagram
    class Shark {
        -File archiveFile
        +with(File) Shark
        +getGeneratedClass(String) String
        +getAllClassNames() List~String~
        +getManifest() String
        +getAllMethods() List~String~
        +getAllStrings() List~String~
        +isMultiDex() boolean
        +isCustomMultiDex() boolean
    }

    class SilverGhostFacade {
        <<utility>>
        +getAllClassNames(File) List~String~
        +exportClassFromApk(List~String~)
        +getGeneratedClassString(String, File) String
        +inspectApk(List~String~)
        +getManifest(File) String
        +getAllMethods(File) List~String~
        +inspectPackages(List~String~)
        +getAllStrings(File) List~String~
        +exportArchive(List~String~)
        +isMultiDex(File) boolean
        +isCustomMultiDex(File) boolean
    }

    Shark --> SilverGhostFacade : uses
```

External tools can use these APIs to:
- List all classes in an archive
- Get the decompiled code for a specific class
- Retrieve the manifest from an APK
- Extract all methods or strings
- Check if an APK is multi-dex

Sources: [ClassySharkWS/src/com/google/classyshark/Shark.java:30-104](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:39-216]()

## The De-obfuscation System

ClassyShark includes support for de-obfuscating code that has been processed by tools like ProGuard. This is implemented through:

1. **TokensMapper**: Interface for mapping obfuscated names to original names
2. **MetaObjectWithMapper**: Wraps Java metadata objects with mapping functionality

```mermaid
classDiagram
    class TokensMapper {
        +readMappings(File) void
        +getReverseClasses() Map~String,String~
    }

    class IdentityMapper {
        +readMappings(File) void
        +getReverseClasses() Map~String,String~
    }

    class MetaObject {
        +getClassGenerics(String) String
        +getName() String
        +getAnnotations() AnnotationInfo[]
        +getModifiers() int
        +getSuperclass() String
        +getSuperclassGenerics() String
        +getInterfaces() InterfaceInfo[]
        +getDeclaredFields() FieldInfo[]
        +getDeclaredConstructors() ConstructorInfo[]
        +getDeclaredMethods() MethodInfo[]
    }

    class MetaObjectWithMapper {
        -Map~String,String~ reverseMappingClasses
        -MetaObject metaObject
        +MetaObjectWithMapper(MetaObject, TokensMapper)
        +getName() String
    }

    TokensMapper <|-- IdentityMapper
    MetaObject <|-- MetaObjectWithMapper
    MetaObjectWithMapper --> TokensMapper : uses
```

The de-obfuscation process works by:
1. Loading a mapping file (typically `mapping.txt` from ProGuard)
2. Creating a TokensMapper with the mapping data
3. Applying the mapper to translators during analysis
4. Wrapping MetaObjects with MetaObjectWithMapper to display original names

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/java/MetaObjectWithMapper.java:29-94](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:110-118]()

## System Initialization and Bootstrapping

When ClassyShark starts, the initialization process follows these steps:

1. Based on command-line arguments, either GUI or CLI mode is selected
2. If using GUI, ClassySharkPanel is created to display the interface
3. If using CLI, CliMode processes command-line arguments
4. The SilverGhost engine is initialized
5. When a file is opened, SilverGhost processes it using ContentReader
6. The appropriate translators are created based on file type

This initialization pattern allows ClassyShark to function both as an interactive tool and as a command-line utility for automated processing.

Sources: [ClassySharkWS/src/com/google/classyshark/Shark.java:90-104]()

## Summary

ClassyShark's architecture is built around the central SilverGhost engine that powers its analysis capabilities. The modular design with Translators for different file types allows for extensibility and maintainability. The separate user interfaces (GUI and CLI) provide flexibility for different usage scenarios, while the public API enables integration with build and CI tools.

The main components of the system are:
- **SilverGhost**: Core analysis engine
- **Translators**: Convert binary formats to human-readable text
- **ContentReader**: Extract contents from binary archives
- **Reducer**: Filter and find classes
- **User Interfaces**: GUI and CLI for user interaction

This architecture allows ClassyShark to efficiently analyze Android APKs, JAR files, DEX files, and native libraries, providing valuable insights for developers.

---

# Page: Core Analysis Engine

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java](ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/Translator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/Translator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/elf/ElfTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/elf/ElfTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/jar/JarInfoTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/jar/JarInfoTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/MetaObjectWithMapper.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/MetaObjectWithMapper.java)

</details>



## Purpose and Scope

The Core Analysis Engine is the heart of ClassyShark, responsible for analyzing and extracting information from binary files such as APKs, JARs, DEX files, and native libraries. This document covers the architecture and operation of the SilverGhost system, which powers ClassyShark's binary analysis capabilities. For information about how specific file formats are translated into human-readable form, see [Translators System](#2.2).

## System Overview

The Core Analysis Engine is built around the SilverGhost class, which provides the main API for analyzing binary archives. SilverGhost orchestrates the process of reading, filtering, and translating binary data, acting as the central coordinator between different components.

### SilverGhost Architecture

```mermaid
classDiagram
    class SilverGhost {
        -File binaryArchive
        -Reducer reducer
        -Translator translator
        -ContentReader contentReader
        -TokensMapper tokensMapper
        -FullArchiveReader fullArchiveReader
        +setBinaryArchive(File)
        +readContents()
        +filter(String)
        +translateArchiveElement(String)
        +getArchiveElementTokens()
        +getCurrentClassContent()
    }
    
    class ContentReader {
        +load()
        +getAllClassNames()
        +getAllComponents()
    }
    
    class Reducer {
        +reduce(String)
        +getAutocompleteClassName()
        +getAllClassNames()
    }
    
    class Translator {
        <<interface>>
        +getClassName()
        +addMapper(TokensMapper)
        +apply()
        +getElementsList()
        +getDependencies()
    }
    
    class TranslatorFactory {
        +createTranslator(String, File, List, FullArchiveReader)
    }
    
    class TokensMapper {
        +readMappings(File)
        +getReverseClasses()
    }
    
    class FullArchiveReader {
        +readAsyncArchive(File)
    }
    
    SilverGhost --> ContentReader : uses
    SilverGhost --> Reducer : uses
    SilverGhost --> Translator : uses
    SilverGhost --> TokensMapper : uses
    SilverGhost --> FullArchiveReader : uses
    SilverGhost ..> TranslatorFactory : creates translators
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:34-196]()

## Core Components

### SilverGhost

SilverGhost is the main API class of the Core Analysis Engine. It coordinates the process of reading binary archives, filtering contents, and translating specific elements into human-readable form.

Key responsibilities:
- Loading binary archives
- Reading and filtering archive contents
- Translating specific archive elements
- Handling ProGuard mapping files
- Providing search functionality for manifest files

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:34-196]()

### ContentReader

ContentReader loads and parses binary archives to extract their contents. It provides access to:
- All class names within the archive
- Components within the archive (structural elements)

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:61-64](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:82-88]()

### Reducer

Reducer is responsible for filtering and reducing the list of class names based on user input. It enables:
- Text-based filtering of class names
- Autocomplete functionality for class names

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:64](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:90-100]()

### Translator System

The Translator system converts binary formats into human-readable representations. It's a key part of the analysis engine that:
- Processes specific archive elements (classes, resources, etc.)
- Generates structured data that can be displayed to users
- Extracts dependencies between classes

The interface is defined in the `Translator` interface:

```mermaid
classDiagram
    class Translator {
        <<interface>>
        +getClassName()
        +addMapper(TokensMapper)
        +apply()
        +getElementsList()
        +getDependencies()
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
        XML_CDATA
        XML_COMMENT
        XML_DEFAULT
        SELECTION
    }
    
    Translator ..> ELEMENT : returns list of
    ELEMENT --> TAG : has tag of type
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/Translator.java:26-58]()

### TranslatorFactory

TranslatorFactory creates appropriate Translator implementations based on file types:
- APK Translator for Android applications
- DEX Translator for Dalvik Executable files
- JAR Translator for Java Archive files
- ELF Translator for native libraries
- Java Translator for Java class files
- XML Translator for XML resources

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:124-127]()

### TokensMapper

TokensMapper provides mapping between obfuscated tokens and their original names, typically used with ProGuard mapping files:
- Maps obfuscated class names to original names
- Enhances readability of obfuscated code

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:111-118](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/MetaObjectWithMapper.java:24-94]()

## Main Workflow

The typical workflow of the Core Analysis Engine follows these steps:

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant SG as "SilverGhost"
    participant CR as "ContentReader"
    participant RD as "Reducer"
    participant TF as "TranslatorFactory"
    participant TR as "Translator"
    
    User->>SG: setBinaryArchive(file)
    User->>SG: readContents()
    SG->>CR: new ContentReader(binaryArchive)
    SG->>CR: load()
    CR-->>SG: return loaded contents
    SG->>RD: new Reducer(allClassNames)
    
    User->>SG: filter(searchText)
    SG->>RD: reduce(searchText)
    RD-->>SG: filtered class names
    SG-->>User: return filtered results
    
    User->>SG: translateArchiveElement(elementName)
    SG->>TF: createTranslator(elementName, binaryArchive, classNames)
    TF-->>SG: return appropriate translator
    SG->>TR: addMapper(tokensMapper)
    SG->>TR: apply()
    User->>SG: getArchiveElementTokens()
    SG->>TR: getElementsList()
    TR-->>SG: return element tokens
    SG-->>User: return formatted elements
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:52-146]()

### Setting and Reading Archives

The first step in using the Core Analysis Engine is to set the binary archive to be analyzed and read its contents:

```
silverGhost.setBinaryArchive(binaryFile);
silverGhost.readContents();
```

This process:
1. Creates a ContentReader for the archive
2. Loads all class names and components
3. Creates a Reducer for filtering
4. Reads the manifest file (for APKs)
5. Initializes asynchronous archive reading

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:52-76]()

### Filtering and Searching

Once contents are loaded, the engine provides powerful filtering capabilities:

```
List<String> results = silverGhost.filter(searchText);
```

The filter operation:
1. Passes the search text to the Reducer
2. Returns class names that match the search criteria
3. Updates autocomplete suggestions

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:98-100]()

### Translating Archive Elements

To analyze specific elements within an archive:

```
silverGhost.translateArchiveElement(elementName);
List<Translator.ELEMENT> tokens = silverGhost.getArchiveElementTokens();
```

This process:
1. Creates an appropriate Translator for the element
2. Applies the TokensMapper (if available)
3. Executes the translation process
4. Returns formatted elements for display

Each element in the result list contains:
- Text content
- A tag indicating the type (MODIFIER, IDENTIFIER, ANNOTATION, etc.)

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:121-134]()

## Specialized Analysis Features

### APK Manifest Analysis

For APK files, the Core Analysis Engine provides special handling for the Android manifest:

```
List<Translator.ELEMENT> manifestMatches = silverGhost.getManifestMatches(searchText);
```

This feature:
1. Searches the AndroidManifest.xml content for the given text
2. Returns matching sections with context (surrounding lines)
3. Formats results with appropriate tags for display

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:148-195]()

### ProGuard Mapping Support

The engine supports de-obfuscation through ProGuard mapping files:

```
silverGhost.readMappingFile(mappingFile);
```

This enables:
1. Mapping obfuscated class names to original names
2. Improving readability of obfuscated code
3. More meaningful search results

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:111-118]()

## Integration with User Interfaces

The Core Analysis Engine is designed to work with both GUI and CLI interfaces:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        GUI["GUI Mode"]
        CLI["CLI Mode"]
    end
    
    subgraph "Core Analysis Engine"
        SG["SilverGhost"]
        SGF["SilverGhostFacade"]
    end
    
    GUI -->|"Uses directly"| SG
    CLI -->|"Uses via facade"| SGF
    SGF -->|"Delegates to"| SG
    
    SG -->|"Provides data for"| GUI
    SGF -->|"Formats output for"| CLI
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhost.java:34-196]()

## Translator Examples

The Core Analysis Engine uses different translators for various file types. Here are some examples:

| File Type | Translator | Description |
|-----------|------------|-------------|
| APK       | ApkTranslator | Analyzes Android application packages |
| DEX       | DexTranslator | Translates Dalvik Executable files |
| JAR       | JarInfoTranslator | Provides information about Java Archive files |
| ELF       | ElfTranslator | Analyzes native libraries |
| Class     | JavaTranslator | Decompiles Java class files |
| XML       | XmlHighlighter | Formats and highlights XML files |

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/jar/JarInfoTranslator.java:31-78](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/elf/ElfTranslator.java:37-132]()

---

# Page: Translators System

# Translators System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/apk/ApkReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/apk/ApkReader.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlDecompressor.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlDecompressor.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlHighlighter.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlHighlighter.java)

</details>



The Translators System is a core component of ClassyShark that converts binary file formats into human-readable representations. It provides a unified framework for analyzing various formats such as APK, DEX, JAR, ELF, and XML files, making their contents accessible for inspection and analysis.

For information about how translators are integrated with the Core Analysis Engine, see [Core Analysis Engine](#2.1).

## Overview

The Translators System consists of specialized implementations that handle specific file formats. Each translator understands how to parse, analyze, and present its target format in a consistent way for the rest of the application.

```mermaid
classDiagram
    class Translator {
        <<interface>>
        +String getClassName()
        +void addMapper(TokensMapper)
        +void apply()
        +List~ELEMENT~ getElementsList()
        +List~String~ getDependencies()
    }
    
    class ELEMENT {
        +String text
        +TAG tag
    }
    
    class TAG {
        <<enumeration>>
        KEYWORD
        MODIFIER
        DOCUMENT
        IDENTIFIER
        XML_TAG
        XML_ATTR_NAME
        XML_ATTR_VALUE
        XML_COMMENT
        XML_CDATA
        XML_DEFAULT
    }
    
    class ApkTranslator {
        -File apkFile
        -ApkDashboard apkDashboard
        -List~ELEMENT~ elements
        +ApkTranslator(File)
        +void apply()
    }
    
    class DexInfoTranslator {
        -File apkFile
        -String dexFileName
        -int index
        -List~ELEMENT~ elements
        +DexInfoTranslator(String, File)
        +void apply()
    }
    
    class XmlTranslator {
        -String xmlName
        -File xmlFile
        -List~ELEMENT~ elements
        +void apply()
    }
    
    Translator ..> ELEMENT : returns
    Translator --> TAG : uses
    Translator <|.. ApkTranslator : implements
    Translator <|.. DexInfoTranslator : implements
    Translator <|.. XmlTranslator : implements
```

Sources: [com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82](), [com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:37-115]()

## Translator Interface

The `Translator` interface defines a common contract that all format-specific translators implement:

| Method | Description |
|--------|-------------|
| `getClassName()` | Returns the class name or file identifier for the data being translated |
| `addMapper(TokensMapper)` | Adds a mapper for reverse mapping obfuscated names |
| `apply()` | Performs the actual translation, analyzing the binary data |
| `getElementsList()` | Returns the translated content as a list of styled text elements |
| `getDependencies()` | Returns a list of dependencies found in the translated file |

Each translator implementation returns a list of `ELEMENT` objects, which are styled text segments used for display in the UI. Each element has a text value and a tag that determines how it should be styled.

Sources: [com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:42-73](), [com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:50-108]()

## Translation Process

When ClassyShark analyzes a file, the following process takes place:

```mermaid
sequenceDiagram
    participant SG as SilverGhost
    participant TR as TranslatorFactory
    participant T as Specific Translator
    participant CR as ContentReader
    
    SG->>SG: setBinaryArchive(file)
    SG->>CR: readContents()
    CR-->>SG: contents
    SG->>TR: createTranslator(elementName)
    TR-->>SG: translatorInstance
    SG->>T: apply()
    
    alt APK Translation
        T->>T: Create ApkDashboard
        T->>T: Inspect APK contents
    else DEX Translation
        T->>T: Extract DEX statistics
        T->>T: Analyze native methods
    else XML Translation
        T->>T: Decompress binary XML
        T->>T: Highlight XML syntax
    end
    
    T-->>SG: getElementsList()
    SG-->>SG: Format and display results
```

Sources: [com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:52-62](), [com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:59-100]()

## Translator Implementations

The system includes several specialized translator implementations for different file formats:

### APK Translator

The `ApkTranslator` analyzes Android application packages and creates a comprehensive dashboard that includes:

- DEX file information (method counts, class counts)
- Native libraries and dependencies
- Potential security issues
- Manifest information

```mermaid
graph TD
    subgraph "APK Translation Process"
        AT["ApkTranslator"] --> AD["ApkDashboard"]
        AD --> MDR["MultidexReader"]
        AD --> MI["ManifestInspector"]
        AD --> JDI["JavaDependenciesInspector"]
        
        MDR --> DE1["classes.dex Analysis"]
        MDR --> DE2["classes2.dex Analysis"]
        MDR --> DEN["..."]
        
        DE1 --> NM["Native Methods Analysis"]
        DE1 --> MC["Method Count Analysis"]
    end
```

Sources: [com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82](), [com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:37-212]()

### DEX Translator

The `DexInfoTranslator` analyzes DEX files (Dalvik Executable format) and extracts information such as:

- Class count
- String count
- Type count
- Method count
- Class names with native method calls

Sources: [com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:37-115](), [com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java:25-59]()

### XML Translator

The XML translators process Android binary XML files:

1. `XmlDecompressor` - Converts binary XML format to readable text
2. `XmlHighlighter` - Adds syntax highlighting by identifying tags, attributes, and values

```mermaid
graph LR
    BX["Binary XML"] --> XD["XmlDecompressor"]
    XD --> XT["Text XML"]
    XT --> XH["XmlHighlighter"]
    XH --> HX["Highlighted XML"]
    
    subgraph "XML Highlighting"
        XH --> T["Tags"]
        XH --> A["Attributes"]
        XH --> V["Values"]
        XH --> C["CDATA"]
        XH --> CM["Comments"]
    end
```

Sources: [com/google/classyshark/silverghost/translator/xml/XmlDecompressor.java:46-411](), [com/google/classyshark/silverghost/translator/xml/XmlHighlighter.java:32-178]()

## Support Systems

The translators rely on various support systems for extracting and processing content:

### Content Readers

The `ContentReader` classes extract content from binary archives:

- `ApkReader` - Extracts content from APK files
- `DexReader` - Reads class names and information from DEX files
- `MultidexReader` - Handles APKs with multiple DEX files

Sources: [com/google/classyshark/silverghost/contentreader/apk/ApkReader.java:27-55](), [com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:36-393]()

### APK Dashboard

The `ApkDashboard` provides a comprehensive summary of an APK by collecting data from multiple analyzers:

```mermaid
classDiagram
    class ApkDashboard {
        +ArrayList~ClassesDexDataEntry~ classesDexEntries
        +ArrayList~ClassesDexDataEntry~ customClassesDexEntries
        +List~String~ nativeLibs
        +ArrayList~String~ nativeDependencies
        +List~String~ nativeErrors
        +List~String~ allClasses
        +File apkFile
        +void inspect()
        +String toString()
    }
    
    class ClassesDexDataEntry {
        +int index
        +int nativeMethodsCount
        +Set~String~ classesWithNativeMethods
        +int allMethods
        +List~String~ syntheticAccessors
        +String getName()
    }
    
    class ApkNativeMethodsVisitor {
        -ClassesDexDataEntry dexData
        +ApkNativeMethodsVisitor(ClassesDexDataEntry)
        +ClassVisitor visitClass(int, String, String[], String, String[])
    }
    
    ApkDashboard *-- ClassesDexDataEntry : contains
    ApkNativeMethodsVisitor --> ClassesDexDataEntry : populates
```

Sources: [com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:37-212](), [com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java:23-63](), [com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java:25-59]()

## Integration with SilverGhost

The Translators System is a key component of the SilverGhost core, which is the central engine of ClassyShark:

```mermaid
graph TD
    SG["SilverGhost"] --> TR["TranslatorFactory"]
    TR --> APK["ApkTranslator"]
    TR --> DEX["DexInfoTranslator"]
    TR --> XML["XML Translators"]
    TR --> JAR["JAR Translators"]
    TR --> ELF["ELF Translators"]
    
    SG --> CR["ContentReaders"]
    CR --> AR["ApkReader"]
    CR --> DR["DexReader"]
    
    SG --> UI["User Interface"]
    UI --> DP["DisplayPanel"]
    
    APK --> AD["ApkDashboard"]
    DEX --> DV["DexView"]
    XML --> XV["XmlView"]
```

The SilverGhost component selects the appropriate translator based on the file type being analyzed, then applies the translator to extract meaningful information that can be presented to the user.

Sources: [com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:52-62](), [com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:59-100]()

## Conclusion

The Translators System is a fundamental component that enables ClassyShark to convert complex binary file formats into human-readable representations. By providing a consistent interface and specialized implementations for different file types, it creates a flexible and extensible architecture that can be easily enhanced to support new formats or extract additional information from existing formats.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/Main.java](ClassySharkWS/src/com/google/classyshark/Main.java)
- [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java](ClassySharkWS/src/com/google/classyshark/cli/CliMode.java)
- [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java](ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java)
- [ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java](ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java)
- [ClassySharkWS/src/com/google/classyshark/gui/settings/ThemeChosenListener.java](ClassySharkWS/src/com/google/classyshark/gui/settings/ThemeChosenListener.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/ThemeManager.java](ClassySharkWS/src/com/google/classyshark/gui/theme/ThemeManager.java)

</details>



This document provides an overview of the user interfaces available in ClassyShark, including both the graphical user interface (GUI) and command-line interface (CLI). It explains how these interfaces are implemented, how they interact with other components of the system, and how users can switch between them. For detailed information about the specific GUI components, see [GUI Components](#3.1), and for more on visualization features, see [Visualization Components](#3.2).

## Overview

ClassyShark provides two primary interface modes:

1. **Graphical User Interface (GUI)** - A full-featured window-based interface for interactive exploration of binary files
2. **Command-Line Interface (CLI)** - A text-based interface for scripting and automation

The interface mode is determined at startup based on command-line arguments passed to the application. Both interfaces interact with the same core analysis engine ([Core Analysis Engine](#2.1)) but present the results in different ways.

```mermaid
flowchart TB
    subgraph "ClassyShark Interfaces"
        User["User"]
        Main["Main class"]
        
        subgraph "User Interfaces"
            GUI["GUI Mode"]
            CLI["CLI Mode"]
        end
        
        subgraph "Core"
            Silver["SilverGhost/SilverGhostFacade"]
        end
        
        User --> |"Launches"| Main
        Main --> |"No args or -open"| GUI
        Main --> |"Other commands"| CLI
        
        GUI --> Silver
        CLI --> Silver
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/Main.java:29-48]()

## Interface Selection Logic

ClassyShark determines which interface to use based on the command-line arguments provided when launching the application:

- If no arguments are provided or the first argument is `-open`, the GUI mode is launched
- Otherwise, the CLI mode is used

```mermaid
flowchart TD
    Start["Application Start"] --> Check{"Check Arguments"}
    Check --> |"No args or -open"| GUI["Start GUI Mode"]
    Check --> |"Other commands"| CLI["Start CLI Mode"]
    
    GUI --> |"Build UI"| GUIPanel["Create ClassySharkPanel"]
    CLI --> |"Process commands"| CLIProcess["Execute Command"]
    
    CLIProcess --> Export["Export"]
    CLIProcess --> Inspect["Inspect"]
    CLIProcess --> MethodCounts["Method Counts"]
    CLIProcess --> Update["Update"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/Main.java:34-47]()

## GUI Mode

The graphical user interface provides an interactive environment for exploring and analyzing binary files. It consists of several panels, including the file tree, display area, and various visualization components.

### Initialization and Structure

The GUI mode is implemented in the `GuiMode` class, which builds and displays the main application window. The initialization process includes:

1. Checking for updates
2. Setting up the system look and feel
3. Creating the main frame with the `ClassySharkPanel`
4. Applying the current theme

```mermaid
classDiagram
    class Main {
        +main(String[] args)
        -isGui(List~String~ args)
    }
    
    class GuiMode {
        -theme: Theme
        +with(List~String~ args)
        +getTheme(): Theme
        -buildAndShowClassyShark(List~String~ args)
        -buildClassySharkFrame(List~String~ args)
    }
    
    class ClassySharkPanel {
        -SilverGhost silverGhost
        -DisplayArea displayArea
        -FilesTree filesTree
        -MethodsCountPanel methodsCountPanel
        -RingChartPanel ringChartPanel
        -Toolbar toolbar
    }
    
    class ThemeManager {
        +getCurrentTheme(): Theme
        +saveCurrentTheme(Theme)
        +getThemeFrom(int): Theme
        +getThemes(): String[]
    }
    
    Main --> GuiMode: calls
    GuiMode --> ClassySharkPanel: creates
    GuiMode --> ThemeManager: uses
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java:34-96]()

### GUI Mode Command-Line Arguments

The GUI mode can be launched with various command-line arguments to control its behavior:

| Argument Pattern | Description |
|------------------|-------------|
| No arguments | Opens the GUI with no file loaded |
| `-open [archive]` | Opens the GUI with the specified archive loaded |
| `-open [archive] [class]` | Opens the GUI with the specified archive and navigates to the specified class |

Example:
```
java -jar ClassyShark.jar -open app.apk
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java:69-94]()

### Theming System

The GUI supports multiple themes, currently offering light and dark modes. The theming system is managed by the `ThemeManager` class, which handles:

1. Loading the current theme
2. Saving theme preferences
3. Applying themes to UI components

```mermaid
flowchart TD
    User["User"] --> |"Opens settings"| Settings["Settings Dialog"]
    Settings --> |"Select theme"| ThemeCombo["Theme ComboBox"]
    ThemeCombo --> |"Selection changed"| Listener["ThemeChosenListener"]
    Listener --> |"Save selection"| Manager["ThemeManager"]
    Manager --> |"Write to"| Properties["properties file"]
    
    Start["Application Start"] --> |"Load theme"| Manager
    Manager --> |"Read from"| Properties
    Manager --> |"Create"| Theme["Theme (Light/Dark)"]
    Theme --> |"Apply to"| Components["UI Components"]
```

Sources: 
- [ClassySharkWS/src/com/google/classyshark/gui/theme/ThemeManager.java:1-76]()
- [ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java:1-64]()
- [ClassySharkWS/src/com/google/classyshark/gui/settings/ThemeChosenListener.java:1-28]()

### Settings Dialog

The `SettingsFrame` provides a dialog for users to customize the application. Currently, it only contains options for changing the theme, but it's designed to be extensible for future settings.

Sources: [ClassySharkWS/src/com/google/classyshark/gui/settings/SettingsFrame.java:1-64]()

## CLI Mode

The command-line interface provides a text-based way to interact with ClassyShark, suitable for scripting and automation. It's implemented in the `CliMode` class.

### Command-Line Arguments

The CLI mode supports several operations through command-line arguments:

| Command | Description |
|---------|-------------|
| `-export [archive]` | Exports the contents of the archive to a text file |
| `-export [archive] [class]` | Exports a specific class from the archive |
| `-inspect [archive]` | Prints APK analysis information |
| `-methodcounts [archive]` | Shows packages with method counts |
| `-update` | Checks for and downloads updates |

Example:
```
java -jar ClassyShark.jar -export app.apk com.example.MainActivity
```

```mermaid
flowchart LR
    CLI["CLI Mode"] --> |"args parsing"| Operand{"Determine Operand"}
    
    Operand --> |"-export (archive only)"| ExportArchive["exportArchive()"]
    Operand --> |"-export (with class)"| ExportClass["exportClassFromApk()"]
    Operand --> |"-inspect"| InspectApk["inspectApk()"]
    Operand --> |"-methodcounts"| InspectPackages["inspectPackages()"]
    Operand --> |"-update"| CheckVersion["checkVersionConsole()"]
    
    ExportArchive --> SilverGhost["SilverGhostFacade"]
    ExportClass --> SilverGhost
    InspectApk --> SilverGhost
    InspectPackages --> SilverGhost
    CheckVersion --> UpdateManager["UpdateManager"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:32-80]()

### Error Handling

The CLI mode includes error handling for common issues:

1. Missing command-line arguments
2. Non-existent files
3. Invalid operands

When errors occur, helpful error messages are displayed that include usage instructions.

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:34-42](), [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:47-57]()

## Interface Integration with Other Systems

Both the GUI and CLI interfaces integrate with several other systems in ClassyShark:

1. **Update System** - Both interfaces can check for and apply updates through the `UpdateManager`
2. **Core Analysis Engine** - Both interfaces use the `SilverGhost` system for analyzing binary files
3. **Analytics System** - The `Analytics` class tracks application activations, regardless of interface

```mermaid
flowchart TB
    subgraph "User Interfaces"
        GUI["GUI Mode"]
        CLI["CLI Mode"]
    end
    
    subgraph "Support Systems"
        Update["Update Manager"]
        Analytics["Analytics"]
    end
    
    subgraph "Core Systems"
        Silver["SilverGhost / SilverGhostFacade"]
        Translators["Translators"]
    end
    
    GUI --> Update
    CLI --> Update
    
    GUI --> Silver
    CLI --> Silver
    
    Silver --> Translators
    
    Main["Main class"] --> Analytics
```

Sources: 
- [ClassySharkWS/src/com/google/classyshark/Main.java:38-41]()
- [ClassySharkWS/src/com/google/classyshark/gui/GuiMode.java:42]()
- [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:75]()

## Summary

ClassyShark provides two complementary user interfaces:

1. **GUI Mode** - Offers a rich, interactive experience with visual representations of binary structures, suitable for exploration and analysis
2. **CLI Mode** - Provides a scriptable interface for automation and integration with other tools

Both interfaces share the same underlying analysis engine but present the results in different ways suited to their respective use cases. The system automatically selects the appropriate interface based on command-line arguments.

---

# Page: GUI Components

# GUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java](ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/IDisplayArea.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/IDisplayArea.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/ChristmasBG.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/ChristmasBG.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/Doodle.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/Doodle.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/SanFranBG.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/SanFranBG.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/SharkBG.java](ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/SharkBG.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/toolbar/Toolbar.java](ClassySharkWS/src/com/google/classyshark/gui/panel/toolbar/Toolbar.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/tree/FilesTree.java](ClassySharkWS/src/com/google/classyshark/gui/panel/tree/FilesTree.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/jar/JarReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/jar/JarReader.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/methodscounter/RootBuilder.java](ClassySharkWS/src/com/google/classyshark/silverghost/methodscounter/RootBuilder.java)
- [ClassySharkWS/src/resources/ic_mappings.png](ClassySharkWS/src/resources/ic_mappings.png)

</details>



This document provides a comprehensive guide to the graphical user interface components in ClassyShark. It covers the main panel structure, navigation elements, display areas, and how they interact with the core analysis engine.

For information about visual elements specific to performance analysis, see [Visualization Components](#3.2). For details on the theming system that affects the appearance of GUI components, see [Theming System](#3.3).

## Main Panel Architecture

The GUI of ClassyShark is built around the `ClassySharkPanel`, which serves as both the main container for all visual elements and the controller that coordinates interactions between components. This panel implements two key interfaces:

- `ViewerController`: Handles class selection events from various components
- `ToolbarController`: Processes toolbar button actions and text input

```mermaid
classDiagram
    class ClassySharkPanel {
        -SilverGhost silverGhost
        -Toolbar toolbar
        -JSplitPane jSplitPane
        -DisplayArea displayArea
        -FilesTree filesTree
        -MethodsCountPanel methodsCountPanel
        -RingChartPanel ringChartPanel
        +onSelectedClassName(String)
        +openArchive()
        +onGoBackPressed()
        +displayArchive(File)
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
        +onMappingsButtonPressed()
        +onSettingsButtonPressed()
        +onChangeLeftPaneVisibility(boolean)
        +onChangedTextFromTypingArea(String)
    }
    
    ClassySharkPanel --|> ViewerController : implements
    ClassySharkPanel --|> ToolbarController : implements
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:59-60](), [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:76-78]()

## Visual Layout

The ClassySharkPanel arranges components in a split-pane layout with a toolbar at the top:

```mermaid
flowchart TD
    subgraph "ClassySharkPanel"
        Toolbar["Toolbar (Top)"]
        
        subgraph "JSplitPane"
            direction LR
            subgraph "Left Panel (JTabbedPane)"
                FilesTree["Files Tree Tab"]
                MethodsCount["Methods Count Tab"]
            end
            
            subgraph "Right Panel"
                DisplayArea["Display Area"]
                RingChart["Ring Chart Panel (alternates with Display Area)"]
            end
        end
    end
    
    Toolbar --> JSplitPane
    FilesTree --> DisplayArea
    MethodsCount --> RingChart
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:300-349]()

The split pane divider can be toggled using a button in the toolbar, allowing users to hide the left panel when needed.

## Key Components

### Toolbar

The toolbar provides navigation controls, file operations, and a text input area for searching and filtering content. It consists of:

- Toggle button for left panel visibility
- Open button for loading archives
- Back and view navigation buttons
- Text area for searching/filtering
- Mapping import button
- Export button
- Settings button

```mermaid
flowchart LR
    subgraph "Toolbar"
        direction LR
        ToggleBtn["Left Panel Toggle"]
        OpenBtn["Open Archive"]
        BackBtn["Go Back"]
        ViewBtn["View Selected"]
        TextArea["Text Input Area"]
        MappingBtn["Import Mappings"]
        ExportBtn["Export Content"]
        RecentBtn["Recent Archives"]
        SettingsBtn["Settings"]
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/toolbar/Toolbar.java:39-100](), [ClassySharkWS/src/com/google/classyshark/gui/panel/toolbar/Toolbar.java:53-81]()

### Files Tree

The FilesTree component displays a hierarchical view of the contents within the loaded binary archive. It organizes:

- Classes by package hierarchy
- Resources by directory
- Native libraries in a separate section

For APK files, the tree organizes content into classes, resources, and native libraries sections. For JAR files, it primarily shows class packages.

```mermaid
flowchart TD
    subgraph "FilesTree Structure Example"
        direction TB
        Root["APK Filename"]
        Classes["classes"]
        Resources["res"]
        Libs["libs"]
        
        Root --> Classes
        Root --> Resources
        Root --> Libs
        
        ClassesDex["classes.dex"]
        Classes --> ClassesDex
        
        PackageNode["com.example.app"]
        ClassesDex --> PackageNode
        
        Class1["MainActivity.class"]
        Class2["MyHelper.class"]
        PackageNode --> Class1
        PackageNode --> Class2
        
        LayoutDir["layout"]
        Resources --> LayoutDir
        
        Layout1["activity_main.xml"]
        Layout2["fragment_detail.xml"]
        LayoutDir --> Layout1
        LayoutDir --> Layout2
        
        Lib1["libexample.so"]
        Libs --> Lib1
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/tree/FilesTree.java:43-87](), [ClassySharkWS/src/com/google/classyshark/gui/panel/tree/FilesTree.java:88-147]()

### Display Area

The DisplayArea is the main content viewer, responsible for rendering:

1. Class names during search/filtering
2. Class content with syntax highlighting
3. Welcome screen with ClassyShark logo (ASCII art)
4. Error messages

```mermaid
stateDiagram-v2
    [*] --> Sharkey: Initial state
    Sharkey --> ClassesList: Search or filter
    Sharkey --> ClassContent: Select class
    ClassesList --> ClassContent: Select class
    ClassContent --> ClassesList: Go back
    ClassContent --> Error: Loading error
    ClassesList --> Error: Search error
    Error --> ClassesList: New search
    
    state Sharkey {
        [*] --> DisplayWelcomeArt
    }
    
    state ClassesList {
        [*] --> FormatClassNames
        FormatClassNames --> HighlightMatches
    }
    
    state ClassContent {
        [*] --> ParseTokens
        ParseTokens --> ApplySyntaxHighlighting
        ApplySyntaxHighlighting --> ScrollToSelection
    }
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java:49-200](), [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java:316-386]()

The DisplayArea implements rich text rendering with style-based highlighting for different code elements (modifiers, identifiers, annotations, etc.), creating a code-editor-like reading experience.

## Interaction Patterns

### File Loading Process

When a file is loaded into ClassyShark, a sequence of operations occurs to populate the UI:

```mermaid
sequenceDiagram
    participant User
    participant CPanel as ClassySharkPanel
    participant SGhost as SilverGhost
    participant FTree as FilesTree
    participant DArea as DisplayArea
    participant MCount as MethodsCountPanel
    
    User->>CPanel: Open file
    CPanel->>SGhost: setBinaryArchive(file)
    CPanel->>SGhost: readContents()
    Note over SGhost: Analyzes archive in background
    SGhost-->>CPanel: Return file contents
    CPanel->>FTree: fillArchive(file, classNames, components)
    CPanel->>DArea: displaySharkey()
    CPanel->>MCount: loadFile(file)
    
    User->>FTree: Select class
    FTree->>CPanel: onSelectedClassName(className)
    CPanel->>SGhost: translateArchiveElement(className)
    SGhost-->>CPanel: Return element tokens
    CPanel->>DArea: displayClass(tokens, className)
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:236-247](), [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:363-395]()

### Search and Filter Mechanism

The text input in the toolbar enables dynamic filtering of class names:

```mermaid
sequenceDiagram
    participant User
    participant Toolbar
    participant CPanel as ClassySharkPanel
    participant SGhost as SilverGhost
    participant DArea as DisplayArea
    
    User->>Toolbar: Type search text
    Toolbar->>CPanel: onChangedTextFromTypingArea(text)
    CPanel->>SGhost: filter(text)
    SGhost-->>CPanel: Return filtered class names
    CPanel->>SGhost: getManifestMatches(text)
    SGhost-->>CPanel: Return manifest matches
    
    alt One result
        CPanel->>SGhost: translateArchiveElement(className)
        SGhost-->>CPanel: Return element tokens
        CPanel->>DArea: displayClass(tokens, "")
    else Multiple results
        CPanel->>DArea: displaySearchResults(filteredClasses, manifestMatches, text)
    else No results
        CPanel->>DArea: displayError()
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:415-511]()

### Interactive Features

The Display Area supports interactive browsing through:

1. Double-clicking on a class name in the search results to view it
2. Double-clicking on an import statement to navigate to that class
3. Double-clicking on a type reference to navigate to the referenced class

```mermaid
flowchart TD
    subgraph "Display Area Interactions"
        MouseEvent["Mouse Double-Click Event"]
        
        MouseEvent --> CheckState{"Check Display State"}
        
        CheckState -->|"Classes List"| ViewClass["View Selected Class"]
        CheckState -->|"Inside Class"| CheckTarget{"Check Click Target"}
        
        CheckTarget -->|"Import Statement"| ExtractImport["Extract Import Class Name"]
        CheckTarget -->|"Type Reference"| ExtractWord["Extract Clicked Word"]
        
        ExtractImport --> FindClass["Find and View Class"]
        ExtractWord --> FindType["Find and View Type"]
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java:70-118]()

## State Management

ClassySharkPanel maintains state about the currently loaded archive and selected class. Key state variables include:

| State Variable | Purpose |
|----------------|---------|
| `silverGhost` | Core analysis engine instance |
| `displayArea` | Current display content manager |
| `isDataLoaded` | Whether an archive has been loaded |
| `dividerLocation` | Position of the split pane divider |

The panel also coordinates state changes through its controller interfaces.

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:75-78]()

## Integration with Core Engine

The GUI components interact with the SilverGhost analysis engine, which performs:

1. Reading the contents of binary archives
2. Filtering class names based on search text
3. Translating binary class data into displayable formats
4. Extracting dependencies and references

```mermaid
flowchart TD
    subgraph "GUI Components"
        ClassySharkPanel
        Toolbar
        FilesTree
        DisplayArea
    end
    
    subgraph "Core Engine"
        SilverGhost
        Translators["Translator Factory"]
        ContentReaders["Content Readers"]
    end
    
    ClassySharkPanel -->|"Commands"| SilverGhost
    SilverGhost -->|"Results"| ClassySharkPanel
    
    SilverGhost -->|"Creates"| Translators
    SilverGhost -->|"Uses"| ContentReaders
    
    Translators -->|"Process"| BinaryData["Binary Data"]
    ContentReaders -->|"Extract"| BinaryData
```

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:77-78](), [ClassySharkWS/src/com/google/classyshark/gui/panel/ClassySharkPanel.java:415-507]()

## Initialization and Startup

When ClassyShark starts, it displays an ASCII shark logo in the display area, waiting for the user to open a file. This startup sequence provides a clean, welcoming interface while making the file opening action the focus.

Sources: [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/doodles/SharkBG.java:25-51](), [ClassySharkWS/src/com/google/classyshark/gui/panel/displayarea/DisplayArea.java:421-438]()

## Summary

The GUI components of ClassyShark form a cohesive system that allows users to:

1. Load and explore various binary archives (APK, JAR, DEX, etc.)
2. Browse the hierarchical structure of classes and resources
3. View and analyze class content with syntax highlighting
4. Search and filter through class names
5. Examine method counts and visualize them

The architecture follows an MVC-like pattern with ClassySharkPanel serving as the controller between the SilverGhost model and the various view components.

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/gui/panel/ArchiveDisplayer.java](ClassySharkWS/src/com/google/classyshark/gui/panel/ArchiveDisplayer.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/FileTransferHandler.java](ClassySharkWS/src/com/google/classyshark/gui/panel/FileTransferHandler.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/ViewerController.java](ClassySharkWS/src/com/google/classyshark/gui/panel/ViewerController.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/chart/RingChart.java](ClassySharkWS/src/com/google/classyshark/gui/panel/chart/RingChart.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/chart/RingChartPanel.java](ClassySharkWS/src/com/google/classyshark/gui/panel/chart/RingChartPanel.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java](ClassySharkWS/src/com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java)
- [ClassySharkWS/src/com/google/classyshark/gui/panel/toolbar/RecentArchivesButton.java](ClassySharkWS/src/com/google/classyshark/gui/panel/toolbar/RecentArchivesButton.java)

</details>



The Visualization Components in ClassyShark provide graphical representations of binary file data, allowing users to understand the structure and composition of Android APKs, JAR files, and other binary archives. These components focus on visualizing method counts and package hierarchies to help developers identify code size issues and understand application structure.

For information about the main GUI components that host these visualizations, see [GUI Components](#3.1). For information about the theming system that affects visualization appearance, see [Theming System](#3.3).

## Component Architecture

ClassyShark's visualization system comprises two primary components: RingChart and MethodsCountPanel. These components interact with the SilverGhost core analysis engine to provide visual insights into analyzed binary files.

```mermaid
classDiagram
    class ViewerController {
        <<interface>>
        +onSelectedClassName(String)
        +onSelectedImportFromMouseClick(String)
        +onSelectedTypeClassFromMouseClick(String)
        +onSelectedMethodCount(ClassNode)
    }
    
    class RingChartPanel {
        -RingChart ringChart
        -ClassNode rootNode
        +setRootNode(ClassNode)
        +paint(Graphics)
        +getToolTipText(MouseEvent)
    }
    
    class RingChart {
        -Map colorClassNodeMap
        -ClassNode selectedNode
        +render(int, int, ClassNode, Graphics)
        +getClassNodeAt(int, int)
        +setSelectedNode(ClassNode)
    }
    
    class MethodsCountPanel {
        -DefaultTreeModel treeModel
        -JTree jTree
        -ViewerController viewerController
        +loadFile(File)
        -addNodes(ClassNode, DefaultMutableTreeNode)
    }
    
    class ClassNode {
        -String key
        -int methodCount
        -Map childNodes
        +getMethodCount()
        +getChildNodes()
    }
    
    ViewerController <-- RingChartPanel : notifies
    ViewerController <-- MethodsCountPanel : notifies
    RingChartPanel *-- RingChart : contains
    RingChartPanel --> ClassNode : displays
    MethodsCountPanel --> ClassNode : displays
    RingChart --> ClassNode : renders
```

Sources: [com/google/classyshark/gui/panel/chart/RingChartPanel.java](), [com/google/classyshark/gui/panel/chart/RingChart.java](), [com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java](), [com/google/classyshark/gui/panel/ViewerController.java]()

## RingChart Component

The RingChart provides a circular visualization of package hierarchies where:
- Each ring represents a level in the package hierarchy
- Segments within rings represent packages or classes
- Segment size corresponds to method count
- Different segments use different visual patterns to distinguish packages

### Implementation Details

The RingChart visualization is implemented across two main classes:

1. `RingChart`: Core rendering engine that draws the circular chart
2. `RingChartPanel`: Container that manages user interactions with the chart

```mermaid
flowchart TD
    subgraph "RingChart Visualization System"
        RCP["RingChartPanel"]
        RC["RingChart"]
        CN["ClassNode hierarchy"]
        VC["ViewerController"]
        
        RCP -->|"contains"| RC
        RC -->|"renders"| CN
        RCP -->|"displays"| CN
        RCP -->|"notifies on click via\nonSelectedMethodCount()"| VC
    end
```

Sources: [com/google/classyshark/gui/panel/chart/RingChart.java](), [com/google/classyshark/gui/panel/chart/RingChartPanel.java]()

The `RingChart` class handles the complex rendering logic using Java2D graphics operations:

```
render(width, height, rootNode, graphics) → Creates buffered image and sets up rendering context
├── calculateDimensions → Determines chart size and positioning  
└── renderNode(width, height, radius, startAngle, endAngle, node, graphics, depth, palette)
    ├── calculateAngles → Determines segment size based on method count
    ├── assignColors → Maps colors to segments for identification
    ├── drawSegments → Renders arc segments with appropriate angles
    ├── drawLabels → Adds text labels to segments
    └── recursiveRender → Calls renderNode on child nodes for outer rings
```

The segments in the chart are colored using a predefined palette defined in [com/google/classyshark/gui/panel/chart/RingChart.java:40-131](), with different colors for top-level packages and their sub-packages.

### Interactive Features

RingChartPanel implements several interactive features:

1. **Mouse hover highlighting**: 
   - Tracks mouse movement over segments [com/google/classyshark/gui/panel/chart/RingChartPanel.java:40-58]()
   - Highlights segment under cursor via `setSelectedNode` [com/google/classyshark/gui/panel/chart/RingChart.java:147-149]()

2. **Tooltips**:
   - Shows package name and method count on hover [com/google/classyshark/gui/panel/chart/RingChartPanel.java:97-103]()
   - Retrieves node data via `getClassNodeAt` [com/google/classyshark/gui/panel/chart/RingChart.java:178-184]()

3. **Click navigation**:
   - Handles clicks to select packages [com/google/classyshark/gui/panel/chart/RingChartPanel.java:60-91]()
   - Notifies ViewerController to update other components [com/google/classyshark/gui/panel/chart/RingChartPanel.java:68]()

## MethodsCountPanel Component

The MethodsCountPanel displays a hierarchical tree view of packages and their method counts, providing a complementary visualization to the RingChart.

### Implementation Details

The MethodsCountPanel is implemented in a single main class that manages a JTree component:

```mermaid
flowchart TD
    subgraph "MethodsCount Visualization System"
        MCP["MethodsCountPanel"]
        JT["JTree with\nCustom CellRenderer"]
        NW["NodeWorker\nSwingWorker"]
        CN["ClassNode hierarchy"]
        VC["ViewerController"]
        RB["RootBuilder"]
        
        MCP -->|"contains"| JT
        JT -->|"displays"| CN
        MCP -->|"loads data via"| NW
        NW -->|"uses"| RB
        RB -->|"creates"| CN
        MCP -->|"notifies on selection via\nonSelectedMethodCount()"| VC
    end
```

Sources: [com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java]()

The component performs these key functions:

1. **Tree Construction**:
   - Builds a JTree representation of the package hierarchy [com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java:96-108]()
   - Uses `DefaultMutableTreeNode` to wrap `ClassNode` objects
   - Recursively adds child nodes to represent the package structure

2. **Asynchronous Loading**:
   - Uses `NodeWorker` SwingWorker to load data without blocking UI [com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java:110-136]()
   - Processes package structure and method counts in background
   - Updates UI on completion via SwingWorker's `done()` method

3. **Selection Handling**:
   - Processes tree selection events [com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java:76-85]()
   - Extracts selected `ClassNode` from tree
   - Notifies ViewerController for coordinated updates

## User Interaction Flow

The visualization components work together to provide a cohesive analysis experience through the ViewerController interface.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "RingChartPanel" as RCP
    participant "RingChart" as RC
    participant "MethodsCountPanel" as MCP
    participant "ViewerController" as VC
    
    U->>RCP: "clicks on segment"
    RCP->>RC: "getClassNodeAt(x, y)"
    RC-->>RCP: "returns ClassNode"
    RCP->>VC: "onSelectedMethodCount(classNode)"
    VC->>MCP: "update selection"
    
    U->>MCP: "selects tree node"
    MCP->>VC: "onSelectedMethodCount(node)"
    VC->>RCP: "setRootNode(node)"
    RCP->>RC: "setSelectedNode(node)"
    RCP->>RCP: "repaint()"
```

Sources: [com/google/classyshark/gui/panel/chart/RingChartPanel.java:60-91](), [com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java:76-85](), [com/google/classyshark/gui/panel/ViewerController.java]()

This interaction flow enables:
- Synchronized selection between both visualizations
- Drill-down navigation through package hierarchies
- Focused analysis on specific packages or classes

## File Transfer Support

Both visualization components support drag-and-drop file operations via the `FileTransferHandler` class:

```mermaid
classDiagram
    class FileTransferHandler {
        -ArchiveDisplayer archiveDisplayer
        +canImport(TransferSupport)
        +importData(TransferSupport)
    }
    
    class ArchiveDisplayer {
        <<interface>>
        +displayArchive(File)
    }
    
    class ViewerController {
        <<interface>>
    }
    
    class RingChartPanel {
    }
    
    class MethodsCountPanel {
    }
    
    ArchiveDisplayer <|-- ViewerController : extends
    FileTransferHandler --> ArchiveDisplayer : uses
    RingChartPanel --> FileTransferHandler : uses
    MethodsCountPanel --> FileTransferHandler : uses
```

Sources: [com/google/classyshark/gui/panel/FileTransferHandler.java](), [com/google/classyshark/gui/panel/chart/RingChartPanel.java:93](), [com/google/classyshark/gui/panel/methodscount/MethodsCountPanel.java:92-93]()

The handler processes dropped files by:
1. Checking if the file is a supported archive type [com/google/classyshark/gui/panel/FileTransferHandler.java:60]()
2. Updating configuration for current directory and recent archives [com/google/classyshark/gui/panel/FileTransferHandler.java:61-63]()
3. Triggering archive display via the ArchiveDisplayer interface [com/google/classyshark/gui/panel/FileTransferHandler.java:64]()

## Integration with ClassyShark

The visualization components integrate with the main ClassyShark system through the `ViewerController` interface, which defines these key methods:

| Method | Purpose |
|--------|---------|
| `onSelectedClassName` | Handle selection of a class name |
| `onSelectedImportFromMouseClick` | Handle clicks on import statements |
| `onSelectedTypeClassFromMouseClick` | Handle clicks on type references |
| `onSelectedMethodCount` | Handle selection in method count visualizations |

Sources: [com/google/classyshark/gui/panel/ViewerController.java]()

When implementing a custom visualization, you must:
1. Accept a ViewerController in the constructor 
2. Notify the controller of significant user interactions
3. Support theme application for consistent visual styling
4. Handle file transfer operations for drag-and-drop support

These visualization components provide ClassyShark users with powerful tools to analyze APK structure and understand method count distribution, which is critical for addressing performance concerns related to DEX file size and method count limitations in Android applications.

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/gui/theme/SwingThemeApplier.java](ClassySharkWS/src/com/google/classyshark/gui/theme/SwingThemeApplier.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/Theme.java](ClassySharkWS/src/com/google/classyshark/gui/theme/Theme.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/dark/DarkColorScheme.java](ClassySharkWS/src/com/google/classyshark/gui/theme/dark/DarkColorScheme.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/dark/DarkIconScheme.java](ClassySharkWS/src/com/google/classyshark/gui/theme/dark/DarkIconScheme.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/dark/DarkTheme.java](ClassySharkWS/src/com/google/classyshark/gui/theme/dark/DarkTheme.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/light/LightColorScheme.java](ClassySharkWS/src/com/google/classyshark/gui/theme/light/LightColorScheme.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/light/LightIconScheme.java](ClassySharkWS/src/com/google/classyshark/gui/theme/light/LightIconScheme.java)
- [ClassySharkWS/src/com/google/classyshark/gui/theme/light/LightTheme.java](ClassySharkWS/src/com/google/classyshark/gui/theme/light/LightTheme.java)

</details>



## Purpose and Overview

The ClassyShark Theming System provides a consistent visual appearance across the application with support for both light and dark modes. This document details the architecture and implementation of the theming system that styles the GUI components.

For information about the GUI components that are styled by this system, see [GUI Components](#3.1).

## Architecture

The theming system follows a clean architecture pattern with interfaces defining the required behaviors and concrete implementations providing the specific themes.

```mermaid
classDiagram
    SwingThemeApplier <|-- Theme
    Theme <|.. DarkTheme
    Theme <|.. LightTheme
    DarkTheme --> DarkColorScheme
    DarkTheme --> DarkIconScheme
    LightTheme --> LightColorScheme
    LightTheme --> LightIconScheme
    
    class SwingThemeApplier {
        <<interface>>
        +applyTo(component)
    }
    
    class Theme {
        <<interface>>
        +getToggleIcon()
        +getRecentIcon()
        +getBackIcon()
        +getForwardIcon()
        +getOpenIcon()
        +getExportIcon()
        +getMappingIcon()
        +getSettingsIcon()
        +getDefaultColor()
        +getKeyWordsColor()
        +getIdentifiersColor()
        +getAnnotationsColor()
        +getSelectionBgColor()
        +getNamesColor()
        +getBackgroundColor()
    }
    
    class DarkTheme {
        -toggleIcon: ImageIcon
        -recentIcon: ImageIcon
        -backIcon: ImageIcon
        -forwardIcon: ImageIcon
        -openIcon: ImageIcon
        -exportIcon: ImageIcon
        -mappingsIcon: ImageIcon
        -settingsIcon: ImageIcon
        +applyTo(component)
    }
    
    class LightTheme {
        -toggleIcon: ImageIcon
        -recentIcon: ImageIcon
        -backIcon: ImageIcon
        -forwardIcon: ImageIcon
        -openIcon: ImageIcon
        -exportIcon: ImageIcon
        -mappingsIcon: ImageIcon
        -settingsIcon: ImageIcon
        +applyTo(component)
    }
    
    class DarkColorScheme {
        +BACKGROUND
        +BACKGROUND_LIGHT
        +DEFAULT
        +KEYWORDS
        +IDENTIFIERS
        +ANNOTATIONS
        +SELECTION_BG
        +NAMES
    }
    
    class LightColorScheme {
        +DEFAULT
        +KEYWORDS
        +IDENTIFIERS
        +ANNOTATIONS
        +SELECTION_BG
        +NAMES
    }
    
    class DarkIconScheme {
        +TOGGLE_ICON_PATH
        +RECENT_ICON_PATH
        +BACK_ICON_PATH
        +NEXT_ICON_PATH
        +OPEN_ICON_PATH
        +EXPORT_ICON_PATH
        +MAPPING_ICON_PATH
        +SETTINGS_ICON_PATH
    }
    
    class LightIconScheme {
        +TOGGLE_ICON_PATH
        +RECENT_ICON_PATH
        +BACK_ICON_PATH
        +NEXT_ICON_PATH
        +OPEN_ICON_PATH
        +EXPORT_ICON_PATH
        +MAPPING_ICON_PATH
        +SETTINGS_ICON_PATH
    }
```

Sources: [com/google/classyshark/gui/theme/Theme.java:1-28](), [com/google/classyshark/gui/theme/SwingThemeApplier.java:1-6](), [com/google/classyshark/gui/theme/dark/DarkTheme.java:1-151](), [com/google/classyshark/gui/theme/light/LightTheme.java:1-126](), [com/google/classyshark/gui/theme/dark/DarkColorScheme.java:1-17](), [com/google/classyshark/gui/theme/light/LightColorScheme.java:1-33](), [com/google/classyshark/gui/theme/dark/DarkIconScheme.java:1-16](), [com/google/classyshark/gui/theme/light/LightIconScheme.java:1-17]()

## Core Components

### Theme Interface

The `Theme` interface extends `SwingThemeApplier<Component>` and defines all methods needed for a complete theme:

```mermaid
classDiagram
    class Theme {
        <<interface>>
        +getToggleIcon(): ImageIcon
        +getRecentIcon(): ImageIcon
        +getBackIcon(): ImageIcon
        +getForwardIcon(): ImageIcon
        +getOpenIcon(): ImageIcon
        +getExportIcon(): ImageIcon
        +getMappingIcon(): ImageIcon
        +getSettingsIcon(): ImageIcon
        +getDefaultColor(): Color
        +getKeyWordsColor(): Color
        +getIdentifiersColor(): Color
        +getAnnotationsColor(): Color
        +getSelectionBgColor(): Color
        +getNamesColor(): Color
        +getBackgroundColor(): Color
        +applyTo(Component): void
    }
```

Sources: [com/google/classyshark/gui/theme/Theme.java:1-28]()

The `Theme` interface provides methods for:

1. **Icon Retrieval**: Methods to get application icons (toggle, recent, back, forward, open, export, mapping, settings)
2. **Color Definitions**: Methods to get colors for different UI elements (default, keywords, identifiers, annotations, selection background, names, background)
3. **Theme Application**: The `applyTo(Component)` method for applying the theme to any Swing component

### Theme Implementations

ClassyShark provides two concrete implementations of the `Theme` interface:

#### 1. Dark Theme

The `DarkTheme` class implements a dark color scheme with light text and icons on a dark background.

Key features:
- Customizes background colors for different component types
- Applies different background shades for various UI elements
- Overrides system defaults for a consistent dark appearance

Sources: [com/google/classyshark/gui/theme/dark/DarkTheme.java:1-151]()

#### 2. Light Theme

The `LightTheme` class implements a light color scheme with dark text and icons on a light background.

Key features:
- Maintains system defaults for most components
- Implements minimal customization to preserve the default Swing look and feel
- Has an empty `applyTo` method since it largely relies on system defaults

Sources: [com/google/classyshark/gui/theme/light/LightTheme.java:1-126]()

### Color Schemes

Each theme has its own color scheme class that defines the colors used:

#### Dark Color Scheme

```
BACKGROUND        = new Color(32, 32, 32)
BACKGROUND_LIGHT  = new Color(46, 48, 50)
IDENTIFIERS       = new Color(0xFF, 0xFF, 0x80)
DEFAULT           = new Color(0xd8, 0xd8, 0xd8)
KEYWORDS          = new Color(133, 153, 0)
ANNOTATIONS       = new Color(108, 113, 196)
SELECTION_BG      = new Color(7, 56, 66)
NAMES             = new Color(88, 110, 117)
```

Sources: [com/google/classyshark/gui/theme/dark/DarkColorScheme.java:1-17]()

#### Light Color Scheme

```
DEFAULT       = new Color(101, 123, 131)
KEYWORDS      = new Color(181, 137, 0)
IDENTIFIERS   = new Color(133, 153, 0)
ANNOTATIONS   = new Color(108, 113, 196)
SELECTION_BG  = new Color(7, 56, 66)
NAMES         = new Color(147, 161, 161)
```

Sources: [com/google/classyshark/gui/theme/light/LightColorScheme.java:1-33]()

### Icon Schemes

Each theme also has its own icon scheme class that defines paths to the icons used:

#### Icon Path Structure

Both themes use the same basic structure for icon paths:

```
ROOT_PATH = "/resources/"
EXTENSION = ".png"
```

The full paths are constructed as `ROOT_PATH + icon_name + EXTENSION`.

Sources: [com/google/classyshark/gui/theme/dark/DarkIconScheme.java:1-16](), [com/google/classyshark/gui/theme/light/LightIconScheme.java:1-17]()

## Theme Application Process

The following diagram illustrates how themes are applied to components:

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant CT as "Current Theme"
    participant DT as "DarkTheme"
    participant LT as "LightTheme"
    
    Note over UI: Component creation
    UI->>CT: applyTo(component)
    
    alt Dark Theme
        CT->>DT: applyTo implementation
        DT->>UI: Set background to BACKGROUND
        
        alt Component is JTree/JTextField/JMenuItem/JPopupMenu
            DT->>UI: Set background to BACKGROUND_LIGHT
        else Component is JLabel
            DT->>UI: Set foreground to IDENTIFIERS
        end
        
        alt Component is JTextField
            DT->>UI: Set foreground to IDENTIFIERS
        end
    else Light Theme
        CT->>LT: applyTo implementation
        Note over LT: Empty implementation (uses system defaults)
    end
```

Sources: [com/google/classyshark/gui/theme/dark/DarkTheme.java:132-150](), [com/google/classyshark/gui/theme/light/LightTheme.java:120-125]()

## Theme Implementation Details

### Dark Theme Specifics

The dark theme applies specific styling to different types of components:

1. `JTree`, `JTextField`, `JMenuItem`, and `JPopupMenu` components receive a slightly lighter background color (`BACKGROUND_LIGHT`) for better contrast
2. `JLabel` components receive a specific foreground color (`IDENTIFIERS`)
3. `JTextField` components receive a specific foreground color (`IDENTIFIERS`)
4. All other components receive the standard dark background color (`BACKGROUND`)

The decision to apply a lighter background is determined by the `shallBeLighter` method:

```java
private boolean shallBeLighter(Component component) {
    return component instanceof JTree || component instanceof JTextField ||
            component instanceof JMenuItem || component instanceof JPopupMenu;
}
```

Sources: [com/google/classyshark/gui/theme/dark/DarkTheme.java:132-150]()

The dark theme also modifies the global UI manager setting for menu items:

```java
UIManager.put("MenuItem.foreground", IDENTIFIERS);
```

Sources: [com/google/classyshark/gui/theme/dark/DarkTheme.java:43-54]()

### Light Theme Specifics

The light theme's `applyTo` method is intentionally empty as it relies on system defaults:

```java
@Override
public void applyTo(Component component) {
    /**
     * Do nothing as we don't want to override system defaults for the light theme
     */
}
```

Sources: [com/google/classyshark/gui/theme/light/LightTheme.java:120-125]()

## Summary of Theme Components

The following table summarizes the components and their responsibilities in the theming system:

| Component | Type | Responsibility |
|-----------|------|----------------|
| `Theme` | Interface | Defines the contract for a theme with methods for icons, colors, and application |
| `SwingThemeApplier` | Interface | Defines the contract for applying a theme to a component |
| `DarkTheme` | Class | Implements a dark theme with custom styling for Swing components |
| `LightTheme` | Class | Implements a light theme that mostly relies on system defaults |
| `DarkColorScheme` | Class | Defines colors used in the dark theme |
| `LightColorScheme` | Class | Defines colors used in the light theme |
| `DarkIconScheme` | Class | Defines icon paths used in the dark theme |
| `LightIconScheme` | Class | Defines icon paths used in the light theme |

Sources: [com/google/classyshark/gui/theme/Theme.java:1-28](), [com/google/classyshark/gui/theme/SwingThemeApplier.java:1-6](), [com/google/classyshark/gui/theme/dark/DarkTheme.java:1-151](), [com/google/classyshark/gui/theme/light/LightTheme.java:1-126](), [com/google/classyshark/gui/theme/dark/DarkColorScheme.java:1-17](), [com/google/classyshark/gui/theme/light/LightColorScheme.java:1-33](), [com/google/classyshark/gui/theme/dark/DarkIconScheme.java:1-16](), [com/google/classyshark/gui/theme/light/LightIconScheme.java:1-17]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/Main.java](ClassySharkWS/src/com/google/classyshark/Main.java)
- [ClassySharkWS/src/com/google/classyshark/Shark.java](ClassySharkWS/src/com/google/classyshark/Shark.java)
- [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java](ClassySharkWS/src/com/google/classyshark/cli/CliMode.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java](ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java)
- [CommandLine.pdf](CommandLine.pdf)

</details>



This document describes the Command-Line Interface (CLI) of ClassyShark, which provides a non-graphical way to analyze binary archives including APKs, JARs, DEX files, and class files. For information about the graphical user interface, see [GUI Components](#3.1).

## Overview

ClassyShark's CLI enables users to perform quick analysis of Android applications and Java archives directly from the terminal. It supports operations such as exporting classes, inspecting APKs, counting methods, and updating the application itself.

```mermaid
flowchart TB
    subgraph "Entry Point"
        Main["Main.java"]
    end
    
    subgraph "Interface Layer"
        CliMode["CliMode"]
    end
    
    subgraph "Core Analysis"
        SGF["SilverGhostFacade"]
        SG["SilverGhost"]
        TR["Translators"]
        CR["ContentReader"]
    end
    
    Main -->|"CLI arguments"| CliMode
    CliMode -->|"commands"| SGF
    SGF -->|"delegates to"| SG
    SG -->|"uses"| TR
    SG -->|"uses"| CR
```

Sources: [ClassySharkWS/src/com/google/classyshark/Main.java:38-48](), [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:32-80]()

## Command-Line Arguments

The ClassyShark CLI accepts the following arguments:

| Argument | Description |
|----------|-------------|
| `-open` | Open an archive with GUI |
| `-export` | Export to file |
| `-methodcounts` | View packages with method counts |
| `-inspect` | Print APK analysis |
| `-update` | Update ClassyShark to the latest version |

The basic syntax follows this pattern:
```
java -jar ClassyShark.jar [-options] <archive> [args...]
```

Where:
- `options` is one of the commands above
- `archive` is the path to the binary file (APK, JAR, DEX, class)
- `args` is an optional classname for operations like export

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:34-42]()

## Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "Main"
    participant CliMode as "CliMode"
    participant SGF as "SilverGhostFacade"
    
    User->>Main: Run with arguments
    Main->>Main: Check if GUI mode
    Main->>CliMode: with(args)
    CliMode->>CliMode: Parse arguments
    
    alt export command
        CliMode->>SGF: exportArchive(args) or exportClassFromApk(args)
    else inspect command
        CliMode->>SGF: inspectApk(args)
    else methodcounts command
        CliMode->>SGF: inspectPackages(args)
    else update command
        CliMode->>UpdateManager: checkVersionConsole()
    else invalid command
        CliMode->>User: Display error message
    end
    
    SGF-->>User: Output results
```

Sources: [ClassySharkWS/src/com/google/classyshark/Main.java:38-48](), [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:47-80]()

## Command Operations

### Export Command

The export command has two forms:

1. Export entire archive:
   ```
   java -jar ClassyShark.jar -export <archive>
   ```

2. Export specific class from APK:
   ```
   java -jar ClassyShark.jar -export <archive> <classname>
   ```

This command extracts classes from binary archives and writes them to files in a readable format.

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:61-66](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:50-69](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:147-155]()

### Inspect Command

The inspect command provides detailed analysis of an APK file:

```
java -jar ClassyShark.jar -inspect <apk_file>
```

This command analyzes the APK and outputs information such as manifest details, permissions, activities, services, and other important APK characteristics.

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:68-70](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:86-96]()

### Method Counts Command

The method counts command shows method counts by package:

```
java -jar ClassyShark.jar -methodcounts <archive> [-flat]
```

By default, it displays a hierarchical tree of packages with method counts. The optional `-flat` argument changes the output to a flat list format.

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:71-73](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:115-137]()

### Update Command

The update command checks for and downloads updates to ClassyShark:

```
java -jar ClassyShark.jar -update
```

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:74-76]()

## Integration with Core Analysis Engine

The CLI's functionality is implemented through the `SilverGhostFacade` class, which serves as an intermediary between the CLI and the core analysis engine.

```mermaid
graph TD
    subgraph "CLI Interface"
        CliMode["CliMode"]
    end
    
    subgraph "Facade Layer"
        SGF["SilverGhostFacade"]
    end
    
    subgraph "Core Components"
        SG["SilverGhost"]
        CR["ContentReader"]
        TF["TranslatorFactory"]
        APK["ApkTranslator"]
        DEX["DexMethodsDumper"]
        STR["DexStringsDumper"]
        EXP["Exporter"]
        RB["RootBuilder"]
    end
    
    CliMode -->|"export"| SGF
    CliMode -->|"inspect"| SGF
    CliMode -->|"methodcounts"| SGF
    
    SGF -->|"exportClassFromApk"| TF
    SGF -->|"exportArchive"| EXP
    SGF -->|"inspectApk"| APK
    SGF -->|"inspectPackages"| RB
    SGF -->|"getAllMethods"| DEX
    SGF -->|"getAllStrings"| STR
    
    SG -->|"uses"| CR
    TF -->|"creates"| APK
```

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:24-27](), [ClassySharkWS/src/com/google/classyshark/silverghost/SilverGhostFacade.java:39-217]()

## Programmatic API

Beyond the command-line interface, ClassyShark also offers a programmatic API through the `Shark` class, which can be used for integration with build tools and continuous integration pipelines.

```mermaid
classDiagram
    class Shark {
        -File archiveFile
        +with(File) Shark
        +getGeneratedClass(String) String
        +getAllClassNames() List~String~
        +getManifest() String
        +getAllMethods() List~String~
        +getAllStrings() List~String~
        +isMultiDex() boolean
        +isCustomMultiDex() boolean
    }
    
    class SilverGhostFacade {
        +getGeneratedClassString(String, File) String
        +getAllClassNames(File) List~String~
        +getManifest(File) String
        +getAllMethods(File) List~String~
        +getAllStrings(File) List~String~
        +isMultiDex(File) boolean
        +isCustomMultiDex(File) boolean
    }
    
    Shark --> SilverGhostFacade : uses
```

The `Shark` class provides the following key methods:

| Method | Description |
|--------|-------------|
| `with(File)` | Factory method to create a Shark instance |
| `getGeneratedClass(String)` | Gets the decompiled class as string |
| `getAllClassNames()` | Gets all class names in the archive |
| `getManifest()` | Gets the manifest from an APK |
| `getAllMethods()` | Gets all methods from an APK |
| `getAllStrings()` | Gets all string table entries from an APK |
| `isMultiDex()` | Checks if an APK is multidex |
| `isCustomMultiDex()` | Checks if an APK is custom multidex |

Sources: [ClassySharkWS/src/com/google/classyshark/Shark.java:30-104]()

## Example Usage

Here are some example commands for using ClassyShark's CLI:

1. Export a specific class from an APK:
   ```
   java -jar ClassyShark.jar -export app.apk com.example.MainActivity
   ```

2. Inspect an APK:
   ```
   java -jar ClassyShark.jar -inspect app.apk
   ```

3. View method counts:
   ```
   java -jar ClassyShark.jar -methodcounts app.apk
   ```

4. View method counts in flat format:
   ```
   java -jar ClassyShark.jar -methodcounts app.apk -flat
   ```

5. Update ClassyShark:
   ```
   java -jar ClassyShark.jar -update
   ```

Sources: [ClassySharkWS/src/com/google/classyshark/cli/CliMode.java:32-80]()

---

# Page: APK Analysis

# APK Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java)

</details>



## Purpose and Scope

The APK Analysis system in ClassyShark provides comprehensive examination of Android Application Packages (APKs). It extracts and presents critical information about DEX files, native libraries, Android manifest configurations, and potential security issues, enabling developers to understand the structure and characteristics of APK files. This page documents the architecture and key components of the APK analysis subsystem.

For information about specific APK components like DEX files and manifest analysis, see [DEX Analysis](#4.2) and [Manifest Analysis](#4.3).

## Architecture Overview

The APK Analysis system consists of several interconnected components that extract, process, and present information about APK files.

```mermaid
graph TD
    A["ApkTranslator"] --> B["ApkDashboard"]
    B --> C["MultidexReader"]
    B --> D["JavaDependenciesInspector"]
    B --> E["ManifestInspector"]
    E --> F["AndroidManifestPlainTextReader"]
    E --> G["ReceiverActionsBL"]
    B --> H["ApkNativeMethodsVisitor"]
    C --> I["ClassesDexDataEntry"]
    
    A --> J["SilverGhost"] 
    J --> A
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:37-212]()

The analysis process follows these steps:

1. The `ApkTranslator` receives an APK file for analysis
2. It creates an `ApkDashboard` to collect and organize information
3. The `ApkDashboard` uses specialized components to extract different aspects of the APK
4. Results are formatted into a readable table and returned to the caller

## Analysis Flow

The following diagram illustrates the data flow during APK analysis:

```mermaid
sequenceDiagram
    participant User as "User"
    participant AT as "ApkTranslator"
    participant AD as "ApkDashboard"
    participant MDR as "MultidexReader"
    participant MI as "ManifestInspector"
    participant AMPR as "AndroidManifestPlainTextReader"
    
    User->>AT: Provide APK file
    AT->>AD: Create dashboard
    AT->>AD: inspect()
    AD->>MDR: fillApkDashboard()
    MDR->>AD: Extract DEX info
    MDR->>AD: Extract native libraries
    MDR->>AD: Extract class names
    AD->>MI: getManifestRecommendations()
    MI->>AMPR: Parse AndroidManifest.xml
    AMPR->>MI: Return actions with receivers
    MI->>AD: Return manifest analysis
    AD->>AT: Return formatted results
    AT->>User: Display dashboard
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:53-62](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:53-55](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:40-143]()

## APK Dashboard

The `ApkDashboard` is the central data structure that collects and organizes information about the APK. It serves as a model for presenting the extracted information to users.

### Data Collected

The dashboard collects several types of information:

| Data Type | Description | Storage Structure |
|-----------|-------------|-------------------|
| DEX Files | Standard DEX files (classes.dex, classes2.dex, etc.) | `classesDexEntries` ArrayList |
| Custom DEX Files | DEX files in non-standard locations | `customClassesDexEntries` ArrayList |
| Native Libraries | .so files in the APK | `nativeLibs` List |
| Native Dependencies | Libraries required by native components | `nativeDependencies` ArrayList |
| Native Errors | Problems with native components | `nativeErrors` List |
| All Classes | Complete list of classes in the APK | `allClasses` List |

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:39-45]()

### Information Display

The APK Dashboard formats information into a table with recommendations and descriptions:

```mermaid
graph TD
    AD["ApkDashboard.toString()"] --> DT["Create table data"]
    DT --> DC["Add DEX entries"]
    DT --> JE["Add Java dependencies errors"]
    DT --> MR["Add manifest recommendations"]
    DT --> NL["Add native library errors"]
    DC --> T["Format as table"]
    JE --> T
    MR --> T
    NL --> T
    T --> R["Return formatted table"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:164-202]()

## DEX Analysis

ClassyShark's APK Analysis system performs detailed examination of DEX files within APKs, including support for multi-dex applications.

### Multi-dex Support

The system can detect and analyze multiple DEX files within an APK:

```mermaid
graph TD
    MDR["MultidexReader"] --> PR["Process regular DEX files"]
    MDR --> PI["Process inner ZIP/JAR with DEX files"]
    PR --> CD["Create ClassesDexDataEntry"]
    PI --> CD
    CD --> SM["Store method counts"]
    CD --> SN["Store native method info"]
    CD --> SC["Store classes with native methods"]
    
    MDR --> RC["Read class names from all DEX files"]
    RC --> SA["Store all class names"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:40-143](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:145-231]()

### Native Method Analysis

For each DEX file, the system collects information about native methods:

```mermaid
classDiagram
    class ApkNativeMethodsVisitor {
        -ClassesDexDataEntry dexData
        +visitClass()
        +visitMethod()
    }
    
    class ClassesDexDataEntry {
        +int index
        +int nativeMethodsCount
        +Set~String~ classesWithNativeMethods
        +int allMethods
        +List~String~ syntheticAccessors
        +getName()
        +toString()
    }
    
    ApkNativeMethodsVisitor --> ClassesDexDataEntry: Updates
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java:25-59](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java:23-63]()

## Manifest Analysis

ClassyShark's APK Analysis examines the AndroidManifest.xml file to identify potential security issues and configuration problems.

### Manifest Inspection Process

```mermaid
graph TD
    MI["ManifestInspector"] --> GM["Get manifest content"]
    GM --> AMPTR["Create AndroidManifestPlainTextReader"]
    AMPTR --> GA["Get actions with receivers"]
    GA --> RABL["Process with ReceiverActionsBL"]
    RABL --> BL["Check against blacklist"]
    BL --> RI["Return inspection results"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:25-49](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:42-118]()

### Manifest Content Extraction

The `AndroidManifestPlainTextReader` extracts key information from the manifest using XPath:

1. Receiver actions: Extracts all `<action>` elements within `<receiver>` elements
2. Services: Extracts all `<service>` elements

This information is used to identify potential security issues, such as receivers listening for system broadcasts that might expose sensitive functionality.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:72-96](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:98-117]()

## Native Library Analysis

The APK Analysis system examines native libraries (.so files) within the APK to identify dependencies and potential issues.

### Native Library Extraction and Analysis

```mermaid
graph TD
    MDR["MultidexReader"] --> DNL["Detect native libraries"]
    DNL --> ENL["Extract native libraries"]
    ENL --> ADR["Analyze dependencies using Elf reader"]
    ADR --> CDP["Collect dependency information"]
    ADR --> DSI["Create DynamicSymbolsInspector"]
    DSI --> CNE["Check for native errors"]
    CNE --> SN["Store native library info"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:116-133]()

### Native Library Inspection

The system checks for private API usage in native libraries:

```mermaid
graph TD
    AD["ApkDashboard"] --> GP["getPrivateLibErrorTag()"]
    GP --> PNI["PrivateNativeLibsInspector.isPrivate()"]
    PNI --> C["Check against known private APIs"]
    C --> R["Return error if private API found"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:82-90]()

## Integration with ClassyShark

The APK Analysis system integrates with the rest of ClassyShark through the `ApkTranslator`, which implements the common `Translator` interface. This allows the APK analysis functionality to be used in both the GUI and CLI interfaces.

```mermaid
classDiagram
    class Translator {
        <<interface>>
        +getClassName()
        +addMapper()
        +apply()
        +getElementsList()
        +getDependencies()
    }
    
    class ApkTranslator {
        -File apkFile
        -ApkDashboard apkDashboard
        -List~ELEMENT~ elements
        +ApkTranslator(File)
        +apply()
        +getElementsList()
        +getDependencies()
    }
    
    Translator <|-- ApkTranslator : implements
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82]()

## Conclusion

ClassyShark's APK Analysis system provides a comprehensive view of an Android application package, extracting and presenting information about DEX files, native libraries, the Android manifest, and other components. It identifies potential issues and presents the results in a readable format, helping developers understand and improve their Android applications.

---

# Page: APK Dashboard

# APK Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkAndroid/build.gradle](ClassySharkAndroid/build.gradle)
- [ClassySharkWS/src/META-INF/MANIFEST.MF](ClassySharkWS/src/META-INF/MANIFEST.MF)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/Table.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/Table.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ReceiverActionsBL.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ReceiverActionsBL.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java)

</details>



## Purpose and Scope

The APK Dashboard is a core analysis component of ClassyShark that provides comprehensive summary information about Android application packages (APKs). It examines DEX files, native libraries, Java dependencies, and manifest configurations to identify potential issues, inefficiencies, and security concerns. This document covers the architecture, functionality, and output of the APK Dashboard system.

For information about specific DEX file analysis, see [DEX Analysis](#4.2). For manifest analysis details, see [Manifest Analysis](#4.3).

## Overview

The APK Dashboard aggregates and displays key metrics about an APK in a formatted table. It performs several types of inspections:

1. DEX file analysis (method counts, native methods)
2. Java dependency analysis (duplicate or deprecated libraries)
3. System broadcast receiver analysis
4. Native library inspection (including private API usage)

This information helps developers understand the composition of their APK and identify potential issues that may affect performance, security, or maintainability.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:37-61]()

## Architecture

The APK Dashboard is created through collaboration between several components, as shown in the following diagram:

```mermaid
classDiagram
    direction LR
    class "ApkTranslator" {
        -File apkFile
        -ApkDashboard apkDashboard
        -List<ELEMENT> elements
        +apply()
        +getElementsList()
    }
    
    class "ApkDashboard" {
        -File apkFile
        +ArrayList<ClassesDexDataEntry> classesDexEntries
        +ArrayList<ClassesDexDataEntry> customClassesDexEntries
        +List<String> nativeLibs
        +ArrayList<String> nativeDependencies
        +List<String> nativeErrors
        +List<String> allClasses
        +inspect()
        +getJavaDependenciesErrors()
        +getManifestRecommendations()
        +toString()
    }
    
    class "MultidexReader" {
        <<static>>
        +fillApkDashboard(File, ApkDashboard)
        +readClassNamesFromMultidex(File, List<String>, List<Component>)
    }
    
    class "ClassesDexDataEntry" {
        +int index
        +int nativeMethodsCount
        +Set<String> classesWithNativeMethods
        +int allMethods
        +getName()
    }
    
    class "JavaDependenciesInspector" {
        -List<String> allClasses
        -boolean hasGlide/hasPicasso/hasFresco
        -boolean hasOkHttp/hasVolley/hasLoopj
        +getInspections()
    }
    
    class "ManifestInspector" {
        +getInspections()
    }
    
    class "ReceiverActionsBL" {
        +List<String> approvedActions
        +getBGActionsList()
    }
    
    class "ApkNativeMethodsVisitor" {
        -ClassesDexDataEntry dexData
    }
    
    ApkTranslator --> ApkDashboard : creates
    ApkDashboard --> MultidexReader : uses
    ApkDashboard --> JavaDependenciesInspector : uses
    ApkDashboard --> ManifestInspector : uses
    MultidexReader --> ClassesDexDataEntry : fills
    MultidexReader --> ApkNativeMethodsVisitor : applies
    ManifestInspector --> ReceiverActionsBL : uses
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:37-212]()

## Data Collection Process

The data collection process for the APK Dashboard follows these steps:

```mermaid
sequenceDiagram
    participant "ApkTranslator" as AT
    participant "ApkDashboard" as AD
    participant "MultidexReader" as MR
    participant "JavaDependenciesInspector" as JDI
    participant "ManifestInspector" as MI
    
    AT->>AD: new ApkDashboard(apkFile)
    AT->>AD: inspect()
    AD->>MR: fillApkDashboard(apkFile, this)
    
    MR-->>AD: Extract DEX files
    MR-->>AD: Extract native libraries
    MR-->>AD: Read all classes
    
    AD->>JDI: new JavaDependenciesInspector(allClasses)
    AD->>JDI: getInspections()
    JDI-->>AD: Return Java dependency issues
    
    AD->>MI: new ManifestInspector(apkFile)
    AD->>MI: getInspections()
    MI-->>AD: Return manifest recommendations
    
    AD-->>AT: Return formatted dashboard
    AT-->>User: Display dashboard
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:53-62](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:53-55](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:40-142]()

## Key Components

### ApkDashboard

The `ApkDashboard` class is the central component that coordinates the inspection process and aggregates results. It maintains several data structures:

- `classesDexEntries`: Standard DEX files (classes.dex, classes2.dex, etc.)
- `customClassesDexEntries`: Custom DEX files (found in embedded JARs/ZIPs)
- `nativeLibs`: Native library files (.so)
- `nativeDependencies`: Dependencies of native libraries
- `nativeErrors`: Errors found in native libraries
- `allClasses`: All classes in the APK

The `inspect()` method initiates the analysis process, which is performed by `MultidexReader.fillApkDashboard()`.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:37-61](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:164-203]()

### ClassesDexDataEntry

Each `ClassesDexDataEntry` represents data about a single DEX file within the APK:

- `index`: The index of the DEX file (0 for classes.dex, etc.)
- `nativeMethodsCount`: Number of native methods
- `classesWithNativeMethods`: Set of class names with native methods
- `allMethods`: Total number of methods

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java:23-63]()

### MultidexReader

The `MultidexReader` is responsible for extracting and analyzing DEX files and other components from the APK:

1. It opens the APK as a ZIP file and iterates through entries
2. For DEX files, it extracts and analyzes them using `ApkNativeMethodsVisitor`
3. For native libraries, it extracts them and analyzes their dependencies
4. For embedded ZIP/JAR files, it extracts and analyzes any DEX files inside them

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:40-142]()

## Inspectors and Analyzers

The APK Dashboard employs several specialized inspectors to analyze different aspects of the APK:

### JavaDependenciesInspector

Analyzes all classes in the APK to detect:

1. Duplicate libraries (multiple image loading, HTTP, or JSON parsing libraries)
2. Deprecated libraries (Apache HTTP, ActionBar Sherlock, etc.)
3. Server-side libraries in mobile apps (e.g., Guava)

```mermaid
flowchart TB
    subgraph "JavaDependenciesInspector"
        JDI["JavaDependenciesInspector"] --> |"checks for"| IL["Image Libraries"]
        JDI --> |"checks for"| HL["HTTP Libraries"]
        JDI --> |"checks for"| JP["JSON Parsers"]
        JDI --> |"checks for"| DL["Deprecated Libraries"]
        
        IL --> Glide
        IL --> Picasso
        IL --> Fresco
        
        HL --> OkHttp
        HL --> Volley
        HL --> Loopj
        
        JP --> Jackson
        JP --> Gson
        JP --> Moshi
        
        DL --> ApacheHttp
        DL --> ActionBarSherlock
        DL --> PullToRefresh
        DL --> ViewPagerIndicator
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java:22-149]()

### ManifestInspector and ReceiverActionsBL

The `ManifestInspector` analyzes the Android manifest file, while `ReceiverActionsBL` specifically checks for broadcast receivers that might be affected by background execution limitations in newer Android versions.

It maintains a whitelist of approved broadcast actions and flags any system broadcasts that are no longer supported for background execution.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ReceiverActionsBL.java:30-88]()

### ApkNativeMethodsVisitor

The `ApkNativeMethodsVisitor` is an ASM visitor that scans DEX files to identify:
- Classes with native methods
- Total count of native methods

This information helps identify potential JNI usage and security concerns related to native code.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java:25-59]()

## Output Formatting

The APK Dashboard formats its output as a text-based table using the `Table` utility class. The table presents:

1. DEX files with their method counts
2. Java dependency issues
3. System broadcast recommendations
4. Native library errors

Sample output structure:

| Recommendation | Description |
|----------------|-------------|
| classes.dex | 12345 methods |
| classes2.dex | 6789 methods |
|  |  |
| Java | Duplicate image loading libraries - picasso glide |
| Java | Guava (server side library) usage |
|  |  |
| System Broadcast | com.google.android.action.EXAMPLE ==> com.example.Receiver |
|  |  |
| Native Error | libexample.so - private api! |

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:164-203](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/Table.java:30-335]()

## Integration with ClassyShark

The APK Dashboard is invoked through the `ApkTranslator` class, which implements the `Translator` interface in ClassyShark's translation system:

```mermaid
flowchart LR
    User["User"] --> |"Opens APK"| CS["ClassyShark"]
    CS --> |"creates"| AT["ApkTranslator"]
    AT --> |"apply()"| AD["ApkDashboard"]
    AD --> |"inspect()"| Analysis["Analysis Process"]
    Analysis --> |"results"| AD
    AD --> |"toString()"| Table["Formatted Table"]
    Table --> AT
    AT --> |"display"| User
```

When a user opens an APK file in ClassyShark, the system creates an `ApkTranslator` instance. When the user selects the APK dashboard view, the `apply()` method is called, which:

1. Creates a new `ApkDashboard` instance
2. Calls `inspect()` to analyze the APK
3. Formats the results as a table
4. Returns the formatted output for display

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:53-62]()

## Conclusion

The APK Dashboard provides a comprehensive overview of an Android application package, offering valuable insights into its composition, dependencies, and potential issues. By analyzing DEX files, Java dependencies, manifest configurations, and native libraries, it helps developers identify problems that might affect performance, security, or maintainability.

The dashboard's modular architecture allows for easy extension with new types of inspections as Android platform requirements evolve.

---

# Page: DEX Analysis

# DEX Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/apk/ApkReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/apk/ApkReader.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java)

</details>



## Purpose and Scope

This document details how ClassyShark analyzes DEX (Dalvik Executable) files within Android applications. DEX files contain the compiled bytecode executed by the Android runtime. This page covers the components, processes, and techniques used by ClassyShark to extract and display information from DEX files, including class counts, method signatures, and native method detection.

For information about general APK analysis, see [APK Analysis](#4), and for APK Dashboard functionality, see [APK Dashboard](#4.1).

## DEX Analysis Architecture

ClassyShark's DEX analysis system extracts detailed information from DEX files through a set of specialized components that work together to parse and interpret the binary structure.

```mermaid
graph TD
    subgraph "DEX Analysis Components"
        DIT["DexInfoTranslator"] --> DLB["DexlibLoader"]
        DIT --> MCR["MultidexReader"]
        DIT --> CNMI["ClassesWithNativeMethods"]
        
        DMD["DexMethodsDumper"] --> ASM["ASM Libraries"]
        DMD --> DLA["DexlibAdapter"]
        
        APR["ApkReader"] --> MCR
    end
    
    subgraph "Integration Points"
        DIT --> SG["SilverGhost Core"]
        DMD --> SG
        APR --> CR["ContentReader System"]
    end
    
    subgraph "DEX File Structure Analysis"
        DLB --> DBDF["DexBackedDexFile"]
        DBDF --> CC["Class Count"]
        DBDF --> SC["String Count"]
        DBDF --> TC["Type Count"]
        DBDF --> PC["Proto Count"]
        DBDF --> FC["Field Count"]
        DBDF --> MC["Method Count"]
    end
    
    style DIT fill:#ddd,stroke:#333,stroke-width:2px
    style DMD fill:#ddd,stroke:#333,stroke-width:2px
    style APR fill:#ddd,stroke:#333,stroke-width:2px
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:37-115](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java:41-194](), [ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/apk/ApkReader.java:27-55]()

## DEX Information Extraction Process

The DEX analysis process in ClassyShark involves extracting a DEX file from an APK, loading it with specialized libraries, and then querying its structure to obtain metrics and content information.

```mermaid
sequenceDiagram
    participant SG as SilverGhost
    participant DIT as DexInfoTranslator
    participant MDR as MultidexReader
    participant DLB as DexlibLoader
    participant DBDF as DexBackedDexFile
    
    SG->>DIT: apply()
    DIT->>MDR: extractClassesDex(dexFileName, apkFile)
    MDR-->>DIT: File classesDex
    DIT->>DLB: loadDexFile(classesDex)
    DLB-->>DIT: DexFile dxFile
    DIT->>DBDF: cast to DexBackedDexFile
    DIT->>DBDF: getClassCount()
    DBDF-->>DIT: class count
    DIT->>DBDF: getStringCount()
    DBDF-->>DIT: string count
    DIT->>DBDF: getTypeCount()
    DBDF-->>DIT: type count
    DIT->>DBDF: getProtoCount()
    DBDF-->>DIT: proto count
    DIT->>DBDF: getFieldCount()
    DBDF-->>DIT: field count
    DIT->>DBDF: getMethodCount()
    DBDF-->>DIT: method count
    DIT->>DIT: getClassesWithNativeMethodsPerDexIndex()
    DIT-->>SG: Return ELEMENT list with DEX info
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:60-100]()

## DEX Information Extraction

When analyzing a DEX file, ClassyShark extracts several key metrics that provide insights into the size and complexity of the application code.

### Key Metrics Extracted

The `DexInfoTranslator` class extracts the following metrics from DEX files:

| Metric | Description | Source in Code |
|--------|-------------|----------------|
| Class Count | Number of classes defined in the DEX file | `dataPack.getClassCount()` |
| String Count | Number of string constants in the DEX file | `dataPack.getStringCount()` |
| Type Count | Number of type references in the DEX file | `dataPack.getTypeCount()` |
| Proto Count | Number of method prototypes in the DEX file | `dataPack.getProtoCount()` |
| Field Count | Number of field references in the DEX file | `dataPack.getFieldCount()` |
| Method Count | Number of method references in the DEX file | `dataPack.getMethodCount()` |
| File Size | Size of the DEX file in bytes (displayed in readable format) | `JarInfoTranslator.readableFileSize()` |
| Native Classes | Classes that contain native method calls | `getClassesWithNativeMethodsPerDexIndex()` |

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:69-95]()

### Presentation Format

When displaying DEX information, ClassyShark uses a tagged element system to represent different types of information with appropriate formatting:

```
classes: 1500        (MODIFIER tag)
strings: 10000       (DOCUMENT tag)
types: 500           (DOCUMENT tag)
protos: 300          (DOCUMENT tag)
fields: 2000         (DOCUMENT tag)
methods: 5000        (IDENTIFIER tag)

File size: 2.5 MB    (DOCUMENT tag)

Classes with Native Calls  (MODIFIER tag)
com.example.NativeClass   (DOCUMENT tag)
com.example.JniWrapper    (DOCUMENT tag)
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:69-95]()

## DEX Method Analysis

ClassyShark provides detailed method extraction capabilities through the `DexMethodsDumper` class, which uses ASM libraries to analyze the bytecode structure of DEX files.

### Method Information Extraction Flow

```mermaid
flowchart TD
    subgraph "DexMethodsDumper Workflow"
        A["dumpMethods(archiveFile)"] --> B["Open ZipInputStream"]
        B --> C["Iterate through ZipEntries"]
        C --> D{"Is .dex file?"}
        D -- "Yes" --> E["Extract to temporary file"]
        E --> F["fillAnalysis(dexIndex, file)"]
        F --> G["Create ApplicationReader"]
        G --> H["Create ApkInspectVisitor"]
        H --> I["Visit methods and extract info"]
        I --> J["Format method signatures"]
        J --> K["Add to methodsList"]
        D -- "No" --> C
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java:43-98](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java:100-109]()

### Method Signature Processing

The `ApkInspectVisitor` inner class within `DexMethodsDumper` handles the detailed processing of method signatures:

1. Extracts access modifiers using Java's `Modifier.toString()`
2. Determines return type with custom type parsing logic
3. Captures method name
4. Processes parameter types using ASM's `Type.getArgumentTypes()`
5. Formats everything into a standard Java method signature format

For example, a DEX method might be formatted as:
```
public static void onCreate(android.os.Bundle)
private int calculateScore(java.lang.String,int)
protected native byte[] processData(byte[])
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java:111-193]()

## Native Method Detection

A key feature of ClassyShark's DEX analysis is the ability to identify classes that contain native method calls. This is particularly useful for security analysis and understanding JNI dependencies.

### Native Method Detection Process

```mermaid
graph TD
    subgraph "Native Method Detection"
        A["DexInfoTranslator"] --> B["getClassesWithNativeMethodsPerDexIndex()"]
        B --> C["Extract DEX file"]
        C --> D["Scan for methods with native modifier"]
        D --> E["Collect classes with native methods"]
        E --> F["Add to ELEMENT list with DOCUMENT tag"]
    end
```

Native methods are identified by checking for the `native` modifier flag in method declarations and then collecting the containing classes.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:87-95]()

## Integration with Multidex Support

Android applications can contain multiple DEX files when they exceed the 65,536 method reference limit. ClassyShark provides full support for analyzing multidex applications.

```mermaid
graph TD
    subgraph "Multidex Processing"
        A["ApkReader"] --> B["readClassNamesFromMultidex()"]
        B --> C["Process classes.dex"]
        B --> D["Process classes2.dex"]
        B --> E["Process classes3.dex"]
        B --> F["... and so on"]
        
        G["DexMethodsDumper"] --> H["Process each .dex file"]
        H --> I["Extract dexIndex from filename"]
        I --> J{"classes.dex?"}
        J -- "Yes" --> K["dexIndex = 0"]
        J -- "No" --> L["Use numeric value"]
        
        M["DexInfoTranslator"] --> N["Apply with specific index"]
    end
```

The system handles DEX file naming conventions:
- `classes.dex` is treated as index 0
- `classes2.dex` has index 2
- And so on

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/apk/ApkReader.java:38-40](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java:61-71](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:112-114]()

## Type Conversion System

DEX files use a specific type notation system that differs from standard Java syntax. ClassyShark includes utilities for converting between these formats.

```mermaid
graph TD
    subgraph "DEX Type Conversion"
        A["DEX Type Notation"] --> B["getDecName() method"]
        B --> C{"Starts with '['?"}
        C -- "Yes" --> D["Array type: add '[]' suffix"]
        C -- "No" --> E{"Starts with 'L'?"}
        E -- "Yes" --> F["Object type: convert / to ."]
        E -- "No" --> G{"Primitive type?"}
        G -- "Yes" --> H["Look up in primitiveTypes map"]
        G -- "No" --> I["Return 'void'"]
    end
```

Example type conversions:
- `[I` → `int[]`
- `Ljava/lang/String;` → `java.lang.String`
- `V` → `void`
- `Z` → `boolean`

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java:119-134]()

## DEX Analysis in the ClassyShark Workflow

The DEX analysis system is a key component of ClassyShark's broader APK analysis capabilities and integrates with other systems.

```mermaid
graph TD
    subgraph "ClassyShark System Integration"
        UI["User Interface"] --> SG["SilverGhost"]
        SG --> TR["Translator Factory"]
        TR --> DIT["DexInfoTranslator"]
        TR --> DMD["DexMethodsDumper"]
        
        SG --> AR["ApkReader"]
        AR --> MDR["MultidexReader"]
        
        DIT --> DP["DisplayPanel"]
        DMD --> DP
    end
```

When a user selects a DEX file for analysis in ClassyShark, the system:
1. Uses the `SilverGhost` core to coordinate the analysis
2. Identifies the file type and selects the appropriate translator
3. Applies the `DexInfoTranslator` to extract metrics and information
4. May use `DexMethodsDumper` for detailed method analysis
5. Formats and displays the results in the UI

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexInfoTranslator.java:37-115](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/dex/DexMethodsDumper.java:41-194](), [ClassySharkWS/src/com/google/classyshark/silverghost/contentreader/apk/ApkReader.java:27-55]()

---

# Page: Manifest Analysis

# Manifest Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlDecompressor.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlDecompressor.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlHighlighter.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlHighlighter.java)

</details>



## Overview

The Manifest Analysis system in ClassyShark provides comprehensive examination and interpretation of AndroidManifest.xml files from Android APK packages. This system extracts the binary manifest from APKs, decompresses it into readable XML format, and performs inspection to identify potential security risks and architectural patterns. The manifest analysis is a critical component of the broader [APK Analysis](#4) system, providing insights into application permissions, components, and behaviors.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:25-49]()

## System Architecture

The Manifest Analysis system is composed of several interconnected components that work together to extract, parse, and analyze Android manifests.

```mermaid
flowchart TD
    subgraph "Manifest Analysis System"
        MI["ManifestInspector"]
        AMPTR["AndroidManifestPlainTextReader"]
        RABL["ReceiverActionsBL"]
        
        MI --> AMPTR
        MI --> RABL
        AMPTR --> RABL
    end
    
    subgraph "XML Processing"
        XD["XmlDecompressor"]
        XH["XmlHighlighter"]
    end
    
    subgraph "APK Analysis"
        APK["ApkTranslator"]
        AD["ApkDashboard"]
    end
    
    APK --> AD
    AD --> MI
    MI --> XD
    XD --> AMPTR
    AMPTR --> XH
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:25-49](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:41-118]()

## Manifest Extraction and Decompression

Android APKs contain a binary XML version of AndroidManifest.xml that needs to be decompressed and converted to readable text. The `XmlDecompressor` handles this critical conversion process.

### Binary XML Decompression

The `XmlDecompressor` class converts Android's binary XML format into human-readable XML text. This is a complex process that involves:

1. Parsing the binary XML headers and structure
2. Extracting and interpreting string tables
3. Processing various resource types and references
4. Reconstructing XML elements, attributes, and values

```mermaid
sequenceDiagram
    participant SG as "SilverGhostFacade"
    participant XD as "XmlDecompressor"
    participant SR as "String Resources"
    participant XML as "Readable XML"
    
    SG->>XD: decompressXml(binaryData)
    XD->>XD: parseStrings(dataInput)
    XD->>SR: extractStringTable()
    XD->>XD: processXmlChunks()
    loop For each XML tag
        XD->>XD: parseStartTag/parseEndTag/parseCDataTag
        XD->>XML: appendFormattedXml()
    end
    XD->>SG: return xmlString
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlDecompressor.java:46-412]()

## Manifest Inspection

Once the manifest is extracted and decompressed, ClassyShark performs inspection to identify important components, permissions, and potential security issues.

### AndroidManifestPlainTextReader

The `AndroidManifestPlainTextReader` class parses the decompressed XML manifest and provides methods to extract specific information:

- `getActionsWithReceivers()`: Maps action names to receiver components
- `getServices()`: Lists all service components declared in the manifest

The class uses XPath expressions to efficiently navigate and extract data from the XML document.

```mermaid
classDiagram
    class AndroidManifestPlainTextReader {
        -Document doc
        +AndroidManifestPlainTextReader(File xmlFile)
        +AndroidManifestPlainTextReader(String xmlString)
        +Map<String, String> getActionsWithReceivers()
        +List<String> getServices()
    }
    
    class ManifestInspector {
        -File apkFile
        +ManifestInspector(File apkFile)
        +List<String> getInspections()
    }
    
    class ReceiverActionsBL {
        +ReceiverActionsBL(Map<String, String> actions)
        +List<String> getBGActionsList()
    }
    
    ManifestInspector --> AndroidManifestPlainTextReader: uses
    ManifestInspector --> ReceiverActionsBL: uses
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:41-118]()

### Receiver Actions Analysis

The manifest inspection has a special focus on broadcast receivers and the actions they listen for. This is particularly important for security analysis, as certain system broadcasts can allow apps to perform background operations that might impact battery life or security.

The `ReceiverActionsBL` class (Business Logic) is used to analyze the receiver actions extracted from the manifest and identify potentially concerning patterns.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:42-45]()

## Integration with APK Analysis

The Manifest Analysis system is integrated with the broader APK Analysis system, providing critical information to the APK Dashboard.

```mermaid
flowchart LR
    subgraph "User Interface"
        DP["DisplayPanel"]
    end
    
    subgraph "APK Analysis"
        AT["ApkTranslator"]
        AD["ApkDashboard"]
    end
    
    subgraph "Manifest Analysis"
        MI["ManifestInspector"]
        AMPTR["AndroidManifestPlainTextReader"]
        RABL["ReceiverActionsBL"]
    end
    
    DP --> AT
    AT --> AD
    AD --> MI
    MI --> AMPTR
    AMPTR --> RABL
    MI --> RABL
    MI --> AD
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:25-49]()

## XML Highlighting

For visual presentation of the manifest, the `XmlHighlighter` class processes the decompressed XML and annotates different elements with appropriate syntax highlighting tags.

### Highlighting Components

The XML highlighter uses regular expressions to identify different components of the XML:

| Component Type | Description | Pattern Example |
|---------------|-------------|----------------|
| TAG | XML element tags | `<manifest>`, `</manifest>` |
| ATTR_NAME | Attribute names | `android:name`, `android:version` |
| ATTR_VALUE | Attribute values | `"com.example.app"`, `"1.0"` |
| COMMENT | XML comments | `<!-- comment -->` |
| CDATA | CDATA sections | `<![CDATA[...]]>` |

These components are mapped to visual styles in the ClassyShark UI, making the manifest easier to read and understand.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlHighlighter.java:32-144]()

## Manifest Data Flow

The following diagram illustrates how manifest data flows through the ClassyShark system:

```mermaid
flowchart TD
    subgraph "Input"
        APK["APK File"]
    end
    
    subgraph "Processing"
        SG["SilverGhostFacade"]
        XD["XmlDecompressor"]
        AMPTR["AndroidManifestPlainTextReader"]
        MI["ManifestInspector"]
        RABL["ReceiverActionsBL"]
    end
    
    subgraph "Output"
        AD["ApkDashboard"]
        XH["XmlHighlighter"]
        DP["DisplayPanel"]
    end
    
    APK --> SG
    SG --> XD
    XD --> AMPTR
    AMPTR --> MI
    MI --> RABL
    RABL --> AD
    AMPTR --> XH
    XH --> DP
    AD --> DP
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:25-49](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlDecompressor.java:46-412](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/xml/XmlHighlighter.java:32-144]()

## Key Features and Capabilities

The Manifest Analysis system provides several key capabilities:

1. **Binary XML Decompression**: Converts Android's binary XML format to readable XML text
2. **Component Extraction**: Identifies activities, services, receivers, and providers
3. **Security Analysis**: Flags potentially risky broadcast receivers and permissions
4. **Formatted Display**: Provides syntax highlighting for better visualization
5. **Inspection Results**: Generates a list of observations about the application's manifest

These capabilities make the Manifest Analysis system an essential component of ClassyShark's APK analysis toolkit, providing valuable insights into Android application structure and behavior.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:25-49](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:41-118]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java](ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java)
- [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java](ClassySharkWS/src/com/google/classyshark/updater/models/Release.java)
- [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java](ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java](ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java](ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java](ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java](ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java)
- [ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java](ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java)
- [ClassySharkWS/src/resources/ic_update.png](ClassySharkWS/src/resources/ic_update.png)

</details>



The Update System in ClassyShark provides automated version checking and update capabilities. This component enables the application to detect when a new version is available on GitHub, notify users about available updates, and facilitate the download process. The system functions in both GUI and CLI modes, adapting its behavior accordingly.

## Overview

The Update System is designed to periodically check for new releases of ClassyShark against the GitHub repository. When a newer version is found, the system prompts the user to download the update and then manages the download process. After a successful download, the system notifies the user that the new version is available for use.

```mermaid
graph TD
    subgraph "Update System Components"
        UM["UpdateManager"]
        AD["AbstractDownloader"]
        GD["GuiDownloader"]
        CD["CliDownloader"]
        RM["Release Model"]
        RD["ReleaseDownloadData"]
        MSG["MessageRunnable"]
        NU["NamingUtils"]
    end

    UM -->|"creates"| AD
    AD -->|"extended by"| GD
    AD -->|"extended by"| CD
    AD -->|"uses"| RM
    RM -->|"contains"| RD
    GD -->|"uses"| MSG
    AD -->|"uses"| NU
    
    subgraph "External Systems"
        GH["GitHub API"]
        CS["ClassyShark Main App"]
    end
    
    CS -->|"initiates update check"| UM
    AD -->|"queries"| GH
    GH -->|"provides releases"| AD
```

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java](), [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java](), [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java](), [ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java]()

## Core Components

### UpdateManager

The `UpdateManager` class serves as the entry point for update operations. It follows the singleton pattern and provides methods for checking updates in both GUI and CLI environments.

```java
// Key methods
public void checkVersionConsole() // Initiates version check in CLI mode
public void checkVersionGui()     // Initiates version check in GUI mode
```

The `UpdateManager` delegates the actual update checking and downloading to specialized downloaders based on the application mode.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java:29-59]()

### Downloader Hierarchy

The update system implements a hierarchy of downloaders to handle different UI modes:

```mermaid
classDiagram
    class AbstractDownloader {
        -Release current
        +checkNewVersion()
        +onReleaseReceived(Release)
        +warnAboutNew(Release)*
        +onReleaseDownloaded(File, Release)*
    }
    
    class GuiDownloader {
        -static AbstractDownloader instance
        +warnAboutNew(Release)
        +onReleaseDownloaded(File, Release)
        +getInstance()
    }
    
    class CliDownloader {
        -static AbstractDownloader instance
        +warnAboutNew(Release)
        +onReleaseDownloaded(File, Release)
        +getInstance()
    }
    
    AbstractDownloader <|-- GuiDownloader
    AbstractDownloader <|-- CliDownloader
```

- **AbstractDownloader**: Defines common functionality for both GUI and CLI downloaders
- **GuiDownloader**: Handles updates in graphical interface mode, showing dialogs for user interaction
- **CliDownloader**: Manages updates in command-line mode, using console for user prompts

Sources: [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java:31-65](), [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java:28-46](), [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java:28-61]()

### Release Model

The `Release` class represents a GitHub release and provides mechanisms to compare versions and extract download information.

Key features:
- Version comparison (`isNewerThan` method)
- Changelog access
- Download URL extraction

The class works with `ReleaseDownloadData` to access the binary download URL.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java:29-111](), [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java:21-47]()

## Update Process Workflow

The update process follows different paths depending on whether ClassyShark is running in GUI or CLI mode:

```mermaid
sequenceDiagram
    participant UM as UpdateManager
    participant AD as AbstractDownloader
    participant GD as GuiDownloader
    participant CD as CliDownloader
    participant GH as GitHub API
    participant User
    
    alt GUI Mode
        User->>UM: Trigger update check
        UM->>UM: checkVersionGui()
        UM->>GD: getDownloaderFrom(true)
        GD->>GH: checkNewVersion()
        GH-->>GD: latest release data
        
        alt New Version Available
            GD->>User: Show update dialog
            User->>GD: Confirm download
            GD->>GH: Download new version
            GH-->>GD: JAR file
            GD->>User: Show success with changelog
        end
    else CLI Mode
        User->>UM: Trigger update check
        UM->>UM: checkVersionConsole()
        UM->>CD: getDownloaderFrom(false)
        CD->>GH: checkNewVersion()
        GH-->>CD: latest release data
        
        alt New Version Available
            CD->>User: Prompt for download (y/N)
            User->>CD: Respond "y"
            CD->>GH: Download new version
            GH-->>CD: JAR file
            CD->>User: Display download location
        end
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java:39-58](), [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java:34-64](), [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java:33-41](), [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java:33-55]()

## GUI Mode Updates

In GUI mode, the update system provides visual feedback using Swing dialogs:

1. When a new version is found, no confirmation is required (the `warnAboutNew` method in `GuiDownloader` always returns true)
2. After download, a dialog displays showing:
   - New version name
   - Changelog from GitHub
   - Uses an update icon from resources

```java
// Message dialog creation in GUI mode
void onReleaseDownloaded(File file, Release release) {
    SwingUtilities.invokeLater(new MessageRunnable(release.getReleaseName(), release.getChangelog()));
}
```

The `MessageRunnable` class builds the notification dialog with:
- Title: "New ClassyShark version [version]"
- Body: Download notification and full changelog

Sources: [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java:33-41](), [ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java:21-45]()

## CLI Mode Updates

In command-line mode, the update process is more interactive:

1. When a new version is found, user is prompted with:
   - Release name
   - Changelog
   - Download confirmation (y/N)
2. After download, a console message displays:
   - New version information
   - File path to the downloaded JAR

```java
// User prompt in CLI mode
boolean warnAboutNew(Release release) {
    String message = "New ClassyShark version available!\n" +
            release.getReleaseName() + "\n" +
            release.getChangelog() + "\n" +
            "Do you wish to download it? (y/N)";

    System.out.println(message);
    Scanner scanner = new Scanner(System.in);

    return scanner.next().equalsIgnoreCase("y");
}
```

Sources: [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java:33-56]()

## Version Comparison Logic

The update system determines whether a version is newer by comparing version numbers in `Release.isNewerThan()`:

```java
public boolean isNewerThan(Release other) {
    return getMajorVersion() > other.getMajorVersion() ||
           getMajorVersion() == other.getMajorVersion() && getMinorVersion() > other.getMinorVersion();
}
```

This comparison:
1. First checks if the major version is higher
2. If major versions are equal, checks if minor version is higher

The current version is represented by a `Release` object initialized with the application's current version.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java:83-86](), [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java:32]()

## File Naming and Storage

Downloaded updates are saved with a filename containing:
- "ClassyShark" prefix
- Creation date timestamp (from GitHub release)
- ".jar" extension

The file is saved in the same directory as the running application.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java:30-38]()

## Integration with GitHub API

The update system queries the GitHub API to retrieve release information. While the actual API implementation is not visible in the provided files, the system expects:

1. Release metadata that includes:
   - Version name
   - Creation date
   - Changelog (body)
   - Download assets

2. Binary assets attached to releases that contain the JAR file

The system deserializes this information using the GSON library, as indicated by the `@SerializedName` annotations in the model classes.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java:31-37](), [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java:23-24]()

## Using the Update System

To initiate an update check programmatically:

```java
// For GUI applications
UpdateManager.getInstance().checkVersionGui();

// For CLI applications
UpdateManager.getInstance().checkVersionConsole();
```

These methods will trigger the update check process in the appropriate mode.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java:36-46]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ClassySharkAndroid/build.gradle](ClassySharkAndroid/build.gradle)
- [ClassySharkWS/build.gradle](ClassySharkWS/build.gradle)
- [ClassySharkWS/gradlew](ClassySharkWS/gradlew)
- [ClassySharkWS/gradlew.bat](ClassySharkWS/gradlew.bat)
- [ClassySharkWS/src/META-INF/MANIFEST.MF](ClassySharkWS/src/META-INF/MANIFEST.MF)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/Table.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/Table.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ReceiverActionsBL.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ReceiverActionsBL.java)
- [third_party/ASMDEX.LICENSE](third_party/ASMDEX.LICENSE)
- [third_party/java-binutils.LICENSE](third_party/java-binutils.LICENSE)

</details>



## Purpose and Scope

This document describes the build system used by ClassyShark, including build configuration, dependencies, and output artifacts. The build system is responsible for compiling source code, managing dependencies, and packaging the application for distribution.

ClassyShark uses Gradle as its primary build tool, with separate configurations for the desktop (ClassySharkWS) and Android (ClassySharkAndroid) versions.

## Build System Architecture

The build system is implemented using Gradle and is organized into separate build configurations for the desktop and Android applications.

```mermaid
graph TD
    subgraph "Build System Components"
        GR["Gradle Build Tool"]
        WB["ClassySharkWS Build"]
        AB["ClassySharkAndroid Build"]
        TD["Third-party Dependencies"]
    end
    
    subgraph "Build Outputs"
        JA["JAR Artifacts"]
        FA["Fat JAR"]
        AP["APK Artifacts"]
    end
    
    GR --> WB
    GR --> AB
    
    WB --> JA
    WB --> FA
    AB --> AP
    
    TD --> WB
    TD --> AB
    
    classDef nocolor fill:#fff,stroke:#000;
    class GR,WB,AB,TD,JA,FA,AP nocolor;
```

Sources: [ClassySharkWS/build.gradle:1-67](), [ClassySharkAndroid/build.gradle:1-24]()

## Desktop Build Configuration (ClassySharkWS)

The desktop version of ClassyShark uses a detailed Gradle configuration defined in `build.gradle`. This configuration specifies dependencies, source directories, and packaging options.

### Core Configuration

The core build settings establish the basic project parameters, including Java compatibility and repository sources.

```mermaid
classDiagram
    class "build.gradle" {
        +group: "classyshark"
        +version: "1.0-SNAPSHOT"
        +plugins: java, java-library-distribution
        +sourceCompatibility: 1.8
    }
    
    class "SourceConfiguration" {
        +sourceSets: main
        +java.srcDirs: src/
        +resources.srcDirs: src/
    }
    
    class "Repositories" {
        +flatDir: ../third_party
        +mavenCentral()
    }
    
    "build.gradle" --> "SourceConfiguration"
    "build.gradle" --> "Repositories"
```

Sources: [ClassySharkWS/build.gradle:1-27]()

### Custom Source Directory Structure

ClassyShark doesn't follow the standard Maven/Gradle project layout. Instead, it uses a custom source directory structure:

```
ClassySharkWS/
├── src/                  # Main source directory (non-standard location)
│   └── com/google/classyshark/  # Main package hierarchy
├── build.gradle          # Build configuration
├── gradlew               # Gradle wrapper script
└── third_party/          # Local dependencies
```

The build script is configured to handle this non-standard layout:

```
sourceSets {
    main {
        java {
            srcDirs = ['src/']
        }
        resources {
            srcDirs = ['src/']
        }
    }
}
```

Sources: [ClassySharkWS/build.gradle:17-27]()

### Dependency Management

The ClassySharkWS build configuration manages two types of dependencies:

1. **Local JAR dependencies** - Stored in the `third_party` directory
2. **Maven dependencies** - Retrieved from Maven Central

```mermaid
graph TD
    subgraph "Dependency Management"
        BD["build.gradle dependencies"]
        
        subgraph "Local Dependencies"
            LD["../third_party directory"]
            AS["asmdex-1.0.jar"]
            UT["util-2.0.6.jar"]
            JB["java-binutils.jar"]
        end
        
        subgraph "Maven Dependencies"
            MA["Maven Central Repository"]
            ASM["org.ow2.asm:asm-all:5.2"]
            DEX["org.smali:dexlib2:2.2.7"]
            BC["org.apache.bcel:bcel:6.5.0"]
            RF["com.squareup.retrofit2:converter-gson:2.9.0"]
            GS["com.google.code.gson:gson-parent:2.9.0"]
            GV["com.google.guava:guava:31.1-jre"]
            OK["com.squareup.okhttp3:okhttp:4.10.0"]
            OI["com.squareup.okio:okio:3.2.0"]
            RT["com.squareup.retrofit2:retrofit:2.9.0"]
        end
    end
    
    BD --> LD
    BD --> MA
    
    LD --> AS
    LD --> UT
    LD --> JB
    
    MA --> ASM
    MA --> DEX
    MA --> BC
    MA --> RF
    MA --> GS
    MA --> GV
    MA --> OK
    MA --> OI
    MA --> RT
    
    classDef nocolor fill:#fff,stroke:#000;
    class BD,LD,AS,UT,JB,MA,ASM,DEX,BC,RF,GS,GV,OK,OI,RT nocolor;
```

Sources: [ClassySharkWS/build.gradle:29-45]()

The dependencies serve the following purposes:

| Dependency | Purpose |
|------------|---------|
| asmdex-1.0.jar | DEX bytecode manipulation and analysis |
| util-2.0.6.jar | Utility functions |
| java-binutils.jar | Binary file utilities |
| asm-all | Java bytecode manipulation and analysis |
| dexlib2 | DEX file parsing and analysis |
| bcel | Java class file analysis |
| retrofit2 | REST API client for Java |
| gson | JSON serialization/deserialization |
| guava | Collection of utility classes |
| okhttp | HTTP client |
| okio | I/O library |

The `JavaDependenciesInspector` class references many of these libraries when analyzing APK dependencies, helping identify duplicate or deprecated libraries in analyzed applications.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/JavaDependenciesInspector.java:48-148]()

### Packaging Configuration

The build system defines two JAR packaging tasks:

1. **Default JAR** - Contains only the ClassyShark classes
2. **Fat JAR** - Contains ClassyShark classes and all dependencies (self-contained executable)

```mermaid
graph TD
    subgraph "JAR Packaging"
        BP["build.gradle packaging"]
        
        subgraph "Default JAR Task"
            JT["jar task"]
            MF["MANIFEST.MF"]
            MC["Main-Class: com.google.classyshark.Main"]
            CP["Class-Path: configurations.compile"]
        end
        
        subgraph "Fat JAR Task"
            FJ["fatJar task"]
            FM["MANIFEST.MF"]
            FMC["Main-Class: com.google.classyshark.Main"]
            ZT["zipTree of all dependencies"]
        end
    end
    
    BP --> JT
    BP --> FJ
    
    JT --> MF
    MF --> MC
    MF --> CP
    
    FJ --> FM
    FM --> FMC
    FJ --> ZT
    
    classDef nocolor fill:#fff,stroke:#000;
    class BP,JT,MF,MC,CP,FJ,FM,FMC,ZT nocolor;
```

Sources: [ClassySharkWS/build.gradle:47-66](), [ClassySharkWS/src/META-INF/MANIFEST.MF:1-4]()

## Android Build Configuration

The Android version uses a separate Gradle configuration with Android-specific build settings.

```
buildscript {
    repositories {
        jcenter()
    }
    dependencies {
        classpath 'com.android.tools.build:gradle:3.0.0-beta2'
    }
}

allprojects {
    repositories {
        jcenter()
    }
}
```

Sources: [ClassySharkAndroid/build.gradle:1-24]()

## Build Process

The build process consists of several stages that transform source code into distributable artifacts.

```mermaid
flowchart TD
    subgraph "ClassySharkWS Build Process"
        A["Gradle Build Invocation"]
        B["Compile Java Sources"]
        C["Process Resources"]
        D["Copy Dependencies"]
        E["Generate Default JAR"]
        F["Generate Fat JAR (optional)"]
        G["Create Distribution (optional)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    classDef nocolor fill:#fff,stroke:#000;
    class A,B,C,D,E,F,G nocolor;
```

Common build tasks include:

1. **Clean build**: `./gradlew clean build`
2. **Create default JAR**: `./gradlew jar`
3. **Create fat JAR**: `./gradlew fatJar`
4. **Create distribution ZIP**: `./gradlew distZip`

Sources: [ClassySharkWS/build.gradle:5-66](), [ClassySharkWS/gradlew:1-172]()

## Build Exclusions

The repository's `.gitignore` file indicates which build artifacts and temporary files are not tracked in version control:

```
.gradle/
ClassySharkWS/.gradle/
ClassySharkWS/build/
ClassySharkWS/out/
ClassySharkWS/ClassyShark*.jar
```

This helps keep the repository clean and focused on source code rather than generated artifacts.

Sources: [.gitignore:1-46]()

## Third-Party Dependencies and Licensing

ClassyShark depends on several third-party libraries, each with its own license. These licenses are documented in the repository:

| Library | License | File |
|---------|---------|------|
| java-binutils | Eclipse Public License 1.0 | [third_party/java-binutils.LICENSE]() |
| ASMDEX | BSD 3-Clause License | [third_party/ASMDEX.LICENSE]() |

The build system ensures that these dependencies are properly included in the packaged application.

Sources: [third_party/java-binutils.LICENSE:1-70](), [third_party/ASMDEX.LICENSE:1-29]()

## Integration with Other Systems

The build system integrates with other ClassyShark components:

```mermaid
graph TD
    subgraph "System Integration"
        BS["Build System"]
        SG["SilverGhost Core Engine"]
        UI["User Interfaces"]
        UP["Update System"]
    end
    
    BS -->|"Packages"| SG
    BS -->|"Packages"| UI
    BS -->|"Configures"| UP
    
    classDef nocolor fill:#fff,stroke:#000;
    class BS,SG,UI,UP nocolor;
```

The build system provides the foundation that allows all other components to function together as a cohesive application.

Sources: [ClassySharkWS/build.gradle:1-67](), [ClassySharkWS/src/META-INF/MANIFEST.MF:1-4]()