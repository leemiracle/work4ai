# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [src/main/java/the/bytecode/club/bytecodeviewer/Constants.java](src/main/java/the/bytecode/club/bytecodeviewer/Constants.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/SmaliAssembler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/SmaliAssembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java](src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/BootCheck.java](src/main/java/the/bytecode/club/bytecodeviewer/util/BootCheck.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/MiscUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/MiscUtils.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java](src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SleepUtil.java](src/main/java/the/bytecode/club/bytecodeviewer/util/SleepUtil.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Dex2Jar.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Dex2Jar.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java)

</details>



This page documents the process for installing Bytecode Viewer (BCV) and setting up the necessary dependencies to run it effectively. For information about the general overview of BCV and its features, see [Overview](#1).

## System Requirements

Bytecode Viewer is a Java-based application with the following requirements:

| Requirement | Minimum/Recommended |
|-------------|---------------------|
| Java Runtime Environment | Java 8 (1.8) or higher |
| Memory/RAM | 2GB minimum, 4GB+ recommended |
| Disk Space | 500MB for application and temporary files |
| Operating Systems | Windows, macOS, Linux |

**Optional requirements** for full functionality:
- JDK (for Java compilation features)
- Python 2.7 (for Krakatau decompiler/assembler)
- Python 3 (for Enjarify APK conversion)

Sources: [pom.xml:8-13](), [README.md:73-75]()

## Installation Process

### Basic Installation

1. Download the latest Bytecode Viewer JAR file from the [releases page](https://github.com/konloch/bytecode-viewer/releases)
2. Run the JAR using Java:
   ```bash
   java -jar Bytecode-Viewer-2.13.x.jar
   ```
   
For systems with limited memory, you can allocate more RAM:
```bash
java -Xmx3G -jar Bytecode-Viewer-2.13.x.jar
```

Sources: [README.md:73-76](), [README.md:102-103]()

### Installation Process Flow

```mermaid
flowchart TD
    Download["Download BCV JAR"] --> RunJAR["Run JAR with java -jar"]
    RunJAR --> FirstRun{"First Run?"}
    FirstRun -- "Yes" --> InitDir["Initialize BCV Directory"]
    InitDir --> CheckDeps["Check Dependencies"]
    FirstRun -- "No" --> LoadSettings["Load Settings"]
    CheckDeps --> DepNeeded{"Dependencies\nNeeded?"}
    DepNeeded -- "Yes" --> GetDeps["Download/Configure Dependencies"]
    DepNeeded -- "No" --> StartBCV["Start BCV"]
    GetDeps --> StartBCV
    LoadSettings --> StartBCV
```

Sources: [Constants.java:128-152](), [BootCheck.java:47-118]()

## Directory Structure and Configuration

### BCV Directory

On first run, Bytecode Viewer creates a configuration directory:
- Windows: `%USERPROFILE%\.Bytecode-Viewer`
- Linux: Either `~/.local/share/.Bytecode-Viewer` or `~/.config/.Bytecode-Viewer` (following XDG spec) or `~/.Bytecode-Viewer`
- MacOS: `~/.Bytecode-Viewer`

This directory stores configuration, temporary files, and external dependencies.

```mermaid
graph TD
    BCVDir["BCV Directory\n(.Bytecode-Viewer)"] --> Settings["settings.bcv\n(Configuration settings)"]
    BCVDir --> RecentFiles["recentfiles.json\n(Recent files list)"]
    BCVDir --> RecentPlugins["recentplugins.json\n(Recent plugins list)"]
    BCVDir --> TempDir["bcv_temp/\n(Temporary working files)"]
    BCVDir --> LibsDir["libs/\n(External libraries)"]
    BCVDir --> KrakatauDir["krakatau_XX/\n(Krakatau decompiler)"]
    BCVDir --> EnjarifyDir["enjarify_XX/\n(Enjarify converter)"]
```

Sources: [Constants.java:78-90](), [Constants.java:100-122]()

### Configuration Files

Bytecode Viewer uses several configuration files:
- `settings.bcv`: Main settings file
- `recentfiles.json`: JSON file containing recently opened files
- `recentplugins.json`: JSON file containing recently used plugins

Sources: [Constants.java:83-85]()

## Setting Up External Tools

For full functionality, BCV needs external tools properly configured.

### Setting Up Java Compiler

The Java compiler (javac) is required for Java compilation features:

1. If you don't have JDK installed, download and install it
2. On first use of the compilation feature, BCV will prompt you to set the javac path
3. Typically located at:
   - Windows: `C:\Program Files\Java\jdk1.8.0_xxx\bin\javac.exe`
   - Linux/macOS: `/usr/bin/javac` or `/usr/local/bin/javac`

Sources: [JavaCompiler.java:59-63]()

### Setting Up Python

Python is needed for certain decompilers and converters:

1. **Python 2.7** - Required for Krakatau decompiler/assembler
   - Download and install from python.org or package manager
   - BCV will prompt to set the Python 2 path when needed

2. **Python 3** - Required for Enjarify APK converter
   - Download and install from python.org or package manager
   - BCV will prompt to set the Python 3 path when needed

Sources: [KrakatauAssembler.java:51-52](), [Enjarify.java:81-82]()

## Component Dependencies

Bytecode Viewer relies on various components during setup and operation:

```mermaid
graph TD
    subgraph "Setup Components"
        BCV["BytecodeViewer"] --> Constants["Constants"]
        BCV --> BootCheck["BootCheck"]
        BCV --> Config["Configuration"]
        BCV --> Security["SecurityMan"]
        BCV --> ExtRes["ExternalResources"]
    end
    
    subgraph "External Tools"
        ExtRes --> JavacPath["Java Compiler"]
        ExtRes --> Python2Path["Python 2.7"]
        ExtRes --> Python3Path["Python 3"]
    end
    
    subgraph "Dependency Converters"
        Dex2Jar["Dex2Jar Converter"]
        EnjarifyConv["Enjarify Converter"]
        APKTool["APKTool"]
    end
    
    ExtRes --> Dex2Jar
    ExtRes --> EnjarifyConv
    ExtRes --> APKTool
    
    Python2Path --> Krakatau["Krakatau Decompiler"]
    Python3Path --> EnjarifyConv
```

Sources: [Constants.java:33-91](), [SecurityMan.java:43-389](), [ExternalResources.java references from other files]()

## Resource Import System

Bytecode Viewer uses multiple resource importers to handle different file formats:

```mermaid
flowchart TD
    File["Input File"] --> FileType{"File Type"}
    FileType -- ".jar/.zip" --> JarImporter["Jar/Zip Importer"]
    FileType -- ".class" --> ClassImporter["Class Importer"]
    FileType -- ".apk" --> APKImporter["APK Importer"]
    FileType -- ".dex" --> DEXImporter["DEX Importer"]
    
    APKImporter --> APKTool["APKTool\n(Resource Decoding)"]
    APKImporter --> Converter{"Conversion Method"}
    
    DEXImporter --> Converter
    
    Converter -- "Dex2Jar" --> Dex2JarTool["Dex2Jar Converter"]
    Converter -- "Enjarify" --> EnjarifyTool["Enjarify Converter"]
    
    JarImporter --> ResourceContainer["ResourceContainer"]
    ClassImporter --> ResourceContainer
    Dex2JarTool --> ResourceContainer
    EnjarifyTool --> ResourceContainer
    APKTool --> ResourceContainer
```

Sources: [APKResourceImporter.java:37-64](), [DEXResourceImporter.java:37-53](), [ResourceContainerImporter.java:41-247]()

## First-Time Setup Process

When Bytecode Viewer is run for the first time, it performs the following setup steps:

1. Creates the BCV directory in the user's home directory
2. On Windows, marks the directory as hidden
3. Creates necessary subdirectories
4. Checks for and downloads/extracts required dependencies
5. Initializes the configuration with default settings

Sources: [Constants.java:100-153](), [BootCheck.java:47-118]()

## Security Considerations

Bytecode Viewer includes a security manager to sandbox potentially malicious code:

1. Restricts execution of external processes
2. Controls file system write access
3. Blocks unauthorized network connections
4. Prevents system exits from plugins

Note: Some security features may be disabled depending on your version and configuration.

Sources: [SecurityMan.java:43-389]()

## Troubleshooting Common Issues

### Memory Issues

If you encounter `java.lang.OutOfMemoryError`, increase the JVM heap size:

```bash
java -Xmx3G -jar Bytecode-Viewer-2.13.x.jar
```

Sources: [README.md:102-103]()

### File Permission Issues

If you encounter `java.io.FileNotFoundException`:

- **Windows**: Right-click the jar, go to Properties, select "Unblock" under Security
- **APK Files**: Run BCV as administrator

Sources: [README.md:105-109]()

### UI Lag

If the UI is lagging, change to your system's native theme:
- Go to View → Visual Settings → Window Theme → System Theme

Sources: [README.md:99-100]()

### External Tool Configuration

If external tools are not working:
1. Check that Python 2/3 is installed and paths are correctly set
2. Verify JDK is installed and javac path is correct
3. Check the BCV directory permissions

Sources: [JavaCompiler.java:59-70]()

## Command Line Setup

BCV supports several command-line arguments for headless operation:

```
-help                    Displays the help menu
-clean                   Deletes the BCV directory
-english                 Forces English language translations
-list                    Displays the available decompilers
-decompiler <decompiler> Selects the decompiler, procyon by default
-i <input file>          Selects the input file
-o <output file>         Selects the output file
-t <target classname>    Must be fully qualified classname or "all"
-nowait                  Doesn't wait for the user to read CLI messages
```

Sources: [README.md:49-59]()

---

# Page: Main Components

# Main Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java](src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java](src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)

</details>



This page provides an overview of the main architectural components of Bytecode Viewer (BCV). It outlines the core subsystems and their interactions, establishing a foundation for understanding how BCV processes, displays, and enables interaction with Java bytecode. For details on installing BCV, see [Installation and Setup](#1.1). For information about the command line interface, see [Command Line Interface](#1.3).

## Core System Organization

Bytecode Viewer is organized into several interconnected subsystems, each responsible for different aspects of functionality.

```mermaid
graph TD
    subgraph "Core"
        BCV["BytecodeViewer"] --> Config["Configuration"]
        BCV --> Resources["ResourceContainer"]
        BCV --> SecurityMan["SecurityManager"]
        BCV --> TaskManager["TaskManager"]
    end
    
    subgraph "Resource_Processing"
        Resources --> Importers["Resource Importers"]
        Importers --> ClassImp["ClassImporter"]
        Importers --> JarImp["JarImporter"]
        Importers --> APKImp["APKImporter"]
        Importers --> DEXImp["DEXImporter"]
        Resources --> Exporters["Resource Exporters"]
    end
    
    subgraph "Decompilation"
        BCV --> DecompilerFramework["Decompiler Framework"]
        DecompilerFramework --> ProcyonD["Procyon"]
        DecompilerFramework --> CFRD["CFR"]
        DecompilerFramework --> FernFlowerD["FernFlower"]
        DecompilerFramework --> KrakatauD["Krakatau"]
        DecompilerFramework --> JADXD["JADX"]
        DecompilerFramework --> JDD["JD-GUI"]
        DecompilerFramework --> BytecodeD["Bytecode Disassembler"]
        DecompilerFramework --> SmaliD["Smali Disassembler"]
    end
    
    subgraph "User_Interface"
        BCV --> MainGUI["MainViewerGUI"]
        MainGUI --> ResourcePane["ResourceListPane"]
        MainGUI --> SearchPane["SearchBoxPane"]
        MainGUI --> WorkPane["Workspace"]
        WorkPane --> ClassV["ClassViewer"]
        WorkPane --> FileV["FileViewer"]
    end
    
    subgraph "Plugin_System"
        BCV --> PluginMgr["PluginManager"]
        PluginMgr --> PluginWr["PluginWriter"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:125-158]()

## Core Components

### BytecodeViewer Class

The `BytecodeViewer` class is the central controller of the application. It initializes the application, manages resources, handles exceptions, and coordinates between the various subsystems.

Key responsibilities include:
- Application startup and initialization
- Resource container management
- Process management for external tools
- Exception handling
- Workspace management
- UI state updates

```mermaid
classDiagram
    class BytecodeViewer {
        +static MainViewerGUI viewer
        +static Map~String,ResourceContainer~ resourceContainers
        +static List~Process~ createdProcesses
        +static SecurityMan sm
        +static Refactorer refactorer
        +static BCVCommandLine CLI
        +static boolean hasResources()
        +static void openFiles(File[], boolean)
        +static void updateBusyStatus(boolean)
        +static ClassNode getCurrentlyOpenedClassNode()
        +static void resetWorkspace()
    }
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:125-158](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:164-291]()

### Configuration System

The `Configuration` class serves as a central repository for application settings, state information, and preferences. It maintains settings for:

- Path configurations for external tools (Python, Java, etc.)
- UI preferences (themes, font sizes)
- Runtime state information
- Directory history

```mermaid
classDiagram
    class Configuration {
        +static String python2
        +static String python3
        +static String rt
        +static String java
        +static String javac
        +static File krakatauTempDir
        +static boolean displayParentInTab
        +static boolean simplifiedTabNames
        +static long BOOT_TIMESTAMP
        +static String lastOpenDirectory
        +static String lastSaveDirectory
        +static Language language
        +static LAFTheme lafTheme
        +static RSTATheme rstaTheme
        +static File getLastOpenDirectory()
        +static File getLastSaveDirectory()
    }
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java:37-155]()

### Security Manager

The `SecurityMan` class implements a security manager to sandbox potentially malicious code. It's particularly important when executing decompiled or altered code to prevent harm to the host system.

### Task Manager

The `TaskManager` handles background tasks and threading, ensuring UI responsiveness while performing processor-intensive operations.

## Resource Handling System

The resource handling system manages the loading, storage, and export of class files, JAR archives, APK files, and more.

```mermaid
flowchart TD
    subgraph "Input_Files"
        Files["User Files\n.jar, .class, .apk, .dex"]
    end

    subgraph "Import_Processing"
        ImportResource["ImportResource"]
        ResourceImporters["Resource Importers"]
        APKTool["APKTool"]
        Dex2Jar["Dex2Jar"]
        Enjarify["Enjarify"]
        JarUtils["JarUtils"]
    end

    subgraph "Storage"
        ResourceContainer["ResourceContainer"]
    end

    subgraph "Export_Options"
        ExportZip["Export as ZIP"]
        ExportJar["Export as Runnable JAR"]
        ExportDex["Export as DEX"]
        ExportAPK["Export as APK"]
        DecompileSave["Decompile & Save"]
    end

    Files --> ImportResource
    ImportResource --> ResourceImporters
    ResourceImporters --> |".jar/.class"| JarUtils
    ResourceImporters --> |".apk"| APKTool
    ResourceImporters --> |".dex"| Dex2Jar
    ResourceImporters --> |".apk/.dex"| Enjarify
    
    JarUtils --> ResourceContainer
    APKTool --> ResourceContainer
    Dex2Jar --> ResourceContainer
    Enjarify --> ResourceContainer
    
    ResourceContainer --> ExportZip
    ResourceContainer --> ExportJar
    ResourceContainer --> ExportDex
    ResourceContainer --> ExportAPK
    ResourceContainer --> DecompileSave
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:316-334](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:37-94](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78]()

### ResourceContainer

The `ResourceContainer` is the central storage for loaded resources. Each container represents a logical grouping of resources (typically a JAR, APK, or directory). It maintains collections of:

- Class nodes (`resourceClasses`) - Java class files represented as ASM ClassNodes
- Resource files (`resourceFiles`) - Non-class resources like images, text files, etc.
- APK tool contents - Extracted resources from APK files

Methods for adding resources, retrieving class nodes, and updating class bytecode are provided.

### Resource Import System

The import system handles file loading through specialized importers for different file types:

- **ClassImporter**: Loads individual .class files
- **JarImporter**: Processes JAR archives
- **APKImporter**: Handles Android APK files, using tools like APKTool
- **DEXImporter**: Processes DEX files, using Dex2Jar or Enjarify

### Resource Export System

The export system provides functionality to save resources in various formats:

- **ZIP Export**: Saves all resources as a ZIP archive
- **Runnable JAR Export**: Creates executable JAR files
- **DEX Export**: Saves as Android DEX files
- **APK Export**: Rebuilds Android APK files

## Decompilation System

The decompilation system provides a unified interface to multiple Java decompilers and bytecode disassemblers.

```mermaid
classDiagram
    class AbstractDecompiler {
        <<abstract>>
        +decompileClassNode(ClassNode, byte[]) String
        +decompileToZip(String, String) void
    }
    
    class Decompiler {
        <<enum>>
        NONE
        PROCYON_DECOMPILER
        CFR_DECOMPILER
        FERNFLOWER_DECOMPILER
        BYTECODE_DISASSEMBLER
        HEXCODE_VIEWER
        SMALI_DISASSEMBLER
        KRAKATAU_DECOMPILER
        KRAKATAU_DISASSEMBLER
        JD_DECOMPILER
        JADX_DECOMPILER
        ASM_DISASSEMBLER
        ASMIFIER_CODE_GEN
        JAVAP_DISASSEMBLER
        +getDecompiler() AbstractDecompiler
        +getDecompilerName() String
    }
    
    Decompiler --> AbstractDecompiler
    
    class DecompilerViewComponent {
        -String name
        -JMenu menu
        -DecompilerComponentType type
        -Decompiler[] decompilers
        -JRadioButtonMenuItem java
        -JRadioButtonMenuItem bytecode
        -JCheckBoxMenuItem editable
        +addToGroup(ButtonGroup)
    }
    
    enum DecompilerComponentType {
        JAVA
        JAVA_NON_EDITABLE
        BYTECODE
        BYTECODE_NON_EDITABLE
        JAVA_AND_BYTECODE
        JAVA_AND_BYTECODE_NON_EDITABLE
    }
    
    DecompilerViewComponent --> DecompilerComponentType
    DecompilerViewComponent --> Decompiler
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:28-81](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java:35-123](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java:42-220]()

### Decompiler Framework

The `AbstractDecompiler` interface provides a common API for all decompilers, with methods for:
- Decompiling individual classes (`decompileClassNode`)
- Decompiling to ZIP files (`decompileToZip`)

The `Decompiler` enum lists all available decompilers and provides factory methods to obtain the appropriate implementation.

### Java Decompilers

Bytecode Viewer includes several Java decompilers:
- **Procyon**: A modern Java decompiler with good type inference
- **CFR**: A decompiler focused on handling modern Java features
- **FernFlower**: IntelliJ IDEA's decompiler
- **Krakatau**: A Python-based decompiler with advanced features
- **JD-GUI**: Based on the JD-GUI decompiler
- **JADX**: Android-focused decompiler, useful for APK analysis

### Bytecode Tools

For bytecode analysis, BCV provides:
- **Bytecode Disassembler**: Shows JVM bytecode instructions
- **Smali Disassembler**: Shows Dalvik bytecode in Smali format
- **ASM Disassembler**: Displays bytecode using ASM library
- **ASMifier Code Generator**: Generates ASM code to recreate classes
- **Javap Disassembler**: Uses Java's built-in javap tool

### Decompiler Selection System

The `DecompilerSelectionPane` class manages the UI for selecting decompilers, with components for:
- Selecting decompiler/disassembler type
- Toggling edit mode
- Managing decompiler-specific settings

## User Interface Components

The user interface is built around several key components arranged in a split-pane layout.

```mermaid
graph TD
    subgraph "MainViewerGUI"
        RootMenu["Root Menu Bar"]
        SplitPane2["Main Split Pane"]
        SplitPane1["Left Split Pane"]
    end
    
    subgraph "Left_Panels"
        ResPane["ResourceListPane"]
        SearchPane["SearchBoxPane"]
    end
    
    subgraph "Center_Area"
        WorkPane["Workspace"]
        Tabs["DraggableTabbedPane"]
        ClassView["ClassViewer"]
        FileView["FileViewer"]
    end
    
    subgraph "ClassViewer_Panels"
        BVPanel1["BytecodeViewPanel 1"]
        BVPanel2["BytecodeViewPanel 2"]
        BVPanel3["BytecodeViewPanel 3"]
        DecompPane1["DecompilerSelectionPane 1"]
        DecompPane2["DecompilerSelectionPane 2"]
        DecompPane3["DecompilerSelectionPane 3"]
    end
    
    MainViewerGUI --> RootMenu
    MainViewerGUI --> SplitPane2
    SplitPane2 --> SplitPane1
    SplitPane2 --> WorkPane
    SplitPane1 --> ResPane
    SplitPane1 --> SearchPane
    
    WorkPane --> Tabs
    Tabs --> ClassView
    Tabs --> FileView
    
    ClassView --> BVPanel1
    ClassView --> BVPanel2
    ClassView --> BVPanel3
    BVPanel1 --> DecompPane1
    BVPanel2 --> DecompPane2
    BVPanel3 --> DecompPane3
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:76-343]()

### MainViewerGUI

The `MainViewerGUI` class is the main application window, containing:
- Menu bar with file, view, settings, plugins menus
- Status bar for displaying application state
- Split panes organizing the workspace

```java
public final List<VisibleComponent> uiComponents = new ArrayList<>();
public final Workspace workPane = new Workspace();
public final ResourceListPane resourcePane = new ResourceListPane();
public final SearchBoxPane searchBoxPane = new SearchBoxPane();
public JSplitPane splitPane1;
public JSplitPane splitPane2;
```

### ResourceListPane

The `ResourceListPane` displays loaded resources in a tree structure, allowing:
- Navigation through package hierarchies
- Selection of classes and resources for viewing
- Context menu operations on resources

### SearchBoxPane

The `SearchBoxPane` provides search functionality across loaded resources:
- String searches
- Regex pattern matching
- Method call searches

### Workspace

The `Workspace` manages the tabbed interface for viewing resources, with:
- Multiple tabs for different resources
- Support for dragging tabs
- Tab history tracking

### ClassViewer

The `ClassViewer` displays decompiled Java classes with up to three side-by-side panels:
- Each panel can use a different decompiler
- Panels can be set to editable mode for making changes
- Synchronized scrolling between panels

## Plugin System

The plugin system enables extensibility through user-created plugins.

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
        -SearchableRSyntaxTextArea area
        -String pluginName
        -File savePath
        +runPlugin()
        +save()
        +setSourceFile(File)
    }
    
    Plugin <-- PluginManager : uses
    PluginWriter --> PluginManager : creates/loads
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346]()

### Plugin Manager

The `PluginManager` handles plugin loading and execution with support for:
- Loading plugins from files
- Running plugins directly
- Managing plugin output

### Plugin Writer

The `PluginWriter` provides an interface for creating and editing plugins:
- Syntax highlighting for plugin code
- Save/load functionality
- Direct execution for testing

```java
public PluginWriter(String content, String pluginName) {
    this.content = content;
    this.pluginName = pluginName;
    buildGUI();
}

public void runPlugin() {
    File tempFile = new File(TEMP_DIRECTORY + FS + "temp" + MiscUtils.randomString(32) + FS + pluginName);
    tempFile.getParentFile().mkdirs();
    try {
        updateUIFromDiskChanges(tempFile);
        PluginManager.runPlugin(tempFile);
    } catch (Exception e) {
        BytecodeViewer.handleException(e);
    }
}
```

### Plugin Types

BCV supports different types of plugins:
- **Java Plugins**: Full access to BCV API
- **JavaScript Plugins**: Scripting support for quick tasks
- **Built-in Plugins**: Pre-installed functionality like malicious code scanning, string replacement, etc.

## System Integration

The components above are integrated through the main `BytecodeViewer` class, which serves as the central coordinator.

```mermaid
sequenceDiagram
    participant User as "User"
    participant BCV as "BytecodeViewer"
    participant ResourceSystem as "Resource System"
    participant DecompSystem as "Decompilation System"
    participant UI as "UI Components"
    
    User->>BCV: Open File(s)
    BCV->>ResourceSystem: Import Resources
    ResourceSystem-->>BCV: Resources Loaded
    BCV->>UI: Update Resource List
    
    User->>UI: Select Resource
    UI->>BCV: Request Resource View
    BCV->>DecompSystem: Decompile Resource
    DecompSystem-->>BCV: Decompiled Code
    BCV->>UI: Display in Viewer
    
    User->>UI: Edit Code
    UI->>BCV: Compile Changes
    BCV->>ResourceSystem: Update Resource
    
    User->>UI: Export Resources
    UI->>BCV: Request Export
    BCV->>ResourceSystem: Export Resources
    ResourceSystem-->>User: Exported File
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:558-573](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-280]()

The system integration illustrates how user actions flow through BCV components:
1. User opens files, which are processed by the resource system
2. Resources are made available for selection in the UI
3. When selected, resources are decompiled and displayed
4. Edited code can be compiled back into the resource
5. Resources can be exported in various formats

Key integration points include:
- Resource container references held by BytecodeViewer
- UI components referencing the BytecodeViewer for access to resources
- Decompiler selections persisted through the Configuration system
- Global exception handling coordinated through BytecodeViewer

## Command-Line Integration

In addition to the GUI, BCV provides command-line functionality through the `BCVCommandLine` class, allowing operations like:
- Batch decompilation
- Headless mode processing
- Scripted analysis

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:47-507]()

This integration enables BCV to be used in automated workflows and server environments where a GUI is not available or desired.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java](src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java](src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java)

</details>



This page documents Bytecode Viewer's command-line interface (CLI), which allows users to perform decompilation and analysis tasks without using the graphical user interface. The CLI is useful for automated workflows, batch processing, or integration with other tools.

## Overview

Bytecode Viewer (BCV) provides a command-line interface that allows users to decompile Java bytecode files (.class), Java archives (.jar), Android application packages (.apk), and DEX files. The CLI supports various decompilers, target specification, and output options.

```mermaid
flowchart TD
    subgraph "CLI Processing Flow"
        A["Command-Line Arguments"] --> B{"Contains\nCommands?"}
        B -->|"Yes"| C["Parse Commands"]
        B -->|"No"| D["Start GUI Mode"]
        
        C --> E{"Command\nType?"}
        
        E -->|"Help/List"| F["Display Information"]
        E -->|"Clean"| G["Delete BCV Directory"]
        E -->|"English"| H["Force English Language"]
        E -->|"Decompile"| I["Execute Decompilation"]
        
        I --> J["Load Input File"]
        J --> K["Select Decompiler"]
        K --> L["Find Target Class(es)"]
        L --> M["Decompile"]
        M --> N["Write Output"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:94-207](), [README.md:48-59]()

## Command Line Options

Bytecode Viewer supports the following command-line options:

| Option | Description |
|--------|-------------|
| `-help` | Displays the help menu |
| `-clean` | Deletes the BCV directory |
| `-english` | Forces English language translations |
| `-list` | Displays the available decompilers |
| `-decompiler <decompiler>` | Selects the decompiler (procyon by default) |
| `-i <input file>` | Selects the input file (Jar, Class, APK, ZIP, DEX) |
| `-o <output file>` | Selects the output file (Java or Java-Bytecode) |
| `-t <target classname>` | Either fully qualified classname or "all" to decompile all as zip |
| `-nowait` | Doesn't wait for the user to read the CLI messages |

Sources: [README.md:48-59](), [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:54-62]()

## Integration with BCV Architecture

The CLI functionality integrates with the main BCV system through the `CommandLineInput` class, which acts as an interface between the command-line arguments and the core decompilation functionality:

```mermaid
classDiagram
    class BytecodeViewer {
        +openFiles(File[] files, boolean)
        +blindlySearchForClassNode(String)
        +handleException(Exception)
    }
    
    class CommandLineInput {
        +containsCommand(String[])
        +parseCommandLine(String[])
        +executeCommandLine(String[])
        -accept(ClassNode)
    }
    
    class Decompiler {
        <<enum>>
        PROCYON_DECOMPILER
        CFR_DECOMPILER
        FERNFLOWER_DECOMPILER
        KRAKATAU_DECOMPILER
        KRAKATAU_DISASSEMBLER
        JD_DECOMPILER
        JADX_DECOMPILER
        SMALI_DISASSEMBLER
        ASMIFIER_CODE_GEN
    }
    
    class AbstractDecompiler {
        <<interface>>
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    class Configuration {
        +language
        +canExit
    }
    
    class CLIAction {
        <<enum>>
        GUI
        CLI
        STOP
    }
    
    CommandLineInput --> BytecodeViewer
    CommandLineInput --> Decompiler
    CommandLineInput --> Configuration
    CommandLineInput --> CLIAction
    Decompiler --> AbstractDecompiler
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:46-508](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:28-81]()

## Basic Usage

To use Bytecode Viewer from the command line, you need to specify at minimum:
1. An input file (`-i`)
2. An output file (`-o`)
3. A target class or "all" (`-t`)

### Example Usage

```
java -jar bytecode-viewer.jar -decompiler fernflower -i input.jar -o Output.java -t com.example.MyClass
```

This command will:
1. Use the FernFlower decompiler
2. Process the input.jar file
3. Decompile the class com.example.MyClass
4. Save the decompiled source to Output.java

For batch decompilation, use "all" as the target:

```
java -jar bytecode-viewer.jar -decompiler procyon -i input.jar -o output_sources.zip -t all
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:209-478]()

## Supported Decompilers

The CLI supports all the decompilers available in the GUI version. You can specify which decompiler to use with the `-decompiler` option:

| Decompiler | Description |
|------------|-------------|
| `procyon` | Default Java decompiler with good handling of enum and switch statements |
| `cfr` | Java decompiler with strong type inference and lambda support |
| `fernflower` | IntelliJ's analytical Java decompiler |
| `krakatau` | Java decompiler with alternative approach to decompilation |
| `krakatau-bytecode` | Krakatau's bytecode disassembler |
| `jd-gui` | Classic Java decompiler from JD-GUI |
| `smali` | Disassembler for Android's dex format |
| `asmifier` | Generates Java code that uses ASM to produce the given class |
| `jadx` | Java decompiler with good support for Android DEX files |

You can see a list of all available decompilers by running:

```
java -jar bytecode-viewer.jar -list
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:102-113](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:28-81]()

## CLI Workflow

The following diagram illustrates the complete workflow when using the CLI from command parsing to decompilation:

```mermaid
sequenceDiagram
    participant User
    participant CommandLineInput
    participant BytecodeViewer
    participant Decompiler
    participant FileSystem
    
    User->>CommandLineInput: java -jar bytecode-viewer.jar [args]
    CommandLineInput->>CommandLineInput: containsCommand(args)
    CommandLineInput->>CommandLineInput: parseCommandLine(args)
    alt Has decompilation commands
        CommandLineInput->>BytecodeViewer: openFiles(inputFile)
        CommandLineInput->>CommandLineInput: executeCommandLine(args)
        alt target is "all"
            CommandLineInput->>FileSystem: Create temporary JAR
            CommandLineInput->>Decompiler: decompileToZip(tempJar, outputZip)
        else target is specific class
            CommandLineInput->>BytecodeViewer: blindlySearchForClassNode(target)
            CommandLineInput->>CommandLineInput: accept(classNode)
            CommandLineInput->>Decompiler: decompileClassNode(classNode, bytes)
            CommandLineInput->>FileSystem: Write output file
        end
    else Help/List command
        CommandLineInput->>User: Display information
    else Clean command
        CommandLineInput->>FileSystem: Delete BCV directory
    else No valid commands
        CommandLineInput->>BytecodeViewer: Start GUI
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:94-478]()

## Implementation Details

The CLI functionality is implemented in the `CommandLineInput` class, which uses Apache Commons CLI for parsing command-line arguments. The class has three main methods:

1. `containsCommand`: Checks if the arguments contain any recognized commands
2. `parseCommandLine`: Parses the command line and returns a `CLIAction` enum value (`GUI`, `CLI`, or `STOP`)
3. `executeCommandLine`: Executes the actual CLI operation based on the provided arguments

The decompilation process works by:
1. Opening the input file using `BytecodeViewer.openFiles()`
2. Finding the target class(es) with `BytecodeViewer.blindlySearchForClassNode()`
3. Decompiling with the selected decompiler using either `decompileClassNode()` for single classes or `decompileToZip()` for multiple classes
4. Writing the output to the specified file

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:46-508]()

## Limitations

While the CLI provides significant functionality, there are some limitations compared to the GUI version:

1. Not all decompilers fully support the "decompile all as zip" feature through the CLI
2. Some advanced features like plugin execution are not available via CLI
3. The CLI does not support interactive operations like real-time code editing

For advanced analysis tasks that require interactive features, consider using the full GUI version as described in [Main Components](#1.2).

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:347-349](), [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:375-376](), [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:402-403](), [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:429-430](), [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:456-457]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page explains the fundamental architecture and design patterns of Bytecode Viewer (BCV). It covers the high-level system organization, component relationships, and how the various subsystems work together. For details about specific components like the BytecodeViewer class, see [BytecodeViewer Class](#2.1), and for details about resource handling, see [Resource Handling](#2.2).

## System Overview

Bytecode Viewer is built on a modular architecture that separates functionality into distinct subsystems. The core of the system orchestrates these subsystems to provide a cohesive experience for analyzing and modifying Java and Android applications.

```mermaid
graph TD
    subgraph "Core"
        BCV["BytecodeViewer"] --> Configuration
        BCV --> ResourceMgmt["Resource Management"]
        BCV --> SecurityMan
        BCV --> TaskManager
    end
    
    subgraph "Resource Processing"
        ResourceMgmt --> ResourceContainer
        ResourceContainer --> Importers["Resource Importers"]
        ResourceContainer --> Exporters["Resource Exporters"]
        
        Importers --> ClassImporter
        Importers --> JarImporter
        Importers --> APKImporter
        Importers --> DEXImporter
    end
    
    subgraph "Decompilation"
        BCV --> DecompilerFramework["Decompiler Framework"]
        DecompilerFramework --> AbstractDecompiler
        AbstractDecompiler --> ProcyonDecompiler
        AbstractDecompiler --> CFRDecompiler
        AbstractDecompiler --> FernFlowerDecompiler
        AbstractDecompiler --> KrakatauDecompiler
        AbstractDecompiler --> JDDecompiler
        AbstractDecompiler --> JADXDecompiler
        AbstractDecompiler --> BytecodeDisassembler
        AbstractDecompiler --> SmaliDisassembler
    end
    
    subgraph "UI Architecture"
        BCV --> MainViewerGUI
        MainViewerGUI --> ResourceListPane
        MainViewerGUI --> SearchBoxPane
        MainViewerGUI --> Workspace
        Workspace --> ClassViewer
        Workspace --> FileViewer
        ClassViewer --> BytecodeViewPanel
    end
    
    subgraph "Plugin System"
        BCV --> PluginManager
        PluginManager --> PluginWriter
        PluginManager --> PluginConsole
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:60-123]()

## Core Components

At the heart of Bytecode Viewer is the `BytecodeViewer` class, which serves as the entry point and central orchestrator for the application. This core component coordinates the initialization, operation, and communication between all subsystems.

### Primary Core Components

| Component | Description | Key Responsibilities |
|-----------|-------------|---------------------|
| `BytecodeViewer` | Main orchestrator class | Application entry point, resource management, system coordination |
| `Configuration` | System-wide settings | Store and manage application settings |
| `SecurityMan` | Security manager | Sandbox potentially malicious code execution |
| `TaskManager` | Background task handler | Manage asynchronous tasks and operations |

### Initialization and Boot Process

Bytecode Viewer follows a structured boot sequence when started:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant Boot as "boot()"
    participant Viewer as "MainViewerGUI"
    participant Resources as "ResourceManagement"
    
    User->>Main: Start application
    Main->>Main: Set security manager
    Main->>Main: Initialize CLI
    Main->>Main: Preload settings
    Main->>Main: Set LAF theme
    
    alt GUI Mode
        Main->>Viewer: Create GUI
        Main->>Main: Load settings
        Main->>Boot: Call boot()
        Boot->>Boot: Clean temp folder
        Boot->>Boot: Add shutdown hooks
        Boot->>Boot: Start task manager
        Boot->>Viewer: Setup viewer
        Boot->>Viewer: Set visible
        Boot->>Resources: Open files from args
    else CLI Mode
        Main->>Main: Process CLI commands
    end
```

The main initialization sequence in `BytecodeViewer.java` handles:
1. Setting up the security manager to sandbox code execution
2. Processing command-line arguments
3. Loading configuration settings
4. Creating the UI components (in GUI mode)
5. Setting up shutdown hooks
6. Starting the background task manager
7. Opening any files specified on the command line

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:164-240](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:245-291]()

