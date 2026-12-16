<!-- source: DeepWiki mcp.deepwiki.com · repo Konloch/bytecode-viewer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [VERSION](VERSION)
- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)

</details>



Bytecode Viewer (BCV) is a lightweight Java and Android reverse engineering suite designed to analyze, decompile, and modify Java bytecode. This page provides a high-level overview of the system's architecture, components, and functionality.

For more specific details, see [Installation and Setup](#1.1), [Main Components](#1.2), or [Command Line Interface](#1.3).

## Purpose and Scope

Bytecode Viewer serves as a comprehensive reverse engineering tool that allows users to:

1. Open and analyze Java bytecode from various formats (JAR, CLASS, APK, DEX, etc.)
2. View decompiled code using multiple decompilers side-by-side for comparison
3. Edit Java code and recompile it within the application
4. Extend functionality through a plugin system
5. Export modified code in multiple formats (JAR, DEX, APK, ZIP)

BCV is primarily aimed at Java developers, security researchers, and reverse engineers who need to inspect, analyze, or modify compiled Java applications.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:60-77](), [README.md:1-47]()

## Core Architecture

### High-Level System Overview

```mermaid
graph TD
    subgraph "Core System"
        BCV["BytecodeViewer class"] --> Configuration["Configuration"]
        BCV --> SecurityMan["SecurityMan (sandbox)"]
        BCV --> TaskManager["TaskManager"]
    end
    
    subgraph "Resource Management"
        BCV --> ResourceContainers["resourceContainers Map"]
        ResourceContainers --> ImportResource["ImportResource"]
        ImportResource --> APKTool["APKTool"]
        ImportResource --> Dex2Jar["Dex2Jar"]
        ImportResource --> Enjarify["Enjarify"]
    end
    
    subgraph "User Interface"
        BCV --> ViewerGUI["MainViewerGUI"]
        ViewerGUI --> ResourcePane["resourcePane"]
        ViewerGUI --> WorkPane["workPane"]
        ViewerGUI --> SearchBoxPane["searchBoxPane"]
    end
    
    subgraph "Plugins & Extensions"
        BCV --> PluginManager["PluginManager"]
        PluginManager --> PluginWriter["PluginWriter"]
    end
    
    subgraph "Export System"
        BCV --> Export["Export functionality"]
        Export --> ZipExport["ZipExport"]
        Export --> APKExport["APKExport"]
        Export --> DEXExport["DexExport"]
        Export --> RunnableJAR["RunnableJarExporter"]
    end
```

The BytecodeViewer class serves as the central coordinator for the entire application, managing resources, handling user interactions, and coordinating various subsystems. It provides a set of static methods that other components can use to access core functionality.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:125-840]()

### Resource Management

```mermaid
classDiagram
    class BytecodeViewer {
        +static Map~String,ResourceContainer~ resourceContainers
        +static addResourceContainer(ResourceContainer)
        +static openFiles(File[], boolean)
        +static getFileContents(String)
        +static getLoadedClasses()
    }
    
    class ResourceContainer {
        +String name
        +Map~String,byte[]~ resourceFiles
        +Map~String,ClassNode~ resourceClasses
        +File APKToolContents
        +getClassNode(String)
        +updateClassNodeBytes()
    }
    
    class ImportResource {
        +run()
    }
    
    BytecodeViewer "1" --> "*" ResourceContainer: manages
    BytecodeViewer --> ImportResource: uses
    ImportResource --> ResourceContainer: creates
```

BCV manages resources through `ResourceContainer` objects stored in the static `resourceContainers` map. When users open files, the `ImportResource` class processes them based on their file type, creating appropriate resource containers. These containers store class nodes, resource files, and other data needed for analysis and manipulation.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:135-146](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:316-331](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:558-573]()

## User Interface Components

