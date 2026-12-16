<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 6 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java](jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java)
- [jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java](jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java)
- [jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java](jadx-core/src/main/java/jadx/api/plugins/JadxPluginContext.java)
- [jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadSettingsWindow.java](jadx-core/src/main/java/jadx/api/plugins/events/types/ReloadSettingsWindow.java)
- [jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiSettings.java](jadx-core/src/main/java/jadx/api/plugins/gui/JadxGuiSettings.java)
- [jadx-core/src/main/java/jadx/api/plugins/options/impl/BaseOptionsParser.java](jadx-core/src/main/java/jadx/api/plugins/options/impl/BaseOptionsParser.java)
- [jadx-core/src/main/java/jadx/api/plugins/options/impl/OptionBuilder.java](jadx-core/src/main/java/jadx/api/plugins/options/impl/OptionBuilder.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java)
- [jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java](jadx-core/src/main/java/jadx/core/plugins/JadxPluginsData.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java](jadx-core/src/main/java/jadx/core/plugins/PluginContext.java)
- [jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java](jadx-core/src/main/java/jadx/core/plugins/PluginRuntime.java)
- [jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java](jadx-core/src/test/java/jadx/core/plugins/JadxPluginManagerLoadTest.java)
- [jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputOptions.java](jadx-plugins/jadx-dex-input/src/main/java/jadx/plugins/input/dex/DexInputOptions.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertOptions.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertOptions.java)
- [jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertPlugin.java](jadx-plugins/jadx-java-convert/src/main/java/jadx/plugins/input/javaconvert/JavaConvertPlugin.java)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataOptions.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/KotlinMetadataPlugin.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataDecompilePass.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataPreparePass.kt](jadx-plugins/jadx-kotlin-metadata/src/main/kotlin/jadx/plugins/kotlin/metadata/pass/KotlinMetadataPreparePass.kt)
- [jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestKotlinMetadata.kt](jadx-plugins/jadx-kotlin-metadata/src/test/kotlin/TestKotlinMetadata.kt)
- [jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsOptions.java](jadx-plugins/jadx-rename-mappings/src/main/java/jadx/plugins/mappings/RenameMappingsOptions.java)

</details>



This document describes the plugin system in JADX, including its architecture, plugin loading mechanism, configuration, and available plugin types. The focus is on how JADX discovers, loads, and interacts with plugins, and how plugins extend JADX to support additional input formats and processing features.

## Purpose and Scope

The plugin system in JADX provides a modular and extensible architecture for supporting multiple input formats (such as DEX, Java classes, Smali, AAB, XAPK, APKM, etc.) and additional processing features (such as deobfuscation mappings, Kotlin metadata, and bytecode conversion). 

This is a **parent page** providing a high-level overview. For detailed technical documentation, please refer to the following child pages:
- **[Plugin Architecture and Interfaces](#6.1)** — Details on `JadxPluginManager`, `JadxPlugin`, `JadxPluginContext`, options API, GUI plugin context (`jadx-gui-api`), discovery, and lifecycle.
- **[Input Plugins](#6.2)** — Technical details on DEX, Java, Smali, AAB, and conversion plugins, `jadx-input-api` (`JadxCodeInput`, `ICodeLoader`), and loading into `ClassNode`.
- **[Processing Plugins](#6.3)** — Information on Kotlin metadata, rename mappings, source debug extensions, and how `JadxPass` implementations inject transformations.
- **[Plugin Tools and External Plugin Management](#6.4)** — Managing external plugins via `JadxPluginsTools`, registries (`plugins.json`), local/GitHub release resolvers, and analysis integrations.

---

## High-Level Architecture

The plugin system is orchestrated by `JadxPluginManager` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:26-42](), which manages a collection of `PluginContext` wrappers [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:37-58]() around concrete `JadxPlugin` implementations.

### Diagram: Plugin Infrastructure and Context

```mermaid
graph TD
    subgraph "CoreOrchestration"
        JadxPluginManager["JadxPluginManager"]
        JadxDecompiler["JadxDecompiler"]
    end

    subgraph "PluginLifecycle"
        PluginContext["PluginContext"]
        JadxPlugin["JadxPlugin"]
        AppContext["AppContext"]
    end

    subgraph "RegistryAndData"
        JadxPluginsData["JadxPluginsData"]
    end

    JadxDecompiler -->|"owns"| JadxPluginManager
    JadxPluginManager -->|"resolves to"| PluginContext
    PluginContext -->|"wraps"| JadxPlugin
    PluginContext -->|"provides"| AppContext
    JadxPluginManager -->|"manages"| JadxPluginsData
```

Sources:
[jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:26-42]()
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:37-58]()

---

## Plugin Discovery and Loading

Plugins are discovered using a `JadxPluginLoader` [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:51-65](). During the loading phase, the manager verifies version compatibility via `VerifyRequiredVersion` and resolves conflicts where multiple plugins provide the same feature capabilities [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:60-96]().

### Diagram: Initialization Sequence

```mermaid
sequenceDiagram
    participant JadxPluginManager as "JadxPluginManager"
    participant JadxPluginLoader as "JadxPluginLoader"
    participant PluginContext as "PluginContext"
    participant JadxPlugin as "JadxPlugin"

    JadxPluginManager->>JadxPluginLoader: "load()"
    JadxPluginLoader-->>JadxPluginManager: "List<JadxPlugin>"
    loop For each Plugin
        JadxPluginManager->>PluginContext: "new PluginContext()"
        JadxPluginManager->>JadxPluginManager: "resolve()"
    end
    JadxPluginManager->>PluginContext: "init()"
    PluginContext->>JadxPlugin: "init(JadxPluginContext)"
    JadxPlugin->>PluginContext: "addPass() / addCodeInput()"
```

Sources:
[jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:51-69]()
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:37-73]()

---

## Plugin Configuration and Options

Plugins define configuration parameters by implementing `JadxPluginOptions` and registering them through `context.registerOptions(options)` [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:81-84](). These options are parsed and checked against expected options descriptions during initialization [jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:162-171]().

For details on how these options are surfaced in the UI or CLI, see [Plugin Architecture and Interfaces](#6.1).

Sources:
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:81-84]()
[jadx-core/src/main/java/jadx/core/plugins/JadxPluginManager.java:162-171]()

---

## Extension Points

Plugins extend JADX primarily through the `JadxPluginContext` interface, which provides registration hooks for loaders, passes, and event listeners:

| Extension Point | Interface / Class | Purpose |
| --- | --- | --- |
| **Input Loading** | `JadxCodeInput` | Register new file loaders (e.g., DEX, Java classes, archives) [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:71-78]() |
| **Code Processing** | `JadxPass` | Inject custom visitor passes into the core decompilation pipeline [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:66-68]() |
| **GUI Integration** | `JadxGuiContext` | Add UI actions, menus, and context integrations [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:128-131]() |
| **Resource Loading** | `IResourcesLoader` | Customize binary or text Android resource loading [jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:123-126]() |

For details on input formats, see [Input Plugins](#6.2). For pipeline transformations, see [Processing Plugins](#6.3).

Sources:
[jadx-core/src/main/java/jadx/core/plugins/PluginContext.java:66-131]()

---

## External Plugin Management

External plugins can be installed, updated, or removed dynamically using external tool wrappers. Helper tools allow fetching plugin metadata and artifacts from remote registries or GitHub releases.

For details on the external management system, registries, and installer tools, see [Plugin Tools and External Plugin Management](#6.4).

---