## Resource Management System

The resource management system handles loading, processing, and maintaining all file resources within the application. This system is responsible for importing various file formats (JAR, APK, DEX, etc.), extracting classes, and making them available for analysis.

### Resource Container Architecture

```mermaid
classDiagram
    class ResourceContainer {
        +String name
        +Map~String, byte[]~ resourceFiles
        +Map~String, ClassNode~ resourceClasses
        +File APKToolContents
        +getClassNode(String name)
        +updateClassNodeBytes()
    }
    
    class BytecodeViewer {
        +Map~String, ResourceContainer~ resourceContainers
        +addResourceContainer(ResourceContainer)
        +getFileContainer(String)
        +getResourceContainers()
    }
    
    class ImportResource {
        +run()
        +openFiles(File[])
    }
    
    BytecodeViewer "1" --> "*" ResourceContainer: manages
    ImportResource --> BytecodeViewer: adds to
    ImportResource --> ResourceContainer: creates
```

Resource containers serve as holders for loaded resources, organizing them by their source file. Each container maintains:
- Reference to the original file
- Map of class names to their ASM ClassNode representations
- Map of resource file names to their raw byte content
- References to any APKTool-processed contents (for APK files)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:134-137](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:316-331]()

### Resource Processing Pipeline

The processing of resources follows a pipeline pattern:

```mermaid
flowchart LR
    Input["Input File"] --> ImportResource
    ImportResource --> ResourceContainerImporter
    
    ResourceContainerImporter --> |JAR/ZIP| JarUtils
    ResourceContainerImporter --> |APK| APKTool
    ResourceContainerImporter --> |DEX| Dex2Jar/Enjarify
    
    JarUtils --> ResourceContainer
    APKTool --> ResourceContainer
    Dex2Jar/Enjarify --> ResourceContainer
    
    ResourceContainer --> ResourceListPane
    ResourceListPane --> |".class"| ClassViewer
    ResourceListPane --> |Other| FileViewer
```

When a file is imported:
1. The `ImportResource` thread processes the file(s)
2. Based on file type, appropriate importers are used
3. For JAR/ZIP files, direct extraction occurs
4. For APK files, APKTool processes the Android resources
5. For DEX files, conversion to JAR happens via Dex2Jar or Enjarify
6. All imported resources are stored in a ResourceContainer
7. The UI is updated to display the new resources

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:557-573](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java]()

## Decompiler Framework

Bytecode Viewer incorporates multiple decompilers through a unified abstraction layer, allowing users to view decompiled code using their preferred decompiler or compare outputs from different decompilers.

### Decompiler Architecture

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
        +getDecompiler() AbstractDecompiler
    }
    
    AbstractDecompiler <|-- ProcyonDecompiler
    AbstractDecompiler <|-- CFRDecompiler
    AbstractDecompiler <|-- FernFlowerDecompiler
    AbstractDecompiler <|-- BytecodeDisassembler
    AbstractDecompiler <|-- SmaliDisassembler
    AbstractDecompiler <|-- KrakatauDecompiler
    AbstractDecompiler <|-- JDDecompiler
    AbstractDecompiler <|-- JADXDecompiler
    
    Decompiler --> AbstractDecompiler: creates
```

The decompiler system uses the Strategy pattern:
1. `AbstractDecompiler` defines the interface for all decompilers
2. Each concrete decompiler implements the decompilation logic
3. The `Decompiler` enum serves as a factory for creating decompiler instances
4. UI components request decompilation through this abstraction

This architecture enables easy extension with new decompilers while maintaining a consistent interface for UI components to interact with any decompiler.

### Decompilation Process

The decompilation process typically follows these steps:

```mermaid
sequenceDiagram
    participant BVP as "BytecodeViewPanel"
    participant Decompiler
    participant Concrete as "Concrete Decompiler"
    participant ExternalRes as "ExternalResources"
    
    BVP->>Decompiler: getDecompiler()
    Decompiler->>Concrete: create
    BVP->>Concrete: decompileClassNode(ClassNode, byte[])
    
    alt External Decompiler
        Concrete->>ExternalRes: getJavaCommand()/getPython2Command()
        ExternalRes-->>Concrete: command
        Concrete->>Concrete: Execute external process
    else Internal Decompiler
        Concrete->>Concrete: Direct decompilation
    end
    
    Concrete-->>BVP: Decompiled source code
    BVP->>BVP: Display in text area
```

The system supports both:
- Java-based decompilers that run in-process (Procyon, CFR, etc.)
- External decompilers that run as separate processes (Krakatau)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/]()

## Plugin System

Bytecode Viewer includes a flexible plugin system that allows users to extend functionality for analyzing and modifying Java bytecode.

### Plugin Architecture

```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +execute(List~ClassNode~)
    }
    
    class PluginManager {
        +runPlugin(File)
        +runPlugin(Plugin)
        +addExceptionUI(ExceptionUI)
        +addConsole(PluginConsole)
    }
    
    class PluginWriter {
        -SearchableRSyntaxTextArea area
        -File savePath
        +save()
        +runPlugin()
    }
    
    class PluginConsole {
        +appendText(String)
        +getTextArea()
    }
    
    class ConcretePlugin {
        +execute(List~ClassNode~)
    }
    
    Plugin <|.. ConcretePlugin
    PluginManager --> Plugin: executes
    PluginWriter --> PluginManager: creates plugins
    PluginManager --> PluginConsole: outputs to
```

The plugin system uses a simple but effective pattern:
1. All plugins implement the `Plugin` interface with a single `execute` method
2. The `PluginManager` handles loading and running plugins
3. `PluginWriter` provides an editor for creating and modifying plugins
4. `PluginConsole` displays output and errors from plugin execution

This architecture allows plugins to be written in Java or JavaScript, and either loaded at runtime or written directly in the application.

### Plugin Execution Flow

```mermaid
flowchart TD
    Start["Start Plugin"] --> LoadPlugin["Load Plugin"]
    LoadPlugin --> ValidatePlugin["Validate Plugin"]
    
    ValidatePlugin --> |"Valid"| PrepareExecution["Prepare Execution Environment"]
    ValidatePlugin --> |"Invalid"| ShowError["Show Error"]
    
    PrepareExecution --> CollectResources["Collect ClassNodes"]
    CollectResources --> ExecutePlugin["Execute Plugin"]
    
    ExecutePlugin --> |"Success"| UpdateUI["Update UI if needed"]
    ExecutePlugin --> |"Error"| HandleException["Handle Exception"]
    
    UpdateUI --> End["End"]
    HandleException --> End
    ShowError --> End
```

Plugins have access to:
- All loaded class files via ASM ClassNode objects
- Ability to modify bytecode
- Utilities for analysis and transformation
- Console output for displaying results

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/]()

## User Interface Architecture

The BCV user interface follows a multi-pane layout that organizes functionality into distinct areas.

### UI Component Structure

```mermaid
classDiagram
    class MainViewerGUI {
        +List~VisibleComponent~ uiComponents
        +Workspace workPane
        +ResourceListPane resourcePane
        +SearchBoxPane searchBoxPane
        +JSplitPane splitPane1
        +JSplitPane splitPane2
    }
    
    class Workspace {
        +JTabbedPane tabs
        +getActiveResource()
        +getLastActiveClass()
    }
    
    class ResourceListPane {
        +JTree tree
        +addResourceContainer(ResourceContainer)
    }
    
    class ClassViewer {
        +BytecodeViewPanel bytecodeViewPanel1
        +BytecodeViewPanel bytecodeViewPanel2
        +BytecodeViewPanel bytecodeViewPanel3
    }
    
    class BytecodeViewPanel {
        +DecompilerSelectionPane pane
        +SearchableRSyntaxTextArea textArea
        +refresh()
        +compile()
    }
    
    MainViewerGUI --> Workspace: contains
    MainViewerGUI --> ResourceListPane: contains
    MainViewerGUI --> SearchBoxPane: contains
    Workspace --> ClassViewer: displays
    ClassViewer --> BytecodeViewPanel: contains
```

The main UI components are organized as:
1. Main window (`MainViewerGUI`) containing split panes
2. Left side containing:
   - `ResourceListPane` for navigating loaded resources
   - `SearchBoxPane` for searching across resources
3. Right side containing:
   - `Workspace` with tabs for open resources
   - Each resource tab can show up to three decompilation views

This UI architecture allows users to:
- Browse the structure of loaded resources
- Search across all resources
- View multiple resources simultaneously
- Compare decompilations from different decompilers

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:76-343]()

### Component Initialization and Relationships

The UI components are initialized through a structured process that establishes their relationships:

```mermaid
flowchart TD
    Init["MainViewerGUI constructor"] --> BuildMenuBar["Build Menu Bar"]
    BuildMenuBar --> BuildFileMenu["Build File Menu"]
    BuildFileMenu --> BuildViewMenu["Build View Menu"]
    BuildViewMenu --> BuildSettingsMenu["Build Settings Menu"]
    BuildSettingsMenu --> BuildPluginMenu["Build Plugin Menu"]
    BuildPluginMenu --> BuildObfuscateMenu["Build Obfuscate Menu"]
    
    BuildObfuscateMenu --> CreateSplitPanes["Create Split Panes"]
    CreateSplitPanes --> RegisterComponents["Register UI Components"]
    RegisterComponents --> SetDefaultViews["Set Default Views"]
```

The main window layout uses JSplitPane components to organize:
- A vertical split between ResourceListPane and SearchBoxPane
- A horizontal split between the left pane (resources/search) and right pane (workspace)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:294-343]()

## Export and Save System

Bytecode Viewer provides multiple ways to export and save resources after they've been loaded, viewed, or modified.

### Export Options

| Export Type | Purpose | Implementation |
|-------------|---------|----------------|
| Zip/Jar | Save all resources as a JAR/ZIP file | `ZipExport` |
| Runnable JAR | Create an executable JAR with specified main class | `RunnableJarExporter` |
| DEX | Export as Android DEX file | `DexExport` |
| APK | Rebuild as Android APK | `APKExport` |
| Decompiled Source | Export decompiled source code | `ResourceDecompiling` |

### Export Process Flow

```mermaid
flowchart TD
    Start["Export Request"] --> CheckResources["Check Loaded Resources"]
    CheckResources --> |"No Resources"| ShowError["Show Error Message"]
    CheckResources --> |"Has Resources"| AutoCompile["Auto-Compile if needed"]
    
    AutoCompile --> PromptSaveLocation["Prompt for Save Location"]
    PromptSaveLocation --> |"Cancelled"| End["End"]
    PromptSaveLocation --> |"Location Selected"| ProcessExport["Process Export"]
    
    ProcessExport --> |"Zip/Jar"| SaveAsJar["JarUtils.saveAsJar()"]
    ProcessExport --> |"Runnable JAR"| ExportJar["ExportJar Dialog"]
    ProcessExport --> |"DEX"| Dex2JarProcess["Process with Dex2Jar"]
    ProcessExport --> |"APK"| APKToolProcess["Process with APKTool"]
    ProcessExport --> |"Decompiled Source"| Decompile["Decompile with selected decompiler"]
    
    SaveAsJar --> UpdateUI["Update UI Status"]
    ExportJar --> UpdateUI
    Dex2JarProcess --> UpdateUI
    APKToolProcess --> UpdateUI
    Decompile --> UpdateUI
    
    UpdateUI --> End
    ShowError --> End
```

All export operations follow a similar pattern:
1. Verify resources are loaded
2. Auto-compile if needed
3. Prompt for save location
4. Process the export using appropriate tools
5. Update UI status during and after export

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:37-94](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-280]()

## Global Hotkey System

Bytecode Viewer implements a global hotkey system that provides keyboard shortcuts for common operations throughout the application.

```mermaid
flowchart TD
    KeyEvent["Key Event"] --> CheckTimestamp["Check Last Execution Time"]
    CheckTimestamp --> |"Too Recent"| Ignore["Ignore Event"]
    CheckTimestamp --> |"Sufficient Time Passed"| CheckHotkey["Check Which Hotkey"]
    
    CheckHotkey --> |"Ctrl+O"| OpenFile["Open File"]
    CheckHotkey --> |"Ctrl+N"| NewWorkspace["New Workspace"]
    CheckHotkey --> |"Ctrl+T"| Compile["Compile"]
    CheckHotkey --> |"Ctrl+R"| RunCode["Run Code"]
    CheckHotkey --> |"Ctrl+S"| ExportResources["Export Resources"]
    CheckHotkey --> |"Ctrl+W"| CloseTab["Close Active Tab"]
    CheckHotkey --> |"Ctrl+L"| OpenRecent["Open Recent File"]
    
    OpenFile --> UpdateStatus["Update UI Status"]
    NewWorkspace --> UpdateStatus
    Compile --> UpdateStatus
    RunCode --> UpdateStatus
    ExportResources --> UpdateStatus
    CloseTab --> UpdateStatus
    OpenRecent --> UpdateStatus
```

The hotkey system is implemented in the `GlobalHotKeys` class, which intercepts key events from the Swing UI. Key combinations trigger various actions like:
- Opening files (Ctrl+O)
- Creating a new workspace (Ctrl+N)
- Compiling code (Ctrl+T)
- Running code (Ctrl+R)
- Exporting resources (Ctrl+S)
- Closing tabs (Ctrl+W)
- Opening recent files (Ctrl+L)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:38-183]()

## Threading and Task Management

Bytecode Viewer uses a task management system to handle background operations without freezing the UI.

```mermaid
classDiagram
    class TaskManager {
        +start()
        +runTask(Runnable)
        +delayLoop(int, Consumer)
    }
    
    class BytecodeViewer {
        +getTaskManager()
        +updateBusyStatus(boolean)
        +clearBusyStatus()
    }
    
    class ImportResource {
        +run()
    }
    
    BytecodeViewer --> TaskManager: uses
    ImportResource --> TaskManager: scheduled on
```

Many operations in BCV run in separate threads:
- Loading resources via `ImportResource` thread
- Compilation via dedicated threads
- Export operations
- Plugin execution
- Decompilation processes

The task manager coordinates these background operations while the UI remains responsive. Status updates are provided to the user through the `updateBusyStatus` method.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:153-157](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:642-653]()

## Error Handling and Debugging

BCV implements a centralized error handling system to capture, report, and manage exceptions throughout the application.

```mermaid
flowchart TD
    Exception["Exception Occurs"] --> HandleException["BytecodeViewer.handleException()"]
    HandleException --> IsCLI{"Is CLI Mode?"}
    
    IsCLI --> |"Yes"| PrintStackTrace["Print Stack Trace"]
    IsCLI --> |"No"| CreateExceptionUI["Create ExceptionUI"]
    
    CreateExceptionUI --> ShowDialog["Show Exception Dialog"]
    ShowDialog --> OptionsToUser["Options to user:\n- Report bug\n- Copy details\n- View details"]
```

The error handling system:
1. Centralizes exception handling through `BytecodeViewer.handleException()`
2. Provides different handling for CLI vs. GUI modes
3. In GUI mode, creates a user-friendly ExceptionUI dialog
4. Allows users to report bugs, copy details, or view exception details

This system ensures that exceptions don't crash the application and provides useful information for debugging and reporting issues.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:686-700]()

---

# Page: BytecodeViewer Class

# BytecodeViewer Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Overview

The `BytecodeViewer` class is the central orchestration component of the Bytecode Viewer application. It serves as the primary entry point and controller for the entire application, connecting all major subsystems together. This class manages the application lifecycle, handles resources, coordinates the GUI, and provides core utility methods used throughout the application.

For information about the user interface implementation, see [User Interface](#3). For details about specific decompilers, see [Decompilation System](#4).

## Class Structure and Responsibilities

The `BytecodeViewer` class is designed as a central hub with static methods and fields that provide global access to core functionality. It acts as an orchestrator rather than implementing specific functionality itself.

```mermaid
classDiagram
    class BytecodeViewer {
        +static MainViewerGUI viewer
        +static Map~String, ResourceContainer~ resourceContainers
        +static List~Process~ createdProcesses
        +static SecurityMan sm
        +static Refactorer refactorer
        +static Gson gson
        +static BCVCommandLine CLI
        +static main(String[] args)
        +static boot()
        +static addResourceContainer(ResourceContainer)
        +static openFiles(File[], boolean)
        +static hasResources()
        +static getResourceContainers()
        +static compile(boolean, boolean)
        +static startPlugin(File)
        +static getTaskManager()
        +static showMessage(String)
        +static handleException(Throwable)
        +static refreshAllTabs()
        +static resetWorkspace(boolean)
        +static cleanup()
    }
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:125-840]()

## Application Lifecycle

The `BytecodeViewer` class manages the entire application lifecycle, from startup to shutdown.

### Initialization Process

When the application starts, the main method performs the following sequence:

1. Set security manager to control execution
2. Initialize command-line interface
3. Load settings
4. Set UI look and feel
5. Launch the appropriate bootloader (fat jar or standard)
6. Start background threads (version checker, cleanup, etc.)
7. Display the GUI

```mermaid
flowchart TD
    Start["Application Start"]
    Main["main() method"]
    Security["Set Security Manager"]
    CLI["Initialize CLI"]
    Settings["Load Settings"]
    LaF["Setup Look and Feel"]
    Boot["Boot Process"]
    Background["Start Background Threads"]
    GUI["Display GUI"]
    OpenFiles["Open Files from Arguments"]
    
    Start --> Main
    Main --> Security
    Security --> CLI
    CLI --> Settings
    Settings --> LaF
    LaF --> Boot
    Boot --> Background
    Background --> GUI
    GUI --> OpenFiles
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:164-240]()

### Shutdown Handling

The application registers a shutdown hook to handle cleanup when the program exits:

1. Destroy all created processes
2. Save settings
3. Clean up temporary files

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:251-258]()

## Resource Management

One of the primary responsibilities of the `BytecodeViewer` class is managing resources (JAR files, class files, etc.).

### Resource Container Handling

```mermaid
flowchart TD
    AddResource["addResourceContainer()"]
    ResourceMap["resourceContainers Map"]
    UIUpdate["Update ResourceListPane"]
    OpenFiles["openFiles()"]
    ImportThread["ImportResource Thread"]
    Refresh["Refresh UI"]
    
    AddResource --> ResourceMap
    ResourceMap --> UIUpdate
    OpenFiles --> ImportThread
    ImportThread --> AddResource
    AddResource --> Refresh
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:316-331](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:558-573]()

### Key Resource Methods

The `BytecodeViewer` class provides several methods to interact with loaded resources:

| Method | Purpose |
|--------|---------|
| `addResourceContainer()` | Adds a resource container to BCV's list |
| `openFiles()` | Opens files and optionally adds them to recent files |
| `hasResources()` | Checks if any resources are loaded |
| `getResourceContainers()` | Returns all loaded resource containers |
| `getFileContainer()` | Gets a specific resource container by name |
| `getActiveResource()` | Gets the currently active resource being viewed |
| `getCurrentlyOpenedClassNode()` | Gets the currently opened ClassNode |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:316-433]()

## GUI Integration

The `BytecodeViewer` class maintains a reference to the main GUI and provides methods to interact with it.

### UI Update Methods

```mermaid
flowchart LR
    BCV["BytecodeViewer"]
    GUI["MainViewerGUI"]
    
    BCV -->|"viewer reference"| GUI
    BCV -->|"showMessage()"| GUI
    BCV -->|"updateBusyStatus()"| GUI
    BCV -->|"refreshAllTabs()"| GUI
    BCV -->|"resetWorkspace()"| GUI
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:618-630](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:642-653]()

### Workspace Management

The class provides methods to manipulate the workspace:

- `resetWorkspace()` - Clears all loaded resources and resets the UI
- `refreshAllTabs()` - Refreshes the content of all open tabs
- `refreshAllTabTitles()` - Updates the titles of all tabs

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:726-773]()

## Compilation and Execution

### Compilation Process

The `BytecodeViewer` class manages code compilation through the `compile()` method, which:

1. Iterates through all open class viewers
2. Attempts to compile all editable panes
3. Reports success or failure

```mermaid
flowchart TD
    Compile["compile(boolean message, boolean successAlert)"]
    SetBusy["updateBusyStatus(true)"]
    GetViewers["Get all loaded viewers"]
    CompileLoop["For each ClassViewer"]
    CompilePanel1["Compile bytecodeViewPanel1"]
    CompilePanel2["Compile bytecodeViewPanel2"]
    CompilePanel3["Compile bytecodeViewPanel3"]
    ShowMessage["Show success/failure message"]
    ClearBusy["updateBusyStatus(false)"]
    
    Compile --> SetBusy
    SetBusy --> GetViewers
    GetViewers --> CompileLoop
    CompileLoop --> CompilePanel1
    CompilePanel1 --> CompilePanel2
    CompilePanel2 --> CompilePanel3
    CompilePanel3 --> ShowMessage
    ShowMessage --> ClearBusy
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:507-550]()

### Auto-Compilation

The class provides an `autoCompileSuccessful()` method that's called during various operations (like refresh) to ensure all editable panes are compiled automatically if the auto-compile setting is enabled.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:486-499]()

## Plugin System

The `BytecodeViewer` class includes methods for plugin management:

### Starting Plugins

The `startPlugin()` method:
1. Verifies the plugin file exists
2. Creates a PluginWriter instance for the plugin
3. Adds the plugin to recent plugins list

```mermaid
flowchart TD
    StartPlugin["startPlugin(File file)"]
    CheckExists["Check if file exists"]
    FileExists{"File exists?"}
    ShowError["Show error message"]
    RemoveRecent["Remove from recent plugins"]
    CreateWriter["Create PluginWriter"]
    ShowWriter["Show plugin writer UI"]
    AddRecent["Add to recent plugins"]
    
    StartPlugin --> CheckExists
    CheckExists --> FileExists
    FileExists -->|No| ShowError
    ShowError --> RemoveRecent
    FileExists -->|Yes| CreateWriter
    CreateWriter --> ShowWriter
    ShowWriter --> AddRecent
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:68-150]()

## Error Handling

The `BytecodeViewer` class provides centralized error handling through the `handleException()` method, which displays a bug reporting window for user feedback.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:686-700]()

## File Operations

### Export Functionality

The class provides integration with various export options:

```mermaid
flowchart TD
    BCV["BytecodeViewer"]
    ZipExport["ZipExport"]
    DexExport["DexExport"]
    APKExport["APKExport"]
    RunnableJar["RunnableJarExporter"]
    Decompile["ResourceDecompiling"]
    
    BCV -->|"export as zip"| ZipExport
    BCV -->|"export as dex"| DexExport
    BCV -->|"export as apk"| APKExport
    BCV -->|"export as runnable jar"| RunnableJar
    BCV -->|"decompile and save"| Decompile
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:37-94](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-279]()

### Temporary File Management

The class includes methods for cleaning up temporary files:

- `cleanup()` - Deletes temporary directory contents
- `cleanupAsync()` - Asynchronous version of cleanup()

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:778-801]()

## Global Access Point

The `BytecodeViewer` class serves as a central access point for various application components:

```mermaid
componentDiagram
    component "BytecodeViewer" as BCV
    component "MainViewerGUI" as GUI
    component "ResourceContainers" as RC
    component "TaskManager" as TM
    component "SecurityManager" as SM
    component "PluginSystem" as PS
    component "Refactorer" as RF
    component "CLI" as CLI
    
    BCV -- GUI
    BCV -- RC
    BCV -- TM
    BCV -- SM
    BCV -- PS
    BCV -- RF
    BCV -- CLI
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:132-150]()

## System Integration

### Hotkey Handling

The `BytecodeViewer` class is integrated with the global hotkey system, which routes commands through it:

```mermaid
flowchart TD
    KeyboardEvent["KeyEvent"]
    HotkeyHandler["GlobalHotKeys.keyPressed()"]
    CheckCombo["Check key combination"]
    OpenFiles["BytecodeViewer.openFiles()"]
    ResetWorkspace["BytecodeViewer.resetWorkspace()"]
    Compile["BytecodeViewer.compile()"]
    RunOptions["Show RunOptions dialog"]
    ExportResource["Export resource"]
    CloseTab["Close active tab"]
    OpenRecent["Open recent file"]
    
    KeyboardEvent --> HotkeyHandler
    HotkeyHandler --> CheckCombo
    CheckCombo -->|"CTRL+O"| OpenFiles
    CheckCombo -->|"CTRL+N"| ResetWorkspace
    CheckCombo -->|"CTRL+T"| Compile
    CheckCombo -->|"CTRL+R"| RunOptions
    CheckCombo -->|"CTRL+S"| ExportResource
    CheckCombo -->|"CTRL+W"| CloseTab
    CheckCombo -->|"CTRL+L"| OpenRecent
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:38-183]()

## Conclusion

The `BytecodeViewer` class is the central hub of the Bytecode Viewer application, providing coordination between all major subsystems. It manages resources, handles user interactions, provides utility methods, and ensures proper application lifecycle management. Its static nature allows it to be accessed from anywhere in the application, making it a true singleton controller for the entire system.

---

# Page: Resource Handling

# Resource Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/main/java/the/bytecode/club/bytecodeviewer/Constants.java](src/main/java/the/bytecode/club/bytecodeviewer/Constants.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/SmaliAssembler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/SmaliAssembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/AboutWindow.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/AboutWindow.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JMenuItemIcon.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JMenuItemIcon.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/WaitBusyIcon.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/WaitBusyIcon.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListIconRenderer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListIconRenderer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginTemplate.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginTemplate.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/IconResources.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/IconResources.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/Resource.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/Resource.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceType.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceType.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java](src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/MiscUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/MiscUtils.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java](src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SyntaxLanguage.java](src/main/java/the/bytecode/club/bytecodeviewer/util/SyntaxLanguage.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Dex2Jar.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Dex2Jar.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java)

</details>



## Purpose and Scope

This document explains how Bytecode Viewer (BCV) loads, processes, and manages different resource types including class files, JAR archives, APK files, DEX files, and other resource types. It covers the architecture of resource handling systems, the import process flow from files to in-memory representation, and the conversion mechanisms for different file formats.

For information about how security is applied to resource handling, see [Security System](#2.3).

## Resource Handling Architecture

Bytecode Viewer's resource handling system is built to support a variety of file formats used in Java and Android development. It uses a modular architecture with specialized importers for different file types that all populate a common resource container format.

### Resource Handling Flow Diagram

```mermaid
graph TD
    User(["User"])
    User -->|"Load File"| ImportResource["ImportResource"]

    subgraph "Resource Import System"
        ImportResource -->|"Detect file type"| Import["Import Detection"]
        Import --> Importers
        
        subgraph "Importers"
            Importers --> ClassImporter["ClassResourceImporter"]
            Importers --> JarImporter["ZipResourceImporter (JAR)"]
            Importers --> ZipImporter["ZipResourceImporter (ZIP)"]
            Importers --> APKImporter["APKResourceImporter"]
            Importers --> DEXImporter["DEXResourceImporter"]
            Importers --> DirectoryImporter["DirectoryResourceImporter"]
            Importers --> FileImporter["FileResourceImporter"]
        end
        
        ClassImporter --> ResourceContainerImporter
        JarImporter --> ResourceContainerImporter
        ZipImporter --> ResourceContainerImporter
        APKImporter --> APKProcessing["APK Processing"]
        DEXImporter --> DEXProcessing["DEX Processing"]
        DirectoryImporter --> DirectScan["Directory Scanning"]
        FileImporter --> ResourceContainerImporter
        
        APKProcessing -->|"Resource decoding"| APKTool
        APKProcessing --> Apk2Jar
        DEXProcessing --> Apk2Jar
        
        subgraph "Resource Converters"
            Apk2Jar -->|"Selected via UI"| Dex2Jar["Dex2Jar Converter"]
            Apk2Jar -->|"Selected via UI"| Enjarify["Enjarify Converter"]
        end
        
        Dex2Jar --> ResourceContainerImporter
        Enjarify --> ResourceContainerImporter
        APKTool --> ResourceContainerImporter
        DirectScan --> ResourceContainerImporter
    end
    
    ResourceContainerImporter["ResourceContainerImporter"] --> ResourceContainer["ResourceContainer"]
    ResourceContainer --> BytecodeViewer["BytecodeViewer.resourceContainers"]
    BytecodeViewer -->|"Display in UI"| ResourceListPane["ResourceListPane"]
```

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java:30-95]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java:41-247]()
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java:1-96]()

## Resource Container Structure

The `ResourceContainer` is the core class for storing all imported resources. It maintains separate collections for different types of resources:

```mermaid
classDiagram
    class ResourceContainer {
        -File file
        -String name
        -File APKToolContents
        +Map~String, ClassNode~ resourceClasses
        +Map~String, byte[]~ resourceClassBytes
        +Map~String, byte[]~ resourceFiles
        +copy(ResourceContainer)
        +getClassNode(String name)
        +getFileContents(String name)
    }
    
    class Resource {
        -String name
        -String workingName
        -ResourceContainer container
        +byte[] getResourceBytes()
        +ClassNode getResourceClassNode()
    }
    
    Resource --> ResourceContainer
```

The `ResourceContainer` stores:
- `resourceClasses`: A map of class names to their corresponding ASM `ClassNode` objects
- `resourceClassBytes`: A map of class file names to their raw bytecode as byte arrays
- `resourceFiles`: A map of resource file names to their contents as byte arrays
- `APKToolContents`: A reference to the decoded APK resources folder (when applicable)

The container provides methods to access both class nodes and file contents, abstracting the details of how these resources were imported.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/Resource.java:32-70]()

## Resource Types and Classification

BCV classifies resources by their file extensions using the `ResourceType` enum:

| Resource Type | Extensions | Icon |
|---------------|-----------|------|
| CLASS_FILE | class | classIcon |
| JAVA_ARCHIVE | jar, war, ear | jarIcon |
| ZIP_ARCHIVE | zip | zipIcon |
| ANDROID_ARCHIVE | apk, wapk, dex, xapk | androidIcon |
| IMAGE_FILE | png, jpg, jpeg, bmp, gif, etc. | imageIcon |
| CONFIG_TEXT_FILE | properties, xml, yml, etc. | configIcon |
| JAVA_FILE | java | javaIcon |
| TEXT_FILE | txt, md, log, html, css | textIcon |

This classification is used to determine the appropriate importer and to display the correct icon in the UI.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceType.java:30-90]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/IconResources.java:41-121]()
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListIconRenderer.java:37-150]()

## Resource Import Process

### Import Flow

The resource import process begins when a user selects a file to open:

```mermaid
flowchart TD
    Start([Start]) --> ImportResource["ImportResource.run()"]
    ImportResource -->|"For each file"| FileExists{"File exists?"}
    FileExists -->|"No"| ShowError["Show error & remove from recent files"]
    FileExists -->|"Yes"| IsDirectory{"Is directory?"}
    
    IsDirectory -->|"Yes"| DirectoryImporter["Import.DIRECTORY.getImporter().open()"]
    IsDirectory -->|"No"| ImportKnownFile["importKnownFile() - check extension"]
    
    ImportKnownFile -->|"Extension recognized"| SpecificImporter["Use appropriate importer"]
    ImportKnownFile -->|"Extension unknown"| DefaultImporter["Import.FILE.getImporter().open()"]
    
    SpecificImporter --> CreateContainer["Create ResourceContainer"]
    DefaultImporter --> CreateContainer
    DirectoryImporter --> CreateContainer
    
    CreateContainer --> PopulateContainer["Populate container with resources"]
    PopulateContainer --> AddToViewer["BytecodeViewer.addResourceContainer()"]
    AddToViewer --> End([End])
    
    ShowError --> End
```

This process dynamically selects the appropriate importer based on file extension and type detection.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java:30-95]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java:43-109]()

### Resource Import Types

BCV supports various import types through specialized importers:

| Importer | File Types | Description |
|----------|------------|-------------|
| ClassResourceImporter | .class | Imports individual class files |
| ZipResourceImporter | .jar, .zip | Imports JAR and ZIP archives |
| APKResourceImporter | .apk | Imports Android APK packages |
| DEXResourceImporter | .dex | Imports Android DEX files |
| XAPKResourceImporter | .xapk | Imports compressed APK files |
| DirectoryResourceImporter | directories | Imports entire directories |
| FileResourceImporter | other files | Generic file importer |

Each importer processes its specific file type and populates a `ResourceContainer`.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java:37-65]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java:32-46]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java:37-64]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java:37-53]()

## APK and DEX Processing

Android application processing is a key feature of BCV, involving several specialized components:

```mermaid
flowchart TD
    APKFile["APK File"] --> APKImporter["APKResourceImporter"]
    
    APKImporter -->|"If resources enabled"| APKTool["APKTool.decodeResources()"]
    APKImporter --> JarUtils["JarUtils.loadResources()"]
    APKImporter --> Apk2Jar["Apk2Jar.obtainImpl()"]
    
    APKTool --> DecodedResources["Decoded Resources"]
    
    subgraph "Resource Conversion"
        Apk2Jar --> ConversionMethod{"Selected Conversion Method"}
        ConversionMethod -->|"Dex2Jar"| Dex2JarConverter["Dex2Jar Converter"]
        ConversionMethod -->|"Enjarify"| EnjarifyConverter["Enjarify Converter"]
        
        Dex2JarConverter --> ClassExtraction["Extract Classes"]
        EnjarifyConverter --> ClassExtraction
    end
    
    DecodedResources --> ResourceFiles["Resource Files"]
    JarUtils --> ResourceFiles
    ClassExtraction --> JavaClasses["Java Classes"]
    
    ResourceFiles --> ResourceContainer["ResourceContainer"]
    JavaClasses --> ResourceContainer
```

This process involves:

1. **APK Decompilation**: Using APKTool to decode Android resources
2. **Resource Extraction**: Extracting non-class resources from the APK
3. **DEX to Java Conversion**: Converting DEX bytecode to Java bytecode using either:
   - **Dex2Jar**: A stable, mature DEX to JAR converter
   - **Enjarify**: An alternative DEX to JAR converter with different handling strategies

The user can select the preferred conversion method in the UI.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java:37-64]()
- [src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java:33-95]()
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java:16-96]()
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Dex2Jar.java:40-127]()
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java:40-140]()

## Resource Container Importer

The `ResourceContainerImporter` is a key component that handles the process of importing various resource types into a `ResourceContainer`. It supports different import methods:

```mermaid
classDiagram
    class ResourceContainerImporter {
        -ResourceContainer container
        +importAsFile() : ResourceContainerImporter
        +importAsFolder() : ResourceContainerImporter
        +importAsZip() : ResourceContainerImporter
        +addUnknownFile(String name, InputStream stream, boolean classesOnly) : ResourceContainerImporter
        +addClassResource(String name, InputStream stream) : ResourceContainerImporter
        +addResource(String name, InputStream stream) : ResourceContainerImporter
        -importZipInputStream(boolean classesOnly) : ResourceContainerImporter
        -importApacheZipFile(boolean classesOnly) : ResourceContainerImporter
    }
    
    ResourceContainerImporter --> ResourceContainer
```

The importer provides several import strategies:
- **importAsFile**: Imports a single file into the container
- **importAsFolder**: Recursively imports files from a directory structure
- **importAsZip**: Extracts and imports resources from a ZIP/JAR archive

For ZIP/JAR archives, it provides two alternative implementations:
1. Using Java's built-in `ZipInputStream`
2. Falling back to Apache Commons' `ZipFile` if the standard Java implementation fails

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java:41-247]()

## JarUtils and File Processing

The `JarUtils` class contains legacy methods for loading and processing JAR files and other archives. While parts of this functionality are being replaced by the more modular importer system, it still provides important utility functions:

- **importArchiveA/B**: Two methods for importing archives with different implementations
- **loadResourcesFromFolder**: Recursively loads resources from a directory
- **loadResources**: Loads resources from a ZIP archive
- **saveAsJar/saveAsJarClassesOnly**: Methods for saving class resources as JAR files

The class handles the extraction of class files and resources from archives and the creation of ASM `ClassNode` objects from bytecode.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java:51-495]()

## File Security and Sandboxing

Resource handling includes security measures to protect against potentially malicious files. The `SecurityMan` class implements a Java security manager that restricts:

- File operations outside of BCV directories
- Network access
- Process execution

These restrictions apply to loaded resources and plugins, providing a sandboxed environment for analyzing potentially untrusted code.