```mermaid
graph TD
    subgraph "MainViewerGUI"
        MainGUI["MainViewerGUI class"] --> SplitPane1["splitPane1"]
        MainGUI --> SplitPane2["splitPane2"]
        MainGUI --> RootMenu["rootMenu (JMenuBar)"]
        
        SplitPane1 --> ResourcePane["resourcePane"]
        SplitPane1 --> SearchPane["searchBoxPane"]
        
        SplitPane2 --> SplitPane1
        SplitPane2 --> WorkPane["workPane (Workspace)"]
        
        WorkPane --> Tabs["tabs"]
        Tabs --> ClassViewer["ClassViewer"]
        Tabs --> FileViewer["FileViewer"]
        
        ClassViewer --> BytecodePanel1["bytecodeViewPanel1"]
        ClassViewer --> BytecodePanel2["bytecodeViewPanel2"]
        ClassViewer --> BytecodePanel3["bytecodeViewPanel3"]
        
        BytecodePanel1 --> DecompilerPane1["Decompiler Selection"]
        BytecodePanel1 --> TextArea1["SearchableRSyntaxTextArea"]
    end
```

The MainViewerGUI class creates and manages the entire user interface. The UI is split into three main areas:
1. **Resource List Pane**: Shows all loaded resources in a tree structure
2. **Search Box Pane**: Provides search functionality across all loaded resources
3. **Workspace**: Contains tabs with opened resources, typically showing up to 3 different decompiler views side by side

The interface uses JSplitPane components to allow users to resize each section according to their preferences.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:76-343]()

## Resource Processing Flow

```mermaid
flowchart TD
    Input["User Input Files\n.jar, .class, .apk, .dex"] --> OpenFiles["BytecodeViewer.openFiles()"]
    OpenFiles --> ImportThread["ImportResource Thread"]
    
    subgraph "Resource Processing"
        ImportThread --> FileDetect["File Type Detection"]
        FileDetect --> JarProcess["Process JAR/Class\nJarUtils"]
        FileDetect --> APKProcess["Process APK\nAPKTool"]
        FileDetect --> DEXProcess["Process DEX\nDex2Jar/Enjarify"]
        
        JarProcess --> ResourceContainerUpdate["Update resourceContainers Map"]
        APKProcess --> ResourceContainerUpdate
        DEXProcess --> ResourceContainerUpdate
    end
    
    ResourceContainerUpdate --> UIUpdate["Update Resource List UI"]
    UIUpdate --> UserSelect["User Selects Resource"]
    UserSelect --> Decompile["Decompile Selected Resource"]
    Decompile --> Display["Display in ClassViewer/FileViewer"]
    
    Display --> EditCode["User Edits Code"]
    EditCode --> Compile["Compile (if enabled)"]
    Compile --> UpdateBytecode["Update Class Bytecode"]
    
    Display --> Export["Export Options"]
    Export --> SaveJar["Save as JAR"]
    Export --> SaveDex["Save as DEX"]
    Export --> SaveApk["Save as APK"]
    Export --> DecompileSave["Decompile & Save"]
```

When users open files in BCV, they go through a processing pipeline that:
1. Detects the file type and determines how to handle it
2. Uses appropriate tools to process each format (e.g., APKTool for APKs, Dex2Jar for DEX files)
3. Creates ResourceContainer objects to store the processed data
4. Updates the UI to display the loaded resources
5. Decompiles resources on demand when selected by the user

This workflow ensures efficient processing of various file formats while maintaining a consistent user experience.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:558-573](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:293-312]()

## Decompilation System

BCV integrates multiple decompilers to provide users with different perspectives on the same code:

