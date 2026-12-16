<!-- source: DeepWiki mcp.deepwiki.com · repo Konloch/bytecode-viewer · page 5 Plugin System · fetched 2026-11-16 -->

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