Key security restrictions for resources include:
- Limiting file writes to specific extensions and directories
- Restricting execution of external processes
- Blocking network listening

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:43-389]()

## Resource Export

While the focus of BCV is on importing and analyzing resources, it also provides capabilities for exporting resources in various formats:

- Exporting class files
- Saving JAR archives
- Generating DEX files
- Creating APK files

The export process generally works in the reverse direction of the import process, converting in-memory representations back to files on disk.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java:25-28]()
- [src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java:340-494]()

## Utilities for Resource Handling

BCV includes several utility classes that support resource handling:

- **MiscUtils**: Provides file utilities, random name generation, and more
- **FileHeaderUtils**: Detects file types based on magic numbers in file headers
- **ZipUtils**: Handles ZIP file operations
- **SyntaxLanguage**: Determines the appropriate syntax highlighting for file types

These utility classes provide the foundation for the resource handling system, enabling operations like file detection, name generation, and content analysis.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/util/MiscUtils.java:43-428]()
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SyntaxLanguage.java:31-116]()

## Temporary File Management

Resource handling frequently requires creating and managing temporary files. BCV uses a dedicated temporary directory structure:

```
~/.Bytecode-Viewer/bcv_temp/   (Main temp directory)
└── [random_string]/           (Temp subdirectory for specific operations)
    └── [processed files]      (Extracted/converted resources)
```

This structure helps manage temporary files created during resource processing and ensures cleanup after operations are complete.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/Constants.java:86-90]()
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java:43-46]()

## Plugin Resource Handling

BCV's plugin system also interacts with resource handling, allowing plugins to access and manipulate loaded resources. Plugins can:

- Access loaded class nodes
- Process resources
- Create new resources

The `CompiledJavaPluginLaunchStrategy` demonstrates how plugins load and handle class resources, using similar techniques to the main resource handling system.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java:40-232]()
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginTemplate.java:31-79]()

---

# Page: Security System

# Security System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/main/java/the/bytecode/club/bytecodeviewer/Constants.java](src/main/java/the/bytecode/club/bytecodeviewer/Constants.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/Settings.java](src/main/java/the/bytecode/club/bytecodeviewer/Settings.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/SmaliAssembler.java](src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/SmaliAssembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/bytecode/ClassNodeDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/bytecode/ClassNodeDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/obfuscators/JavaObfuscator.java](src/main/java/the/bytecode/club/bytecodeviewer/obfuscators/JavaObfuscator.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java](src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/JarUtils.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/MiscUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/MiscUtils.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java](src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/TempFile.java](src/main/java/the/bytecode/club/bytecodeviewer/util/TempFile.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/ZipUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/ZipUtils.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Apk2Jar.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Dex2Jar.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Dex2Jar.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java](src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java)

</details>



The Security System in Bytecode Viewer (BCV) provides a protective sandbox that prevents potentially malicious code from harming the user's system. This system acts as a safety mechanism when working with untrusted bytecode, especially during decompilation, plugin execution, and file system operations.

## Overview

Bytecode Viewer implements a custom Java `SecurityManager` that restricts dangerous operations such as:

- Executing arbitrary system commands
- Writing to unauthorized locations on the file system
- Opening network sockets for listening
- Terminating the application via `System.exit()`

The security system serves as a critical layer of protection when working with unknown or potentially malicious Java bytecode, especially when using plugins or executing compiled code within the application's environment.

```mermaid
flowchart TD
    subgraph "Security System Components"
        SecurityMan["SecurityMan"] --> CheckExec["Command Execution Control"]
        SecurityMan --> CheckWrite["File Write Control"]
        SecurityMan --> CheckListen["Network Listen Control"]
        SecurityMan --> CheckExit["System Exit Control"]
        SecurityMan --> ClassWhitelist["Class Execution Whitelist"]
        TempFile["Temporary File Management"] --> Cleanup["Automatic Cleanup"]
    end

    subgraph "Protected Operations"
        PluginExecution["Plugin Execution"]
        Decompilation["Decompiler Process"]
        FileSystemAccess["File System Access"]
        ImportOperations["Resource Import"]
    end

    SecurityMan --> PluginExecution
    SecurityMan --> Decompilation
    SecurityMan --> FileSystemAccess
    TempFile --> FileSystemAccess
    SecurityMan --> ImportOperations
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:43-389](), [src/main/java/the/bytecode/club/bytecodeviewer/util/TempFile.java:15-160]()

## Core Security Manager

Bytecode Viewer implements a custom security manager that extends Java's built-in `SecurityManager` class. This component is responsible for enforcing security policies throughout the application.

```mermaid
classDiagram
    class SecurityManager {
        +checkExec(String)
        +checkWrite(String)
        +checkListen(int)
        +checkExit(int)
        +checkPermission(Permission)
    }
    
    class SecurityMan {
        -AtomicInteger silentExec
        -boolean printing
        -boolean printingPackage
        +silenceExec(boolean)
        +setPrinting(boolean)
        +setPrintingPackage(boolean)
        +checkExec(String)
        +checkWrite(String)
        +checkListen(int)
        +checkExit(int)
        +canClassExecute(String)
    }
    
    SecurityManager <|-- SecurityMan
```

The `SecurityMan` class provides granular control over different types of security-sensitive operations:

- **Command Execution Control**: Prevents execution of unauthorized system commands
- **File Write Control**: Restricts where files can be written on the system
- **Network Listen Control**: Blocks applications from listening on network ports
- **System Exit Control**: Prevents malicious code from terminating the application
- **Class Whitelist**: Only allows trusted classes to perform certain operations

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:43-389]()

### Command Execution Control

The security manager implements strict controls over which system commands can be executed and which classes are allowed to execute them.

```mermaid
flowchart TD
    checkExec["checkExec(String cmd)"] --> disabledCheck{"DISABLE_EXEC_SANDBOX?"}
    disabledCheck -->|"Yes (currently true)"| allow1[Allow Execution]
    disabledCheck -->|"No"| checkWhitelist["Check Command Whitelist"]
    
    checkWhitelist --> commandAllowed{"Command in whitelist?"}
    commandAllowed -->|"No"| block["Block Execution"]
    commandAllowed -->|"Yes"| checkPath["Check Path Safety"]
    
    checkPath --> pathSafe{"Path safe?"}
    pathSafe -->|"No"| block
    pathSafe -->|"Yes"| checkClass["Check Class Whitelist"]
    
    checkClass --> classAllowed{"Class allowed?"}
    classAllowed -->|"No"| block
    classAllowed -->|"Yes"| allow2["Allow Execution"]
```

The command execution control checks several conditions:

1. Whether sandbox is disabled (currently set to true)
2. Whether the command is in the whitelist (Python, Java, attrib, etc.)
3. Whether the path is safe (not in temp directory, not a JAR or JS file)
4. Whether the calling class is authorized

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:77-173](), [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:178-193]()

### File System Security

The security manager restricts write access to only specific locations and file types to prevent malicious code from damaging the system or writing unauthorized files.

```mermaid
flowchart TD
    checkWrite["checkWrite(String file)"] --> disabledCheck{"DISABLE_DISK_WRITE_SANDBOX?"}
    disabledCheck -->|"Yes (currently true)"| allow1[Allow Write]
    disabledCheck -->|"No"| checkExtension["Check File Extension"]
    
    checkExtension --> extensionAllowed{"Allowed Extension?"}
    extensionAllowed -->|"Yes"| allow2["Allow Write"]
    extensionAllowed -->|"No"| checkLocation["Check Write Location"]
    
    checkLocation --> locationCheck{"BCV or Temp Directory?"}
    locationCheck -->|"Yes"| allow3["Allow Write"]
    locationCheck -->|"No"| block["Block Write"]
```

The file system security checks:

1. Whether the write sandbox is disabled (currently set to true)
2. Whether the file has an allowed extension (.zip, .jar, .apk, .dex, .class, etc.)
3. Whether the write location is within BCV directory or system temp directory

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:347-388]()

## Temporary File Management

Bytecode Viewer includes a dedicated system for securely managing temporary files, which is crucial for preventing file system pollution and potential security risks.

```mermaid
classDiagram
    class TempFile {
        -File parent
        -File file
        -String uniqueName
        -HashSet~String~ createdFilePaths
        +getParent() File
        +getFile() File
        +getUniqueName() String
        +newTemporaryParent() 
        +setParent(File)
        +setUniqueName(String)
        +markAsCreatedFile(File)
        +cleanup()
        +createFileFromExtension(String) File
        +static createTemporaryFile(boolean, String) TempFile
    }
```

Key features of the temporary file management system:

- Automatic cleanup of temporary files after use
- Secure random name generation to prevent conflicts
- Tracking of all created files for comprehensive cleanup
- Dedicated temporary parent directories to isolate resources

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/TempFile.java:15-160]()

## Security Configuration

The security system can be configured through constant flags in the `SecurityMan` class and through application settings:

| Configuration Flag | Description | Current Value |
|-------------------|-------------|---------------|
| `DISABLE_EXEC_SANDBOX` | Disables command execution sandboxing | `true` |
| `DISABLE_DISK_WRITE_SANDBOX` | Disables file write restrictions | `true` |
| `DECOMPILERS_AUTOMATICALLY_CLEANUP` | Controls whether decompiler temp files are cleaned up | Configurable via Settings |

Note that currently both sandbox restrictions are disabled by default, as indicated by the comment in the code:

> "This was disabled on 02-13-2022, at some point in the future I will fix the compatibility issues and re-enable it."

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:45-46](), [src/main/java/the/bytecode/club/bytecodeviewer/Settings.java:48-50]()

## Whitelisted Operations

The security manager implements a class whitelist to determine which classes are allowed to execute sensitive operations:

```mermaid
flowchart LR
    subgraph "Whitelisted Classes"
        direction TB
        KrakatauDecompiler["KrakatauDecompiler"]
        KrakatauDisassembler["KrakatauDisassembler"]
        CFRDecompiler["CFRDecompiler"]
        ProcyonDecompiler["ProcyonDecompiler"]
        FernFlowerDecompiler["FernFlowerDecompiler"]
        JDGUIDecompiler["JDGUIDecompiler"]
        KrakatauAssembler["KrakatauAssembler"]
        ExternalResources["ExternalResources"]
        Enjarify["Enjarify"]
        APKTool["APKTool"]
        BytecodeViewer["BytecodeViewer"]
        Constants["Constants"]
        JavaCompiler["JavaCompiler"]
    end
    
    SecurityMan["SecurityMan.canClassExecute()"] --> Whitelisted
```

The whitelist allows only specific trusted classes to execute sensitive operations, particularly focused on:

- Decompiler implementations that need to execute external processes
- Tool wrappers for APKTool, Enjarify, etc.
- Core application classes

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:178-193]()

## Integration with External Tools

The security system plays a critical role when Bytecode Viewer interacts with external tools and processes:

```mermaid
sequenceDiagram
    participant BCV as "BytecodeViewer"
    participant SM as "SecurityMan"
    participant ET as "External Tool"
    
    BCV->>SM: Request to Execute External Tool
    SM->>SM: Check Command Whitelist
    SM->>SM: Check Path Safety
    SM->>SM: Check Class Whitelist
    SM-->>BCV: Allow/Deny Execution
    
    alt Execution Allowed
        BCV->>ET: Execute Process
        ET-->>BCV: Return Results
        BCV->>BCV: Process Results
    else Execution Blocked
        BCV->>BCV: Handle Security Exception
    end
```

Examples of external tools integration managed by the security system:

1. **Krakatau Assembler/Disassembler**: Python-based tools for bytecode manipulation
2. **Enjarify**: Tool to translate Android Dalvik bytecode to Java bytecode
3. **APKTool**: Tool for APK reverse engineering
4. **Java Compiler**: Used for compiling Java source code

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java:46-124](), [src/main/java/the/bytecode/club/bytecodeviewer/util/apk2Jar/Enjarify.java:45-140](), [src/main/java/the/bytecode/club/bytecodeviewer/util/APKTool.java:38-95](), [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java:45-157]()

## Security Concerns for Resource Importing

The security system is particularly important during resource import operations, which involve reading and processing potentially malicious files:

```mermaid
flowchart TD
    ResourceImport["Resource Import"] --> FileCheck["File Type Check"]
    FileCheck --> APK["APK Processing"]
    FileCheck --> DEX["DEX Processing"]
    FileCheck --> JAR["JAR Processing"]
    FileCheck --> CLASS["Class File Processing"]
    
    APK --> APKImporter["APKResourceImporter"]
    APKImporter --> TempCopy["Create Temp Copy"]
    TempCopy --> APKTool["APKTool Integration"]
    APKTool --> ResourceExtraction["Resource Extraction"]
    APKTool --> Apk2Jar["Dex2Jar or Enjarify"]
    
    DEX --> DEXImporter["DEXResourceImporter"]
    DEXImporter --> TempCopy2["Create Temp Copy"]
    TempCopy2 --> Apk2Jar2["Dex2Jar or Enjarify"]
    
    subgraph "Security Checks"
        TempCopy
        TempCopy2
        ResourceExtraction
    end
```

For each resource type, the importer:

1. Creates isolated temporary copies of input files
2. Processes them in a controlled environment
3. Uses the security manager to restrict operations
4. Cleans up temporary resources when complete

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/APKResourceImporter.java:37-64](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DEXResourceImporter.java:37-53](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainerImporter.java:41-246]()

## Compiler and Decompiler Security

The security system is essential when compiling and decompiling code, as these operations often require executing external processes and managing file system access:

```mermaid
flowchart TD
    subgraph "Compilation Process"
        JavaCompilation["Java Compiler"] --> TempFile1["Create Temp Files"]
        TempFile1 --> ExecuteJavac["Execute javac"]
        ExecuteJavac --> ReadCompiledClass["Read Compiled Class"]
        
        KrakatauAssembly["Krakatau Assembler"] --> TempFile2["Create Temp Files"]
        TempFile2 --> ExecutePython["Execute Python"]
        ExecutePython --> ReadAssembledClass["Read Assembled Class"]
        
        SmaliAssembly["Smali Assembler"] --> TempFile3["Create Temp Files"]
        TempFile3 --> SmaliCommand["Execute Smali"]
        SmaliCommand --> ReadSmaliOutput["Read Output"]
    end
    
    SecurityMan["SecurityMan"] --> ExecuteJavac
    SecurityMan --> ExecutePython
    SecurityMan --> SmaliCommand
    
    TempFile["TempFile Management"] --> TempFile1
    TempFile --> TempFile2
    TempFile --> TempFile3
```

Key security considerations for compilers and decompilers:

1. Temporary file creation and cleanup
2. Safe execution of external processes
3. Proper handling of class data
4. Prevention of system command injection

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/JavaCompiler.java:45-157](), [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/KrakatauAssembler.java:46-124](), [src/main/java/the/bytecode/club/bytecodeviewer/compilers/impl/SmaliAssembler.java:40-121]()

## Current Limitations and Future Improvements

As noted in the code comments, the sandbox features are currently disabled:

> "This was disabled on 02-13-2022, at some point in the future I will fix the compatibility issues and re-enable it."

Future improvements to the security system could include:

1. Re-enabling the execution and write sandboxes after fixing compatibility issues
2. Enhanced JNI protection to prevent native code execution escapes
3. Improved class whitelist system with more granular permissions
4. Runtime monitoring of resource usage (memory, CPU, etc.)

Despite the sandbox being currently disabled, the architecture is designed to provide robust security when enabled, and the temporary file management continues to function as a security measure.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:80-82](), [src/main/java/the/bytecode/club/bytecodeviewer/util/SecurityMan.java:353-355]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsolePrintStream.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsolePrintStream.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JTextAreaOutputStream.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JTextAreaOutputStream.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/MethodsRenderer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/MethodsRenderer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/TabComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/TabComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/FileViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/FileViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ResourceViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ResourceViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)

</details>



This page provides an overview of the Bytecode Viewer (BCV) user interface architecture, components, and interactions. It explains the main UI elements, how they're organized, and how they function together to provide the Java/Android reverse engineering environment.

For information about the decompilation system that powers the code views, see [Decompilation System](#4).

## Overview of UI Architecture

Bytecode Viewer's user interface is built using Swing and follows a split-pane layout pattern. The UI is primarily managed through the `MainViewerGUI` class, which serves as the main application window and container for all other UI components.

```mermaid
classDiagram
    class BytecodeViewer {
        +static MainViewerGUI viewer
        +boot()
        +openFiles()
        +resetWorkspace()
    }
    
    class MainViewerGUI {
        +ResourceListPane resourcePane
        +SearchBoxPane searchBoxPane
        +Workspace workPane
        +JSplitPane splitPane1
        +JSplitPane splitPane2
        +JMenuBar rootMenu
        +buildMenuBar()
        +buildFileMenu()
        +buildViewMenu()
        +buildSettingsMenu()
        +buildPluginMenu()
    }
    
    class Workspace {
        +JTabbedPane tabs
        +Map openedTabs
        +addResourceTab()
        +resetWorkspace()
        +getActiveResource()
    }
    
    class ResourceViewer {
        <<abstract>>
        +Resource resource
        +refresh()
        +refreshTitle()
    }
    
    class ClassViewer {
        +BytecodeViewPanel bytecodeViewPanel1
        +BytecodeViewPanel bytecodeViewPanel2
        +BytecodeViewPanel bytecodeViewPanel3
        +JSplitPane sp
        +JSplitPane sp2
        +refresh()
        +resetDivider()
    }
    
    class FileViewer {
        +SearchableRSyntaxTextArea textArea
        +JPanel mainPanel
        +BufferedImage image
        +setContents()
        +refresh()
    }
    
    BytecodeViewer --> MainViewerGUI
    MainViewerGUI --> Workspace
    Workspace --> ResourceViewer
    ResourceViewer <|-- ClassViewer
    ResourceViewer <|-- FileViewer
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:124-840](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:76-343](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java:52-411](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/FileViewer.java:45-177](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ResourceViewer.java:33-79]()

## Main UI Layout

The user interface is divided into three main areas arranged in a split-pane layout:

1. **Resource Navigation** (left side, top): Shows loaded files and classes in a tree view
2. **Search Box** (left side, bottom): Provides search functionality across resources
3. **Workspace** (right side): Main content area displaying open files with multiple tabs

```mermaid
flowchart TD
    subgraph "MainViewerGUI"
        MainFrame["Main Frame"]
        
        subgraph "SplitPane2"
            subgraph "SplitPane1"
                ResourceListPane
                SearchBoxPane
            end
            
            subgraph "Workspace"
                Tabs["TabbedPane (Tabs)"]
            end
        end
        
        MainFrame --> SplitPane2
        SplitPane2 --> SplitPane1
        SplitPane2 --> Workspace
        SplitPane1 --> ResourceListPane
        SplitPane1 --> SearchBoxPane
        Workspace --> Tabs
    end
```

The UI is constructed in the `MainViewerGUI` constructor where the split panes are set up:

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:295-343]()

## Menu System

The main menu bar is organized into several sections, each providing access to different functionality:

1. **File Menu**: Operations for opening, saving, and exporting files
2. **View Menu**: Controls display of decompilers and visual settings
3. **Plugins Menu**: Access to plugins and plugin management
4. **Settings Menu**: Application configuration options

```mermaid
flowchart LR
    MenuBar --> FileMenu
    MenuBar --> ViewMenu
    MenuBar --> PluginsMenu
    MenuBar --> SettingsMenu
    
    subgraph "FileMenu"
        AddResource["Add..."]
        NewWorkspace["New Workspace"]
        ReloadResources["Reload Resources"]
        Run["Run"]
        Compile["Compile"]
        SaveOptions["Save Options"]
        RecentFiles["Recent Files"]
        About["About"]
        Exit["Exit"]
    end
    
    subgraph "ViewMenu"
        VisualSettings["Visual Settings"]
        Pane1["Decompiler Pane 1"]
        Pane2["Decompiler Pane 2"]
        Pane3["Decompiler Pane 3"]
    end
    
    subgraph "PluginsMenu"
        OpenPlugin["Open Plugin..."]
        RecentPlugins["Recent Plugins"]
        NewPlugin["New Plugin..."]
        BuiltInPlugins["Built-in Plugins"]
    end
    
    subgraph "SettingsMenu"
        CompileSettings["Compile Settings"]
        ThemeSettings["Theme Settings"]
        DecompilerSettings["Decompiler Settings"]
        LanguageSettings["Language Settings"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:93-290](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:344-398]()

## Resource Navigation System

The resource navigation system allows users to browse loaded files and classes in a hierarchical tree structure.

### Resource List Pane

This pane displays all loaded resources as a tree. Resources are organized by their source container (JAR, APK, etc.) and can be navigated by expanding nodes to reveal their contents. When a resource is selected, it is opened in the workspace area.

```mermaid
flowchart TD
    ResourceContainers(["Resource Containers"])
    ResourceTree["Resource Tree"]
    ResourceContainers --> ResourceTree
    
    subgraph "Tree Structure"
        Container1["Container 1"]
        Container2["Container 2"]
        Package1["Package 1"]
        Package2["Package 2"]
        Class1["Class 1.class"]
        Class2["Class 2.class"]
        OtherFile["Other File"]
    end
    
    ResourceTree --> Container1
    ResourceTree --> Container2
    Container1 --> Package1
    Package1 --> Class1
    Package1 --> Class2
    Container2 --> Package2
    Container2 --> OtherFile
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:313-331](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java:38-148]()

### Search Box Pane

The search box allows users to find specific content across loaded resources, supporting string searches, regular expressions, and method searches.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:85]()

## Workspace and Content Display

The workspace is the main content area where resource viewers are displayed in tabs. There are two primary types of resource viewers:

1. **ClassViewer**: For displaying and decompiling Java class files
2. **FileViewer**: For displaying other files like images, text files, or binary content

### ClassViewer

The ClassViewer can display a class file using up to three different decompilers simultaneously in split panes. Each pane can be configured independently.

```mermaid
flowchart TD
    ClassViewer --> SplitPane
    SplitPane --> BytecodeViewPanel1["Bytecode View Panel 1"]
    SplitPane --> SplitPane2["Split Pane 2"]
    SplitPane2 --> BytecodeViewPanel2["Bytecode View Panel 2"]
    SplitPane2 --> BytecodeViewPanel3["Bytecode View Panel 3"]
    
    subgraph "BytecodeViewPanel"
        DecompilerSelectionPane
        CodeDisplay["RSyntaxTextArea"]
        MethodsList["Methods List"]
    end
    
    BytecodeViewPanel1 --> DecompilerSelectionPane
    BytecodeViewPanel1 --> CodeDisplay
    BytecodeViewPanel1 --> MethodsList
```

The ClassViewer dynamically adjusts its layout based on which decompiler panes are active:
- If all three panes are active, it creates a nested split pane structure
- If only two panes are active, it uses a single split pane
- If only one pane is active, it displays just that pane without splits

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java:52-411]()

### FileViewer

The FileViewer displays non-class files and adapts its content based on the file type:
- Text files are displayed in a syntax-highlighted text area
- Images are displayed with zoom capabilities
- Binary files are shown in a hex viewer

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/FileViewer.java:45-177]()

## Tab Management

Resources are displayed in tabs, allowing users to have multiple files open simultaneously. Each tab has:
- A title displaying the resource name
- A close button
- A context menu with additional options

```mermaid
classDiagram
    class TabComponent {
        -JTabbedPane pane
        +closePane()
        +removeTab()
    }
    
    class TabMouseListener {
        +mouseClicked()
        +mousePressed()
        +convert()
    }
    
    class JTabbedPane {
        +addTab()
        +removeTabAt()
    }
    
    class ResourceViewer {
        <<abstract>>
        +Resource resource
        +getTabName()
        +refresh()
    }
    
    TabComponent --> JTabbedPane
    TabComponent --> TabMouseListener
    JTabbedPane --> ResourceViewer
```

The tab system supports:
- Closing individual tabs
- Closing all tabs except the current one
- Middle-click to close a tab
- Showing file path in tab titles (optional)
- Simplifying class names in tab titles (optional)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/TabComponent.java:33-274](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ResourceViewer.java:33-79]()

## Resource Decompilation Views

Class files can be viewed using different decompilers simultaneously. Each decompiler view is contained in a BytecodeViewPanel that includes:

1. A decompiler selection dropdown
2. Code display area with syntax highlighting
3. Methods list for quick navigation

Users can select from multiple decompilers:
- Procyon
- CFR
- FernFlower
- Krakatau
- JADX
- JD-GUI
- Bytecode Disassembler
- Smali Disassembler

The decompiler interface supports:
- Synchronizing views between panes (optional)
- Editing decompiled code
- Recompiling modified code
- Navigation through class methods

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java:55-100](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/MethodsRenderer.java:34-66]()

## Global Keyboard Shortcuts

The UI supports several keyboard shortcuts for common operations:

```
CTRL + O: Open file
CTRL + N: New workspace
CTRL + T: Compile
CTRL + R: Run
CTRL + S: Export resources
CTRL + W: Close active tab
CTRL + L: Open last loaded resource
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:38-183]()

## Export and Save Operations

The UI provides various options for exporting and saving resources:

1. **Save as Runnable JAR**: Creates an executable JAR file
2. **Save as DEX**: Exports to Android DEX format
3. **Save as APK**: Rebuilds an APK with modified classes
4. **Save as ZIP**: Creates a ZIP archive of resources
5. **Decompile & Save**: Exports decompiled source code

```mermaid
flowchart LR
    ExportMenu["Export Options"]
    ExportMenu --> RunnableJar["Save as Runnable JAR"]
    ExportMenu --> DEX["Save as DEX"]
    ExportMenu --> APK["Save as APK"]
    ExportMenu --> ZIP["Save as ZIP"]
    ExportMenu --> Decompile["Decompile & Save"]
    
    RunnableJar --> FileChooser1["File Chooser"]
    DEX --> FileChooser2["File Chooser"]
    APK --> FileChooser3["File Chooser"]
    ZIP --> FileChooser4["File Chooser"]
    Decompile --> DecompilerSelect["Decompiler Selection"]
    DecompilerSelect --> FileChooser5["File Chooser"]
    
    FileChooser1 --> ExportProcess1["Export Process"]
    FileChooser2 --> ExportProcess2["Export Process"]
    FileChooser3 --> ExportProcess3["Export Process"]
    FileChooser4 --> ExportProcess4["Export Process"]
    FileChooser5 --> ExportProcess5["Export Process"]
```

Each export operation has its own dialog for selecting the output file and configuring export options.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:37-94](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-279]()

## Plugin Interface

The UI includes a plugin system that allows users to create, load, and run custom plugins. The plugin interface consists of:

1. **Plugin Manager**: For loading and running plugins
2. **Plugin Writer**: An editor for creating and modifying plugins
3. **Plugin Console**: Displays plugin output and messages

```mermaid
classDiagram
    class PluginWriter {
        -SearchableRSyntaxTextArea area
        -String pluginName
        -File savePath
        +setVisible()
        +setPluginName()
        +openPlugin()
        +runPlugin()
        +save()
    }
    
    class JFrameConsolePrintStream {
        -JTextAreaOutputStream textAreaOutputStreamOut
        -JTextAreaOutputStream textAreaOutputStreamErr
        +setVisible()
        +finished()
        +update()
    }
    
    class JTextAreaOutputStream {
        -StringBuilder sb
        -JTextArea textArea
        -PrintStream og
        +write()
        +update()
    }
    
    PluginWriter --> JFrameConsolePrintStream
    JFrameConsolePrintStream --> JTextAreaOutputStream
```

The plugin writer provides:
- Syntax highlighting for plugin code
- Save and load functionality
- Direct plugin execution
- File change monitoring

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsolePrintStream.java:35-141](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JTextAreaOutputStream.java:30-72]()

## Status Updates and Progress Indication

The UI provides feedback about ongoing operations through:
- Status indicators
- Busy status updates
- Error handling and exception display

```mermaid
sequenceDiagram
    participant User
    participant MainViewerGUI as "MainViewerGUI"
    participant BytecodeViewer as "BytecodeViewer"
    participant Operation as "Background Operation"
    
    User->>MainViewerGUI: Initiates operation
    MainViewerGUI->>BytecodeViewer: Request operation
    BytecodeViewer->>BytecodeViewer: updateBusyStatus(true)
    BytecodeViewer->>Operation: Start operation in thread
    Operation-->>BytecodeViewer: Operation completed/failed
    BytecodeViewer->>BytecodeViewer: updateBusyStatus(false)
    alt Operation failed
        BytecodeViewer->>BytecodeViewer: handleException(e)
        BytecodeViewer-->>User: Show error dialog
    else Operation succeeded
        BytecodeViewer-->>User: Update UI/Show result
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:618-653](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:686-700]()

## Summary

The Bytecode Viewer UI provides a comprehensive environment for Java and Android reverse engineering with:

1. A split-pane layout separating resource navigation from content display
2. Multiple decompiler views for analyzing the same class file
3. Support for various file types including classes, images, and other resources
4. Extensive export and save capabilities
5. A plugin system for extending functionality
6. Global keyboard shortcuts for common operations
7. Status feedback for background operations

The UI is designed to be flexible, allowing users to customize their workspace according to their needs while providing powerful tools for code analysis and modification.

---

# Page: Main Window Components

# Main Window Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DraggableTabbedPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DraggableTabbedPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/Workspace.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/Workspace.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)

</details>



This section describes the primary user interface elements that make up the main window of Bytecode Viewer (BCV). It covers the layout structure, menu components, file navigation, workspace area, and search functionality. For information about specific resource viewing panels, see [Code Display and Analysis](#3.3).

## Main Window Layout

The main window uses a hierarchical layout with split panes to organize its components. The UI is designed to provide easy access to loaded resources while maximizing the viewing area for code analysis.

```mermaid
graph TD
    subgraph "MainViewerGUI"
        JMenuBar["Root Menu Bar"]
        MainContent["Main Content Area"]
        
        MainContent --> SplitPane2["splitPane2 (Horizontal Split)"]
        SplitPane2 --> SplitPane1["splitPane1 (Vertical Split)"]
        SplitPane2 --> WorkspacePane["Workspace"]
        
        SplitPane1 --> ResourcePane["ResourceListPane"]
        SplitPane1 --> SearchPane["SearchBoxPane"]
        
        WorkspacePane --> TabsPane["DraggableTabbedPane"]
        TabsPane --> ResourceViewers["ResourceViewers (ClassViewer/FileViewer)"]
        
        WorkspacePane --> ButtonPanel["Button Panel"]
        ButtonPanel --> RefreshButton["Refresh Button"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:295-343](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/Workspace.java:49-99]()

## Primary UI Component Structure

```mermaid
classDiagram
    class MainViewerGUI {
        +rootMenu: JMenuBar
        +splitPane1: JSplitPane
        +splitPane2: JSplitPane
        +resourcePane: ResourceListPane
        +searchBoxPane: SearchBoxPane
        +workPane: Workspace
    }
    
    class Workspace {
        +tabs: JTabbedPane
        +buttonPanel: JPanel
        +refreshClass: JButton
        +openedTabs: Set~String~
        +addClassResource()
        +addFileResource()
        +resetWorkspace()
    }
    
    class ResourceListPane {
        +treeView: JTree
        +addResourceContainer()
        +resetWorkspace()
    }
    
    class SearchBoxPane {
        +searchText: JTextField
        +searchButton: JButton
        +resetWorkspace()
    }
    
    class ResourceViewer {
        <<abstract>>
        +resource: ResourceContainer
        +refreshTitle()
        +refresh()
    }
    
    class ClassViewer {
        +bytecodeViewPanel1: BytecodeViewPanel
        +bytecodeViewPanel2: BytecodeViewPanel
        +bytecodeViewPanel3: BytecodeViewPanel
    }
    
    class FileViewer {
        +viewPanel: FileViewerPanel
    }
    
    MainViewerGUI --> Workspace
    MainViewerGUI --> ResourceListPane
    MainViewerGUI --> SearchBoxPane
    Workspace --> "0..*" ResourceViewer
    ResourceViewer <|-- ClassViewer
    ResourceViewer <|-- FileViewer
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:76-88](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/Workspace.java:49-99]()

## Menu Bar Components

The main menu bar provides access to all major functions of Bytecode Viewer. It's organized into the following sections:

### File Menu

The File menu includes operations for loading, saving, and exporting resources:

| Menu Item | Description |
|-----------|-------------|
| Add... | Opens a file chooser dialog to load new resources |
| New Workspace | Clears the current workspace |
| Reload Resources | Refreshes currently loaded resources |
| Run | Executes the currently selected code |
| Compile | Compiles the currently viewed code |
| Save As... | Options for exporting resources (JAR, DEX, APK, ZIP) |
| Decompile & Save... | Options for decompiling and saving code |
| Recent Files | List of recently opened files |
| About | Shows application information |
| Exit | Closes the application |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:93-106](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:350-389]()

### View Menu

The View menu handles visual settings and decompiler options for each pane:

| Menu Item | Description |
|-----------|-------------|
| Visual Settings | Contains UI appearance options |
| View Pane 1 | Decompiler selection for first pane |
| View Pane 2 | Decompiler selection for second pane |
| View Pane 3 | Decompiler selection for third pane |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:110-113](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:391-398]()

### Settings Menu

The Settings menu contains configuration options for BCV's behavior and appearance:

| Menu Item | Description |
|-----------|-------------|
| Compile On Save | Toggle automatic compilation on save |
| Compile On Refresh | Toggle automatic compilation on refresh |
| Refresh On View Change | Toggle refreshing when switching views |
| Update Check | Toggle version update checking |
| APK Conversion/Decoding | Options for APK processing |
| Bytecode Decompiler | Settings for bytecode decompiler |
| FernFlower Settings | Options for FernFlower decompiler |
| Procyon Settings | Options for Procyon decompiler |
| CFR Settings | Options for CFR decompiler |
| Font Size | Text size adjustment |
| Language | UI language selection |
| Window/Text Area Theme | Visual theme options |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:135-172](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:400-434]()

### Plugins Menu

The Plugins menu provides access to plugin functionality:

| Menu Item | Description |
|-----------|-------------|
| Open Plugin | Loads external plugins |
| Recent Plugins | List of recently used plugins |
| New Java/Javascript Plugin | Creates new plugins |
| Built-in plugins | Various analysis tools like Code Sequence Diagram, Malicious Code Scanner, etc. |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:116-132]()

## Resource List Panel

The Resource List Panel (resourcePane) displays a tree-structured view of all loaded resources. It allows users to:

1. Navigate through the hierarchy of loaded resources
2. Select files and classes to view
3. Right-click for contextual operations
4. Visualize the structure of JAR, APK, and class files

When a user double-clicks a resource in this pane, the appropriate viewer is opened in the workspace area.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:317-331]()

## Workspace Area

The Workspace is the main display area for resource content. It features:

1. A tabbed interface allowing multiple files to be open simultaneously
2. Draggable tabs for rearranging the workspace layout
3. A refresh button for updating the current view
4. Support for displaying different resource types:
   - Class files via ClassViewer (showing decompiled source, bytecode, etc.)
   - Other files via FileViewer (showing text, images, etc.)

```mermaid
graph TD
    subgraph "Workspace"
        Tabs["DraggableTabbedPane"]
        ButtonPanel["Button Panel"]
        
        Tabs --> Tab1["Tab 1: ResourceViewer"]
        Tabs --> Tab2["Tab 2: ResourceViewer"]
        Tabs --> TabN["Tab N: ResourceViewer"]
        
        Tab1 --> |"ClassViewer"| ClassContent["Decompiled Code/Bytecode Display"]
        Tab2 --> |"FileViewer"| FileContent["File Content Display"]
        
        ButtonPanel --> RefreshButton["Refresh Button"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/Workspace.java:49-99](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DraggableTabbedPane.java:25-35]()

The Workspace manages a list of opened tabs and provides methods to:
- Add new class resources (`addClassResource`)
- Add new file resources (`addFileResource`)
- Track the active resource (`getActiveResource`)
- Reset the workspace (`resetWorkspace`)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/Workspace.java:101-199]()

## Search Box Panel

The Search Box Panel provides functionality to search through the loaded resources. Key features include:

1. Search by text string
2. Search using regular expressions
3. Search for method calls
4. Display of search results that can be clicked to navigate to the relevant code section

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:85]()

## Export and Save Functions

Bytecode Viewer provides several options for exporting and saving resources:

1. **Save As Runnable JAR**: Creates an executable JAR file from the loaded classes
2. **Save As DEX**: Exports classes as an Android DEX file
3. **Save As APK**: Repackages resources as an Android APK
4. **Save As ZIP**: Exports resources as a ZIP archive
5. **Decompile & Save**: Exports decompiled source code

These functions are accessible from the File menu and implement specific export processes according to the selected format.

```mermaid
flowchart TD
    subgraph "Export Process"
        Start["Export Request"]
        FileChooser["File Chooser Dialog"]
        CompileCheck["Auto Compile Check"]
        ExportThread["Export Thread"]
        Completion["Export Complete"]
        
        Start --> FileChooser
        FileChooser --> CompileCheck
        CompileCheck --> ExportThread
        ExportThread --> Completion
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:37-94](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:43-280]()