```mermaid
classDiagram
    class AbstractDecompiler {
        <<abstract>>
        +decompileClassNode(ClassNode, byte[]) String
        +decompileToZip(String, String) void
    }
    
    class Decompiler {
        <<enum>>
        PROCYON_DECOMPILER
        CFR_DECOMPILER
        FERNFLOWER_DECOMPILER
        BYTECODE_DISASSEMBLER
        SMALI_DISASSEMBLER
        KRAKATAU_DECOMPILER
        KRAKATAU_DISASSEMBLER
        JD_DECOMPILER
        JADX_DECOMPILER
        JAVAP_DISASSEMBLER
        +getDecompiler() AbstractDecompiler
    }
    
    class DecompilerSelectionPane {
        +getSelectedDecompiler() Decompiler
        +setDefault()
    }
    
    class BytecodeViewPanel {
        +textArea SearchableRSyntaxTextArea
        +compile() boolean
        +refresh() void
    }
    
    AbstractDecompiler <|-- ProcyonDecompiler
    AbstractDecompiler <|-- CFRDecompiler
    AbstractDecompiler <|-- FernFlowerDecompiler
    AbstractDecompiler <|-- KrakatauDecompiler
    AbstractDecompiler <|-- JDDecompiler
    AbstractDecompiler <|-- JADXDecompiler
    
    Decompiler --> AbstractDecompiler: instantiates
    DecompilerSelectionPane --> Decompiler: selects
    BytecodeViewPanel --> DecompilerSelectionPane: contains
    BytecodeViewPanel --> AbstractDecompiler: uses for decompilation
```

The decompilation system is built around an extensible architecture that allows for multiple decompilers to be used interchangeably. Each decompiler implements the AbstractDecompiler interface, providing a consistent way to decompile class nodes. The Decompiler enum acts as a factory, returning the appropriate decompiler instance based on user selection.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:110-114](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-280]()

## Plugin System

```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +execute(List~ClassNode~)
    }
    
    class PluginManager {
        +runPlugin(File)
        +runPlugin(Plugin)
    }
    
    class PluginWriter {
        -String content
        -String pluginName
        -File savePath
        +buildGUI()
        +runPlugin()
        +save()
    }
    
    class BytecodeViewer {
        +static getLoadedClasses()
        +static startPlugin(File)
    }
    
    BytecodeViewer --> PluginManager: uses
    BytecodeViewer --> PluginWriter: uses
    PluginManager --> Plugin: executes
    PluginWriter --> PluginManager: creates/edits plugins
    Plugin --> BytecodeViewer: accesses classes via
```

BCV includes a powerful plugin system that allows users to create custom tools for analyzing and modifying Java bytecode. Plugins can be written in Java or JavaScript and are executed through the PluginManager. The system provides access to all loaded classes, enabling plugins to perform complex operations on the bytecode.

The PluginWriter component allows users to create and edit plugins directly within BCV, with real-time feedback and execution capabilities.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601]()

## Export Functionality

BCV provides multiple options for exporting processed or modified code:

| Export Type | Description | Implementation Class |
|-------------|-------------|---------------------|
| Zip/Jar | Export all loaded classes as a ZIP/JAR file | ZipExport |
| DEX | Convert and export as Android DEX format | DexExport |
| APK | Rebuild and export as Android APK | APKExport |
| Runnable JAR | Create an executable JAR with specified main class | RunnableJarExporter |
| Decompiled Source | Export decompiled source code for individual classes or all classes | ResourceDecompiling |

Each export option follows a similar workflow:
1. Prompt the user for a save location
2. Process the loaded classes into the appropriate format
3. Save the result to the specified location

For complex formats like APK, the system leverages external tools like APKTool to rebuild the package with modified bytecode.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:37-94](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-280]()

## Command-Line Interface

In addition to the GUI, BCV provides a command-line interface for batch processing and automation. The CLI supports operations such as:

- Opening files for analysis
- Selecting decompilers
- Exporting decompiled code
- Processing multiple files 

The CLI is initialized during application startup and is handled by the `BCVCommandLine` class.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:189-190](), [README.md:48-59]()

## Licensing

Bytecode Viewer is released under the GNU General Public License v3.0, making it free and open-source software. This copyleft license ensures that all derivatives of BCV must also be distributed under the same license terms.

Sources: [LICENSE:1-648](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:1-17]()

---

