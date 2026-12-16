<!-- source: DeepWiki mcp.deepwiki.com · repo google/android-classyshark · page 2 System Architecture · fetched 2026-11-16 -->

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