## Hotkey Support

Bytecode Viewer implements global hotkeys for quick access to common functions:

| Hotkey | Function |
|--------|----------|
| Ctrl+O | Open file or folder |
| Ctrl+N | New workspace |
| Ctrl+T | Compile |
| Ctrl+R | Run remote code |
| Ctrl+S | Export resources |
| Ctrl+W | Close active tab |
| Ctrl+L | Open last opened resource |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:38-183]()

## Plugin System Interface

The main window integrates with the plugin system through:

1. The Plugins menu that provides access to built-in and external plugins
2. The PluginWriter window that allows creation and editing of plugins
3. The ability to run plugins on the currently loaded resources

```mermaid
flowchart TD
    subgraph "Plugin System UI"
        PluginsMenu["Plugins Menu"]
        PluginWriter["Plugin Writer Window"]
        OpenPlugin["Open Plugin Dialog"]
        RunPlugin["Plugin Execution"]
        
        PluginsMenu --> PluginWriter
        PluginsMenu --> OpenPlugin
        PluginWriter --> RunPlugin
        OpenPlugin --> RunPlugin
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346]()

The PluginWriter provides an editor for creating and modifying plugins, with features for:
- Syntax highlighting
- Auto-save
- Execution of plugins directly from the editor
- Integration with the main UI either as a separate window or as a tab in the workspace

---

# Page: Resource Navigation

# Resource Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/AboutWindow.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/AboutWindow.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JMenuItemIcon.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JMenuItemIcon.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/WaitBusyIcon.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/WaitBusyIcon.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListIconRenderer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListIconRenderer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/PerformSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/PerformSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchRadius.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchRadius.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchType.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchType.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginTemplate.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginTemplate.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/IconResources.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/IconResources.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/Resource.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/Resource.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceType.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceType.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/FieldCallSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/FieldCallSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/LDCSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/LDCSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MemberWithAnnotationSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MemberWithAnnotationSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MethodCallSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MethodCallSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/RegexSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/RegexSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/SyntaxLanguage.java](src/main/java/the/bytecode/club/bytecodeviewer/util/SyntaxLanguage.java)

</details>



## Purpose and Scope

This document explains the Resource Navigation system in Bytecode Viewer, which allows users to browse, search, and interact with loaded files. The navigation pane organizes files in a hierarchical tree structure, providing visual cues for different file types and enabling quick navigation to specific resources. For information about how code is displayed after selecting a resource, see [Code Display and Analysis](#3.3).

## Overview

The Resource Navigation pane is located on the left side of the Bytecode Viewer interface and serves as the primary method for browsing loaded files. It displays a hierarchical view of all loaded resources (JAR, APK, class files, etc.) and provides functionality to:

- View the structure of loaded files
- Open files for analysis
- Search through resources
- Access context menu operations
- Expand and collapse file hierarchies

```mermaid
flowchart TD
    subgraph "Resource Navigation System"
        ResourceListPane["ResourceListPane"] --> ResourceTree["ResourceTree"]
        ResourceListPane --> QuickSearch["Quick Search"]
        ResourceListPane --> ExpandCollapseButtons["Expand/Collapse Buttons"]
        ResourceTree --> ResourceTreeNodes["ResourceTreeNodes"]
        ResourceTreeNodes --> IconRenderer["ResourceListIconRenderer"]
        ResourceListPane --> ContextMenu["Right-Click Context Menu"]
    end
    
    subgraph "Resources"
        RC["ResourceContainer"] --> ClassFiles["Class Files"]
        RC --> OtherResources["Other Resources"]
    end
    
    ResourceListPane --> RC
    
    subgraph "User Actions"
        UserClick["User Click"] --> OpenResource["Open Resource"]
        UserSearch["User Search"] --> FilterResources["Filter Resources"]
        UserRightClick["User Right-Click"] --> ShowContextMenu["Show Context Menu"]
    end
    
    UserClick --> ResourceTree
    UserSearch --> QuickSearch
    UserRightClick --> ResourceTree
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:53-69](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:87-123]()

## Resource Navigation Components

The Resource Navigation pane consists of several key components that work together to provide a comprehensive file browsing experience:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| ResourceListPane | Main container for resource navigation | TranslatedVisibleComponent that implements FileDrop.Listener |
| ResourceTree | Tree visualization of resources | JTree with custom tree nodes |
| ResourceTreeNode | Individual nodes in the tree | Custom tree node for resources |
| Quick Search | Text field for quickly finding resources | JTextField with search handling |
| Expand/Collapse buttons | Control tree visibility | JButtons to expand or collapse all nodes |
| Context Menu | Right-click menu for operations | JPopupMenu with custom actions |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:62-74]()

### ResourceListPane

The `ResourceListPane` is the main container for the resource navigation system. It extends `TranslatedVisibleComponent` and implements the `FileDrop.Listener` interface to support drag-and-drop file loading.

Key features of the ResourceListPane include:
- Tree view of resources with collapsible nodes
- Quick search for finding resources
- Expand/collapse all buttons
- Exact path and case-sensitive search options
- Auto-open option for resources
- Drag-and-drop file loading support

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:87-123]()

## Resource Tree Structure

Resources in Bytecode Viewer are organized in a hierarchical tree structure, with the root node labeled "Loaded Files:". Each loaded resource container (JAR, APK, etc.) becomes a child of this root, and its contents are displayed as children of that node.

```mermaid
graph TD
    Root["Loaded Files:"] --> Container1["example.jar"]
    Root --> Container2["example.apk"]
    
    Container1 --> PackageA["com"]
    PackageA --> PackageB["example"]
    PackageB --> PackageC["package"]
    PackageC --> ClassA["ExampleClass.class"]
    PackageC --> ClassB["AnotherClass.class"]
    
    Container1 --> ResourceA["resources"]
    ResourceA --> ResourceB["images"]
    ResourceB --> ImageA["logo.png"]
    
    Container2 --> DecodedResources["Decoded Resources"]
    Container2 --> Dex["classes.dex"]
    DecodedResources --> AndroidManifest["AndroidManifest.xml"]
```

The tree structure is built recursively by the `buildTree` method in `ResourceListPane`. For class files, the path segments are split by `/` and represented as nested nodes, while other resource files are similarly organized based on their paths.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:158-221]()

## Resource Types and Icons

Bytecode Viewer distinguishes between different types of resources and provides appropriate icons for visual identification. The `ResourceType` enum defines various file types, and the `ResourceListIconRenderer` ensures the correct icon is displayed for each node in the tree.

```mermaid
classDiagram
    class ResourceType {
        <<enum>>
        +CLASS_FILE
        +JAVA_ARCHIVE
        +ZIP_ARCHIVE
        +ANDROID_ARCHIVE
        +IMAGE_FILE
        +CONFIG_TEXT_FILE
        +JAVA_FILE
        +TEXT_FILE
        +CPP_FILE
        +CSHARP_FILE
        +BAT_FILE
        +SH_FILE
        +getIcon() Icon
    }
    
    class ResourceListIconRenderer {
        +getTreeCellRendererComponent(...) Component
        +cacheNodeIcon(ResourceTreeNode, Icon) void
    }
    
    class IconResources {
        +classIcon Icon
        +jarIcon Icon
        +zipIcon Icon
        +androidIcon Icon
        +imageIcon Icon
        +configIcon Icon
        +javaIcon Icon
        +textIcon Icon
        +folderIcon Icon
        +packagesIcon Icon
        +...
    }
    
    ResourceListIconRenderer --> ResourceType : uses
    ResourceType --> IconResources : references
```

The system supports various resource types, including:
- Class files (.class)
- Java archives (.jar, .war, .ear)
- ZIP archives (.zip)
- Android archives (.apk, .dex)
- Images (.png, .jpg, etc.)
- Configuration files (.properties, .xml, etc.)
- Source code files (.java, .cpp, etc.)
- Text files (.txt, .md, etc.)

Each resource type has a dedicated icon that helps users quickly identify the file type in the navigation tree.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceType.java:30-84](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListIconRenderer.java:37-149](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/IconResources.java:41-121]()

## Navigation and Interaction

### Opening Resources

When a user clicks on a resource in the tree, the `openPath` method is called to handle the resource:

```mermaid
flowchart TD
    MouseClick["Mouse Click on Resource"] --> GetPath["Get Tree Path"]
    GetPath --> PathValid{"Is Path Valid?"}
    PathValid -- No --> End["End"]
    PathValid -- Yes --> BuildName["Build Resource Name"]
    BuildName --> GetContainer["Get Resource Container"]
    GetContainer --> GetContent["Get Resource Content"]
    GetContent --> IsClassFile{"Is Class File?"}
    IsClassFile -- Yes --> AddClassResource["Add Class Resource to Workspace"]
    IsClassFile -- No --> IsOtherResource{"Is Other Resource?"}
    IsOtherResource -- Yes --> AddFileResource["Add File Resource to Workspace"]
    IsOtherResource -- No --> End
```

The system determines the appropriate way to display the resource based on its type:
- Class files (.class) are decompiled and shown in the ClassViewer
- Other files (images, text, etc.) are displayed in the FileViewer
- Known file types that can be imported through external applications are handled specially

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:320-405]()

### Context Menu

Right-clicking on a resource in the tree displays a context menu with operations relevant to the selected resource. The context menu is built by the `ContextMenu` class and provides operations such as:
- Quick decompilation with different decompilers
- Saving resources
- Deleting resources
- Copy operations

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:78-85](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:452-467]()

### Tree Expansion

The Resource Navigation pane provides buttons to expand or collapse all nodes in the tree:
- The "Open" button expands all nodes in the tree
- The "Close" button collapses all nodes except the root

This functionality is implemented through the `expandAll` method, which traverses the tree recursively to expand or collapse nodes.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:469-481](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:224-248]()

## Quick Search Functionality

The Resource Navigation pane includes a Quick Search feature that allows users to quickly find resources without opening the search panel. The search field is located at the bottom of the navigation pane.

```mermaid
sequenceDiagram
    participant User
    participant QuickSearch as "Quick Search Field"
    participant SearchKeyAdapter
    participant ResourceTree
    
    User->>QuickSearch: Type search text
    QuickSearch->>SearchKeyAdapter: Key press event
    SearchKeyAdapter->>ResourceTree: Search for matching nodes
    ResourceTree-->>User: Highlight matching node
    
    User->>QuickSearch: Press Enter
    QuickSearch->>SearchKeyAdapter: Enter key event
    SearchKeyAdapter->>ResourceTree: Navigate to next match
    ResourceTree-->>User: Select matching node
```

Features of the Quick Search:
- Searches for file names in the resource tree
- Options for exact path matching and case sensitivity
- Auto-open option to automatically open matching resources
- Keyboard shortcuts for focusing the search field (Ctrl+F)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:72](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:539-567]()

## Integration with Search System

In addition to the Quick Search in the Resource Navigation pane, Bytecode Viewer also offers a more comprehensive search system through the Search Box pane. This system allows searching across all resources using different search types:

```mermaid
classDiagram
    class SearchBoxPane {
        +treeRoot TranslatedDefaultMutableTreeNode
        +tree JTree
        +typeBox JComboBox<SearchType>
        +searchRadiusBox JComboBox<SearchRadius>
        +search JButton
        +search() void
    }
    
    class SearchType {
        <<enum>>
        +STRINGS
        +REGEX
        +METHOD_CALL
        +FIELD_CALL
        +MEMBER_WITH_ANNOTATION
        +panel SearchPanel
    }
    
    class SearchRadius {
        <<enum>>
        +ALL_CLASSES
        +CURRENT_CLASS
    }
    
    class SearchPanel {
        <<interface>>
        +getPanel() JPanel
        +search(ResourceContainer, String, ClassNode, boolean) void
    }
    
    class LDCSearch {
        +search(ResourceContainer, String, ClassNode, boolean) void
    }
    
    class RegexSearch {
        +search(ResourceContainer, String, ClassNode, boolean) void
    }
    
    class MethodCallSearch {
        +search(ResourceContainer, String, ClassNode, boolean) void
    }
    
    SearchBoxPane --> SearchType
    SearchBoxPane --> SearchRadius
    SearchType --> SearchPanel
    LDCSearch ..|> SearchPanel
    RegexSearch ..|> SearchPanel
    MethodCallSearch ..|> SearchPanel
```

The search system supports various search types:
- String search (LDCSearch) - Search for string constants
- Regex search - Search using regular expressions
- Method call search - Find method invocations
- Field call search - Find field accesses
- Member with annotation search - Find annotated class members

Search results are displayed in a tree structure, and clicking on a result opens the corresponding resource in the workspace.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java:46-242](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchType.java:28-48](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/LDCSearch.java:43-122](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/RegexSearch.java:49-113](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MethodCallSearch.java:44-151]()

## Adding and Removing Resources

The Resource Navigation system provides methods to add and remove resources from the tree:

```mermaid
flowchart TD
    subgraph "Adding Resources"
        AddContainer["addResourceContainer(ResourceContainer)"] --> CreateNode["Create Root Node"]
        CreateNode --> BuildTree["Build Tree Structure"]
        BuildTree --> SortTree["Sort Tree Nodes"]
        SortTree --> UpdateUI["Update UI"]
    end
    
    subgraph "Removing Resources"
        RemoveResource["removeResource(ResourceContainer)"] --> RemoveNode["Remove Node from Parent"]
        RemoveNode --> UpdateUIRemove["Update UI"]
    end
    
    subgraph "Resource Deletion"
        DeletePath["deletePath(TreePath)"] --> CheckPath["Check Path Validity"]
        CheckPath --> GetContainer["Get Resource Container"]
        GetContainer --> DeleteContainer["Delete Container"]
        DeleteContainer --> ClearMemory["Clear Resource Maps"]
        ClearMemory --> RemoveFromList["Remove from Resource List"]
    end
```

When resources are added, a new node is created in the tree, and its structure is built recursively. When resources are removed, the corresponding node is removed from the tree, and all associated resources are cleared from memory.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:134-156](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:152-156](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:410-436]()

## Resetting the Workspace

The Resource Navigation pane provides a method to reset the workspace, which removes all resources from the tree:

```java
public void resetWorkspace() {
    treeRoot.removeAllChildren();
    tree.repaint();
    tree.updateUI();
}
```

This method is called when the user resets the workspace or starts a new session.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:284-289]()

## Keyboard Navigation

The Resource Navigation pane supports keyboard navigation through the resource tree:
- Enter key: Opens the selected resource
- Typing characters: Activates the quick search and starts searching
- Ctrl+F: Focuses the quick search field

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:502-536]()

---

# Page: Code Display and Analysis

# Code Display and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsolePrintStream.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsolePrintStream.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JTextAreaOutputStream.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JTextAreaOutputStream.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/MethodsRenderer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/MethodsRenderer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/actions/GoToAction.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/actions/GoToAction.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/TabComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/TabComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/FileViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/FileViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ResourceViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ResourceViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ArrayParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ArrayParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/AssignParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/AssignParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ConditionalParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ConditionalParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/FieldAccessParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/FieldAccessParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MethodCallParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MethodCallParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MyVoidVisitor.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MyVoidVisitor.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParameterParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParameterParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParserUtil.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParserUtil.java)

</details>



The Code Display and Analysis system in Bytecode Viewer (BCV) is responsible for rendering decompiled or disassembled Java bytecode in the user interface, allowing users to analyze and navigate through code, and providing tools for understanding code structure and relationships. This page explains how the system displays code from different decompilers, processes code content for analysis, and provides interactive features like code navigation and element highlighting.

For related functionality about searching within code resources, see [Search Functionality](#3.4).

## Core Components

The Code Display and Analysis system consists of several key components that work together to provide a feature-rich code viewing experience:

```mermaid
classDiagram
    class BytecodeViewPanel {
        +Decompiler decompiler
        +int panelIndex
        +createPane(ClassViewer)
        +updatePane(ClassViewer, byte[], JButton, boolean)
        +compiler: Compiler
    }
    
    class BytecodeViewPanelUpdater {
        +processDisplay()
        +buildTextArea(Decompiler, String)
        +synchronizePane()
        +markOccurrences()
        +SearchableRSyntaxTextArea updateUpdaterTextArea
    }
    
    class ClassViewer {
        +BytecodeViewPanel bytecodeViewPanel1
        +BytecodeViewPanel bytecodeViewPanel2
        +BytecodeViewPanel bytecodeViewPanel3
        +resetDivider()
        +selectMethod()
        +List~MethodParser~ methods
    }
    
    class SearchableRSyntaxTextArea {
        +getScrollPane()
        +getText()
        +getCaretPosition()
    }
    
    class ClassFileContainer {
        +NavigableMap fieldMembers
        +NavigableMap methodMembers
        +NavigableMap methodLocalMembers
        +NavigableMap methodParameterMembers
        +NavigableMap classReferences
        +parse()
    }
    
    class GoToAction {
        +actionPerformed(ActionEvent)
        +openClass(String, boolean, boolean)
        +moveCursor(int, int)
    }
    
    ClassViewer "1" --> "1..3" BytecodeViewPanel : contains
    BytecodeViewPanel "1" --> "1" BytecodeViewPanelUpdater : has
    BytecodeViewPanelUpdater "1" --> "1" SearchableRSyntaxTextArea : updates
    BytecodeViewPanelUpdater --> ClassFileContainer : uses
    SearchableRSyntaxTextArea --> GoToAction : uses
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java:53-103](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:65-78](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java:28-42]()

## Display Process Flow

The following diagram illustrates the process flow when a user opens a class file for viewing and analysis:

```mermaid
sequenceDiagram
    participant User
    participant ClassViewer
    participant BytecodeViewPanel
    participant BytecodeViewPanelUpdater
    participant Decompiler
    participant ClassFileContainer
    participant TextArea

    User->>ClassViewer: Select class file
    ClassViewer->>ClassViewer: setPanes()
    ClassViewer->>BytecodeViewPanel: createPane()
    ClassViewer->>BytecodeViewPanel: updatePane(bytes, isEditable)
    BytecodeViewPanel->>BytecodeViewPanelUpdater: new(panel, bytes, button, editable)
    BytecodeViewPanelUpdater->>BytecodeViewPanelUpdater: startNewThread()
    BytecodeViewPanelUpdater->>BytecodeViewPanelUpdater: processDisplay()
    
    alt If regular decompiler
        BytecodeViewPanelUpdater->>Decompiler: decompileClassNode(classNode, bytes)
        Decompiler-->>BytecodeViewPanelUpdater: decompiled source
        BytecodeViewPanelUpdater->>ClassFileContainer: new(name, source)
        ClassFileContainer->>ClassFileContainer: parse()
        BytecodeViewPanelUpdater->>BytecodeViewPanelUpdater: buildTextArea(decompiler, source)
        BytecodeViewPanelUpdater->>TextArea: configure and add to panel
        BytecodeViewPanelUpdater->>BytecodeViewPanelUpdater: synchronizePane()
    else If hex viewer
        BytecodeViewPanelUpdater->>BytecodeViewPanel: Add HexViewer
    end
    
    ClassViewer->>ClassViewer: resetDivider()
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:90-166](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java:72-142]()

## Code Analysis Features

The Code Display and Analysis system provides several key features for analyzing and understanding code:

### Code Element Analysis and Highlighting

One of the core features is the ability to highlight and navigate between related code elements:

```mermaid
flowchart TD
    subgraph "User Interaction"
        click["Select code element"]
        navigate["Navigate to declaration"]
    end
    
    subgraph "Element Tracking"
        parse["Parse code structure (JavaParser)"]
        resolve["Resolve symbol references"]
        mark["Mark occurrences of element"]
    end
    
    subgraph "Storage"
        container["ClassFileContainer"]
        locations["Element locations
        - Fields
        - Methods
        - Parameters
        - Local Variables
        - Class References"]
    end
    
    click --> mark
    navigate --> "GoToAction"
    parse --> resolve
    resolve --> container
    container --> locations
    locations --> mark
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:506-735](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java:31-42]()

### Element Types and Tracking

The system tracks various types of code elements for analysis and navigation:

| Element Type | Description | Storage in `ClassFileContainer` |
|--------------|-------------|--------------------------------|
| Fields | Class member variables | `fieldMembers` |
| Methods | Class methods and constructors | `methodMembers` |
| Parameters | Method parameters | `methodParameterMembers` |
| Local Variables | Variables declared within methods | `methodLocalMembers` |
| Class References | References to other classes | `classReferences` |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java:31-35]()

### Method Navigation

The system extracts method information from decompiled code and provides an easy way to navigate between methods:

```mermaid
flowchart TD
    subgraph "Method Extraction"
        parse["Parse decompiled source"]
        regex["Apply regex to find methods"]
        store["Store method information"]
    end
    
    subgraph "UI Components"
        dropdown["Method dropdown"]
        caret["Caret position listener"]
        viewport["Viewport change listener"]
    end
    
    subgraph "Navigation"
        select["Select method from dropdown"]
        jump["Jump to method in code"]
        sync["Synchronize across panels"]
    end
    
    parse --> regex
    regex --> store
    store --> dropdown
    select --> jump
    jump --> sync
    caret --> sync
    viewport --> sync
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:339-400](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/MethodsRenderer.java:34-66]()

## Multiple View Management

A key feature of Bytecode Viewer is the ability to view a class using multiple decompilers simultaneously:

```mermaid
flowchart TD
    subgraph "User Configuration"
        select["Select decompilers for panes"]
        paneConfig["Configure panel layout"]
    end
    
    subgraph "ClassViewer Layout"
        check1["Check bytecodeViewPanel1 decompiler"]
        check2["Check bytecodeViewPanel2 decompiler"]
        check3["Check bytecodeViewPanel3 decompiler"]
        layout["Determine appropriate layout"]
    end
    
    subgraph "Panel Arrangements"
        single["Single panel display"]
        split2["Two-panel split view"]
        split3["Three-panel split view"]
    end
    
    select --> check1
    select --> check2
    select --> check3
    check1 --> layout
    check2 --> layout
    check3 --> layout
    layout --> single
    layout --> split2
    layout --> split3
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ClassViewer.java:282-366]()

## View Synchronization

When multiple panels are displayed, the system can synchronize them to provide a consistent viewing experience:

### Position Synchronization

```mermaid
sequenceDiagram
    participant VP1 as Viewport Panel 1
    participant TA1 as Text Area 1
    participant Sync as SynchronizationSystem
    participant TA2 as Text Area 2
    participant VP2 as Viewport Panel 2
    
    VP1->>Sync: viewportChanged
    Sync->>TA1: getCurrentPosition
    TA1-->>Sync: activeViewLine
    
    alt If synchronized viewing enabled
        Sync->>TA1: getMethod(activeViewLine)
        TA1-->>Sync: activeMethod
        Sync->>TA2: findMethod(activeMethod)
        TA2-->>Sync: correspondingLine
        Sync->>VP2: setViewPosition(correspondingLine)
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:240-325]()

### Method Selection Synchronization

```mermaid
sequenceDiagram
    participant User
    participant Panel1 as BytecodeViewPanel 1
    participant CV as ClassViewer
    participant Panel2 as BytecodeViewPanel 2
    participant Panel3 as BytecodeViewPanel 3
    
    User->>Panel1: selectMethod(line)
    Panel1->>CV: caretUpdate
    CV->>Panel1: methods.findActiveMethod(line)
    
    alt If synchronized viewing enabled
        CV->>Panel2: selectMethod(method)
        CV->>Panel3: selectMethod(method)
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:199-237]()

## Code Navigation and Go-To Action

One of the powerful features is the ability to navigate to declarations of code elements:

```mermaid
flowchart TD
    subgraph "User Actions"
        click["Ctrl+Click on code element"]
        hotkey["Press Ctrl+B"]
    end
    
    subgraph "Element Resolution"
        token["Get token at cursor position"]
        typeCheck["Determine element type"]
    end
    
    subgraph "Navigation"
        sameCls["Navigate within same class"]
        diffCls["Open other class"]
        locate["Locate declaration"]
        highlight["Highlight declaration"]
    end
    
    click --> "GoToAction"
    hotkey --> "GoToAction"
    "GoToAction" --> token
    token --> typeCheck
    
    typeCheck -->|Field| field["Check if field"]
    typeCheck -->|Method| method["Check if method"]
    typeCheck -->|Class| class["Check if class"]
    
    field --> sameCls
    field --> diffCls
    method --> sameCls
    method --> diffCls
    class --> diffCls
    
    sameCls --> locate
    diffCls --> locate
    locate --> highlight
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/actions/GoToAction.java:29-431]()

## Text Area Setup and Configuration

The system creates and configures specialized text areas for displaying code:

```mermaid
flowchart TD
    subgraph "Text Area Creation"
        create["Create SearchableRSyntaxTextArea"]
        theme["Apply theme configuration"]
        style["Set syntax highlighting style"]
    end
    
    subgraph "Feature Configuration"
        folding["Enable code folding"]
        search["Add search panel"]
        error["Add error stripe"]
        goto["Configure go-to action"]
    end
    
    subgraph "Interaction Setup"
        mouse["Add mouse listeners"]
        keyboard["Add keyboard shortcuts"]
        caret["Add caret listeners"]
    end
    
    create --> theme
    theme --> style
    style --> folding
    folding --> search
    search --> error
    error --> goto
    goto --> mouse
    mouse --> keyboard
    keyboard --> caret
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:403-504]()

## Non-Class File Handling

While the main focus is on class files, the system also handles viewing of non-class files:

| File Type | Handling Method | Features |
|-----------|----------------|----------|
| Images | Rendered directly | Zoom in/out with mouse wheel |
| Binary files | Hex viewer | Shows byte values and ASCII representation |
| Text files | Syntax-highlighted editor | Based on file extension |
| Unknown types | Text or hex view | Based on content heuristics |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/FileViewer.java:55-175]()

## Special Handling By Decompiler Type

The system handles different decompiler outputs in specialized ways:

```mermaid
flowchart TD
    subgraph "Decompiler Selection"
        select["Select decompiler for panel"]
    end
    
    subgraph "Special Handling"
        hex["Hexcode Viewer"]
        bytecode["Bytecode Disassembler"]
        java["Java Decompilers"]
    end
    
    subgraph "Display Configuration"
        hexView["Create HexViewer"]
        tokenMaker["Custom TokenMaker for bytecode"]
        syntax["Java syntax highlighting"]
    end
    
    select --> check["Check decompiler type"]
    check -->|HEX_VIEWER| hex
    check -->|BYTECODE_DISASSEMBLER| bytecode
    check -->|Java decompilers| java
    
    hex --> hexView
    bytecode --> tokenMaker
    java --> syntax
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:96-146](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:416-425]()

## Code Highlighting and Analysis Process

The following diagram illustrates how code elements are analyzed and highlighted:

```mermaid
flowchart TD
    subgraph "User Actions"
        moveCaret["Move caret in text"]
    end
    
    subgraph "Token Analysis"
        getToken["Get token at caret position"]
        resolve["Determine token type"]
    end
    
    subgraph "Marking Process"
        field["Mark field occurrences"]
        method["Mark method occurrences"]
        param["Mark parameter occurrences"]
        local["Mark local variable occurrences"]
        cls["Mark class occurrences"]
    end
    
    subgraph "Visual Feedback"
        stripe["Update error stripe"]
        highlight["Apply highlighting"]
    end
    
    moveCaret --> "MarkerCaretListener"
    "MarkerCaretListener" --> getToken
    getToken --> resolve
    
    resolve --> field
    resolve --> method
    resolve --> param
    resolve --> local
    resolve --> cls
    
    field --> highlight
    method --> highlight
    param --> highlight
    local --> highlight
    cls --> highlight
    
    highlight --> stripe
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:506-753]()

## Integration with Resource System

The Code Display and Analysis system integrates with the broader resource management system of Bytecode Viewer:

```mermaid
flowchart TD
    subgraph "Resource System"
        resource["Resource"]
        container["ResourceContainer"]
        bytes["Resource Bytes"]
    end
    
    subgraph "Code Display System"
        viewer["ClassViewer / FileViewer"]
        panel["BytecodeViewPanel"]
        updater["BytecodeViewPanelUpdater"]
    end
    
    subgraph "Analysis System"
        decompiler["Decompiler"]
        cfContainer["ClassFileContainer"]
        parser["JavaParser"]
    end
    
    resource --> container
    container --> bytes
    bytes --> viewer
    viewer --> panel
    panel --> updater
    updater --> decompiler
    decompiler --> cfContainer
    cfContainer --> parser
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ResourceViewer.java:33-77](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceContainer.java:38-148]()

## Conclusion

The Code Display and Analysis system is a sophisticated component of Bytecode Viewer that provides powerful tools for viewing and analyzing Java bytecode and decompiled source code. Through its integration of syntax highlighting, code navigation, element tracking, and multiple synchronized views, it enables users to effectively understand and work with Java class files and other resources.

---

# Page: Search Functionality

# Search Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/api/ASMResourceUtil.java](src/main/java/the/bytecode/club/bytecodeviewer/api/ASMResourceUtil.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/api/BCV.java](src/main/java/the/bytecode/club/bytecodeviewer/api/BCV.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableJTextArea.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableJTextArea.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableRSyntaxTextArea.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableRSyntaxTextArea.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/VisibleComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/VisibleComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceTree.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceTree.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceTreeNode.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceTreeNode.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/SearchKeyAdapter.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/SearchKeyAdapter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/PerformSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/PerformSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchRadius.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchRadius.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchType.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchType.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ComponentViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/viewer/ComponentViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/FieldCallSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/FieldCallSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/LDCSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/LDCSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MemberWithAnnotationSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MemberWithAnnotationSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MethodCallSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MethodCallSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/RegexSearch.java](src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/RegexSearch.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/MethodParser.java](src/main/java/the/bytecode/club/bytecodeviewer/util/MethodParser.java)

</details>



This page documents the various search capabilities of Bytecode Viewer (BCV). Search in BCV is implemented across multiple levels: file navigation, bytecode analysis, and text search within displayed code. These features enable users to locate and analyze specific code elements or patterns across loaded resources.

## 1. Overview of Search Capabilities

Bytecode Viewer provides several search mechanisms:

1. **Resource Navigation Search** - Quick file search in the resource navigation pane
2. **Bytecode/Class Analysis Search** - Search across bytecode for strings, patterns, method calls, etc.
3. **In-Text Search** - Search within displayed code views

```mermaid
flowchart TD
    subgraph "Search Mechanisms"
        ResourceSearch["Resource Navigation Search"]
        BytecodeSearch["Bytecode Analysis Search"]
        TextSearch["In-Text Search"]
    end
    
    subgraph "Search Components"
        QuickSearch["Quick File Search"]
        SearchBox["Search Box Pane"]
        TextAreaSearch["Text Area Search Panel"]
    end
    
    ResourceSearch --> QuickSearch
    BytecodeSearch --> SearchBox
    TextSearch --> TextAreaSearch
    
    QuickSearch --> |"locate files"| Files
    SearchBox --> |"analyze bytecode"| ClassNodes
    TextAreaSearch --> |"find in text"| CodeDisplay
    
    subgraph "Searchable Content"
        Files["Loaded Resources"]
        ClassNodes["Class Bytecode"]
        CodeDisplay["Displayed Code"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:61-569](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java:46-244](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableRSyntaxTextArea.java:41-211]()

## 2. Resource Navigation Search

The resource navigation pane includes a "Quick file search" feature that allows users to locate and navigate to specific resources within the loaded files.

### 2.1 Quick Search Interface

Located at the bottom of the resource list pane, the quick search includes:
- A search text field
- Options for exact path matching
- Case sensitivity toggle
- Auto-open option

```mermaid
classDiagram
    class ResourceListPane {
        +JTextField quickSearch
        +JCheckBox exact
        +JCheckBox caseSensitive
        +JCheckBox autoOpen
        +SearchKeyAdapter search
        +attachQuickSearchListeners()
    }
    
    class SearchKeyAdapter {
        +keyPressed(KeyEvent)
    }
    
    ResourceListPane --> SearchKeyAdapter
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java:65-73](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/SearchKeyAdapter.java:32-175]()

### 2.2 Search Behavior

The resource navigation search works as follows:

1. User enters a search term in the quick search field
2. Upon pressing Enter, the `SearchKeyAdapter` handles the search:
   - Exact path search: finds exact matches in the resource tree
   - Non-exact search: finds resources containing the search term
3. The matching resource is highlighted and, if auto-open is enabled, opened automatically

This search functionality is particularly useful for navigating large JAR files or projects with many classes.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/SearchKeyAdapter.java:44-174]()

## 3. Bytecode Analysis Search

The dedicated Search Box Pane provides more advanced search capabilities for analyzing bytecode.

### 3.1 Search Box Interface

```mermaid
flowchart TD
    subgraph "SearchBoxPane"
        SearchOptions["Search Options"]
        SearchRadius["Search Radius"]
        SearchType["Search Type"]
        SearchPanel["Search Type Panel"]
        ResultTree["Results Tree"]
    end
    
    SearchType --> |"selects"| SearchPanel
    SearchOptions --> ExactMatch["Exact Match"]
    SearchOptions --> SearchButton["Search Button"]
    
    SearchButton --> |"triggers"| Search
    
    Search --> |"populates"| ResultTree
    ResultTree --> |"double-click"| OpenResource["Open in Editor"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java:46-167]()

### 3.2 Search Types

Bytecode Viewer supports several types of searches for analyzing bytecode:

| Search Type | Description | Implementation Class |
|-------------|-------------|---------------------|
| Strings | Searches for string constants (LDC instructions) | `LDCSearch` |
| Regex | Searches using regular expressions | `RegexSearch` |
| Method Call | Searches for method invocations | `MethodCallSearch` |
| Field Call | Searches for field access | `FieldCallSearch` |
| Member With Annotation | Searches for annotated members | `MemberWithAnnotationSearch` |

Each search type has a dedicated panel that appears when the type is selected, allowing users to input search parameters specific to that type.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchType.java:28-49](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/LDCSearch.java:43-122](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/RegexSearch.java:49-113](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MethodCallSearch.java:44-151](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/FieldCallSearch.java:33-96](), [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MemberWithAnnotationSearch.java:44-105]()

### 3.3 Search Radius

Users can specify the scope of the search:

- **All Classes**: Search across all loaded resources
- **Current Class**: Search only within the currently active class

When "All Classes" is selected, the search is executed in a background thread to prevent the UI from freezing during lengthy operations.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchRadius.java:25-43](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/PerformSearch.java:36-67]()

### 3.4 Search Results 

Search results are displayed in a tree view within the search box pane:

1. Each search result appears as a node in the results tree
2. Left-clicking a result opens it in the editor
3. Right-clicking a result shows a context menu with additional options

```mermaid
sequenceDiagram
    participant User
    participant SearchBoxPane
    participant SearchType
    participant ResourceContainer
    participant ResultsTree
    
    User->>SearchBoxPane: Select search type
    User->>SearchBoxPane: Configure search parameters
    User->>SearchBoxPane: Click "Search"
    
    alt Search All Classes
        SearchBoxPane->>PerformSearch: Start background thread
        PerformSearch->>SearchType: Execute search on all resources
    else Search Current Class
        SearchBoxPane->>SearchType: Execute on current class only
    end
    
    SearchType->>ResourceContainer: Search for pattern
    ResourceContainer-->>SearchType: Return matches
    SearchType->>ResultsTree: Add results as tree nodes
    ResultsTree-->>User: Display results
    
    User->>ResultsTree: Click result
    ResultsTree->>BytecodeViewer: Open resource
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java:127-164](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/PerformSearch.java:36-67]()

## 4. In-Text Search

Bytecode Viewer provides text search capabilities within the code display panels through two specialized components: `SearchableRSyntaxTextArea` and `SearchableJTextArea`.

