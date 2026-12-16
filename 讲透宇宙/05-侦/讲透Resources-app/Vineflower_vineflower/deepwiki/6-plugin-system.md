<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 6 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullOptions.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPass.java)
- [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java](plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java)
- [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java](plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java)
- [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java](plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingPlugin.java)
- [src/org/jetbrains/java/decompiler/api/DecompilerOption.java](src/org/jetbrains/java/decompiler/api/DecompilerOption.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java](src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java)
- [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java](src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java)
- [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java](src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java)
- [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java](src/org/jetbrains/java/decompiler/api/plugin/Plugin.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java](src/org/jetbrains/java/decompiler/main/decompiler/OptionParser.java)
- [src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java](src/org/jetbrains/java/decompiler/main/plugins/InJarClassLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java)
- [src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/JarPluginSource.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java](src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java)
- [src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java](src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java)
- [src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java](src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java)
- [src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java](src/org/jetbrains/java/decompiler/struct/SingleFileContextSource.java)

</details>



Vineflower features a modular architecture that allows the decompiler to be extended through a dedicated plugin system. This system enables the support of non-Java JVM languages (like Kotlin and Scala), the addition of custom transformation passes, and the integration of specialized variable renaming strategies.

### Architecture Overview

The plugin system is centered around the `Plugin` interface [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:10-10](). Plugins are discovered at runtime and managed by the `PluginContext` [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:24-24](). 

#### Plugin Discovery and Loading
Vineflower employs multiple strategies to locate and load plugins via `PluginSource` implementations [src/org/jetbrains/java/decompiler/main/plugins/PluginSources.java]():
*   **`ServicePluginSource`**: Uses the standard Java `ServiceLoader` mechanism to find classes implementing the `Plugin` interface [src/org/jetbrains/java/decompiler/main/plugins/ServicePluginSource.java:10-10]().
*   **`JarPluginLoader`**: A specialized loader for "Jar-in-Jar" plugins located within the main Vineflower JAR under `META-INF/plugins` [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java:11-22](). It utilizes a custom `InJarClassLoader` to isolate plugin dependencies [src/org/jetbrains/java/decompiler/main/plugins/JarPluginLoader.java:42-42]().

#### System Interaction Diagram
The following diagram illustrates how the `PluginContext` bridges the core decompiler with external extensions.

**Plugin Registration and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Discovery["Plugin Discovery"]
        Init["Initialization"]
        Execution["Pass Execution"]
    end

    subgraph "Code Entity Space"
        PS["PluginSource"]
        PC["PluginContext"]
        PR["JavaPassRegistrar"]
        P["Plugin"]
        
        PS -- "findPlugins()" --> PC
        PC -- "initialize()" --> P
        P -- "registerJavaPasses(registrar)" --> PR
        PC -- "runPasses(location, context)" --> PR
    end

    Discovery --- PS
    Init --- PC
    Execution --- PR
```
**Sources:** [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:42-88](), [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:52-54]()

### Extension Points

Plugins can hook into the decompilation pipeline through several mechanisms:

1.  **Custom Passes**: Plugins register `NamedPass` or `ClassPass` objects using the `JavaPassRegistrar` [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java:12-12](). These are executed at specific `JavaPassLocation` points, such as the `MAIN_LOOP` [src/org/jetbrains/java/decompiler/api/java/JavaPassLocation.java]().
2.  **Language Specifications**: By providing a `LanguageSpec`, a plugin can define a completely custom decompilation process, including a specialized `LanguageChooser` for detection and a `StatementWriter` for output generation [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java:6-15]().
3.  **Variable Renaming**: Plugins can provide an `IVariableNamingFactory` to implement custom logic for naming local variables and parameters [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:71-73]().
4.  **Custom Options**: Plugins can define their own CLI and configuration options via `PluginOptions` [src/org/jetbrains/java/decompiler/api/plugin/PluginOptions.java](), which are integrated into the help system [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java:62-70]().

**Plugin Capability Mapping**
```mermaid
classDiagram
    class Plugin {
        <<interface>>
        +id() String
        +getLanguageSpec() LanguageSpec
        +getRenamingFactory() IVariableNamingFactory
        +registerJavaPasses(JavaPassRegistrar)
    }
    class LanguageSpec {
        +name: String
        +chooser: LanguageChooser
        +writer: StatementWriter
        +extension: String
    }
    class JavaPassRegistrar {
        +register(JavaPassLocation, NamedPass)
        +registerClassPass(ClassPassLocation, ClassPass)
    }
    Plugin --> LanguageSpec : "defines language"
    Plugin --> JavaPassRegistrar : "registers passes"
```
**Sources:** [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:10-74](), [src/org/jetbrains/java/decompiler/api/plugin/LanguageSpec.java:6-26](), [src/org/jetbrains/java/decompiler/api/java/JavaPassRegistrar.java:12-29]()

---

### Bundled Plugins

Vineflower includes several built-in plugins that leverage the architecture described above.

#### Kotlin Plugin
The Kotlin plugin provides full support for decompiling Kotlin-compiled bytecode back into Kotlin source code. It uses a `LanguageChooser` to detect Kotlin metadata and a specialized `StatementWriter` for Kotlin syntax.

For details, see [Kotlin Plugin](#6.1).

#### Other Plugins
Several other plugins are bundled to handle specific bytecode patterns or improve output quality:
*   **IdeaNotNull**: Resugars code generated by IntelliJ IDEA's `@NotNull` annotations [plugins/idea-not-null/src/main/java/org/vineflower/ideanotnull/IdeaNotNullPlugin.java:19-19]().
*   **Variable Renaming**: Provides improved variable naming strategies, including "JAD" and "Tiny" styles [plugins/variable-renaming/src/main/java/org/vineflower/variablerenaming/VariableRenamingOptions.java:9-11]().
*   **Scala Plugin**: Basic support for decompiling Scala-compiled bytecode [plugins/scala/src/main/java/org/vineflower/scala/ScalaPlugin.java]().

For details, see [Other Plugins](#6.2).

**Sources:** [src/org/jetbrains/java/decompiler/main/plugins/PluginContext.java:1-146](), [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleHelp.java:109-122](), [src/org/jetbrains/java/decompiler/api/plugin/Plugin.java:1-74]()

---

