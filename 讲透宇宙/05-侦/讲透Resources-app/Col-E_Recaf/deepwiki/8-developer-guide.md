<!-- source: DeepWiki mcp.deepwiki.com · repo Col-E/Recaf · page 8 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java](recaf-core/src/main/java/software/coley/recaf/plugin/Plugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/ClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java](recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/DelegatingClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java](recaf-core/src/main/java/software/coley/recaf/services/comment/PersistClassComments.java)
- [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java](recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/MappingListeners.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/LoadedPlugin.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/LoadedPlugin.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoader.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginClassLoader.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginId.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginId.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManagerConfig.java](recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManagerConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java](recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java](recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java](recaf-core/src/main/java/software/coley/recaf/services/script/InsertCancelSignalVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java](recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptEngine.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptEngine.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptResult.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/script/ScriptTemplate.java](recaf-core/src/main/java/software/coley/recaf/services/script/ScriptTemplate.java)
- [recaf-core/src/main/java/software/coley/recaf/util/TestEnvironment.java](recaf-core/src/main/java/software/coley/recaf/util/TestEnvironment.java)
- [recaf-core/src/test/java/software/coley/recaf/services/plugin/PluginManagerTest.java](recaf-core/src/test/java/software/coley/recaf/services/plugin/PluginManagerTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/script/JavacScriptEngineTest.java](recaf-core/src/test/java/software/coley/recaf/services/script/JavacScriptEngineTest.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestBase.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestBase.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestClassUtils.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestClassUtils.java)
- [recaf-core/src/testFixtures/java/software/coley/recaf/test/TestConfigSetup.java](recaf-core/src/testFixtures/java/software/coley/recaf/test/TestConfigSetup.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java](recaf-ui/src/main/java/software/coley/recaf/services/script/ScriptRunController.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/ActionButton.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/ActionButton.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/ConfigMenu.java)
- [recaf-ui/src/test/java/software/coley/recaf/ui/BaseFxTest.java](recaf-ui/src/test/java/software/coley/recaf/ui/BaseFxTest.java)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to or extend the Recaf bytecode editor. It covers the plugin system, scripting engine, CDI architecture, configuration system, and comment/annotation features. For a broader overview of the project architecture and build system, see [Architecture](#1.1).

## Plugin System

Recaf features a robust plugin architecture managed by the `PluginManager` [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java:18-104](). Plugins allow for modular extension of Recaf's core and UI capabilities without modifying the main codebase.

### Core Plugin Components

*   **PluginManager**: The central service for loading, unloading, and querying plugins [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:24-103]().
*   **PluginLoader**: Interface for defining how plugins are read from sources. The `ZipPluginLoader` is the default implementation for loading JAR/ZIP-based plugins [recaf-core/src/main/java/software/coley/recaf/services/plugin/zip/ZipPluginLoader.java]().
*   **PluginGraph**: Manages dependency ordering between plugins, ensuring that if Plugin A depends on Plugin B, they are initialized in the correct order [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginGraph.java]().
*   **CdiClassAllocator**: Integrates the plugin system with Recaf's CDI (Contexts and Dependency Injection) container, allowing plugins to use `@Inject` to access core services [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java:20-57]().

For details on how to write and load a plugin, see [Plugin System](#8.1).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/plugin/PluginManager.java:18-104](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/BasicPluginManager.java:24-103](), [recaf-core/src/main/java/software/coley/recaf/services/plugin/CdiClassAllocator.java:20-57]().

## Scripting Engine

The scripting engine provides a way to automate Recaf tasks using Java syntax. Scripts are compiled on-the-fly using `JavacCompiler` and executed within the application context [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:45-134]().

### Scripting Architecture

| Component | Role |
| :--- | :--- |
| `JavacScriptEngine` | Compiles and runs scripts, providing a set of default imports for Recaf services [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:51-91](). |
| `ScriptManager` | Manages the lifecycle and storage of script files. |
| `GenerateResult` | Represents the output of a script compilation, including the compiled `Class` and diagnostics [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java:20-65](). |
| `CancellationSingleton` | Injected into scripts to allow for graceful cancellation via `poll()` calls inserted into loops [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java:15-44](). |

```mermaid
sequenceDiagram
    participant User
    participant JSE as "JavacScriptEngine"
    participant Alloc as "CdiClassAllocator"
    participant Script as "Generated Script"

    User->>JSE: run(scriptSource)
    JSE->>JSE: generate(scriptSource)
    JSE->>Alloc: instance(compiledClass)
    Alloc-->>JSE: scriptInstance
    JSE->>Script: run()
    Note over Script: Best-effort cancellation via poll()
```

For details, see [Scripting Engine](#8.2).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/script/JavacScriptEngine.java:45-134](), [recaf-core/src/main/java/software/coley/recaf/services/script/GenerateResult.java:20-65](), [recaf-core/src/main/java/software/coley/recaf/services/script/CancellationSingleton.java:15-44]().

## Configuration System

Recaf uses a centralized configuration system to manage application settings. The `ConfigManager` tracks `ConfigContainer` instances, which group related `ConfigValue` entries [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:56-73]().

### Key Configuration Entities

*   **ConfigManager**: Handles the persistence of settings to disk in JSON format via `GsonProvider` [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:83-115]().
*   **ConfigContainer**: A logical group of settings (e.g., "Keybindings", "Decompiler").
*   **ConfigValue**: A single setting with a specific type and default value.
*   **RestoreAwareConfigContainer**: An interface for containers that need to perform actions after their values are loaded from disk [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:158-160]().

For details on creating new configuration sections, see [Configuration System](#8.3).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/config/ConfigManager.java:56-161]().

## Comments and Annotations

Recaf supports adding persistent comments to classes, fields, and methods. These comments are managed by the `CommentManager` and are preserved across sessions [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:59-80]().

### Comment Integration Logic

Recaf uses a two-stage filter process to display comments in decompiled code:
1.  **JvmBytecodeFilter**: Inserts temporary marker annotations (e.g., `@RecafComment_...`) into the bytecode before it is sent to a decompiler [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:83-115]().
2.  **OutputTextFilter**: Replaces these marker annotations in the resulting decompiled text with the actual user-defined comment strings [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:116-160]().

```mermaid
graph TD
    subgraph "Comment Processing"
        CM["CommentManager"] -->|Uses| CIV["CommentInsertingVisitor"]
        CIV -->|Annotates| Bytecode["JVM Bytecode"]
        Bytecode -->|Decompile| Text["Decompiled Java"]
        Text -->|Filter| FinalText["Java with Comments"]
    end

    subgraph "Data Storage"
        CM -->|Manages| WC["WorkspaceComments"]
        WC -->|Contains| CC["ClassComments"]
    end
```

For details on the comment system, see [Comments and Annotations](#8.4).

Sources: [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentManager.java:59-160](), [recaf-core/src/main/java/software/coley/recaf/services/comment/CommentInsertingVisitor.java]().

---