### 4.1 Text Search Interface

Both components provide similar search functionality:
- Search field at the top of the text area
- Next/Previous navigation buttons
- Case sensitivity option
- Keyboard shortcut (Ctrl+F) to focus the search field

```mermaid
classDiagram
    class SearchableRSyntaxTextArea {
        +TextAreaSearchPanel textAreaSearchPanel
        +search(String, boolean, boolean)
        +highlight(String, boolean)
    }
    
    class SearchableJTextArea {
        +JTextField searchInput
        +JCheckBox caseSensitiveSearch
        +search(String, boolean, boolean)
        +highlight(String, boolean)
    }
    
    class JTextAreaUtils {
        +search(JTextComponent, String, boolean, boolean)
        +highlight(JTextComponent, String, boolean)
    }
    
    SearchableRSyntaxTextArea ..> JTextAreaUtils
    SearchableJTextArea ..> JTextAreaUtils
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableRSyntaxTextArea.java:41-211](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableJTextArea.java:42-164]()

### 4.2 Search Features

Text search in BCV includes:

1. **Incremental search**: Results are highlighted as you type
2. **Navigation**: Move between search results with next/previous buttons
3. **Highlighting**: All matches are highlighted in the text
4. **Case sensitivity**: Option to match case or ignore case

When a search is performed, the text area scrolls to the found occurrence and highlights it. The search functionality is available in all code view panels.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableRSyntaxTextArea.java:125-133](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableJTextArea.java:101-109]()

## 5. Search Implementation Details

### 5.1 String/LDC Search

The LDC (Load Constant) search locates string constants in bytecode:

1. Scans through method instructions looking for `LdcInsnNode` nodes
2. Checks if the constant matches the search criteria
3. For each match, creates a result node with class, method, and string information
4. Also checks field initialization values

```java
// Simplified implementation of LDC search
for (MethodNode method : node.methods) {
    for (AbstractInsnNode insnNode : method.instructions) {
        if (insnNode instanceof LdcInsnNode) {
            LdcInsnNode ldcNode = (LdcInsnNode) insnNode;
            String ldcString = ldcNode.cst.toString();
            
            // Check for match based on search criteria
            if (ldcString.contains(searchText)) {
                // Add to search results
            }
        }
    }
}
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/LDCSearch.java:75-121]()

### 5.2 Method Call Search

The Method Call search locates method invocations in bytecode:

1. Searches for `MethodInsnNode` nodes in method instructions
2. Filters based on owner (class), name, and descriptor
3. Supports exact and partial matching based on user preference

```java
// Simplified implementation of Method Call search
for (MethodNode method : node.methods) {
    for (AbstractInsnNode insnNode : method.instructions) {
        if (insnNode instanceof MethodInsnNode) {
            MethodInsnNode methodNode = (MethodInsnNode) insnNode;
            
            // Check if owner, name, and descriptor match search criteria
            if ((searchOwner == null || methodNode.owner.contains(searchOwner)) &&
                (searchName == null || methodNode.name.contains(searchName)) &&
                (searchDesc == null || methodNode.desc.contains(searchDesc))) {
                // Add to search results
            }
        }
    }
}
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/MethodCallSearch.java:92-144]()

### 5.3 Regex Search

The Regex search provides powerful pattern matching across bytecode:

1. Compiles a regular expression pattern from user input
2. Uses `RegexInsnFinder` to scan method instructions
3. Adds matching methods to the search results

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/searching/impl/RegexSearch.java:82-111]()

## 6. Integration with Bytecode Viewer

### 6.1 Search Context Menu

Right-clicking on search results in the search box pane provides a context menu with options:

- Open in a new tab
- Decompile with a specific decompiler
- Copy information about the result

This allows for efficient navigation and analysis of search results.

```mermaid
flowchart TD
    SearchResult["Search Result"] --> |"Right-click"| ContextMenu
    
    subgraph "Context Menu"
        OpenTab["Open in New Tab"]
        DecompileWith["Decompile with..."]
        QuickEdit["Quick Edit"]
        Copy["Copy Information"]
    end
    
    DecompileWith --> Procyon["Procyon"]
    DecompileWith --> CFR["CFR"]
    DecompileWith --> FernFlower["FernFlower"]
    DecompileWith --> Krakatau["Krakatau"]
    DecompileWith --> JADX["JADX"]
    
    OpenTab --> ClassViewer["ClassViewer"]
    QuickEdit --> ClassViewer
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java:205-212](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java:217-241]()

### 6.2 Keyboard Shortcuts

Bytecode Viewer provides keyboard shortcuts for search operations:

- **Ctrl+F**: Focus the search field in text areas
- **Enter**: Navigate to the next search result
- **Ctrl+Mouse Wheel**: Zoom in/out of text (not directly search-related but useful when reviewing search results)

These shortcuts enhance productivity when performing search and analysis tasks.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableRSyntaxTextArea.java:75-89](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableJTextArea.java:71-84]()

## 7. Summary

Bytecode Viewer's search functionality provides comprehensive tools for locating and analyzing code across multiple levels:

1. **Resource Navigation**: Quickly find and open files in the loaded resources
2. **Bytecode Analysis**: Search for strings, patterns, method calls, and other elements in the bytecode
3. **Text Search**: Find and navigate to specific text within the code display

These capabilities work together to create a powerful environment for Java and Android reverse engineering, allowing users to efficiently locate and analyze specific parts of code across complex applications.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcelist/ResourceListPane.java](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourcesearch/SearchBoxPane.java](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SearchableRSyntaxTextArea.java]()

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java](src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java](src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java)

</details>



The Decompilation System of Bytecode Viewer (BCV) provides the core functionality for translating Java bytecode back into readable source code or disassembled formats. This page documents the architecture, components, and workflow of BCV's decompilation system. For information about specific decompilers and their configuration options, see [Supported Decompilers](#4.1).

## Purpose and Scope

The decompilation system serves as an abstraction layer that integrates multiple third-party decompilers and disassemblers into a unified interface. It provides:

1. A common API for invoking different decompilers
2. Management of temporary files required for decompilation
3. Integration with the UI for displaying decompiled code
4. Command-line interface for batch decompilation
5. Error handling and reporting

## Architecture Overview

### Decompilation System Architecture

```mermaid
classDiagram
    class AbstractDecompiler {
        <<abstract>>
        #String decompilerName
        #String decompilerNameProgrammatic
        +AbstractDecompiler(String decompilerName, String decompilerNameProgrammatic)
        +String getDecompilerName()
        +String getDecompilerNameProgrammatic()
        +String decompileClassNode(ClassNode, byte[]) String
        +void decompileToZip(String sourceJar, String zipName)
        #void decompileToZipFallBack(String sourceJar, String zipName)
    }
    
    class Decompiler {
        <<enum>>
        NONE
        PROCYON_DECOMPILER
        CFR_DECOMPILER
        FERNFLOWER_DECOMPILER
        BYTECODE_DISASSEMBLER
        HEXCODE_VIEWER
        SMALI_DISASSEMBLER
        KRAKATAU_DECOMPILER
        KRAKATAU_DISASSEMBLER
        JD_DECOMPILER
        JADX_DECOMPILER
        ASM_DISASSEMBLER
        ASMIFIER_CODE_GEN
        JAVAP_DISASSEMBLER
        -AbstractDecompiler decompiler
        +AbstractDecompiler getDecompiler()
        +String getDecompilerName()
        +String getDecompilerNameProgrammatic()
    }
    
    class ProcyonDecompiler {
        +ProcyonDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
        +DecompilerSettings getDecompilerSettings()
    }
    
    class FernFlowerDecompiler {
        +FernFlowerDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
        -String[] generateMainMethod(String, String)
    }
    
    class CFRDecompiler {
        +CFRDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
        +Options generateOptions()
    }
    
    class JDGUIDecompiler {
        +JDGUIDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class JADXDecompiler {
        +JADXDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class KrakatauDecompiler {
        +KrakatauDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class KrakatauDisassembler {
        +KrakatauDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class SmaliDisassembler {
        +SmaliDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class BytecodeDisassembler {
        +BytecodeDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class JavapDisassembler {
        +JavapDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class DecompilerSelectionPane {
        -int paneID
        -JMenu menu
        -ButtonGroup group
        -List~DecompilerViewComponent~ components
        +DecompilerSelectionPane(int paneID)
        +void setDefault()
        +Decompiler getSelectedDecompiler()
        +void setSelectedDecompiler(Decompiler)
        +boolean isPaneEditable()
    }
    
    Decompiler --> AbstractDecompiler : references
    AbstractDecompiler <|-- ProcyonDecompiler : implements
    AbstractDecompiler <|-- FernFlowerDecompiler : implements
    AbstractDecompiler <|-- CFRDecompiler : implements
    AbstractDecompiler <|-- JDGUIDecompiler : implements
    AbstractDecompiler <|-- JADXDecompiler : implements
    AbstractDecompiler <|-- KrakatauDecompiler : implements
    AbstractDecompiler <|-- KrakatauDisassembler : implements
    AbstractDecompiler <|-- SmaliDisassembler : implements
    AbstractDecompiler <|-- BytecodeDisassembler : implements
    AbstractDecompiler <|-- JavapDisassembler : implements
    DecompilerSelectionPane --> Decompiler : uses
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java]()

### Decompilation Process Flow

```mermaid
flowchart TD
    subgraph "UI Selection"
        A["User selects decompiler via DecompilerSelectionPane"]
        B["DecompilerSelectionPane.getSelectedDecompiler()"]
        C["Decompiler enum instance"]
    end
    
    subgraph "Core Decompilation"
        D["Get AbstractDecompiler implementation via Decompiler.getDecompiler()"]
        E["Call decompileClassNode(ClassNode, byte[])"]
        F["Create temporary files"]
        G["Process class with decompiler-specific logic"]
        H["Read decompilation result"]
        I["Clean up temporary files"]
    end
    
    subgraph "Result Handling"
        J["Return decompiled source code"]
        K["Display in BytecodeViewPanel"]
        L["Handle any errors"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    E -- "Error" --> L
    L --> K
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:64-124](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:64-200]()

## Decompiler Interface

The decompilation system is built around two key components:

1. **AbstractDecompiler**: An abstract class that defines the interface for all decompilers
2. **Decompiler**: An enum that contains all supported decompilers and provides access to them

### AbstractDecompiler

`AbstractDecompiler` is the abstract base class that all decompiler implementations extend. It defines the common interface for decompilation operations:

```java
public abstract class AbstractDecompiler {
    // Decompiles a single class node and returns the source code
    public abstract String decompileClassNode(ClassNode cn, byte[] bytes);
    
    // Decompiles a JAR file to a ZIP file containing decompiled sources
    public abstract void decompileToZip(String sourceJar, String zipName);
}
```

Each implementation of `AbstractDecompiler` provides specific logic for its decompiler, handling temporary files, executing the decompiler, and capturing the output.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:55-57](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:53-59]()

### Decompiler Enum

The `Decompiler` enum defines all the decompilers and disassemblers available in the system:

```java
public enum Decompiler {
    NONE(null),
    PROCYON_DECOMPILER(new ProcyonDecompiler()),
    CFR_DECOMPILER(new CFRDecompiler()),
    FERNFLOWER_DECOMPILER(new FernFlowerDecompiler()),
    BYTECODE_DISASSEMBLER(new BytecodeDisassembler()),
    HEXCODE_VIEWER(null),
    SMALI_DISASSEMBLER(new SmaliDisassembler()),
    KRAKATAU_DECOMPILER(new KrakatauDecompiler()),
    KRAKATAU_DISASSEMBLER(new KrakatauDisassembler()),
    JD_DECOMPILER(new JDGUIDecompiler()),
    JADX_DECOMPILER(new JADXDecompiler()),
    ASM_DISASSEMBLER(new ASMDisassembler()),
    ASMIFIER_CODE_GEN(new ASMifierGenerator()),
    JAVAP_DISASSEMBLER(new JavapDisassembler());

    // Get the AbstractDecompiler implementation
    public AbstractDecompiler getDecompiler() {
        return decompiler;
    }
}
```

Each enum value holds a reference to its corresponding `AbstractDecompiler` implementation (except for `NONE` and `HEXCODE_VIEWER`).

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:29-80]()

## Common Decompilation Pattern

Most decompiler implementations follow a similar pattern for the decompilation process:

1. Create temporary files for input and output
2. Write the bytecode to the input file
3. Execute the decompiler (either in-process or as an external process)
4. Read the decompiled source from the output file
5. Clean up temporary files
6. Handle any errors and return the result

This pattern can be seen in the implementation of `decompileClassNode` in various decompiler classes, such as `ProcyonDecompiler` and `FernFlowerDecompiler`.

### Example: ProcyonDecompiler Implementation

```mermaid
flowchart TD
    A["decompileClassNode() called"] --> B["Create temporary class file"]
    B --> C["Write bytecode to temporary file"]
    C --> D["Initialize Procyon decompiler"]
    D --> E["Configure decompilation settings"]
    E --> F["Decompile the class"]
    F --> G["Read and return decompiled source"]
    F -- "Error" --> H["Return error message"]
    G --> I["Cleanup temporary files"]
    H --> I
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:64-124]()

### Example: FernFlowerDecompiler Implementation

```mermaid
flowchart TD
    A["decompileClassNode() called"] --> B["Create temporary class file"]
    B --> C["Write bytecode to temporary file"]
    C --> D["Handle inner classes (if enabled)"]
    D --> E["Execute FernFlower decompiler"]
    E --> F["Read output Java file"]
    F --> G["Return decompiled source"]
    E -- "Error" --> H["Return error message"]
    G --> I["Cleanup temporary files"]
    H --> I
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:64-200]()

## External Process Decompilers

Some decompilers require execution as external processes, particularly those requiring Python or Java tools:

### Java Tool-based Decompilers

`JavapDisassembler` uses Java's built-in `javap` tool for disassembling bytecode:

```mermaid
flowchart TD
    A["JavapDisassembler.decompileClassNode() called"] --> B["Check if Java tools path is set"]
    B -- "Not set" --> C["Return error message"]
    B -- "Set" --> D["Create temporary class file"]
    D --> E["Load Java tools via URLClassLoader"]
    E --> F["Use reflection to invoke javap"]
    F --> G["Return disassembled output"]
    F -- "Error" --> H["Return error message"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:61-142]()

### Python-based Decompilers

`KrakatauDecompiler` and `KrakatauDisassembler` require Python 2.7:

```mermaid
flowchart TD
    A["KrakatauDecompiler.decompileClassNode() called"] --> B["Check if Python 2 is set"]
    B -- "Not set" --> C["Return error message"]
    B -- "Set" --> D["Check if JRE RT path is set"]
    D -- "Not set" --> E["Show dialog to set RT path"]
    D -- "Set" --> F["Create temporary jar file"]
    F --> G["Execute Python process with Krakatau script"]
    G --> H["Wait for process to complete"]
    H --> I["Read decompiled output file"]
    I --> J["Return decompiled source"]
    G -- "Error" --> K["Return error message"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java:54-161](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java:47-125]()

## External Resource Management

The decompilation system relies on various external resources, such as Java tools, Python interpreters, and RT libraries. These resources are managed by the `ExternalResources` class:

```mermaid
classDiagram
    class ExternalResources {
        -static ExternalResources SINGLETON
        +static ExternalResources getSingleton()
        +String getJavaCommand(boolean blockTillSelected)
        +boolean hasJavaToolsSet()
        +String getJavaTools(boolean blockTillSelected)
        +boolean hasSetPython2Command()
        +String getPython2Command(boolean blockTillSelected)
        +boolean hasSetPython3Command()
        +String getPython3Command(boolean blockTillSelected)
        +void rtCheck()
        +void selectPython2()
        +void selectPython3()
        +void selectJava()
        +void selectJavac()
        +void selectJRERTLibrary()
        +void selectJavaTools()
        +String findLibrary(String nameContains)
    }
    
    class Configuration {
        +static String python2
        +static boolean python2Extra
        +static String python3
        +static boolean python3Extra
        +static String rt
        +static String library
        +static String java
        +static String javac
        +static String javaTools
    }
    
    ExternalResources --> Configuration : uses
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java:42-378](), [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java:37-155]()

The `ExternalResources` class provides methods for:

1. Auto-detecting Java, Python, and other required tools
2. Checking if the necessary resources are set
3. Prompting the user to select resources when needed
4. Finding and managing libraries and dependencies

These capabilities ensure that external decompilers (like Krakatau) have the necessary resources to function properly.

## User Interface Integration

The decompilation system integrates with the Bytecode Viewer UI through components like `DecompilerSelectionPane` and `DecompilerViewComponent`:

### DecompilerSelectionPane

This component manages the selection of decompilers in the UI:

```mermaid
classDiagram
    class DecompilerSelectionPane {
        -int paneID
        -JMenu menu
        -ButtonGroup group
        -List~DecompilerViewComponent~ components
        +DecompilerSelectionPane(int paneID)
        +void setDefault()
        +void buildMenu()
        +Decompiler getSelectedDecompiler()
        +void setSelectedDecompiler(Decompiler)
        +boolean isPaneEditable()
        +void setPaneEditable(boolean)
    }
    
    class DecompilerViewComponent {
        -String name
        -JMenu menu
        -DecompilerComponentType type
        -Decompiler[] decompilers
        -JRadioButtonMenuItem java
        -JRadioButtonMenuItem bytecode
        -JCheckBoxMenuItem editable
        +DecompilerViewComponent(String, DecompilerComponentType, Decompiler...)
        +void addToGroup(ButtonGroup)
    }
    
    DecompilerSelectionPane --> DecompilerViewComponent : contains
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java:42-219](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java:35-123]()

The `DecompilerSelectionPane` creates a menu of decompiler options and manages the selection state. When a decompiler is selected, it provides methods to:

1. Get the selected decompiler (`getSelectedDecompiler()`)
2. Determine if the pane is editable (`isPaneEditable()`)
3. Set the default decompiler for each pane (`setDefault()`)

### Decompiler Categories

Bytecode Viewer organizes its decompilers into several categories:

| Category | Decompilers |
|----------|------------|
| Java Decompilers | Procyon, CFR, FernFlower, Krakatau, JD-GUI, JADX |
| Bytecode Disassemblers | Bytecode Disassembler, Smali, Krakatau Disassembler, Javap |
| Code Generators | ASMifier |
| Other Viewers | Hexcode Viewer |

Each category has different capabilities and UI representations, as seen in the `DecompilerViewComponent.DecompilerComponentType` enum:

```java
public enum DecompilerComponentType {
    JAVA,
    JAVA_NON_EDITABLE,
    BYTECODE,
    BYTECODE_NON_EDITABLE,
    JAVA_AND_BYTECODE,
    JAVA_AND_BYTECODE_NON_EDITABLE;
}
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java:114-122]()

## Command Line Interface

The decompilation system is also accessible through Bytecode Viewer's command-line interface, which allows for batch decompilation of files:

```mermaid
flowchart TD
    A["parseCommandLine() called"] --> B["Check for CLI commands"]
    B -- "Has commands" --> C["Process commands"]
    C --> D["Has decompile command?"]
    D -- "Yes" --> E["Execute decompilation"]
    D -- "No" --> F["Process other commands"]
    E --> G["Call decompileClassNode() or decompileToZip()"]
    G --> H["Save output to specified file"]
    H --> I["Exit application"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:97-207](), [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:209-505]()

The CLI provides options for:

1. Selecting the decompiler to use (`-decompiler`)
2. Specifying the input file (`-i`)
3. Specifying the output file (`-o`)
4. Selecting the target class to decompile (`-t`)
5. Getting a list of available decompilers (`-list`)

Example usage:
```
java -jar bytecodeviewer.jar -decompiler fernflower -i input.jar -o output.java -t com.example.MyClass
```

## Error Handling

The decompilation system has a robust error handling mechanism:

1. Each decompiler implementation catches exceptions during decompilation
2. Errors are formatted into informative messages including stack traces
3. Error messages are returned as strings that replace the decompiled code
4. Simulated errors can be enabled for testing via `Constants.DEV_FLAG_DECOMPILERS_SIMULATED_ERRORS`

Example error message format:
```
[Decompiler Name] ERROR! Please send the stacktrace to konloch@gmail.com

Suggested Fix: Click refresh class, if that doesn't work try another decompiler.

[Stack Trace]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:122-123](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:198-199]()

## Summary

The Decompilation System in Bytecode Viewer provides a unified framework for integrating multiple decompilers and disassemblers. By abstracting the common functionality while allowing for decompiler-specific implementations, it enables users to easily switch between different decompilation approaches for analyzing Java bytecode.

The system's architecture achieves a balance between flexibility and consistency, making it possible to add new decompilers with minimal changes to the codebase. The integration with both the UI and CLI provides multiple ways to access the decompilation functionality, catering to different usage scenarios.

---

# Page: Supported Decompilers

# Supported Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java)

</details>



This page documents the various decompilers and disassemblers integrated into Bytecode Viewer (BCV). For information about how the decompiler interface works internally, see [Decompiler Interface](#4.2).

## Overview

Bytecode Viewer incorporates multiple decompilers and disassemblers to provide users with different options for analyzing Java bytecode. Each decompiler has its own strengths and weaknesses, making certain decompilers better suited for specific situations. Having multiple decompilers available helps overcome the limitations of any single decompiler, providing more accurate source code reconstruction.

## Decompiler Architecture

Before diving into individual decompilers, let's understand how the decompilation system is structured within Bytecode Viewer.

### Decompiler Class Hierarchy

```mermaid
classDiagram
    class AbstractDecompiler {
        <<abstract>>
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
        +String getDecompilerName()
        +String getUniqueKey()
    }
    
    class FernFlowerDecompiler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
        -generate(String, String)
        -generateMainMethod(String, String)
    }
    
    class ProcyonDecompiler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
        +getDecompilerSettings()
    }
    
    class CFRDecompiler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
        +generateOptions()
    }
    
    class JDGUIDecompiler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    class JADXDecompiler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    class KrakatauDecompiler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    class BytecodeDisassembler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    class SmaliDisassembler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    class KrakatauDisassembler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    class JavapDisassembler {
        +decompileClassNode(ClassNode, byte[])
        +decompileToZip(String, String)
    }
    
    AbstractDecompiler <|-- FernFlowerDecompiler
    AbstractDecompiler <|-- ProcyonDecompiler
    AbstractDecompiler <|-- CFRDecompiler
    AbstractDecompiler <|-- JDGUIDecompiler
    AbstractDecompiler <|-- JADXDecompiler
    AbstractDecompiler <|-- KrakatauDecompiler
    AbstractDecompiler <|-- BytecodeDisassembler
    AbstractDecompiler <|-- SmaliDisassembler
    AbstractDecompiler <|-- KrakatauDisassembler
    AbstractDecompiler <|-- JavapDisassembler
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:53-292](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:55-288](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java:57-295](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java:54-199](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java:44-135](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java:46-228](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java:40-75](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java:44-138](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java:46-160](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:53-149]()

### Decompilation Process Flow

```mermaid
flowchart TD
    subgraph "User Interface"
        A["User selects class file"]
        B["User selects decompiler"]
        C["Bytecode View Panel"]
    end
    
    subgraph "Decompilation System"
        D["AbstractDecompiler"]
        E["Specific Decompiler Implementation"]
        F["External Process/Tool"]
        G["Temporary File Creation"]
    end
    
    subgraph "Results"
        H["Decompiled Source Code"]
        I["Error Message"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> G
    G --> F
    F --> H
    F --> I
    H --> C
    I --> C
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:63-199](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:63-123](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java:68-105]()

## Java Decompilers

### FernFlower Decompiler

FernFlower is IntelliJ IDEA's analytical decompiler for Java and is known for its accurate decompilation of complex code structures.

**Key Features:**
- Strong type inference system
- Handles generics, enums, annotations, and lambdas well
- Extensive configuration options for customizing output
- Used by IntelliJ IDEA for its decompilation features

**Configuration Options:**
FernFlower has numerous configuration options, accessible through BCV's UI:
- Remove bridge methods (`rbr`)
- Decompile synthetic class members (`rsy`) 
- Process inner classes (`din`)
- Collapse 1.4 class references (`dc4`)
- Decompile assertions (`das`)
- Hide empty super invocations (`hes`)
- Hide empty default constructor (`hdc`)
- Decompile generic signatures (`dgs`)
- Assume return not throwing exceptions (`ner`)
- Decompile enumerations (`den`)
- Remove getClass() invocations (`rgn`)
- Boolean true/false as 1/0 (`bto`)
- Remove synthetic class name prefix (`ren`)
- Plus many more options available through the UI

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:47-53](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:228-247]()

### Procyon Decompiler

Procyon is a modern Java decompiler with strong support for Java 5+ language features.

**Key Features:**
- Excellent handling of Java 7 and 8 features
- Type inference for generic types
- Lambda expression recovery
- Proper handling of try-with-resources
- Control flow reconstruction
- Enhanced switch statement decompilation

**Configuration Options:**
- Always generate exception variables for catch blocks
- Exclude nested types
- Show debug line numbers
- Include line numbers in bytecode
- Include error diagnostics
- Show synthetic members
- Force explicit type arguments
- Force explicit imports
- Flatten switch blocks
- Unicode output options

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:48-55](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:232-251]()

### CFR Decompiler

CFR is a modern Java decompiler that aims to decompile modern Java features.

**Key Features:**
- Excellent support for Java 9+ features
- Good handling of invokedynamic and lambdas
- String switch decompilation
- Enum switch pattern matching
- Advanced type inference

**Configuration Options:**
CFR offers over 30 configuration options including:
- Decode enum switch statements
- Sugar enums (use enum syntax sugar)
- Decode string switch statements
- Array and collection iteration desugar
- Inner classes handling
- Lambda decoding
- Bridge method handling
- Generic type cleanup
- Boxing/unboxing sugar
- Exception handling options

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java:52-58](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java:185-230]()

### JD-GUI Decompiler

JD-GUI is the decompilation engine behind the popular JD-GUI tool.

**Key Features:**
- Simple, clean output
- Often used as a baseline decompiler
- Decent handling of standard Java features
- Fast decompilation speed

JD-GUI has fewer configuration options compared to other decompilers but offers consistent results across different Java versions.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java:47-54](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java:132-145]()

### JADX Decompiler

JADX is primarily designed for Android DEX file decompilation but also works with Java class files.

**Key Features:**
- Specialized for Android APK/DEX decompilation
- Good handling of Android-specific code patterns
- Strong type inference
- Designed to handle obfuscated code

**Configuration:**
JADX uses command-line style arguments to configure the decompilation process:
- Output directory settings
- Source and resource handling

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java:40-45](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java:70-85]()

### Krakatau Decompiler

Krakatau is a more experimental decompiler that requires Python 2.7 to function.

**Key Features:**
- Different approach to decompilation than other tools
- Sometimes succeeds with challenging code where others fail
- Produces more literal, less "cleaned up" output
- Focuses on functional correctness over readability

**External Requirements:**
- Python 2.7 installation
- Java RT library path configuration

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java:40-47](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java:56-73]()

## Bytecode Disassemblers

In addition to decompilers that attempt to convert bytecode to Java source code, BCV includes several disassemblers that display bytecode in a more readable format.

### Bytecode Disassembler

The built-in bytecode disassembler provides a direct view of the Java bytecode instructions.

**Key Features:**
- Low-level view of bytecode instructions
- Shows actual JVM operations
- Useful for understanding compiler optimizations
- Integrated directly into BCV without external dependencies

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java:36-41](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java:59]()

### Javap Disassembler

Javap is Java's built-in disassembler tool integrated into BCV.

**Key Features:**
- Standard tool that comes with the JDK
- Shows method signatures, constant pool entries
- Displays line number information
- Shows stack frame information

**External Requirements:**
- Requires Java Tools path to be set

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:44-54](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:63-64](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:99-105]()

### Smali Disassembler

Smali is a disassembler specifically for Android's DEX format.

**Key Features:**
- Specialized for Android DEX bytecode
- Uses baksmali tool to disassemble
- Converts Java class files to DEX format first
- Valuable for Android application analysis

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java:38-45](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java:72-76]()

### Krakatau Disassembler

A companion to the Krakatau decompiler, the Krakatau disassembler shows bytecode in an alternative format.

**Key Features:**
- Detailed bytecode representation
- Sometimes more accurate with edge cases than javap
- Different assembly syntax than standard javap output

**External Requirements:**
- Python 2.7 installation

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java:40-47](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java:56-57]()

## Decompiler Feature Comparison

Below is a comparative table of the main features of each decompiler:

| Decompiler/Disassembler | Type | External Dependencies | Java Version Support | Android Support | Config Options | Notable Strengths |
|-------------------------|------|----------------------|---------------------|----------------|---------------|-------------------|
| FernFlower | Decompiler | None | 5-17+ | Limited | Extensive | IntelliJ's default; good with complex structures |
| Procyon | Decompiler | None | 5-11 | Limited | Many | Excellent with Java 8 lambdas and try-with-resources |
| CFR | Decompiler | None | 6-17+ | Limited | Extensive | Strong with modern Java; good string switch handling |
| JD-GUI | Decompiler | None | 5-8 | Limited | Few | Clean output; good baseline decompiler |
| JADX | Decompiler | None | 5-11 | Excellent | Moderate | Specialized for Android; handles obfuscation well |
| Krakatau | Decompiler | Python 2.7 | 5-8 | Limited | Few | Alternative approach; sometimes succeeds where others fail |
| Bytecode Disassembler | Disassembler | None | All | All | None | Direct bytecode view; no external dependencies |
| Javap | Disassembler | Java Tools | All | Limited | Few | Standard JDK tool; shows constant pool |
| Smali | Disassembler | None | N/A | Excellent | None | Android DEX format specialist |
| Krakatau Disassembler | Disassembler | Python 2.7 | All | Limited | Few | Alternative bytecode representation |

Sources: All implementation files in [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/]()

## External Dependencies Configuration

Some decompilers require external tools to function correctly. These can be configured through BCV's settings interface.

### Java Tools Path

Javap disassembler requires the Java tools.jar to be set:

```mermaid
flowchart TD
    A["User opens settings"] --> B["Select 'Set Java Tools Path'"]
    B --> C["Navigate to JDK directory"]
    C --> D["Select tools.jar (usually in lib folder)"]
    D --> E["Path saved in Configuration.javaTools"]
    E --> F["Javap disassembler now available"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java:77-104](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java:273-282]()

### Python 2.7 Configuration

For Krakatau decompiler and disassembler:

```mermaid
flowchart TD
    A["User opens settings"] --> B["Select 'Set Python 2.7 Path'"]
    B --> C["Navigate to Python 2.7 installation"]
    C --> D["Select python executable"]
    D --> E["Path saved in Configuration.python2"]
    E --> F["Krakatau tools now available"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java:109-146](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java:216-226]()

## Usage Recommendations

Different decompilers excel in different scenarios:

1. **General-purpose decompilation**: FernFlower or CFR
2. **Java 8 features (lambdas, method references)**: Procyon or CFR
3. **Android APK analysis**: JADX and Smali
4. **Low-level bytecode investigation**: Bytecode Disassembler or Javap
5. **When other decompilers fail**: Try Krakatau
6. **Multi-decompiler approach**: Use BCV's side-by-side view with multiple decompilers for the most accurate understanding

Using multiple decompilers in parallel often provides the most complete understanding of a class file, as each decompiler may handle certain language constructs better than others.

---

# Page: Decompiler Interface

# Decompiler Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java](src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java](src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java)

</details>



The Decompiler Interface is the core abstraction layer that integrates various Java decompilers and bytecode disassemblers into Bytecode Viewer (BCV). This system provides a unified API for decompiling Java bytecode, regardless of which specific decompilation engine is used. It enables BCV to support multiple decompilers while maintaining a consistent interface for the rest of the application.

For information about the specific decompilers supported by BCV, see [Supported Decompilers](#4.1).

## Architecture Overview

The decompiler interface consists of a well-defined class hierarchy that enables extensibility and uniformity across different decompiler implementations.

```mermaid
classDiagram
    class AbstractDecompiler {
        <<abstract>>
        +String decompilerName
        +String decompilerNameProgrammatic
        +AbstractDecompiler(String name, String programmaticName)
        +String getDecompilerName()
        +String getDecompilerNameProgrammatic()
        +String decompileClassNode(ClassNode, byte[]) 
        +void decompileToZip(String sourceJar, String zipName)
        +void decompileToZipFallBack(String sourceJar, String zipName)
    }
    
    class Decompiler {
        <<enum>>
        NONE
        PROCYON_DECOMPILER
        CFR_DECOMPILER
        FERNFLOWER_DECOMPILER
        BYTECODE_DISASSEMBLER
        HEXCODE_VIEWER
        SMALI_DISASSEMBLER
        KRAKATAU_DECOMPILER
        KRAKATAU_DISASSEMBLER
        JD_DECOMPILER
        JADX_DECOMPILER
        ASM_DISASSEMBLER
        ASMIFIER_CODE_GEN
        JAVAP_DISASSEMBLER
        -AbstractDecompiler decompiler
        +String getDecompilerName()
        +String getDecompilerNameProgrammatic()
        +AbstractDecompiler getDecompiler()
    }
    
    Decompiler --> AbstractDecompiler : "references"
    AbstractDecompiler <|-- ProcyonDecompiler : "extends"
    AbstractDecompiler <|-- CFRDecompiler : "extends"
    AbstractDecompiler <|-- FernFlowerDecompiler : "extends"
    AbstractDecompiler <|-- BytecodeDisassembler : "extends"
    AbstractDecompiler <|-- SmaliDisassembler : "extends"
    AbstractDecompiler <|-- KrakatauDecompiler : "extends"
    AbstractDecompiler <|-- KrakatauDisassembler : "extends"
    AbstractDecompiler <|-- JDGUIDecompiler : "extends"
    AbstractDecompiler <|-- JADXDecompiler : "extends"
    AbstractDecompiler <|-- JavapDisassembler : "extends"
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/AbstractDecompiler.java](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:28-81]()

## Core Components

### AbstractDecompiler

The `AbstractDecompiler` is the base class that all decompiler implementations extend. It defines two primary methods that must be implemented by all concrete decompilers:

1. `decompileClassNode(ClassNode cn, byte[] bytes)` - Decompiles a single class and returns the source as a string
2. `decompileToZip(String sourceJar, String zipName)` - Decompiles all classes in a jar file to a new zip/jar file

It also provides utility methods and common functionality for decompiler implementations:

- `getDecompilerName()` - Returns a user-friendly name for the decompiler
- `getDecompilerNameProgrammatic()` - Returns a system name used for file operations
- `decompileToZipFallBack()` - A default implementation for decompiling to a zip archive

### Decompiler Enum

The `Decompiler` enum serves as a registry of all available decompilers in the system. It provides a centralized location to access all decompiler implementations through a common interface.

```java
public enum Decompiler {
    NONE(null),
    PROCYON_DECOMPILER(new ProcyonDecompiler()),
    CFR_DECOMPILER(new CFRDecompiler()),
    FERNFLOWER_DECOMPILER(new FernFlowerDecompiler()),
    // ... other decompilers
    
    private final AbstractDecompiler decompiler;
    
    public AbstractDecompiler getDecompiler() {
        return decompiler;
    }
}
```

This design allows easy access to any decompiler through the enum value, simplifying decompiler selection and usage throughout the application.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:28-81]()

## Decompiler Implementation Types

The decompilers in BCV can be categorized into three main types:

| Type | Description | Examples |
|------|-------------|----------|
| Java Decompilers | Convert bytecode to Java source code | Procyon, CFR, FernFlower, JADX, JD-GUI, Krakatau |
| Bytecode Disassemblers | Convert bytecode to human-readable bytecode | Bytecode Disassembler, Smali, Krakatau Disassembler, Javap |
| Code Generators | Generate equivalent code in other formats | ASMifier |

### Implementation Flow

