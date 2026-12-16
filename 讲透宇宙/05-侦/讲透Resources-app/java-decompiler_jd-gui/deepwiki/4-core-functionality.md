<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 4 Core Functionality · fetched 2026-11-16 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java](app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java](services/src/main/java/org/jd/gui/view/component/ClassFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/TextPage.java](services/src/main/java/org/jd/gui/view/component/TextPage.java)
- [src/osx/resources/universalJavaApplicationStub.sh](src/osx/resources/universalJavaApplicationStub.sh)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)
- [src/website/img/jd-gui.png](src/website/img/jd-gui.png)

</details>



This document provides an overview of the key features and capabilities that form the core functionality of JD-GUI. These are the essential capabilities that allow JD-GUI to function as a standalone graphical utility for displaying Java source code from CLASS files. For details about the decompilation process itself, see [Decompilation System](#4.1), and for information about how source code is loaded and displayed, see [Source Loading and Display](#4.2).

## Decompilation Overview

JD-GUI's primary function is to decompile Java bytecode (.class files) into readable Java source code. This functionality is implemented around the `ClassFileToJavaSourceDecompiler` class which transforms bytecode into Java source.

### Decompilation Process

The diagram below illustrates the flow of data through the decompilation system:

```mermaid
flowchart TD
    ClassFile["Class File Entry"] --> ContainerLoader["ContainerLoader"]
    ContainerLoader --> Decompiler["ClassFileToJavaSourceDecompiler"]
    Configuration["Configuration Parameters"] --> Decompiler
    Decompiler --> Printer["ClassFilePrinter"]
    Printer --> CodeDisplay["Display Code"]

    subgraph "Preferences"
        Configuration -.- Unicode["Escape Unicode Characters"]
        Configuration -.- LineNumbers["Realign Line Numbers"]
    end

    subgraph "Generated Content"
        Printer --> TypeDeclarations["Type Declarations"]
        Printer --> References["Method/Field References"]
        Printer --> Strings["String Constants"]
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:34-47](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:89-91]()

### Key Components

The decompilation system consists of several important components:

1. **DECOMPILER (ClassFileToJavaSourceDecompiler)**: A static instance that provides the core decompilation functionality
2. **ContainerLoader**: Loads class files from various container types (JAR files, directories)
3. **ClassFilePrinter**: Formats the decompiled code with syntax highlighting, line numbers, and references
4. **Configuration**: Contains user preferences that control decompilation behavior

These components work together to transform bytecode into readable Java source code.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:34](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:76-79]()

## Customizable Decompilation Options

JD-GUI provides several options to customize how class files are decompiled:

| Option | Preference Key | Description | Default |
|--------|----------------|-------------|---------|
| Escape Unicode Characters | ClassFileDecompilerPreferences.escapeUnicodeCharacters | Converts Unicode characters to `\uXXXX` sequences | Off |
| Realign Line Numbers | ClassFileDecompilerPreferences.realignLineNumbers | Attempts to preserve original source line numbers | Off |

These options are stored in the application's preferences system and can be modified through the UI.

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:17-18](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:28-30]()

## Source Loading and Display

JD-GUI prioritizes showing the original source code when possible. It implements a fallback mechanism that first attempts to find the original source code before using decompilation.

### Source Loading Sequence

```mermaid
sequenceDiagram
    participant User as "User"
    participant ClassFilePage as "ClassFilePage"
    participant SourceLoader as "SourceLoader"
    participant Decompiler as "DECOMPILER"
    
    User->>ClassFilePage: Open .class file
    
    ClassFilePage->>SourceLoader: Try to load original source
    alt Original source found
        SourceLoader-->>ClassFilePage: Return source code
    else Source not found
        ClassFilePage->>Decompiler: decompile(entry)
        Decompiler->>ClassFilePage: Return decompiled code
    end
    
    ClassFilePage->>User: Display code
    
    note over ClassFilePage,SourceLoader: Background loading continues
    ClassFilePage->>SourceLoader: Search Maven repositories
    opt Source found later
        SourceLoader-->>ClassFilePage: sourceLoaded(source)
        ClassFilePage->>ClassFilePage: Replace decompiled code
    end
```

This two-phase approach ensures that users can immediately see decompiled code while JD-GUI continues to search for original source code in the background.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:47-55]()

## Source Saving Functionality

JD-GUI allows users to save decompiled source code to `.java` files through the `ClassFileSourceSaverProvider`.

### Source Saving Process

```mermaid
flowchart TD
    SaveCommand["Save Command"] --> ClassFileSourceSaverProvider["ClassFileSourceSaverProvider"]
    ClassFileSourceSaverProvider --> GetFilename["Convert .class to .java filename"]
    GetFilename --> LoadPreferences["Load user preferences"]
    LoadPreferences --> ConfigureOptions["Configure decompilation options"]
    ConfigureOptions --> Decompile["Decompile with DECOMPILER"]
    Decompile --> FormatOutput["Format output"]
    FormatOutput --> AddMetadata["Add metadata (optional)"]
    AddMetadata --> WriteFile["Write to file"]
    
    subgraph "Preferences"
        Preferences["User Preferences"] --> EscapeUnicode["Escape Unicode"]
        Preferences --> RealignLines["Realign Line Numbers"]
        Preferences --> WriteLineNumbers["Write Line Numbers"]
        Preferences --> WriteMetadata["Include Metadata"]
    end
    
    Preferences --> ConfigureOptions
```

When saving a file, JD-GUI:

1. Determines the output file name (replacing `.class` with `.java`)
2. Loads the user's preferences
3. Configures the decompiler with those preferences
4. Decompiles the class file
5. Optionally adds metadata (file location, compiler version, JD-Core version)
6. Writes the formatted source code to the file

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:56-145]()

### Source Saving Options

Users can customize how source code is saved through several options:

| Option | Preference Key | Description | Default |
|--------|----------------|-------------|---------|
| Write Line Numbers | ClassFileSaverPreferences.writeLineNumbers | Include original line numbers | On |
| Write Metadata | ClassFileSaverPreferences.writeMetadata | Add location and version info | On |
| Escape Unicode | ClassFileDecompilerPreferences.escapeUnicodeCharacters | Escape Unicode characters | Off |
| Realign Line Numbers | ClassFileDecompilerPreferences.realignLineNumbers | Maintain original line numbering | Off |

Sources: [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:26-30](), [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java:17-18]()

## Configuration and Preferences

JD-GUI's core functionality is highly configurable through its preferences system. The application stores preferences in an XML configuration file and propagates changes to all components.

### Configuration Management

```mermaid
graph TD
    ConfigFile["jd-gui.cfg XML File"] --> ConfigLoader["ConfigurationXmlPersisterProvider"]
    ConfigLoader --> Configuration["Configuration Object"]
    Configuration --> PrefMap["Preferences Map"]
    
    PrefMap --> DecompilerPrefs["Decompiler Preferences"]
    PrefMap --> SaverPrefs["Source Saver Preferences"]
    PrefMap --> UIPrefs["UI Preferences"]
    
    DecompilerPrefs --> ClassFilePage["ClassFilePage"]
    SaverPrefs --> SourceSaver["ClassFileSourceSaverProvider"]
    
    subgraph "User Interface"
        Configuration --> WindowSize["Window Size/Position"]
        Configuration --> RecentFiles["Recent Files List"]
        Configuration --> LookAndFeel["Look and Feel"]
    end
```

The configuration system:

1. Loads settings from the `jd-gui.cfg` XML file
2. Stores preferences in a centralized map within the `Configuration` object
3. Makes preferences available to all components that need them
4. Persists changes back to the configuration file

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:24-204]()

### JD-Core Version Tracking

JD-GUI tracks and displays the version of the JD-Core decompiler being used, which is stored in the `JdGuiPreferences.jdCoreVersion` preference. This version is displayed in saved files' metadata and can be useful for debugging.

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:26](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:187-203]()

## Integrated Features and Core Functions

The core functionality of JD-GUI comprises several integrated features that work together to provide a complete decompilation experience:

| Feature | Description | Key Component |
|---------|-------------|---------------|
| Decompilation | Converts bytecode to Java source | ClassFileToJavaSourceDecompiler |
| Reference Parsing | Identifies types, methods, fields | ClassFilePrinter |
| Line Number Mapping | Maps between source and bytecode lines | LineNumberStringBuilderPrinter |
| Source Loading | Attempts to find original source code | SourceLoader |
| Configurability | Customizes behavior through preferences | ConfigurationXmlPersisterProvider |
| Source Saving | Exports decompiled source to files | ClassFileSourceSaverProvider |

These features combine to create a powerful tool for exploring and understanding Java bytecode.

Sources: [README.md:10-14](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:227-333]()

## Error Handling

JD-GUI includes robust error handling for decompilation failures. When it encounters errors during decompilation, it:

1. Catches and logs exceptions
2. Displays a simple error message in the UI ("// INTERNAL ERROR //")
3. Continues operation without crashing

This approach ensures that JD-GUI remains usable even when it encounters class files it cannot decompile.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:90-93](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:136-144]()

---

