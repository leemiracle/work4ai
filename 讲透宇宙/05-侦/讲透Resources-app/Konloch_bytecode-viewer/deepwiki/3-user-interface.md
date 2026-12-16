<!-- source: DeepWiki mcp.deepwiki.com · repo Konloch/bytecode-viewer · page 3 User Interface · fetched 2026-11-16 -->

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