```mermaid
graph TD
    subgraph "Decompilation Process"
        A["ClassNode + bytecode"] --> B["decompileClassNode()"]
        B --> C["Temporary Files Creation"]
        C --> D["Decompiler Invocation"]
        D --> E["Process Results"]
        E --> F["Return Decompiled Source"]
        
        G["JAR File"] --> H["decompileToZip()"]
        H --> I["Process JAR/Classes"]
        I --> J["Decompile Each Class"]
        J --> K["Write to Output ZIP"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:63-124](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:64-200]()

## Concrete Decompiler Implementations

### Java Decompilers

#### FernFlower Decompiler

The FernFlower decompiler creates temporary class files, invokes the FernFlower decompiler engine, and handles inner classes. It provides numerous configuration options controlled through BCV's settings panel.

Key Implementation points:
- Creates temporary files for class and output
- Supports inner class decompilation through the `din` option
- Can run the decompiler in a separate process via `LAUNCH_DECOMPILERS_IN_NEW_PROCESS`
- Converts boolean options to FernFlower's numeric format (0/1)

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:53-292]()

#### Procyon Decompiler

The Procyon decompiler directly uses the Procyon API rather than an external process. It configures the decompiler settings based on BCV's configuration options.

Key implementation points:
- Uses `DecompilerSettings` to configure the decompiler behavior
- Provides a custom type loader (`LuytenTypeLoader`) to handle class loading
- Directly invokes the Procyon API to decompile classes

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:55-288]()

### Bytecode Disassemblers

#### Smali Disassembler

The Smali disassembler converts Java bytecode to Smali format, which is Android's human-readable representation of DEX bytecode. It uses the Baksmali tool internally.

Key implementation points:
- Converts Java class files to DEX format
- Invokes the Baksmali tool to disassemble the DEX files
- Locates and reads the output smali files

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java:44-138]()

#### Javap Disassembler

The Javap disassembler uses Java's built-in javap tool from the JDK. It requires the Java tools.jar to be configured.

Key implementation points:
- Uses reflection to load and invoke the Javap tool from tools.jar
- Captures standard output to retrieve the disassembled code
- Requires Java tools path to be configured

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:53-149]()

## External Process Management

Many decompilers require external resources or processes to function. The `ExternalResources` class manages these dependencies and provides methods to locate or configure them.

```mermaid
graph TD
    subgraph "External Resource Management"
        A["ExternalResources"] --> B["Java Command"]
        A --> C["Python 2.7 Command"]
        A --> D["Java Tools.jar"]
        A --> E["RT.jar"]
        
        F["Decompiler"] --> G["Checks Resources"]
        G --> H["Prompts User if Missing"]
        H --> I["Updates Configuration"]
    end
```

For decompilers that invoke external processes, a common pattern is:
1. Check if required external resource is configured
2. Create temporary files for input/output
3. Build the process command with appropriate arguments
4. Execute the process and capture its output
5. Read the results from output files

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java:42-378](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java:46-228]()

## UI Integration

The `DecompilerSelectionPane` provides the UI component for selecting which decompiler to use. It organizes decompilers into categories and builds a menu structure for selection.

```mermaid
graph TD
    subgraph "Decompiler Selection UI"
        A["DecompilerSelectionPane"] --> B["JMenu"]
        A --> C["ButtonGroup"]
        A --> D["List<DecompilerViewComponent>"]
        
        D --> E["Java Decompilers"]
        D --> F["Bytecode Disassemblers"]
        D --> G["Special Tools"]
        
        H["User Selection"] --> I["getSelectedDecompiler()"]
        I --> J["Decompiler.getDecompiler()"]
        J --> K["AbstractDecompiler Implementation"]
    end
```

The DecompilerSelectionPane uses the `DecompilerViewComponent` class to represent each decompiler option in the UI. This component provides Java and bytecode options where applicable, as well as an editable toggle for supported decompilers.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java:42-220](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java:35-123]()

## Command-Line Interface Support

The decompiler interface also supports command-line operations through the `CommandLineInput` class. This allows users to decompile files from the command line without launching the GUI.

Command-line decompilation follows this sequence:
1. Parse command-line arguments
2. Load the input file
3. Determine the decompiler to use
4. Invoke the appropriate decompiler
5. Save the results to the output file

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:47-507]()

## Error Handling

All decompiler implementations follow a consistent error handling pattern:
1. Attempt decompilation in a try-catch block
2. Capture any exceptions
3. Format a standardized error message
4. Return the error message as the result

This ensures that decompilation errors are presented in a consistent way across all decompilers.

Example error handling pattern:
```java
try {
    // Decompilation logic here
    return decompilationResult;
} catch (Throwable e) {
    exception = ExceptionUtils.exceptionToString(e);
} finally {
    // Cleanup temporary files
}

return getDecompilerName() + " " + ERROR + "! " + ExceptionUI.SEND_STACKTRACE_TO + NL + NL
    + TranslatedStrings.SUGGESTED_FIX_DECOMPILER_ERROR + NL + NL + exception;
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:111-123](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:172-174]()

## Summary

The Decompiler Interface provides a flexible and extensible framework for integrating various decompilers and disassemblers into Bytecode Viewer. Its key strengths include:

1. A unified abstract interface for all decompilers
2. A central registry of available decompilers
3. Consistent error handling and reporting
4. Support for both embedded and external process decompilers
5. Integration with the UI for easy decompiler selection
6. Command-line interface support

This architecture allows Bytecode Viewer to support a wide range of decompilation tools while maintaining a consistent user experience and providing a clean extension point for adding new decompilers in the future.

---

# Page: Custom Bytecode Display

# Custom Bytecode Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/actions/GoToAction.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/actions/GoToAction.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ArrayParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ArrayParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/AssignParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/AssignParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ConditionalParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ConditionalParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/FieldAccessParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/FieldAccessParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MethodCallParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MethodCallParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MyVoidVisitor.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/MyVoidVisitor.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParameterParser.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParameterParser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParserUtil.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/parser/visitors/ParserUtil.java)

</details>



## Introduction
The Custom Bytecode Display system in Bytecode Viewer (BCV) provides specialized visualization and analysis capabilities for Java bytecode. Unlike decompilers that attempt to recreate source code, this system focuses on presenting bytecode in various formats with enhanced readability, navigation, and analysis features. This allows users to examine the actual bytecode instructions that the JVM executes, providing deeper insights for reverse engineering and analysis.

For information about Java decompilers that convert bytecode to source code, see [Supported Decompilers](#4.1) and [Decompiler Interface](#4.2).

## Supported Bytecode Formats

Bytecode Viewer supports multiple formats for displaying bytecode:

| Format | Description | Implementation |
|--------|-------------|----------------|
| Bytecode Disassembler | BCV's built-in disassembler with custom formatting | `BytecodeDisassembler` |
| Javap Disassembler | Integration with Java's native `javap` tool | `JavapDisassembler` |
| Krakatau Disassembler | Python-based disassembler with alternative presentation | `KrakatauDisassembler` |
| Smali Disassembler | Converts to Smali format for Android DEX files | `SmaliDisassembler` |
| Hexcode Viewer | Raw hexadecimal view of the bytecode | `HexViewer` |

Each format provides different perspectives on the same bytecode, allowing users to gain comprehensive insights into the code's structure and behavior.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java:40-75](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:53-149](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java:46-160](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java:44-138]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Input Sources"
        ClassNode["ClassNode (ASM)"]
        ByteArray["Raw Bytecode (byte[])"]
    end
    
    subgraph "Disassemblers"
        BD["BytecodeDisassembler"]
        JD["JavapDisassembler"]
        KD["KrakatauDisassembler"]
        SD["SmaliDisassembler"]
        HV["HexViewer"]
    end
    
    subgraph "Display System"
        BVPU["BytecodeViewPanelUpdater"]
        SRTA["SearchableRSyntaxTextArea"]
        CFC["ClassFileContainer"]
        JBTM["JavaBytecodeTokenMaker"]
    end
    
    subgraph "Navigation Features"
        MCL["MarkerCaretListener"]
        GTA["GoToAction"]
        MR["MethodsRenderer"]
        ES["ErrorStripe"]
    end
    
    ClassNode --> BD
    ByteArray --> BD
    ClassNode --> JD
    ByteArray --> JD
    ClassNode --> KD
    ByteArray --> KD
    ClassNode --> SD
    ByteArray --> SD
    ClassNode --> HV
    ByteArray --> HV
    
    BD --> BVPU
    JD --> BVPU
    KD --> BVPU
    SD --> BVPU
    HV --> BVPU
    
    BVPU --> SRTA
    BVPU --> CFC
    BVPU --> JBTM
    
    SRTA --> MCL
    CFC --> GTA
    BVPU --> MR
    MCL --> ES
```

The Custom Bytecode Display system consists of several key components:

1. **Input Processing**: ClassNode or raw bytecode bytes
2. **Disassemblers**: Convert bytecode to readable formats
3. **Display System**: Process and present bytecode
4. **Navigation Features**: Enable analysis and exploration

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:65-166](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java:28-187]()

## Display Process Flow

```mermaid
sequenceDiagram
    participant CV as "ClassViewer"
    participant BVP as "BytecodeViewPanel"
    participant BVPU as "BytecodeViewPanelUpdater"
    participant D as "Disassembler"
    participant SRTA as "SearchableRSyntaxTextArea"
    participant CFC as "ClassFileContainer"
    
    CV->>BVP: create panel with decompiler
    BVP->>BVPU: create updater thread
    BVPU->>BVPU: startNewThread()
    activate BVPU
    BVPU->>BVPU: processDisplay()
    BVPU->>D: decompileClassNode(cn, bytes)
    D-->>BVPU: disassembled text
    BVPU->>CFC: create/get container
    BVPU->>BVPU: buildTextArea()
    BVPU->>SRTA: create with syntax highlighting
    BVPU->>SRTA: setText(disassembled)
    BVPU->>BVPU: synchronizePane()
    BVPU->>SRTA: add navigation features
    deactivate BVPU
```

When displaying bytecode:

1. `ClassViewer` creates a `BytecodeViewPanel` with the selected disassembler
2. `BytecodeViewPanelUpdater` processes the ClassNode in a background thread
3. The appropriate disassembler converts bytecode to text
4. A text area is created with specialized syntax highlighting
5. The disassembled bytecode is displayed
6. Navigation and analysis features are enabled

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:90-166](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:403-504]()

## Custom Bytecode Syntax Highlighting

A key feature of the Custom Bytecode Display is specialized syntax highlighting for bytecode:

```java
if (bytecodeViewPanel.decompiler != Decompiler.BYTECODE_DISASSEMBLER)
{
    bytecodeViewPanel.textArea.setSyntaxEditingStyle(SyntaxConstants.SYNTAX_STYLE_JAVA);
}
else
{
    AbstractTokenMakerFactory tokenMakerFactory = (AbstractTokenMakerFactory) TokenMakerFactory.getDefaultInstance();
    tokenMakerFactory.putMapping("text/javaBytecode", "the.bytecode.club.bytecodeviewer.decompilers.bytecode.JavaBytecodeTokenMaker");
    bytecodeViewPanel.textArea.setSyntaxEditingStyle("text/javaBytecode");
}
```

The custom `JavaBytecodeTokenMaker` provides specialized tokenizing for:

- JVM opcodes (e.g., `invokevirtual`, `aload_0`)
- Method references
- Field references
- String constants
- Numeric constants
- Type descriptors

This specialized highlighting makes bytecode more readable and helps users distinguish different elements.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:416-425]()

## Navigation and Analysis Features

The bytecode display includes several powerful navigation and analysis features:

### Method Navigation

Users can navigate between methods using a dropdown list:

```java
if (BytecodeViewer.viewer.showClassMethods.isSelected())
{
    if (!methods.isEmpty())
    {
        methodsList = new JComboBox<>();
        for (Integer line : methods.getMethodsLines())
            methodsList.addItem(line);
        methodsList.setRenderer(new MethodsRenderer(this));
        // ...
    }
}
```

This creates a dropdown menu of all methods in the class, allowing for quick navigation.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:355-398]()

### Element Highlighting

The system identifies and highlights related code elements:

```java
private void markOccurrences(RSyntaxTextArea textArea, ClassFileContainer classFileContainer, MyErrorStripe errorStripe)
{
    // ...
    markField(textArea, classFileContainer, line, column, finalToken, highlighterEx);
    markMethod(textArea, classFileContainer, line, column, finalToken, highlighterEx);
    markMethodParameter(textArea, classFileContainer, line, column, finalToken, highlighterEx);
    markMethodLocalVariable(textArea, classFileContainer, line, column, finalToken, highlighterEx);
    markClasses(textArea, classFileContainer, line, column, finalToken, highlighterEx);
    // ...
}
```

When a user clicks on a code element, all related instances are highlighted throughout the code.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:506-564](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:566-734]()

### Go-To Declaration

Users can navigate to declarations with CTRL+B:

```java
bytecodeViewPanel.textArea.getInputMap().put(KeyStroke.getKeyStroke(KeyEvent.VK_B, InputEvent.CTRL_DOWN_MASK), "goToAction");
bytecodeViewPanel.textArea.getActionMap().put("goToAction", new GoToAction(classFileContainer));
```

This allows quick navigation to the declaration of fields, methods, variables, and classes.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:448-449](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/actions/GoToAction.java:29-431]()

## Synchronized Multi-View Support

A powerful feature of the Custom Bytecode Display is synchronized viewing across multiple panes:

```java
if (BytecodeViewer.viewer.synchronizedViewing.isSelected())
{
    int methodLine = methods.findActiveMethod(updateUpdaterTextArea.getCaretLineNumber());

    if (methodLine != -1)
    {
        // ...
        for (int i = 0; i < panes; i++)
        {
            if (i != bytecodeViewPanel.panelIndex)
            {
                ClassViewer.selectMethod(viewer, i, methods.getMethod(methodLine));
            }
        }
    }
}
```

This allows users to:

1. View bytecode alongside decompiled Java
2. Compare different bytecode representations
3. Navigate in one view and see the corresponding location in others

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:199-236](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:240-324]()

## Built-in Bytecode Disassembler

The built-in `BytecodeDisassembler` provides a clean, readable format:

```java
public String decompileClassNode(ClassNode cn, byte[] bytes)
{
    // ...
    return ClassNodeDecompiler.decompile(new PrefixedStringBuilder(), new ArrayList<>(), cn).toString();
    // ...
}
```

Features of the built-in disassembler:

1. Clear presentation of method signatures
2. Bytecode instructions with descriptive operands
3. Access flags and metadata
4. Well-formatted constant references

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java:40-75]()

## External Disassembler Integration

Bytecode Viewer integrates several external disassemblers:

### Javap Disassembler

Uses Java's standard `javap` tool:

```java
main.invoke(null, (Object) new String[]{
    "-p", //Shows all classes and members
    "-c", //Prints out disassembled code
    "-constants", //Shows static final constants
    tempClassFile.getAbsolutePath()
});
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:99-106]()

### Krakatau Disassembler

Uses the Python-based Krakatau disassembler:

```java
ProcessBuilder pb = new ProcessBuilder(ArrayUtils.addAll(pythonCommands, "-O",
    krakatauWorkingDirectory + FS + "disassemble.py", 
    "-path", tempJar.getAbsolutePath(), 
    "-out", tempDirectory.getAbsolutePath(), 
    cn.name + ".class"));
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java:72-73]()

### Smali Disassembler

For Android DEX files:

```java
Dex2Jar.saveAsDex(tempClass, tempDex, true);
BaksmaliCmd.main(tempDex.getAbsolutePath(), "-o", tempDexOut.getAbsolutePath());
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java:72-76]()

## ClassFileContainer: Code Analysis Backbone

The `ClassFileContainer` class is a critical component that enables advanced navigation and analysis:

```java
public transient NavigableMap<String, ArrayList<ClassFieldLocation>> fieldMembers = new TreeMap<>();
public transient NavigableMap<String, ArrayList<ClassParameterLocation>> methodParameterMembers = new TreeMap<>();
public transient NavigableMap<String, ArrayList<ClassLocalVariableLocation>> methodLocalMembers = new TreeMap<>();
public transient NavigableMap<String, ArrayList<ClassMethodLocation>> methodMembers = new TreeMap<>();
public transient NavigableMap<String, ArrayList<ClassReferenceLocation>> classReferences = new TreeMap<>();
```

This container:
1. Tracks all fields, methods, parameters, variables, and classes
2. Stores their locations in the displayed code
3. Enables jumping between related elements
4. Supports highlighting related elements
5. Facilitates code analysis across classes

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java:31-35](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/classcontainer/ClassFileContainer.java:121-169]()

## Use Cases and Benefits

The Custom Bytecode Display provides several benefits for Java/Android reverse engineering:

1. **Accuracy**: Shows the actual bytecode executed by the JVM
2. **Completeness**: Reveals details that may be lost in decompilation
3. **Alternative Views**: Different formats provide multiple perspectives
4. **Navigation**: Enhanced exploration of code relationships
5. **Analysis**: Specialized features for understanding code behavior

By providing multiple bytecode representations with powerful navigation and analysis features, the Custom Bytecode Display enables more effective reverse engineering and analysis of Java applications.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/util/BytecodeViewPanelUpdater.java:64-504](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/actions/GoToAction.java:29-431]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java](src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/FileChooser.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/FileChooser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsoleTabbed.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsoleTabbed.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SystemConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SystemConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/DialogUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/DialogUtils.java)

</details>



The Plugin System in Bytecode Viewer (BCV) enables users to extend the functionality of BCV by creating custom plugins for analyzing and manipulating bytecode. This system supports multiple programming languages including Java, JavaScript, Groovy, Python, and Ruby, providing flexibility for plugin development.

## Plugin System Architecture

The plugin system is designed to allow custom code execution against loaded classes, with a simple API and multiple language support.

### Plugin System Components

```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +execute(List~ClassNode~)
        +isFinished() boolean
        +activeContainer ResourceContainer
    }
    
    class PluginManager {
        -LAUNCH_STRATEGIES Map~String,PluginLaunchStrategy~
        -PLUGIN_INSTANCES List~Plugin~
        -activePlugin Plugin
        -activeTabbedConsole JFrameConsoleTabbed
        -activeTabbedException JFrameConsoleTabbed
        -exceptionTabs Map~String,ExceptionUI~
        +runPlugin(Plugin newPluginInstance)
        +runPlugin(File f)
        +addExceptionUI(ExceptionUI ui)
        +addConsole(PluginConsole console)
        +fileFilter() FileFilter
    }
    
    class PluginWriter {
        -area SearchableRSyntaxTextArea
        -content String
        -pluginName String
        -savePath File
        +buildGUI()
        +openPlugin()
        +runPlugin()
        +save()
        +setSourceFile(File file)
        +updateUIFromDiskChanges(File tempFile)
    }
    
    class PluginConsole {
        -showWindow boolean
        -added boolean
        +appendText(String text)
        +getText() String
        +setVisible(boolean visible)
    }
    
    class ExceptionUI {
        +KONLOCH String
        +SEND_STACKTRACE_TO String
        +setupException(Throwable error, String author)
        +setupFrame(String error, String author)
    }
    
    class PluginLaunchStrategy {
        <<interface>>
        +run(File file) Plugin
    }
    
    class BytecodeViewer {
        +startPlugin(File file)
    }
    
    Plugin <-- PluginManager : manages
    PluginManager --> PluginLaunchStrategy : uses
    PluginManager --> PluginConsole : manages
    PluginManager --> ExceptionUI : manages
    PluginWriter --> Plugin : creates/edits
    PluginWriter --> PluginManager : uses
    BytecodeViewer --> PluginWriter : starts
    BytecodeViewer --> PluginManager : uses
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:45-119](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-77](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:41-83](), [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-43](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601]()

### Plugin Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant BCV as "BytecodeViewer"
    participant PM as "PluginManager"
    participant Plugin
    participant PC as "PluginConsole"
    participant EU as "ExceptionUI"
    
    User->>BCV: Start plugin
    BCV->>PM: runPlugin(File)
    PM->>PM: Determine plugin language
    PM->>Plugin: Create plugin instance
    PM->>Plugin: Start plugin thread
    
    alt Success path
        Plugin->>PM: Request console
        PM->>PC: Create and show console
        Plugin->>PC: Write output
        Plugin->>PM: Execution complete
    else Exception path
        Plugin->>BCV: handleException(Throwable)
        BCV->>EU: Create ExceptionUI
        EU->>PM: addExceptionUI
        PM->>EU: Display exception
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:82-137](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:51-104]()

## Plugin Implementation

### Plugin Interface

At the core of the plugin system is the `Plugin` interface, which all plugins must implement:

```java
public interface Plugin {
    void execute(List<ClassNode> classNodeList);
    boolean isFinished();
}
```

The `execute` method receives all loaded class nodes, allowing plugins to analyze or modify them. The `isFinished` method indicates whether the plugin execution is complete.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:45-61]()

### Plugin Launch Strategies

BCV supports multiple programming languages for plugins through a strategy pattern:

```mermaid
classDiagram
    class PluginLaunchStrategy {
        <<interface>>
        +run(File file) Plugin
    }
    
    class JavaPluginLaunchStrategy {
        +run(File file) Plugin
    }
    
    class JavascriptPluginLaunchStrategy {
        +run(File file) Plugin
    }
    
    class GroovyPluginLaunchStrategy {
        +run(File file) Plugin
    }
    
    class PythonPluginLaunchStrategy {
        +run(File file) Plugin
    }
    
    class RubyPluginLaunchStrategy {
        +run(File file) Plugin
    }
    
    PluginLaunchStrategy <|-- JavaPluginLaunchStrategy
    PluginLaunchStrategy <|-- JavascriptPluginLaunchStrategy
    PluginLaunchStrategy <|-- GroovyPluginLaunchStrategy
    PluginLaunchStrategy <|-- PythonPluginLaunchStrategy
    PluginLaunchStrategy <|-- RubyPluginLaunchStrategy
```

Each strategy knows how to load and execute a plugin in its respective language. The `PluginManager` maintains a mapping of file extensions to strategies:

| Extension | Launch Strategy |
|-----------|-----------------|
| .jar | CompiledJavaPluginLaunchStrategy |
| .java | JavaPluginLaunchStrategy |
| .js | JavascriptPluginLaunchStrategy |
| .gy, .groovy | GroovyPluginLaunchStrategy |
| .py, .python | PythonPluginLaunchStrategy |
| .rb, .ruby | RubyPluginLaunchStrategy |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:66-80]()

## Creating and Managing Plugins

### Plugin Writer

The `PluginWriter` provides a GUI for creating and editing plugins:

```mermaid
graph TD
    subgraph "PluginWriter GUI"
        Editor["Code Editor"]
        MenuBar["Menu Bar"]
        Run["Run Button"]
    end
    
    MenuBar --> Open["Open Plugin"]
    MenuBar --> SaveAs["Save As"]
    MenuBar --> Save["Save"]
    MenuBar --> RunMenu["Run"]
    
    Open --> LoadPlugin["Load from File"]
    SaveAs --> SaveDialog["Save Dialog"]
    Save --> SaveFile["Save to File"]
    RunMenu --> ExecutePlugin["Execute Plugin"]
    Run --> ExecutePlugin
    
    LoadPlugin --> Editor
    Editor --> SaveFile
    Editor --> ExecutePlugin
    
    ExecutePlugin --> TempFile["Create Temp File"]
    TempFile --> PluginManager["Run via PluginManager"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:84-152](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:183-225]()

### Plugin Output Handling

Plugins can output information and errors through dedicated UI components:

1. **PluginConsole**: Used for standard output from plugins
2. **ExceptionUI**: Used for displaying exceptions with detailed stack traces

These components can be embedded in tabs or displayed as standalone windows, depending on user settings.

```mermaid
graph TD
    subgraph "Plugin Output System"
        Plugin["Plugin Execution"]
        
        Plugin --> StandardOutput["Standard Output"]
        Plugin --> ExceptionOutput["Exception Output"]
        
        StandardOutput --> PluginConsole["PluginConsole"]
        ExceptionOutput --> ExceptionUI["ExceptionUI"]
        
        PluginConsole --> ConsoleTab["Console Tab"]
        PluginConsole --> ConsoleWindow["Console Window"]
        
        ExceptionUI --> ExceptionTab["Exception Tab"] 
        ExceptionUI --> ExceptionWindow["Exception Window"]
        
        ConsoleTab --> TabbedConsole["JFrameConsoleTabbed"]
        ExceptionTab --> TabbedException["JFrameConsoleTabbed"]
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:142-200](), [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:41-147]()

## Integration with Bytecode Viewer

### Starting Plugins from UI

Users can start plugins through the Bytecode Viewer UI in several ways:

1. Open existing plugin: File > Plugins > Open Plugin...
2. Create new plugin: File > Plugins > New Java/Javascript Plugin...
3. Recent plugins: File > Plugins > Recent Plugins

BCV also comes with several pre-installed plugins accessible through the Plugins menu.

```mermaid
graph LR
    subgraph "User Interface Entry Points"
        OpenPlugin["Open Plugin..."]
        NewJavaPlugin["New Java Plugin..."]
        NewJavascriptPlugin["New Javascript Plugin..."]
        RecentPlugins["Recent Plugins"]
        PreinstalledPlugins["Preinstalled Plugins"]
    end
    
    OpenPlugin --> FileChooser["File Chooser"]
    FileChooser --> LoadPlugin["Load Plugin File"]
    
    NewJavaPlugin --> PluginWriter["Plugin Writer (Java)"]
    NewJavascriptPlugin --> PluginWriter["Plugin Writer (JS)"]
    
    RecentPlugins --> RecentFile["Recent Plugin File"]
    RecentFile --> LoadPlugin
    
    PreinstalledPlugins --> RunInternal["Run Internal Plugin"]
    
    LoadPlugin --> BCVStartPlugin["BytecodeViewer.startPlugin()"]
    PluginWriter --> SavePlugin["Save Plugin"]
    PluginWriter --> RunPlugin["Run Plugin"]
    
    BCVStartPlugin --> PMRunPlugin["PluginManager.runPlugin()"]
    RunPlugin --> PMRunPlugin
    RunInternal --> PMRunPlugin
    
    PMRunPlugin --> PluginExecution["Plugin Execution"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:117-132]()

### Plugin Execution Limitations

BCV only allows one plugin to run at a time. This limitation is enforced in the `PluginManager.runPlugin()` method:

```java
if (activePlugin != null && !activePlugin.isFinished())
{
    BytecodeViewer.showMessage(TranslatedStrings.ONE_PLUGIN_AT_A_TIME.toString());
    return;
}
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:90-94]()

## Creating Custom Plugins

To create a custom plugin, you need to:

1. Create a new plugin file (Java, JavaScript, Python, Ruby, or Groovy)
2. Implement the Plugin interface (directly or indirectly)
3. Implement the `execute(List<ClassNode>)` method to analyze or modify bytecode
4. Save and run the plugin

For more detailed information on creating plugins, see [Creating Plugins](#5.2).

## Conclusion

The Plugin System in Bytecode Viewer provides a powerful mechanism to extend the tool's functionality through custom plugins. With support for multiple programming languages and a simple API, users can easily develop plugins for analyzing, modifying, and visualizing bytecode.

The system handles plugin execution, provides output and error handling, and integrates well with the rest of Bytecode Viewer, making it a core component of the application's extensibility.

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java](src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/FileChooser.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/FileChooser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsoleTabbed.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsoleTabbed.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SystemConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SystemConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/DialogUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/DialogUtils.java)

</details>



The Plugin Architecture in Bytecode Viewer provides a framework for extending the application's functionality through custom plugins. This page documents how the plugin system is organized, how plugins are executed, and how developers can interact with it. For information about creating your own plugins, see [Creating Plugins](#5.2).

## Overview of Plugin System

Bytecode Viewer's plugin system allows users to write custom code that can analyze and manipulate Java bytecode. The system supports multiple programming languages including Java, JavaScript, Groovy, Python, and Ruby. Plugins have full access to all loaded classes and can perform operations such as deobfuscation, code analysis, string extraction, or any custom bytecode manipulation.

```mermaid
flowchart TD
    User([User]) --> |"Creates/Opens"| Plugin[Plugin File]
    Plugin --> |"Loaded by"| PluginManager[PluginManager]
    PluginManager --> |"Uses"| LaunchStrategy[Plugin Launch Strategy]
    LaunchStrategy --> |"Creates"| PluginInstance[Plugin Instance]
    PluginInstance --> |"Executes"| ClassProcessing[Class Processing]
    ClassProcessing --> |"Outputs to"| PluginConsole[Plugin Console]
    ClassProcessing --> |"May throw"| Exception[Exceptions]
    Exception --> |"Displayed in"| ExceptionUI[Exception UI]
    PluginWriter[Plugin Writer] --> |"Creates/Edits"| Plugin
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:46-239](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:41-150](), [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60]()

## Core Components

The plugin system consists of several core components that work together to provide the plugin functionality:

```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +execute(List~ClassNode~)
        +isFinished() boolean
    }
    
    class PluginManager {
        -LAUNCH_STRATEGIES: Map~String, PluginLaunchStrategy~
        -PLUGIN_INSTANCES: List~Plugin~
        -activePlugin: Plugin
        +runPlugin(File)
        +runPlugin(Plugin)
        +addExceptionUI(ExceptionUI)
        +addConsole(PluginConsole)
    }
    
    class PluginLaunchStrategy {
        <<interface>>
        +run(File): Plugin
    }
    
    class PluginWriter {
        -area: SearchableRSyntaxTextArea
        -pluginName: String
        -savePath: File
        +buildGUI()
        +openPlugin()
        +runPlugin()
        +save()
    }
    
    class PluginConsole {
        +appendText(String)
        +setText(String)
    }
    
    class ExceptionUI {
        +setupException(Throwable, String)
        +setupFrame(String, String)
    }
    
    Plugin <.. PluginManager: manages
    PluginManager --> PluginLaunchStrategy
    PluginLaunchStrategy ..> Plugin: creates
    PluginWriter --> PluginManager: uses
    PluginManager ..> PluginConsole: manages
    PluginManager ..> ExceptionUI: manages
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:46-239](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:41-150](), [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60]()

### Plugin Interface

At the core of the system is the `Plugin` interface, which all plugins must implement. It defines the entry point for plugin execution.

```java
public interface Plugin {
    void execute(List<ClassNode> classNodeList);
    boolean isFinished();
}
```

When a plugin is executed, BCV passes a list of `ClassNode` objects representing all loaded classes to the `execute` method, allowing the plugin to access and manipulate the bytecode.

### Plugin Manager

The `PluginManager` class manages the entire lifecycle of plugins, including:

1. Loading plugins from files
2. Selecting the appropriate launch strategy based on file extension
3. Running plugins and managing their execution
4. Handling plugin output and exceptions
5. Providing console and exception UI for plugins

The manager ensures that only one plugin runs at a time to avoid conflicts.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:46-239]()

### Plugin Launch Strategies

The plugin system supports multiple programming languages through different launch strategies. Each strategy is responsible for interpreting or compiling the plugin code and creating a Plugin instance.

```mermaid
classDiagram
    class PluginLaunchStrategy {
        <<interface>>
        +run(File): Plugin
    }
    
    class CompiledJavaPluginLaunchStrategy {
        +run(File): Plugin
    }
    
    class JavaPluginLaunchStrategy {
        +run(File): Plugin
    }
    
    class JavascriptPluginLaunchStrategy {
        +run(File): Plugin
    }
    
    class GroovyPluginLaunchStrategy {
        +run(File): Plugin
    }
    
    class PythonPluginLaunchStrategy {
        +run(File): Plugin
    }
    
    class RubyPluginLaunchStrategy {
        +run(File): Plugin
    }
    
    PluginLaunchStrategy <|-- CompiledJavaPluginLaunchStrategy
    PluginLaunchStrategy <|-- JavaPluginLaunchStrategy
    PluginLaunchStrategy <|-- JavascriptPluginLaunchStrategy
    PluginLaunchStrategy <|-- GroovyPluginLaunchStrategy
    PluginLaunchStrategy <|-- PythonPluginLaunchStrategy
    PluginLaunchStrategy <|-- RubyPluginLaunchStrategy
```

The supported file extensions and their corresponding strategies are:
- `.jar` - Compiled Java plugins
- `.java` - Java source code plugins
- `.js` - JavaScript plugins
- `.groovy`, `.gy` - Groovy plugins
- `.python`, `.py` - Python plugins
- `.ruby`, `.rb` - Ruby plugins

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:64-80]()

### Plugin Writer

The `PluginWriter` class provides a UI for creating and editing plugins. It includes:
- A syntax-highlighted code editor
- Options to open existing plugins
- Save functionality
- Direct plugin execution from the editor

The PluginWriter monitors file changes to keep the UI in sync with external edits.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:58-346]()

### Plugin Console and Exception Handling

Plugins can output information using the `PluginConsole` class, which provides a text area for displaying output. When exceptions occur during plugin execution, they are displayed in a dedicated `ExceptionUI`.

Both components can be shown as standalone windows or as tabs in the main interface, depending on the configuration settings.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:41-150](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsoleTabbed.java:31-56]()

## Plugin Execution Flow

The plugin execution follows a specific sequence of operations:

```mermaid
sequenceDiagram
    actor User
    participant PluginWriter
    participant BytecodeViewer
    participant PluginManager
    participant LaunchStrategy
    participant Plugin
    participant PluginConsole
    participant ExceptionUI
    
    User->>PluginWriter: Create/Edit Plugin
    User->>BytecodeViewer: Start Plugin
    BytecodeViewer->>PluginManager: runPlugin(File)
    PluginManager->>PluginManager: Get file extension
    PluginManager->>LaunchStrategy: Select strategy
    LaunchStrategy->>Plugin: Create Plugin instance
    PluginManager->>Plugin: runPlugin(Plugin)
    Plugin->>Plugin: start()
    Plugin->>Plugin: execute(ClassNodes)
    Plugin->>PluginConsole: Output results
    
    alt Exception occurs
        Plugin->>ExceptionUI: Display error
    end
    
    Plugin->>PluginManager: Complete execution
```

1. **Initialization**: User creates or opens a plugin through the PluginWriter or selects an existing plugin.
2. **Loading**: PluginManager identifies the file type and selects the appropriate launch strategy.
3. **Launch**: The strategy loads or compiles the plugin code and creates a Plugin instance.
4. **Execution**: The plugin's `execute` method is called with a list of all loaded class nodes.
5. **Output**: Results are displayed in the PluginConsole, and any exceptions are shown in the ExceptionUI.
6. **Completion**: The plugin execution completes, and the system is ready for the next plugin.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:86-116](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:124-137]()

## Integration with BytecodeViewer

The plugin system is tightly integrated with the main BytecodeViewer application through several methods in the `BytecodeViewer` class:

```java
// Start a plugin from a file
public static void startPlugin(File file) { ... }

// Handle exceptions that may occur in plugins
public static void handleException(Throwable t) { ... }

// Display messages to the user
public static void showMessage(String message) { ... }

// Update busy status in the UI
public static void updateBusyStatus(boolean busyStatus) { ... }
```

Additionally, plugins have access to all loaded classes through the `BytecodeViewer.getLoadedClasses()` method, allowing them to perform operations on the bytecode.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:686-699](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:618-621](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:642-645](), [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:472-481]()

## Plugin UI Integration

The plugin system includes several UI components that integrate with the main BytecodeViewer interface:

1. **Plugin Menu**: The main interface includes a "Plugins" menu with options to open, create, and manage plugins.
2. **Plugin Writer**: Provides a code editor for creating and modifying plugins.
3. **Plugin Console**: Displays output from running plugins.
4. **Exception UI**: Shows errors that occur during plugin execution.

Depending on configuration settings, plugin consoles and exception UIs can be displayed as tabs within the main interface or as separate windows.

```mermaid
flowchart TD
    MainViewerGUI["MainViewerGUI"] --> |"Contains"| PluginsMainMenu["plugins<br>MainMenu"]
    PluginsMainMenu --> |"Opens"| PluginWriter["PluginWriter"]
    PluginsMainMenu --> |"Runs"| BuiltInPlugins["Built-in<br>Plugins"]
    PluginWriter --> |"Creates/Edits"| PluginFile["Plugin File"]
    PluginFile --> |"Loaded by"| PluginManager["PluginManager"]
    PluginManager --> |"Creates"| PluginConsole["PluginConsole"]
    PluginManager --> |"Creates"| ExceptionUI["ExceptionUI"]
    
    subgraph "UI Display Options"
        PluginConsole --> |"As tab"| ComponentViewer["ComponentViewer"]
        PluginConsole --> |"As window"| StandaloneWindow["Standalone<br>Window"]
        ExceptionUI --> |"As tab"| ComponentViewer
        ExceptionUI --> |"As window"| StandaloneWindow
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:115-132](), [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:41-150]()

## Configuration Options

The plugin system includes several configuration options that control its behavior:

1. **Plugin Console Display**: Plugins can output to either a dedicated tab or a separate window.
2. **Exception UI Display**: Exceptions can be shown in either a dedicated tab or a separate window.
3. **Plugin Writer Display**: The plugin editor can be shown as a tab or a separate window.

These options can be set in the BytecodeViewer settings and are stored in the `Configuration` class.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:153-171](), [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:123-132]()

## Conclusion

Bytecode Viewer's plugin architecture provides a powerful and flexible system for extending the application's functionality. By supporting multiple programming languages and providing comprehensive access to loaded classes, it allows developers to create custom tools for bytecode analysis and manipulation. The integration with the main UI ensures a seamless user experience while maintaining the necessary separation between the core application and plugin code.

---

# Page: Creating Plugins

# Creating Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/groovy/ExampleStringDecrypter.gy](plugins/groovy/ExampleStringDecrypter.gy)
- [plugins/groovy/Skeleton.gy](plugins/groovy/Skeleton.gy)
- [plugins/java/ExampleStringDecrypter.java](plugins/java/ExampleStringDecrypter.java)
- [plugins/java/Skeleton.java](plugins/java/Skeleton.java)
- [plugins/java/XposedGenerator.java](plugins/java/XposedGenerator.java)
- [plugins/javascript/ExamplePrintClassesPlugin.js](plugins/javascript/ExamplePrintClassesPlugin.js)
- [plugins/javascript/ExampleStringDecrypter.js](plugins/javascript/ExampleStringDecrypter.js)
- [plugins/javascript/Skeleton.js](plugins/javascript/Skeleton.js)
- [plugins/python/skeleton.py](plugins/python/skeleton.py)
- [plugins/ruby/Skeleton.rb](plugins/ruby/Skeleton.rb)
- [src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java](src/main/java/the/bytecode/club/bytecodeviewer/api/ExceptionUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/api/PluginConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/FileChooser.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/FileChooser.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsoleTabbed.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/JFrameConsoleTabbed.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SystemConsole.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/SystemConsole.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginManager.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/util/DialogUtils.java](src/main/java/the/bytecode/club/bytecodeviewer/util/DialogUtils.java)

</details>



This page provides a comprehensive guide on how to create custom plugins for Bytecode Viewer. Plugins extend Bytecode Viewer's functionality, allowing you to automate tasks, perform custom analysis, and interact with the loaded classes. For information about the general plugin architecture and system design, see [Plugin Architecture](#5.1).

## Overview of the Plugin System

Bytecode Viewer's plugin system is designed to be flexible and supports multiple programming languages. Plugins interact with the decompiled classes through a unified API and can display results through console interfaces provided by the system.

```mermaid
graph TD
    subgraph "Plugin Languages"
        JavaPlugin["Java Plugins"]
        GroovyPlugin["Groovy Plugins"]
        JavaScriptPlugin["JavaScript Plugins"]
        PythonPlugin["Python Plugins"]
        RubyPlugin["Ruby Plugins"]
    end
    
    subgraph "Plugin System Core"
        PluginManager["PluginManager"]
        
        PluginAPI["Plugin API"]
        PluginAPI --> PluginInterface["Plugin Interface"]
        PluginAPI --> ConsoleAPI["Console API"]
        PluginAPI --> ExceptionAPI["Exception API"]
    end
    
    subgraph "Plugin Execution"
        LaunchStrategy["PluginLaunchStrategy"]
        LaunchStrategy --> JavaStrategy["JavaPluginLaunchStrategy"]
        LaunchStrategy --> JSStrategy["JavascriptPluginLaunchStrategy"]
        LaunchStrategy --> GroovyStrategy["GroovyPluginLaunchStrategy"]
        LaunchStrategy --> PythonStrategy["PythonPluginLaunchStrategy"]
        LaunchStrategy --> RubyStrategy["RubyPluginLaunchStrategy"]
    end
    
    JavaPlugin --> PluginManager
    GroovyPlugin --> PluginManager
    JavaScriptPlugin --> PluginManager
    PythonPlugin --> PluginManager
    RubyPlugin --> PluginManager
    
    PluginManager --> LaunchStrategy
    PluginManager --> PluginAPI
```

Sources: [the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:46-80]()

## Supported Plugin Languages

Bytecode Viewer's plugin system supports multiple programming languages, allowing you to create plugins in the language you're most comfortable with:

| Language | File Extension | Strategy Class |
|----------|---------------|----------------|
| Java | .java, .jar | JavaPluginLaunchStrategy, CompiledJavaPluginLaunchStrategy |
| JavaScript | .js | JavascriptPluginLaunchStrategy |
| Groovy | .gy, .groovy | GroovyPluginLaunchStrategy |
| Python | .py, .python | PythonPluginLaunchStrategy |
| Ruby | .rb, .ruby | RubyPluginLaunchStrategy |

Sources: [the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:64-80]()

## Plugin Execution Flow

The following diagram illustrates how plugins are loaded and executed within Bytecode Viewer:

```mermaid
sequenceDiagram
    participant User
    participant BCV as "BytecodeViewer GUI"
    participant PM as "PluginManager"
    participant LS as "LaunchStrategy"
    participant Plugin
    participant Console as "PluginConsole"

    User->>BCV: Select plugin file
    BCV->>PM: runPlugin(File)
    PM->>PM: Determine file extension
    PM->>LS: Get appropriate LaunchStrategy
    LS->>Plugin: Load and instantiate plugin
    Plugin-->>PM: Return plugin instance
    PM->>PM: Check if another plugin is running
    PM->>Plugin: start() plugin thread
    Plugin->>Plugin: execute(classNodeList)
    Plugin->>Console: Create console for output
    Console->>PM: Register console
    Console-->>BCV: Display output
```

Sources: [the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:88-137]()

## Creating Java Plugins

Java plugins give you the most direct access to Bytecode Viewer's API. To create a Java plugin:

1. Create a new Java class that extends `Plugin`
2. Implement the `execute` method
3. Use the provided API to manipulate and analyze ClassNodes

### Java Plugin Template

```java
import java.util.List;
import org.objectweb.asm.tree.ClassNode;
import the.bytecode.club.bytecodeviewer.api.*;

public class YourPluginName extends Plugin {
    @Override
    public void execute(List<ClassNode> classNodesList) {
        // Your plugin logic here
        PluginConsole gui = new PluginConsole("Your Plugin Title");
        gui.setVisible(true);
        gui.appendText("Your plugin output");
    }
}
```

Sources: [plugins/java/Skeleton.java:1-22]()

### Java Plugin Example

Here's an example of a Java plugin that prints information about classes loaded in Bytecode Viewer:

```java
public class PrintClassesPlugin extends Plugin {
    @Override
    public void execute(List<ClassNode> classNodesList) {
        PluginConsole gui = new PluginConsole("Print Classes Plugin");
        gui.setVisible(true);
        
        for(ClassNode classNode : classNodesList) {
            gui.appendText("Resource: " + classNode.name + ".class");
        }
    }
}
```

This plugin creates a console window and lists all loaded classes.

Sources: [plugins/javascript/ExamplePrintClassesPlugin.js:1-20]() (showing similar functionality in JavaScript)

## Creating JavaScript Plugins

JavaScript plugins provide a lightweight way to create plugins without compilation. To create a JavaScript plugin:

1. Create a new `.js` file
2. Define an `execute` function that accepts a `classNodeList` parameter
3. Use the Java types from Bytecode Viewer's API via Java.type()

### JavaScript Plugin Template

```javascript
/**
 ** Description of your plugin
 **
 ** @author Your Name
 **/

function execute(classNodeList) {
    var PluginConsole = Java.type("the.bytecode.club.bytecodeviewer.api.PluginConsole");
    var gui = new PluginConsole("Your Plugin Title");
    gui.setVisible(true);
    gui.appendText("Your plugin output");
}
```

Sources: [plugins/javascript/Skeleton.js:1-13]()

### JavaScript Plugin Example

Here's a JavaScript plugin example that demonstrates interacting with loaded classes:

```javascript
function execute(classNodeList) {
    var PluginConsole = Java.type("the.bytecode.club.bytecodeviewer.api.PluginConsole");
    var gui = new PluginConsole("Example JS Plugin");
    
    for (index = 0; index < classNodeList.length; index++) {
        var cn = classNodeList[index];
        gui.appendText("Resource: " + cn.name + ".class");
    }
    
    gui.setVisible(true);
}
```

Sources: [plugins/javascript/ExamplePrintClassesPlugin.js:9-20]()

## Creating Python Plugins

Python plugins allow you to leverage Python's syntax and libraries. To create a Python plugin:

1. Create a new `.py` file
2. Create a class that extends the `Plugin` class
3. Implement the `execute` method

### Python Plugin Template

```python
from the.bytecode.club.bytecodeviewer.api import Plugin
from the.bytecode.club.bytecodeviewer.api import PluginConsole
from java.lang import Boolean
from org.objectweb.asm.tree import ClassNode

class YourPluginName(Plugin):
    def execute(classNodeList, notUsed): # Python plugins require a second arg
        gui = PluginConsole("Your Plugin Title")
        gui.setVisible(Boolean.TRUE)
        gui.appendText("Your plugin output")
```

Sources: [plugins/python/skeleton.py:1-18]()

## Creating Ruby Plugins

Ruby plugins allow you to use Ruby syntax to create Bytecode Viewer plugins:

1. Create a new `.rb` file
2. Create a class that extends the `Plugin` class
3. Implement the `execute` method

### Ruby Plugin Template

```ruby
require 'java'

java_import 'the.bytecode.club.bytecodeviewer.api.Plugin'
java_import 'the.bytecode.club.bytecodeviewer.api.PluginConsole'
java_import 'java.lang.System'
java_import 'org.objectweb.asm.tree.ClassNode'

class YourPluginName < Plugin
  def execute(classNodeList)
    gui = PluginConsole.new "Your Plugin Title"
    gui.setVisible(true)
    gui.appendText("Your plugin output")
  end
end
```

Sources: [plugins/ruby/Skeleton.rb:1-21]()

## Creating Groovy Plugins

Groovy plugins provide Java-like syntax with more concise code:

1. Create a new `.gy` or `.groovy` file
2. Create a class that extends the `Plugin` class
3. Implement the `execute` method

### Groovy Plugin Template

```groovy
import org.objectweb.asm.tree.ClassNode
import the.bytecode.club.bytecodeviewer.api.*

class YourPluginName extends Plugin {
    @Override
    void execute(List<ClassNode> classNodesList) {
        PluginConsole gui = new PluginConsole("Your Plugin Title")
        gui.setVisible(true)
        gui.appendText("Your plugin output")
    }
}
```

Sources: [plugins/groovy/Skeleton.gy:1-18]()

## Plugin API Components

The following class diagram shows the main components of the Plugin API:

```mermaid
classDiagram
    class Plugin {
        <<abstract>>
        +execute(List~ClassNode~)
        +start()
        +stop()
        +isFinished()
        #activeContainer
    }

    class PluginConsole {
        +PluginConsole(String pluginName)
        +appendText(String)
        +setText(String)
        +setVisible(boolean)
    }

    class ExceptionUI {
        +ExceptionUI(Throwable e)
        +ExceptionUI(String e)
        +ExceptionUI(Throwable e, String author)
        +ExceptionUI(String e, String author)
    }

    class PluginManager {
        <<static>>
        +runPlugin(Plugin)
        +runPlugin(File)
        +addConsole(PluginConsole)
        +addExceptionUI(ExceptionUI)
    }

    Plugin --> PluginConsole: creates
    Plugin --> ExceptionUI: may create
    PluginConsole --> PluginManager: registers with
    ExceptionUI --> PluginManager: registers with
```

Sources: [the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:36-238](), [the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:35-149](), [the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60]()

### The Plugin Class

The `Plugin` abstract class is the base for all Java-based plugins. The key method to implement is:

- `execute(List<ClassNode> classNodesList)`: This method receives a list of `ClassNode` objects representing the classes loaded in Bytecode Viewer.

### PluginConsole

The `PluginConsole` class provides a way to display text output from your plugin:

- `appendText(String)`: Adds text to the console
- `setText(String)`: Sets the console text
- `setVisible(boolean)`: Shows or hides the console

Sources: [the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60](), [the/bytecode/club/bytecodeviewer/gui/components/JFrameConsole.java:37-165]()

### ExceptionUI

The `ExceptionUI` class provides a standardized way to display exceptions:

- `ExceptionUI(Throwable e)`: Creates a new exception UI for a Throwable
- `ExceptionUI(String e)`: Creates a new exception UI for an error message
- `ExceptionUI(Throwable e, String author)`: Creates a new exception UI with author information

Sources: [the/bytecode/club/bytecodeviewer/api/ExceptionUI.java:35-149]()

## Advanced Plugin Example: String Decrypter

Let's examine a more complex plugin example that demonstrates interacting with Java class internals.

The following plugin looks for encrypted strings in loaded classes and attempts to decrypt them:

```java
public class StringDecrypter extends Plugin {
    @Override
    public void execute(List<ClassNode> classNodesList) {
        PluginConsole gui = new PluginConsole("String Decrypter");
        
        // Show warning dialog
        MultipleChoiceDialog dialog = new MultipleChoiceDialog(
            "WARNING", 
            "This will load the classes into the JVM and execute initialize methods.\n" +
            "If the file is malicious, DO NOT CONTINUE.",
            new String[]{"Continue", "Cancel"});
        
        if (dialog.promptChoice() == 0) {
            for (ClassNode cn : classNodesList) {
                try {
                    // Load the class into ClassLoader
                    BCV.getClassNodeLoader().addClass(cn);
                    
                    // Look for encrypted string fields
                    for (FieldNode f : cn.fields) {
                        if (f.name.equals("z")) {
                            // Access field values via reflection
                            for (Field f2 : BCV.getClassNodeLoader().nodeToClass(cn).getFields()) {
                                String s = (String) f2.get(null);
                                if (s != null && !s.isEmpty())
                                    gui.appendText(cn + ":" + s);
                            }
                        }
                    }
                } catch (Exception e) {
                    gui.appendText("Failed loading class " + cn.name);
                }
            }
            gui.setVisible(true);
        }
    }
}
```

This plugin:
1. Creates a console to display results
2. Shows a warning dialog about executing code
3. Loads each class into the JVM
4. Searches for fields named "z" (potentially encrypted strings)
5. Uses reflection to access the actual values
6. Displays the decrypted strings

Sources: [plugins/java/ExampleStringDecrypter.java:1-82]()

## Best Practices for Plugin Development

1. **Handle Exceptions**: Always include appropriate exception handling in your plugins to prevent crashes and provide useful error messages.

2. **Use PluginConsole for Output**: Instead of using `System.out.println()`, use the `PluginConsole` for displaying text. This integrates better with the Bytecode Viewer UI.

3. **Provide Progress Feedback**: For plugins that perform lengthy operations, provide progress updates to the user.

4. **Clean Up Resources**: Make sure to close any resources (files, streams, etc.) that your plugin opens.

5. **Warning for Potentially Harmful Operations**: If your plugin executes code from the analyzed files, show a warning dialog like the `ExampleStringDecrypter` plugin does.

## Plugin API Reference

### Key Classes for Plugin Development

| Class | Purpose |
|-------|---------|
| `Plugin` | Abstract base class for Java plugins |
| `PluginConsole` | GUI component for displaying text output |
| `ExceptionUI` | GUI component for displaying exceptions |
| `PluginManager` | Static class that manages plugin loading and execution |
| `ClassNode` | ASM class representation passed to plugins |
| `BCV` | API access to Bytecode Viewer features |

### Important Methods

| Method | Purpose |
|--------|---------|
| `Plugin.execute(List<ClassNode>)` | Entry point for plugin execution |
| `PluginConsole.appendText(String)` | Add text to the console |
| `BCV.getClassNodeLoader().addClass(ClassNode)` | Load a class into the JVM |
| `BCV.getClassNodeLoader().nodeToClass(ClassNode)` | Convert a ClassNode to a Java Class |
| `PluginManager.runPlugin(File)` | Run a plugin from a file |
| `PluginManager.runPlugin(Plugin)` | Run a plugin instance |

Sources: [the/bytecode/club/bytecodeviewer/plugin/PluginManager.java:88-137](), [the/bytecode/club/bytecodeviewer/api/PluginConsole.java:32-60]()

## Conclusion

Creating plugins for Bytecode Viewer allows you to extend its functionality in powerful ways. Whether you prefer Java, JavaScript, Python, Ruby, or Groovy, the plugin system provides a flexible framework for implementing custom analysis and manipulation of Java bytecode.

The examples provided in this guide should give you a solid foundation for developing your own plugins. For more advanced uses, exploring the existing plugins and the Bytecode Viewer source code can provide additional insights.

---

# Page: Example Plugins

# Example Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/groovy/ExampleStringDecrypter.gy](plugins/groovy/ExampleStringDecrypter.gy)
- [plugins/groovy/Skeleton.gy](plugins/groovy/Skeleton.gy)
- [plugins/java/ExampleStringDecrypter.java](plugins/java/ExampleStringDecrypter.java)
- [plugins/java/Skeleton.java](plugins/java/Skeleton.java)
- [plugins/java/XposedGenerator.java](plugins/java/XposedGenerator.java)
- [plugins/javascript/ExamplePrintClassesPlugin.js](plugins/javascript/ExamplePrintClassesPlugin.js)
- [plugins/javascript/ExampleStringDecrypter.js](plugins/javascript/ExampleStringDecrypter.js)
- [plugins/javascript/Skeleton.js](plugins/javascript/Skeleton.js)
- [plugins/python/skeleton.py](plugins/python/skeleton.py)
- [plugins/ruby/Skeleton.rb](plugins/ruby/Skeleton.rb)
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



## Purpose and Scope

This page documents the example plugins included with Bytecode Viewer and explains how they demonstrate core plugin development concepts. These examples serve as functional tools and learning resources that help users understand how to create their own plugins for extending Bytecode Viewer's functionality.

For information about the general plugin system architecture, see [Plugin Architecture](#5.1). For detailed instructions on creating custom plugins, see [Creating Plugins](#5.2).

## Plugin System Integration

Example plugins integrate with Bytecode Viewer through a common execution flow, regardless of the programming language used:

```mermaid
flowchart TD
    A["User selects plugin"] --> B["BytecodeViewer.startPlugin()"]
    B --> C["PluginWriter loads plugin content"]
    C --> D["User clicks Run button"]
    D --> E["PluginManager.runPlugin()"]
    E --> F["Plugin.execute() receives ClassNodes"]
    F --> G["Plugin processes data"]
    G --> H["Results displayed in PluginConsole"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:200-225]()

## Supported Languages

Bytecode Viewer's plugin system supports multiple programming languages through a common interface:

```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +execute(List~ClassNode~)
    }
    
    class JavaPlugin {
        +execute(List~ClassNode~)
    }
    
    class ScriptingPlugin {
        +execute(classNodeList)
    }
    
    Plugin <|-- JavaPlugin
    Plugin <|-- ScriptingPlugin
    
    ScriptingPlugin <|-- JavaScriptPlugin
    ScriptingPlugin <|-- GroovyPlugin
    ScriptingPlugin <|-- PythonPlugin
    ScriptingPlugin <|-- RubyPlugin
    
    JavaPlugin <|-- Skeleton
    JavaPlugin <|-- ExampleStringDecrypter
    JavaPlugin <|-- XposedGenerator
    
    JavaScriptPlugin <|-- JSkeleton
    JavaScriptPlugin <|-- JSStringDecrypter
    JavaScriptPlugin <|-- PrintClassesPlugin
```

## Available Example Plugins

Bytecode Viewer includes example plugins in multiple programming languages:

| Language | Example Plugins |
|----------|----------------|
| Java | Skeleton.java, ExampleStringDecrypter.java, XposedGenerator.java |
| JavaScript | Skeleton.js, ExampleStringDecrypter.js, ExamplePrintClassesPlugin.js |
| Groovy | Skeleton.gy, ExampleStringDecrypter.gy |
| Python | skeleton.py |
| Ruby | Skeleton.rb |

## Java Example Plugins

### Skeleton Plugin (Java)

The Java skeleton plugin provides a minimal template for creating Java plugins:

Key components:
- Extends the `Plugin` class
- Implements the required `execute` method
- Creates a simple console output

Source: [plugins/java/Skeleton.java:1-22]()

### String Decrypter Plugin (Java)

This plugin demonstrates how to:
- Load classes into the JVM
- Access field values using reflection
- Extract potentially encrypted strings

Implementation details:
- Uses `BCV.getClassNodeLoader()` to load classes into the JVM
- Checks for fields named "z" (common in obfuscated code)
- Uses reflection to extract field values
- Displays extracted strings in a console

Source: [plugins/java/ExampleStringDecrypter.java:1-82]()

### Xposed Generator Plugin

This plugin demonstrates code generation capabilities:

Key features:
- Analyzes the currently opened class
- Extracts method information using regex patterns
- Presents a selection dialog for methods to hook
- Generates Xposed module code based on user selection
- Shows output in a PluginConsole

This plugin is particularly useful for Android reverse engineering, as it automatically creates a template for hooking methods using the Xposed framework.

Source: [plugins/java/XposedGenerator.java:1-331]()

## JavaScript Example Plugins

### Skeleton Plugin (JavaScript)

The JavaScript skeleton demonstrates the basic structure required:

```javascript
function execute(classNodeList) {
    var PluginConsole = Java.type("the.bytecode.club.bytecodeviewer.api.PluginConsole");
    var gui = new PluginConsole("Skeleton Title");
    gui.setVisible(true);
    gui.appendText("executed skeleton example");
}
```

Key points:
- Defines an `execute` function that receives ClassNodes
- Uses `Java.type` to access Java classes from JavaScript
- Creates a simple console interface

Source: [plugins/javascript/Skeleton.js:1-13]()

### String Decrypter Plugin (JavaScript)

The JavaScript version of the string decrypter demonstrates:
- Accessing Java objects from JavaScript
- Bridging JavaScript and Java type systems
- Error handling in a cross-language environment

Source: [plugins/javascript/ExampleStringDecrypter.js:1-69]()

### Class Printer Plugin (JavaScript)

A simple utility plugin that:
- Iterates through all loaded classes
- Displays class names in a console UI

```javascript
function execute(classNodeList) {
    var PluginConsole = Java.type("the.bytecode.club.bytecodeviewer.api.PluginConsole");
    var gui = new PluginConsole("Example Plugin Print Loaded Classes Javascript Edition");
    
    for (index = 0; index < classNodeList.length; index++) {
        var cn = classNodeList[index];
        gui.appendText("Resource: " + cn.name + ".class");
    }
    
    gui.setVisible(true);
}
```

Source: [plugins/javascript/ExamplePrintClassesPlugin.js:1-20]()

## Other Language Examples

### Groovy Example Plugins

The Groovy examples demonstrate Groovy's concise syntax and Java interoperability:
- skeleton.gy - Basic template
- ExampleStringDecrypter.gy - Similar to the Java version but with Groovy syntax

Sources:
- [plugins/groovy/Skeleton.gy:1-18]()
- [plugins/groovy/ExampleStringDecrypter.gy:1-51]()

### Python Example Plugin

Python example showing the basic structure for Python plugins:

```python
from the.bytecode.club.bytecodeviewer.api import Plugin
from the.bytecode.club.bytecodeviewer.api import PluginConsole
from java.lang import Boolean

class skeleton(Plugin):
    def execute(classNodeList, notUsed): #for some reason it requires a second arg
        gui = PluginConsole("Skeleton Title")
        gui.setVisible(Boolean.TRUE)
        gui.appendText("executed skeleton example")
```

Source: [plugins/python/skeleton.py:1-18]()

### Ruby Example Plugin

Simple skeleton template for Ruby plugins demonstrating Ruby's Java integration:

Source: [plugins/ruby/Skeleton.rb:1-21]()

## Example Plugin Workflows

### String Decrypter Workflow

The String Decrypter plugin demonstrates a common workflow for analyzing potentially obfuscated code:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "StringDecrypter" as Plugin
    participant "ClassNodeLoader" as Loader
    participant "PluginConsole" as Console
    
    User->>Plugin: Execute plugin
    Plugin->>User: Show security warning dialog
    User->>Plugin: Choose to continue
    
    loop For each ClassNode
        Plugin->>Loader: addClass(classNode)
        Plugin->>Plugin: Check for field named "z"
        
        alt Field found
            Plugin->>Loader: nodeToClass(classNode)
            Loader->>Plugin: Return Class object
            Plugin->>Plugin: Access field values with reflection
            Plugin->>Console: Display extracted strings
        end
    end
    
    Plugin->>User: Show completion message
```

Sources: [plugins/java/ExampleStringDecrypter.java:19-80](), [plugins/javascript/ExampleStringDecrypter.js:18-68]()

### Xposed Generator Workflow

The Xposed Generator plugin demonstrates advanced code analysis and generation:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "XposedGenerator" as Plugin
    participant "ClassViewer" as ClassViewer
    participant "FernFlowerDecompiler" as Decompiler
    participant "PluginConsole" as Console
    
    User->>Plugin: Execute plugin
    Plugin->>ClassViewer: Get currently open resource
    
    alt No resource open
        Plugin->>User: Show "Open a class first" message
        
    else Class is open
        Plugin->>Plugin: Get ClassNode via getCurrentlyOpenedClassNode()
        Plugin->>Decompiler: Decompile class
        Decompiler->>Plugin: Return decompiled code
        Plugin->>Plugin: Extract methods with regex
        Plugin->>Plugin: Extract package name
        Plugin->>User: Show method selection dialog
        User->>Plugin: Select method to hook
        User->>Plugin: Select template type
        Plugin->>Plugin: Generate Xposed code
        Plugin->>Console: Display generated code
    end
```

Source: [plugins/java/XposedGenerator.java:34-191]()

## Technical Concepts Demonstrated

The example plugins showcase several important concepts for plugin development:

1. **Class Access and Analysis**
   - Using ASM to analyze bytecode structures
   - Accessing class members (fields, methods)
   - Navigating hierarchical relationships

2. **Java Reflection**
   - Loading classes into the JVM during runtime
   - Accessing field values dynamically
   - Executing methods through reflection

3. **UI Interaction**
   - Creating dialogs and prompts
   - Displaying results in PluginConsole
   - Providing user selection interfaces

4. **Code Generation**
   - Building code templates based on analysis
   - Generating valid Java code from templates
   - Outputting generated code to console or files

5. **Error Handling and Security**
   - Safely executing potentially dangerous operations
   - Displaying security warnings
   - Graceful error reporting

## Running Example Plugins

Example plugins can be executed through the following methods:

1. **From the Plugins Menu:**
   - Using built-in plugins like "Show All Strings" or "Malicious Code Scanner"
   - Open external plugins via "Plugins > Open Plugin..."
   - Create new plugins with "Plugins > New Java Plugin..." or "New Javascript Plugin..."

2. **Using the Plugin Writer:**
   - Edit a plugin in the PluginWriter
   - Click "Run" to execute
   - Save the plugin for future use

3. **Using Keyboard Shortcuts:**
   - Global hotkeys for common plugin operations (referenced in [GlobalHotKeys.java:43-182]())

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:580-601](), [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:200-225](), [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:43-182]()

## Security Considerations

Example plugins demonstrate important security practices:

1. **Warning Dialogs:** The ExampleStringDecrypter plugin shows a warning before loading classes into the JVM, as this could potentially execute malicious code.

2. **Resource Cleanup:** Proper cleanup of temporary files and resources.

3. **Error Handling:** Graceful error handling to prevent crashes and unexpected behavior.

4. **Sandboxing:** The plugins operate within BytecodeViewer's security manager constraints.

Source: [plugins/java/ExampleStringDecrypter.java:26-28]()

## Conclusion

The example plugins provided with Bytecode Viewer serve as both functional tools and educational resources. By studying and modifying these examples, users can learn how to create their own plugins to extend Bytecode Viewer's functionality for specific reverse engineering tasks.

Whether you need to analyze obfuscated strings, generate hooking code, or create custom analysis tools, these examples provide a solid foundation for plugin development across multiple programming languages.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java:1-346](), [plugins/java/ExampleStringDecrypter.java:1-82](), [plugins/java/XposedGenerator.java:1-331](), [plugins/javascript/ExampleStringDecrypter.js:1-69]()

---

# Page: Additional Features

# Additional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java](src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java)
- [src/main/resources/translations/english.json](src/main/resources/translations/english.json)
- [src/main/resources/translations/mandarin.json](src/main/resources/translations/mandarin.json)
- [src/main/resources/translations/russian.json](src/main/resources/translations/russian.json)

</details>



This page documents important supplementary features in Bytecode Viewer that enhance its usability and functionality beyond the core decompilation and analysis capabilities. Here, we cover the settings and configuration system, internationalization support, and export functionality. For information about resource handling and importing, see [Resource Handling](#2.2).

## Settings and Configuration System

Bytecode Viewer includes a comprehensive settings management system that persists user preferences across sessions and provides configuration options for various aspects of the application.

### Settings Architecture

The settings system uses a serialization mechanism to save and load user preferences to a settings file on disk.

**Settings Lifecycle Diagram**

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["UI Components"]
    end
    
    subgraph "Memory Storage"
        Config["Configuration Class"]
        Settings["Settings Variables"]
    end
    
    subgraph "Persistence"
        Storage["settings.bcv File"]
    end
    
    UI -->|"User Changes Settings"| Config
    UI -->|"Updates UI"| Settings
    Config -->|"saveSettingsAsync()"| Save["SettingsSerializer.saveSettings()"]
    Save -->|"Write Settings"| Storage
    Storage -->|"App Start"| Preload["preloadSettingsFile()"]
    Preload -->|"Load Critical Settings\n(Theme/Language)"| Config
    Storage -->|"App Start"| Load["loadSettings()"]
    Load -->|"Restore All Settings"| UI
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:18-457]()

### Settings Categories

Bytecode Viewer's settings can be categorized into several groups:

| Category | Description | Examples |
|----------|-------------|----------|
| Decompiler Options | Settings for each decompiler | Procyon, CFR, FernFlower specific options |
| UI Preferences | Visual and interface settings | Font size, theme, tab display options |
| External Tools | Paths to required external tools | Python, Java, Javac paths |
| Import/Export | Settings for file processing | APK conversion methods |
| System | General application behavior | Update checking, crash reporting |

### Settings Storage

The settings are stored in a simple line-by-line text file, with each setting on its own line. The `SettingsSerializer` class handles:

1. **Saving settings** - Collects all settings from UI components and Configuration class and writes them to the settings file
2. **Preloading settings** - Loads critical settings (theme/language) before UI initialization
3. **Loading settings** - Restores all settings to the UI components after startup

Example of key settings stored:
- Decompiler selection for each pane
- Window state (maximized/normal)
- Last open directory
- Preferred external tool paths
- Selected language

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:51-211]()

## Internationalization System

Bytecode Viewer supports multiple languages through a comprehensive internationalization system that allows the entire user interface to be translated.

### Supported Languages

The application supports over 30 languages, making it accessible to users worldwide.

**Language Support Architecture**

```mermaid
classDiagram
    class Language {
        <<enum>>
        -String resourcePath
        -String readableName
        -String htmlIdentifier
        -Set~String~ languageCode
        -Map~String, String~ translationMap
        +setLanguageTranslations()
        +getTranslation()
        +getHTMLPath()
    }
    
    class TranslatedComponents {
        <<enum>>
        -TranslatedComponentReference componentReference
        +getTranslatedComponentReference()
    }
    
    class TranslatedStrings {
        <<enum>>
        -String text
        +setText()
        +toString()
    }
    
    class Configuration {
        +Language language
    }
    
    Language --o Configuration : selected language
    Language --> TranslatedComponents : updates
    Language --> TranslatedStrings : updates
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:19-211](), [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java:19-181](), [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java:19-275]()

### Translation System

Bytecode Viewer's translation system is built around JSON resource files that map translation keys to localized strings:

1. Each supported language has a JSON file containing translations
2. The translation files follow a common structure with matching keys
3. Two types of translatable elements:
   - `TranslatedComponents` - UI components that update when language changes
   - `TranslatedStrings` - Constant strings used in messages and dialogs

```mermaid
flowchart TD
    User["User Selects Language"] -->|"Sets"| ConfLang["Configuration.language"]
    ConfLang -->|"Calls"| SetLang["Language.setLanguageTranslations()"]
    SetLang -->|"Loads"| TransFile["Translation JSON File"]
    TransFile -->|"Updates"| CompRefs["TranslatedComponentReference"]
    TransFile -->|"Updates"| Strings["TranslatedStrings"]
    CompRefs -->|"Triggers"| Translate["translate() Events"]
    Translate -->|"Updates"| UIComp["UI Components"]
    Strings -->|"Used In"| Messages["Application Messages"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:110-147](), [src/main/resources/translations/english.json:1-272](), [src/main/resources/translations/mandarin.json:1-270](), [src/main/resources/translations/russian.json:1-270]()

### Translation Implementation

The internationalization system uses several key components:

1. **Language Enum**: Defines all supported languages with their resource paths and language codes
2. **Translation Lookup**: Maps language codes to Language enum values
3. **TranslatedComponents**: Enum of UI elements that support translation
4. **TranslatedStrings**: Enum of constant strings that support translation
5. **ComponentReference**: Connects translation keys to component update actions

When the language changes, the system:
1. Loads the appropriate JSON translation file
2. Updates all registered component references
3. Updates all translated constant strings
4. Triggers UI refresh to show the new translations

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:110-147]()

## Export Functionality

Bytecode Viewer provides robust export capabilities, allowing users to save decompiled or modified code in various formats.

### Export System Architecture

The export system is designed to support multiple export formats through a common interface:

```mermaid
flowchart TD
    subgraph "User Interface"
        ExportMenu["Export Menu Options"]
    end
    
    subgraph "Export Interface"
        Exporter["Exporter Interface"]
        SaveJar["Save as JAR"]
        SaveZip["Save as ZIP"]
        SaveDex["Save as DEX"]
        SaveApk["Save as APK"]
    end
    
    subgraph "Resources"
        Container["ResourceContainer"]
        Classes["Class Files"]
        Resources["Resource Files"]
    end
    
    ExportMenu -->|"User Selects"| Exporter
    Exporter -->|"Implementation"| SaveJar
    Exporter -->|"Implementation"| SaveZip
    Exporter -->|"Implementation"| SaveDex
    Exporter -->|"Implementation"| SaveApk
    
    SaveJar & SaveZip & SaveDex & SaveApk -->|"Process"| Container
    Container -->|"Contains"| Classes
    Container -->|"Contains"| Resources
    
    SaveJar & SaveZip & SaveDex & SaveApk -->|"Write To"| FileSystem["File System"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java:19-28]()

### Import-Export Relationship

Bytecode Viewer's export functionality is closely related to its import system, as resources that can be imported can typically be exported as well. The system supports:

| File Format | Import Support | Export Support | Notes |
|-------------|---------------|---------------|-------|
| JAR | ✓ | ✓ | Java Archive - Primary format |
| ZIP | ✓ | ✓ | Generic archive format |
| Class | ✓ | ✓ | Individual class files |
| APK | ✓ | ✓ | Android Application Package |
| DEX | ✓ | ✓ | Dalvik Executable |
| XAPK | ✓ | - | Compressed APK (Import only) |
| Directory | ✓ | ✓ | Folder of files |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java:30-95](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java:43-109](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java:46-102]()

### Export Process

The export process generally follows these steps:

1. User selects export format from the menu
2. Application prepares the appropriate exporter
3. Exporter prompts user for export location
4. Resource container contents are processed according to the export format
5. For formats requiring conversion (APK/DEX), additional processing is performed
6. Files are written to the selected location

Different export formats involve specific handling:
- **JAR/ZIP Export**: Classes and resources are packaged directly
- **DEX Export**: Java classes are converted to DEX format
- **APK Export**: Resources are packaged as an Android application

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java:37-65](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java:32-46](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java:32-46]()

## Resource Handling Integration

Bytecode Viewer's additional features work in concert with its resource handling system to provide a cohesive user experience:

```mermaid
flowchart TD
    subgraph "Feature Integration"
        Settings["Settings System"]
        Language["Internationalization"]
        ImportSystem["Resource Importers"]
        ExportSystem["Resource Exporters"]
    end
    
    subgraph "Resource Management"
        ResourceContainer["ResourceContainer"]
        ResourceClasses["Class Resources"]
        ResourceFiles["File Resources"]
    end
    
    Settings -->|"Configures"| ImportSystem
    Settings -->|"Configures"| ExportSystem
    Language -->|"Translates"| UserInterface["User Interface"]
    
    ImportSystem -->|"Populates"| ResourceContainer
    ResourceContainer -->|"Contains"| ResourceClasses
    ResourceContainer -->|"Contains"| ResourceFiles
    ResourceContainer -->|"Provides Data To"| ExportSystem
    
    UserInterface -->|"Controls"| ImportSystem
    UserInterface -->|"Controls"| ExportSystem
    UserInterface -->|"Displays"| ResourceContainer
```

These additional features enhance Bytecode Viewer's functionality by providing a customizable, internationalized interface with flexible import and export capabilities, making it a versatile tool for Java and Android reverse engineering.

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java](src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java](src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java](src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java)
- [src/main/resources/translations/english.json](src/main/resources/translations/english.json)
- [src/main/resources/translations/mandarin.json](src/main/resources/translations/mandarin.json)
- [src/main/resources/translations/russian.json](src/main/resources/translations/russian.json)

</details>



This document describes the settings and configuration system in Bytecode Viewer (BCV). It covers how user preferences, decompiler settings, appearance options, and language choices are stored, loaded, and managed throughout the application. For information about internationalization specifically, see [Internationalization](#6.2).

## 1. Overview of the Settings System

Bytecode Viewer employs a comprehensive settings system to manage user preferences and application configuration. The system is primarily managed through the `SettingsSerializer` class, which handles saving and loading settings to and from disk. Configuration options are stored in a flat file format for persistence between sessions.

### Settings System Architecture

```mermaid
graph TD
    subgraph "Core Settings Framework"
        SettingsSerializer["SettingsSerializer"]
        Config["Configuration"]
        Settings["Settings Class"]
        Constants["Constants"]
    end
    
    subgraph "User Interface"
        ViewerGUI["BytecodeViewer.viewer"]
        DecompilerPane["DecompilerSelectionPane"]
        Components["UI Components"]
    end
    
    subgraph "Configuration Types"
        UISettings["UI Settings"]
        DecompilerSettings["Decompiler Settings"]
        PathSettings["Path Settings"]
        LangSettings["Language Settings"]
    end
    
    subgraph "Persistence"
        SettingsFile["Settings File"]
    end
    
    SettingsSerializer -->|"reads/writes"| SettingsFile
    SettingsSerializer -->|"populates"| Config
    SettingsSerializer -->|"configures"| ViewerGUI
    ViewerGUI -->|"contains"| DecompilerPane
    ViewerGUI -->|"contains"| Components
    
    Config -->|"stores"| UISettings
    Config -->|"stores"| PathSettings
    Config -->|"stores"| LangSettings
    DecompilerPane -->|"manages"| DecompilerSettings
    
    Constants -->|"defines paths"| SettingsFile
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:41-457](), [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java:37-156]()

## 2. Settings Storage and Persistence

### 2.1 Settings File

Settings are stored in a flat file defined by `Constants.SETTINGS_NAME`. Each setting is written on a separate line, and the file is read line by line during loading. The settings file begins with a header that includes the version of BCV.

### 2.2 Saving Settings

Settings are saved through the `saveSettings()` method in `SettingsSerializer`. This method:

1. Collects the current state of all UI components and configuration variables
2. Writes them line by line to the settings file
3. Can be triggered automatically or manually

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant BCV as BytecodeViewer
    participant SS as SettingsSerializer
    participant TM as TaskManager
    participant SF as Settings File
    
    UI->>BCV: User changes setting
    BCV->>SS: saveSettingsAsync()
    SS->>TM: Schedule save task
    TM->>SS: Execute saveSettings()
    
    SS->>BCV: Read current UI state
    SS->>SS: Format settings
    SS->>SF: Write settings line by line
    
    Note over SS,SF: Each setting is written as a separate line
```

The `saveSettingsAsync()` method is called whenever settings change to ensure settings are persisted:

```java
public static void saveSettingsAsync() {
    BytecodeViewer.getTaskManager().doOnce(task -> saveSettings());
}
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:47-216]()

### 2.3 Loading Settings

Settings are loaded in two phases:

1. **Preloading** (`preloadSettingsFile()`): Loads critical UI settings like themes and language before the main UI is initialized
2. **Full Loading** (`loadSettings()`): Loads all settings and applies them to the UI components

```mermaid
sequenceDiagram
    participant App as Application Startup
    participant SS as SettingsSerializer
    participant SF as Settings File
    participant Conf as Configuration
    participant UI as UI Components
    
    App->>SS: preloadSettingsFile()
    SS->>SF: Check if file exists
    SF-->>SS: File exists status
    
    alt Settings file exists
        SS->>SF: Read entire file to memory
        SF-->>SS: Return settings array
        SS->>Conf: Set theme & language
    end
    
    App->>SS: loadSettings()
    alt Settings file exists
        SS->>UI: Apply all settings to UI components
        SS->>Conf: Update configuration variables
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:221-429]()

## 3. Configuration Variables

The `Configuration` class acts as a central repository for runtime configuration variables. These include:

### 3.1 Path Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `python2` | Path to Python 2.7 executable | `""` |
| `python3` | Path to Python 3.x executable | `""` |
| `rt` | Path to JRE Runtime Library | `""` |
| `library` | Path to optional library folder | `""` |
| `java` | Path to Java executable | Based on OS detection |
| `javac` | Path to Javac executable | `""` |
| `javaTools` | Path to Java tools jar | `""` |
| `lastOpenDirectory` | Last directory used for opening files | `"."` |
| `lastSaveDirectory` | Last directory used for saving files | `"."` |
| `lastPluginDirectory` | Last directory used for plugins | `"."` |

### 3.2 UI Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `displayParentInTab` | Show parent filename in tab title | `false` |
| `simplifiedTabNames` | Use simplified names in tabs | `false` |
| `lafTheme` | Look and Feel theme | `LAFTheme.DARK` |
| `rstaTheme` | Text editor theme | Based on `lafTheme` |

### 3.3 Behavior Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `warnForEditing` | Show warning when editing | `false` |
| `pingback` | Allow pingback | `false` |
| `deleteForeignLibraries` | Delete foreign/outdated libraries | `true` |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java:39-94]()

## 4. User Interface Settings

BCV offers extensive customization for the user interface through settings. These settings control the appearance and behavior of the application.

### 4.1 Theme Settings

BCV supports multiple themes for the window and text editor:

#### Window Themes (LAFTheme)
- System Theme (matches OS)
- Dark Theme
- Light Theme
- One Dark Theme
- Solarized Dark/Light Themes
- High Contrast Dark/Light Themes

#### Text Editor Themes (RSTATheme)
- Default (Light)
- Theme Match (matches window theme)
- Dark
- Eclipse
- Intellij
- Visual Studio
- Druid (Dark)
- Monokai (Dark)

```mermaid
graph TD
    subgraph "Theme Configuration Flow"
        Settings["Settings Selection"]
        LAFTheme["LAFTheme Enum"]
        RSTATheme["RSTATheme Enum"]
        LookAndFeel["Swing LookAndFeel"]
        TextArea["RSyntaxTextArea"]
    end
    
    Settings -->|"sets"| LAFTheme
    LAFTheme -->|"determines"| RSTATheme
    LAFTheme -->|"applies to"| LookAndFeel
    RSTATheme -->|"applies to"| TextArea
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java:92-93](), [src/main/resources/translations/english.json:36-61]()

### 4.2 Panel and Viewing Options

BCV's workspace is divided into multiple panes, each configurable:

- Three panes can each be configured with different decompilers
- Each pane can be set to editable or view-only mode
- Font size can be adjusted globally
- Tab display options (show file path, simplify names)
- Synchronized viewing between panes

```mermaid
graph TD
    subgraph "Pane Configuration System"
        ViewPane1["View Pane 1"]
        ViewPane2["View Pane 2"]
        ViewPane3["View Pane 3"]
        DecompSelPane["DecompilerSelectionPane"]
        Settings["SettingsSerializer"]
    end
    
    subgraph "Per-Pane Settings"
        DecompType["Selected Decompiler"]
        EditMode["Editable Mode"]
        FontSize["Font Size"]
    end
    
    ViewPane1 -->|"configures via"| DecompSelPane
    ViewPane2 -->|"configures via"| DecompSelPane
    ViewPane3 -->|"configures via"| DecompSelPane
    
    DecompSelPane -->|"manages"| DecompType
    DecompSelPane -->|"manages"| EditMode
    
    Settings -->|"saves/loads"| DecompType
    Settings -->|"saves/loads"| EditMode
    Settings -->|"saves/loads"| FontSize
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java:42-220](), [src/main/resources/translations/english.json:26-37]()

## 5. Decompiler Configuration

BCV integrates multiple decompilers and disassemblers, each with their own configuration options.

### 5.1 Available Decompilers

The `Decompiler` enum defines all supported decompilers:

| Decompiler | Type | Description |
|------------|------|-------------|
| PROCYON_DECOMPILER | Java Decompiler | Procyon Java decompiler |
| CFR_DECOMPILER | Java Decompiler | CFR Java decompiler |
| FERNFLOWER_DECOMPILER | Java Decompiler | FernFlower Java decompiler |
| KRAKATAU_DECOMPILER | Java Decompiler | Krakatau Java decompiler |
| JD_DECOMPILER | Java Decompiler | JD-GUI Java decompiler |
| JADX_DECOMPILER | Java Decompiler | JADX Java decompiler |
| BYTECODE_DISASSEMBLER | Bytecode Disassembler | Disassemble to bytecode |
| SMALI_DISASSEMBLER | Bytecode Disassembler | Disassemble to smali |
| KRAKATAU_DISASSEMBLER | Bytecode Disassembler | Krakatau bytecode disassembler |
| ASM_DISASSEMBLER | Bytecode Disassembler | ASM-based disassembler |
| ASMIFIER_CODE_GEN | Code Generator | Generate ASM code |
| JAVAP_DISASSEMBLER | Bytecode Disassembler | javap disassembler |
| HEXCODE_VIEWER | Hex Viewer | View raw bytecode as hex |

Note: The order of decompilers in the enum is important for settings serialization, as they are stored by ordinal value rather than name.

```mermaid
graph TD
    subgraph "Decompiler Structure"
        Enum["Decompiler Enum"]
        AbstractDec["AbstractDecompiler"]
        Implementations["Concrete Implementations"]
    end
    
    subgraph "Available Decompilers"
        JavaGroup["Java Decompilers"]
        BytecodeGroup["Bytecode Disassemblers"]
        OtherGroup["Other Viewers"]
    end
    
    JavaGroup --> Procyon["Procyon"]
    JavaGroup --> CFR["CFR"]
    JavaGroup --> FernFlower["FernFlower"]
    JavaGroup --> Krakatau["Krakatau"]
    JavaGroup --> JDGUI["JD-GUI"]
    JavaGroup --> JADX["JADX"]
    
    BytecodeGroup --> BytecodeDisasm["Bytecode Disassembler"]
    BytecodeGroup --> Smali["Smali"]
    BytecodeGroup --> KrakatauDisasm["Krakatau Disassembler"]
    BytecodeGroup --> ASM["ASM Disassembler"]
    BytecodeGroup --> Javap["Javap"]
    
    OtherGroup --> Hex["Hexcode Viewer"]
    OtherGroup --> ASMifier["ASMifier"]
    
    Enum -->|"references"| AbstractDec
    AbstractDec -->|"implemented by"| Implementations
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:29-81]()

### 5.2 Decompiler-Specific Settings

Each decompiler has its own set of configuration options, such as:

#### Fernflower Settings
- Hide bridge methods
- Hide synthetic class members
- Decompile inner classes
- Decompile assertions
- Hide empty super invocation
- Many more optimization options

#### CFR Settings
- Decode enums, string switches
- Remove boilerplate code
- Decompile lambdas
- String builder/buffer conversion
- Various other optimization settings

Settings for each decompiler are saved in the settings file and applied when the decompiler is used.

Sources: [src/main/resources/translations/english.json:157-230](), [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:60-138]()

## 6. Language and Localization Settings

BCV supports multiple languages through its internationalization system. The language setting affects all UI text in the application.

### 6.1 Language Selection

The `Language` enum defines all supported languages, including:
- English (default)
- Arabic, Croatian, Czech, Bulgarian
- Danish, Estonian, Farsi, Finnish, French
- German, Georgian, Greek, Hausa, Hebrew
- Many others (over 30 languages)

The system can either use the system's default language or a user-selected language.

```mermaid
graph TD
    subgraph "Language System"
        LangEnum["Language Enum"]
        ConfigLang["Configuration.language"]
        TranslationFiles["JSON Translation Files"]
        Components["UI Components"]
    end
    
    subgraph "Processes"
        Detect["Detect System Language"]
        UserSelect["User Selection"]
        Load["Load Translations"]
        Apply["Apply Translations"]
    end
    
    Detect -->|"suggests"| ConfigLang
    UserSelect -->|"sets"| ConfigLang
    ConfigLang -->|"selects"| LangEnum
    LangEnum -->|"loads from"| TranslationFiles
    Load -->|"populates"| Apply
    Apply -->|"updates"| Components
```

Key methods in the language system:
- `guessBestLanguage()` - Detects the best language based on system locale
- `setLanguageTranslations()` - Loads and applies translations for the selected language

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:39-211](), [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java:91-155]()

## 7. Command Line Configuration

BCV can be configured and operated via command line arguments, bypassing the GUI entirely.

### 7.1 Available Command Line Options

| Option | Description |
|--------|-------------|
| `-help` | Displays the help menu |
| `-clean` | Deletes the BCV directory |
| `-english` | Forces English language translations |
| `-list` | Displays the available decompilers |
| `-decompiler <name>` | Selects the decompiler (procyon by default) |
| `-i <input>` | Selects the input file |
| `-o <output>` | Selects the output file |
| `-t <target>` | Specifies the target class or "all" |
| `-nowait` | Doesn't wait for the user to read CLI messages |

In CLI mode, settings are not saved to avoid interfering with GUI settings.

```mermaid
flowchart TD
    Start["Start BCV"]
    CheckArgs["Check Command Line Args"]
    ParseOpts["Parse Command Options"]
    DecideMode["Decide Mode"]
    
    ExecuteCLI["Execute CLI Commands"]
    StartGUI["Start GUI"]
    Exit["Exit"]
    
    Start --> CheckArgs
    CheckArgs --> ParseOpts
    ParseOpts --> DecideMode
    
    DecideMode -->|"CLI mode"| ExecuteCLI
    DecideMode -->|"GUI mode"| StartGUI
    ExecuteCLI --> Exit
    
    subgraph "CLI Processing"
        LoadInput["Load Input File"]
        SelectDecompiler["Select Decompiler"]
        ProcessFiles["Process Files"]
        SaveOutput["Save Output"]
    end
    
    ExecuteCLI --> LoadInput
    LoadInput --> SelectDecompiler
    SelectDecompiler --> ProcessFiles
    ProcessFiles --> SaveOutput
    SaveOutput --> Exit
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:47-507](), [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:54-55]()

## 8. Settings Migration and Compatibility

The settings system supports backward compatibility through several mechanisms:

1. **Version Checking**: The settings file begins with the BCV version
2. **Deprecated Settings**: Old settings are marked as `DEPRECATED` but still handled
3. **Error Handling**: Missing settings are gracefully handled with defaults
4. **Incremental Loading**: Critical settings are loaded first, followed by non-critical ones

```java
// Example of handling deprecated settings
save(DEPRECATED); // Placeholder for old setting that's no longer used
```

The settings file structure evolves with each version, but the system is designed to handle older settings files without issues.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:138-163](), [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:421-428]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java](src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java)
- [src/main/resources/translations/arabic.json](src/main/resources/translations/arabic.json)
- [src/main/resources/translations/english.json](src/main/resources/translations/english.json)
- [src/main/resources/translations/farsi.json](src/main/resources/translations/farsi.json)
- [src/main/resources/translations/georgian.json](src/main/resources/translations/georgian.json)
- [src/main/resources/translations/german.json](src/main/resources/translations/german.json)
- [src/main/resources/translations/hebrew.json](src/main/resources/translations/hebrew.json)
- [src/main/resources/translations/html/intro.english.html](src/main/resources/translations/html/intro.english.html)
- [src/main/resources/translations/html/intro.german.html](src/main/resources/translations/html/intro.german.html)
- [src/main/resources/translations/html/intro.mandarin.html](src/main/resources/translations/html/intro.mandarin.html)
- [src/main/resources/translations/malay.json](src/main/resources/translations/malay.json)
- [src/main/resources/translations/mandarin.json](src/main/resources/translations/mandarin.json)
- [src/main/resources/translations/russian.json](src/main/resources/translations/russian.json)

</details>



This page documents the internationalization (i18n) system in Bytecode Viewer (BCV), which enables the application to display its user interface in multiple languages. The system is designed to be extensible, allowing new languages to be added without modifying the core code.

## System Overview

The internationalization system in Bytecode Viewer manages translations for the application's user interface components and static text strings. It enables seamless switching between supported languages while maintaining a consistent user experience.

### Core Components

```mermaid
classDiagram
    class Language {
        <<enum>>
        -String resourcePath
        -String readableName
        -String htmlIdentifier
        -Set~String~ languageCode
        -Map~String, String~ translationMap
        +setLanguageTranslations()
        +getTranslation()
        +printMissingLanguageKeys()
    }
    
    class TranslatedComponents {
        <<enum>>
        -TranslatedComponentReference componentReference
        +getTranslatedComponentReference()
    }
    
    class TranslatedStrings {
        <<enum>>
        -String text
        +setText(String)
        +toString()
    }
    
    class TranslatedComponentReference {
        +String key
        +String value
        +List~Runnable~ runOnUpdate
        +translate()
    }
    
    Language ..> "1" "Map" : "loads translations"
    TranslatedComponents --> "1" TranslatedComponentReference : "references"
    TranslatedStrings --> "1" "String" : "stores text"
    Language ..> TranslatedComponents : "updates"
    Language ..> TranslatedStrings : "updates"
    TranslatedComponentReference --> "0..*" "Runnable" : "executes on translation"
```

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java]()
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java]()
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java]()

The internationalization system consists of three main components:

1. **Language Enum**: Defines all supported languages with their resource paths, readable names, and language codes.
2. **TranslatedComponents Enum**: Maps UI component IDs to their translation references for dynamic UI elements.
3. **TranslatedStrings Enum**: Maps constant strings to their translations for static text not tied to UI components.

## Translation Files

Translations are stored in JSON files in the `resources/translations` directory. Each file contains key-value pairs where the key is a component or string ID and the value is the translated text.

Example translations from different language files:

| Key | English | German | Chinese (Mandarin) |
|-----|---------|--------|-------------------|
| FILE | File | Datei | 文件 |
| ADD | Add... | Hinzufügen... | 打开文件 |
| NEW_WORKSPACE | New Workspace | Neuer Arbeitsbereich | 新建工作区 |
| RELOAD_RESOURCES | Reload Resources | Ressourcen neu laden | 重新加载资源 |
| OPEN | Open... | Öffnen... | 打开... |

Sources:
- [src/main/resources/translations/english.json]()
- [src/main/resources/translations/german.json]()
- [src/main/resources/translations/mandarin.json]()

## Supported Languages

Bytecode Viewer currently supports over 30 languages, each defined as an enum value in the `Language` class:

```java
public enum Language {
    ENGLISH("/translations/english.json", "English", "English", "en"),
    ARABIC("/translations/arabic.json", "عربى", "English", "ar"),
    CROATIAN("/translations/croatian.json", "hrvatski", "English", "hr"),
    CZECH("/translations/czech.json", "čeština", "English", "cs"),
    // Many more languages...
    MANDARIN("/translations/mandarin.json", "普通话", "Mandarin", "zh-CN", "zh_cn", "zh"),
    // ...
}
```

Each language definition includes:
- Resource path to the JSON translation file
- Readable name in the native language
- HTML identifier for localized HTML content
- One or more language codes used for lookup

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:39-84]()

## Translation Process

The following diagram illustrates how translations are loaded and applied when a user changes the language:

```mermaid
sequenceDiagram
    participant User
    participant Configuration
    participant Language
    participant TranslatedComponents
    participant TranslatedStrings
    participant UI

    User->>Configuration: Select language
    Configuration->>Language: setLanguageTranslations()
    Language->>Language: getTranslation()
    Language->>Language: Load JSON file
    
    loop For each TranslatedComponents
        Language->>TranslatedComponents: Update text value
        TranslatedComponents->>UI: Execute update handlers
    end
    
    loop For each TranslatedStrings
        Language->>TranslatedStrings: setText(value)
    end
    
    UI->>User: Display translated UI
```

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:110-147]()

The translation process involves:

1. Loading the JSON translation file for the selected language
2. Updating each UI component's text with the translated value
3. Updating static string values with their translations
4. Triggering update events to refresh the UI

## HTML Content Translation

In addition to UI components and strings, Bytecode Viewer also supports translating HTML content. Each language has corresponding HTML files in the `resources/translations/html` directory for pages like the introduction screen.

```java
public String getHTMLPath(String identifier) {
    return "translations/html/" + identifier + "." + htmlIdentifier + ".html";
}
```

Sources:
- [src/main/resources/translations/html/intro.english.html]()
- [src/main/resources/translations/html/intro.german.html]()
- [src/main/resources/translations/html/intro.mandarin.html]()
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:202-205]()

## Settings Management

The user's language preference is saved and loaded through the `SettingsSerializer` class:

```mermaid
flowchart TD
    A["User starts BCV"] --> B["SettingsSerializer.preloadSettingsFile()"]
    B --> C["Load language from settings"]
    C --> D["Configuration.language = Language.valueOf(asString(130))"]
    D --> E["Language.setLanguageTranslations()"]
    E --> F["Load translations from JSON"]
    F --> G["Update UI components"]
    G --> H["Display translated interface"]
```

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:221-247]()
- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:397-402]()

The language setting is:
1. Preloaded during startup to configure the UI appearance early
2. Fully loaded during the main settings loading process
3. Saved whenever settings are updated

## Implementation Details

### TranslatedComponents

The `TranslatedComponents` enum contains entries for all translatable UI elements:

```java
public enum TranslatedComponents {
    FILE,
    ADD,
    NEW_WORKSPACE,
    RELOAD_RESOURCES,
    // Many more component identifiers...
    
    private final TranslatedComponentReference componentReference;
    
    TranslatedComponents() {
        this.componentReference = new TranslatedComponentReference();
        this.componentReference.key = name();
    }
}
```

Each component has a `TranslatedComponentReference` that contains:
- The translation key (matching the enum name)
- The translated value (populated from the JSON file)
- A list of update handlers to execute when the translation changes

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java:31-261]()

### TranslatedStrings

The `TranslatedStrings` enum contains constant strings that aren't tied to specific UI components:

```java
public enum TranslatedStrings {
    PRODUCT("BCV"),
    PRODUCTNAME("BytecodeViewer"),
    PRODUCT_NAME("Bytecode Viewer"),
    // Other constant strings...
    
    private final String TEXT_ERROR = "FAILED_TO_LOAD";
    private String text = TEXT_ERROR;
    
    // Methods for working with the translated string
}
```

When a translation is loaded, the `setText` method updates the string value, which is then returned by `toString()`.

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java:36-180]()

## Adding a New Language

To add support for a new language:

1. Create a new JSON file in `resources/translations/` (e.g., `newlanguage.json`)
2. Copy the content from `english.json` and translate each value
3. Add the new language to the `Language` enum with appropriate parameters
4. (Optional) Create HTML files like `intro.newlanguage.html` in the `resources/translations/html/` directory

The comment in the `Language` class provides guidance:

```java
/**
 * All of the supported languages
 * <p>
 * TODO: Hindi, Bengali, Korean, Thai & Javanese need fonts to be supplied for them to show.
 *  The default font should be saved so it can be restored for latin-character based languages
 */
```

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:30-38]()

## Missing Translation Handling

The system gracefully handles missing translations:

1. If a translation key is missing in a language file, it logs an error and skips the translation
2. If a translated string fails to load, it displays "FAILED_TO_LOAD" as a fallback

```java
// Check if translation key exists in the loaded map
if(!translationMap.containsKey(text.key)) {
    BCV.logE(true, resourcePath + " -> " + text.key + " - Missing Translation Key");
    continue;
}
```

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:121-124]()
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java:157-164]()

## System Startup and Language Selection

When Bytecode Viewer starts, it follows this sequence for language initialization:

1. During `preloadSettingsFile()`, it loads the language setting early in the startup process
2. This allows UI components to be created with the correct language from the beginning
3. During full settings loading, it completes language initialization including loading all translations
4. If the selected language is not English, it calls `setLanguageTranslations()` to apply translations

```java
// During full settings loading
if (Configuration.language != Language.ENGLISH)
    Configuration.language.setLanguageTranslations(); //load language translations
```

Sources:
- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:234-237]()
- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:401-402]()

---

# Page: Export Functionality

# Export Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java](src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java](src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/PluginWriter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java)

</details>



This page documents the export functionality in Bytecode Viewer (BCV), which allows users to save analyzed or modified code and resources into various formats. These export capabilities are essential for saving work after analysis or preparing files for use in other environments.

## Overview of Export Capabilities

Bytecode Viewer provides multiple export options:

1. **Save as Runnable JAR** - Export as an executable JAR file
2. **Save as DEX** - Export as Android DEX format
3. **Save as APK** - Export as Android application package
4. **Save as ZIP** - Export all resources to a ZIP archive
5. **Decompile & Save** - Export decompiled source code from classes

For information about importing files into BCV, see [Resource Handling](#2.2).

## Export Architecture

### Export System Design

BCV implements a consistent export system through the `Exporter` interface which defines the method `promptForExport()`. Each export format has a dedicated implementation class.

**Export System Diagram**

```mermaid
classDiagram
    class Exporter {
        <<interface>>
        +promptForExport() void
    }
    
    class Export {
        <<enum>>
        RUNNABLE_JAR
        DEX
        APK
        ZIP
        +getExporter() Exporter
    }
    
    class RunnableJarExporter {
        +promptForExport() void
    }
    
    class DexExport {
        +promptForExport() void
    }
    
    class APKExport {
        +promptForExport() void
    }
    
    class ZipExport {
        +promptForExport() void
    }
    
    class ResourceDecompiling {
        +decompileSaveAll() void
        +decompileSaveOpenedResource() void
        -decompileSaveAll(Decompiler, File, File, boolean) void
        -decompileCurrentlyOpenedResource(Decompiler, File, boolean) void
    }
    
    Exporter <|-- RunnableJarExporter
    Exporter <|-- DexExport
    Exporter <|-- APKExport
    Exporter <|-- ZipExport
    Export --> Exporter : "provides"
    MainViewerGUI --> Export : "uses"
    MainViewerGUI --> ResourceDecompiling : "uses for decompilation"
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java]()

### UI Integration

The export functionality is accessible through menu items in BCV's main interface and through hotkeys.

**Menu Integration Diagram**

```mermaid
flowchart TD
    fileMenu["File Menu"]
    saveAsRunnableJar["Save As Runnable Jar"]
    saveAsDex["Save As DEX"]
    saveAsAPK["Save As APK"]
    saveAsZip["Save As Zip"]
    decompileSaveOpened["Decompile & Save Opened Class"]
    decompileSaveAll["Decompile & Save All Classes"]
    
    fileMenu --> saveAsRunnableJar
    fileMenu --> saveAsDex
    fileMenu --> saveAsAPK
    fileMenu --> saveAsZip
    fileMenu --> decompileSaveOpened
    fileMenu --> decompileSaveAll
    
    saveAsRunnableJar --> RunnableJarExporter["RunnableJarExporter.promptForExport()"]
    saveAsDex --> DexExport["DexExport.promptForExport()"]
    saveAsAPK --> APKExport["APKExport.promptForExport()"]
    saveAsZip --> ZipExport["ZipExport.promptForExport()"]
    decompileSaveOpened --> ResourceDecompiling1["ResourceDecompiling.decompileSaveOpenedResource()"]
    decompileSaveAll --> ResourceDecompiling2["ResourceDecompiling.decompileSaveAll()"]
    
    hotkeys["Hotkeys"] --> ctrlS["CTRL+S"]
    ctrlS --> ZipExport
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:94-106](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/MainViewerGUI.java:381-386](), [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:92-148]()

## Export Types

### ZIP Export

The ZIP export is the most basic export type, simply packaging all loaded resources into a ZIP archive.

**ZIP Export Process**

```mermaid
sequenceDiagram
    actor User
    participant UI as MainViewerGUI
    participant ZE as ZipExport
    participant BCV as BytecodeViewer
    participant JU as JarUtils
    
    User->>UI: Select "Save As Zip" or press CTRL+S
    UI->>ZE: promptForExport()
    ZE->>BCV: Check if resources are loaded
    alt No resources loaded
        BCV-->>User: Display error message
    else Resources loaded
        ZE->>BCV: autoCompileSuccessful()
        BCV-->>ZE: Compilation result
        alt Compilation successful
            ZE->>User: Show file chooser dialog
            User->>ZE: Select save location
            ZE->>BCV: updateBusyStatus(true)
            ZE->>JU: saveAsJar(loadedClasses, filepath)
            JU-->>ZE: Save completed
            ZE->>BCV: updateBusyStatus(false)
        end
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:40-94](), [src/main/java/the/bytecode/club/bytecodeviewer/GlobalHotKeys.java:92-148]()

### Runnable JAR Export

The Runnable JAR export creates an executable JAR file with a specified main class.

**Runnable JAR Export Process**

```mermaid
sequenceDiagram
    actor User
    participant UI as MainViewerGUI
    participant RJE as RunnableJarExporter
    participant BCV as BytecodeViewer
    participant ExportJar as ExportJar Dialog
    
    User->>UI: Select "Save As Runnable Jar"
    UI->>RJE: promptForExport()
    RJE->>BCV: Check if resources are loaded
    alt No resources loaded
        BCV-->>User: Display error message
    else Resources loaded
        RJE->>BCV: autoCompileSuccessful()
        BCV-->>RJE: Compilation result
        alt Compilation successful
            RJE->>User: Show file chooser dialog
            User->>RJE: Select save location
            RJE->>ExportJar: create(path)
            ExportJar->>User: Display export options
            User->>ExportJar: Configure JAR settings
            ExportJar->>User: Save JAR file
        end
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/RunnableJarExporter.java:35-78]()

### DEX Export

The DEX export converts Java bytecode to Android DEX format.

**DEX Export Process**

```mermaid
sequenceDiagram
    actor User
    participant UI as MainViewerGUI
    participant DE as DexExport
    participant BCV as BytecodeViewer
    participant JU as JarUtils
    participant D2J as Dex2Jar
    
    User->>UI: Select "Save As DEX"
    UI->>DE: promptForExport()
    DE->>BCV: Check if resources are loaded
    alt No resources loaded
        BCV-->>User: Display error message
    else Resources loaded
        DE->>BCV: autoCompileSuccessful()
        BCV-->>DE: Compilation result
        alt Compilation successful
            DE->>User: Show file chooser dialog
            User->>DE: Select save location
            DE->>BCV: updateBusyStatus(true)
            DE->>JU: saveAsJar(loadedClasses, tempJarPath)
            JU-->>DE: Temp JAR created
            DE->>D2J: saveAsDex(tempJarFile, outputFile)
            D2J-->>DE: DEX file created
            DE->>BCV: updateBusyStatus(false)
        end
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:41-111]()

### APK Export

The APK export creates an Android application package from modified code.

**APK Export Process**

```mermaid
sequenceDiagram
    actor User
    participant UI as MainViewerGUI
    participant AE as APKExport
    participant BCV as BytecodeViewer
    participant JU as JarUtils
    participant APKTool as APKTool
    
    User->>UI: Select "Save As APK"
    UI->>AE: promptForExport()
    AE->>BCV: Check if resources are loaded
    alt No resources loaded
        BCV-->>User: Display error message
    else Resources loaded
        AE->>BCV: Get resource containers
        AE->>AE: Find valid APK containers
        alt No valid APK containers
            AE-->>User: Display error message
        else Valid APK containers found
            AE->>BCV: autoCompileSuccessful()
            BCV-->>AE: Compilation result
            alt Compilation successful
                AE->>User: Show file chooser dialog
                User->>AE: Select save location
                AE->>BCV: updateBusyStatus(true)
                AE->>JU: saveAsJar(loadedClasses, tempJarPath)
                JU-->>AE: Temp JAR created
                AE->>APKTool: buildAPK(tempJarFile, outputFile, apkContainer)
                APKTool-->>AE: APK file created
                AE->>BCV: updateBusyStatus(false)
            end
        end
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/APKExport.java:47-146]()

### Decompile and Save

BCV provides two decompile and save options:
1. Decompile and save the currently opened class
2. Decompile and save all loaded classes

**Decompile Export Process**

```mermaid
sequenceDiagram
    actor User
    participant UI as MainViewerGUI
    participant RD as ResourceDecompiling
    participant BCV as BytecodeViewer
    participant Decompiler as Decompiler
    
    User->>UI: Select "Decompile & Save" option
    alt Decompile all classes
        UI->>RD: decompileSaveAll()
    else Decompile opened class
        UI->>RD: decompileSaveOpenedResource()
    end
    
    RD->>BCV: Check if classes are loaded
    alt No classes loaded
        BCV-->>User: Display error message
    else Classes loaded
        RD->>BCV: autoCompileSuccessful()
        BCV-->>RD: Compilation result
        alt Compilation successful
            RD->>User: Show file chooser dialog
            User->>RD: Select save location
            RD->>User: Prompt for decompiler selection
            User->>RD: Select decompiler(s)
            
            alt All decompilers selected
                RD->>Decompiler: Run each decompiler
                Decompiler-->>RD: Decompiled source(s)
                RD->>User: Save files with decompiler-specific names
            else Single decompiler selected
                RD->>Decompiler: Run selected decompiler
                Decompiler-->>RD: Decompiled source
                RD->>User: Save file
            end
        end
    end
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/ResourceDecompiling.java:59-237]()

## Implementation Details

### Common Export Pattern

All exporters follow a common pattern:

1. Check if resources are loaded
2. Auto-compile any pending changes
3. Prompt user for save location
4. Perform export-specific operations
5. Update UI status during operation

### Compilation Before Export

Before export, BCV automatically compiles any pending changes:

```java
if (!BytecodeViewer.autoCompileSuccessful())
    return;
```

This ensures the exported files include the latest modifications made in the editor.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/BytecodeViewer.java:486-550]()

### Multithreaded Operation

All export operations run in background threads to keep the UI responsive:

```java
Thread exportThread = new Thread(() -> {
    // Export operations
}, "Export Thread Name");
exportThread.start();
```

The UI shows a busy indicator during export operations using:

```java
BytecodeViewer.updateBusyStatus(true);
// Export operations
BytecodeViewer.updateBusyStatus(false);
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:45-92](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/DexExport.java:50-109]()

### Export Location Management

BCV tracks the last used save directory to provide a consistent user experience:

```java
JFileChooser fc = FileChooser.create(Configuration.getLastSaveDirectory(), "Select Export", "File Type", "extension");
// ...
Configuration.setLastSaveDirectory(fc.getSelectedFile());
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:52-58]()

### File Extension Handling

BCV automatically adds appropriate file extensions if the user doesn't specify them:

```java
File file = MiscUtils.autoAppendFileExtension(".extension", fc.getSelectedFile());
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/impl/ZipExport.java:60]()

## Examples

### Exporting a Modified Java Class

1. Open a JAR file containing the class
2. Make modifications to the class in BCV
3. Press CTRL+S or select File → Save As Zip
4. Choose a save location
5. The modified class is saved in the ZIP archive

### Creating a Runnable JAR

1. Open a JAR file containing the application
2. Make any necessary modifications
3. Select File → Save As Runnable Jar
4. Choose a save location
5. In the Export JAR dialog, select the main class
6. Click Save to create the runnable JAR

### Decompiling Classes for Source Code Review

1. Open a JAR file containing the classes
2. Select File → Decompile & Save All Classes
3. Choose a save location
4. Select the desired decompiler(s)
5. The decompiled source code is saved to the specified location

## Conclusion

The export functionality in Bytecode Viewer provides multiple ways to save and export analyzed or modified code. The modular design allows for consistent user experience across different export formats while handling the specific requirements of each format.