<!-- source: DeepWiki mcp.deepwiki.com · repo Grasscutters/Grasscutter · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/a_bug_report.md
- .github/ISSUE_TEMPLATE/b_feature_request.md
- .github/ISSUE_TEMPLATE/config.yml
- .github/PULL_REQUEST_TEMPLATE.md
- .github/workflows/protect_files.yml
- CONTRIBUTING.md
- plugin-schema.json
- src/main/java/emu/grasscutter/plugin/Plugin.java
- src/main/java/emu/grasscutter/plugin/PluginConfig.java
- src/main/java/emu/grasscutter/plugin/PluginIdentifier.java
- src/main/java/emu/grasscutter/plugin/PluginManager.java
- src/main/java/emu/grasscutter/server/event/Cancellable.java
- src/main/java/emu/grasscutter/server/event/Event.java
- src/main/java/emu/grasscutter/server/event/EventHandler.java
- src/main/java/emu/grasscutter/server/event/HandlerPriority.java

</details>



This guide provides technical resources for developers looking to contribute to the Grasscutter project or extend its functionality via plugins. It covers the core development environment, the plugin architecture, and the contribution workflow.

## Development Environment and Build System

Grasscutter uses the Gradle build system to manage dependencies and automate tasks. The project requires **Java 17** for compilation and execution.

### Key Build Components
- **Gradle**: Handles dependency management and JAR packaging.
- **Protobuf**: Used for network packet serialization; classes are generated during the build process.
- **Git Integration**: The build process includes a task to inject the current Git hash into the server version.
- **CI/CD**: GitHub Actions are utilized for automated building and language linting.

For a deep dive into dependencies like KCP, Morphia, and Netty, see [Build System](#6.2).

Sources: [CONTRIBUTING.md:20-23](), [.github/workflows/protect_files.yml:1-15]()

## Plugin System Architecture

The plugin system allows developers to extend server behavior without modifying the core codebase. It is managed by the `PluginManager` and uses an event-driven architecture.

### Plugin Lifecycle
The `PluginManager` loads JAR files from the `plugins/` directory and manages their lifecycle via the `Plugin` base class.

```mermaid
sequenceDiagram
    participant PM as PluginManager
    participant P as Plugin (Base Class)
    participant E as EventHandler
    
    Note over PM: loadPlugins()
    PM->>P: initializePlugin(identifier, classLoader)
    PM->>P: onLoad()
    
    Note over PM: enablePlugins()
    PM->>P: onEnable()
    P->>E: register(plugin)
    E->>PM: registerListener(handler)
    
    Note over PM: disablePlugins()
    PM->>P: onDisable()
```

### Event Handling
Plugins interact with the server by registering `EventHandler` instances for specific `Event` types. Events can be prioritized and, if they implement `Cancellable`, can be halted by a plugin.

| Class | Role |
|-------|------|
| `PluginManager` | Loads JARs, validates `plugin.json` against `API_VERSION`. |
| `Plugin` | Base class providing `getLogger()`, `getDataFolder()`, and lifecycle hooks. |
| `EventHandler` | Wraps a listener function with `HandlerPriority` and cancellation logic. |
| `Event` | The base object passed to listeners; supports `call()` to trigger execution. |

For implementation details and API versioning, see [Plugin System](#6.3).

Sources: [src/main/java/emu/grasscutter/plugin/PluginManager.java:17-33](), [src/main/java/emu/grasscutter/plugin/Plugin.java:15-21](), [src/main/java/emu/grasscutter/server/event/EventHandler.java:7-21](), [src/main/java/emu/grasscutter/server/event/Event.java:6-31]()

## Localization System

Grasscutter uses a robust localization system based on JSON schema. It supports variable injection and categorized namespaces for messages, commands, and gacha info.

- **Storage**: Languages are stored in `src/main/resources/languages/`.
- **Management**: A `manage_languages.py` tool is provided for maintaining translations.
- **Integration**: Plugins can also register their own localization keys.

For the JSON schema and translation guidelines, see [Localization System](#6.1).

Sources: [src/main/java/emu/grasscutter/plugin/PluginManager.java:3-5](), [plugin-schema.json:1-17]()

## Contribution Guidelines

To maintain code quality and project stability, all contributors must follow these standards:

### Code Standards
- **JVM 17**: Code must run on a standard Java 17 JVM.
- **No Native Code**: JNI and native dependencies are prohibited to ensure cross-platform compatibility.
- **No Foreign Languages**: Directly adding non-Java code (like Kotlin) to the main codebase is prohibited.
- **IP Protection**: Avoid using direct game names, character names, or notable weapon names in the code where possible.

### Pull Request (PR) Process
1. **Target Branch**: PRs must be made against the `development` branch. The `stable` branch is reserved for hotfixes.
2. **Protected Files**: Certain files (e.g., `.github/` workflows, `LICENSE`) are protected and can only be modified by core maintainers.
3. **Documentation**: Update the README and Wiki for any changes to environment variables or interfaces.

```mermaid
graph LR
    subgraph "PR Workflow"
        Fork["Fork Repository"] --> Branch["Create Feature Branch"]
        Branch --> Code["Write Code (Java 17)"]
        Code --> Style["Follow Style Guidelines"]
        Style --> PR["Submit PR to 'development'"]
    end

    subgraph "Code Entity Validation"
        PR --> Workflow[".github/workflows/protect_files.yml"]
        Workflow --> |"Check Files"| Validation{"Is Protected?"}
        Validation --> |"Yes"| Close["Auto-Close PR"]
        Validation --> |"No"| Review["Maintainer Review"]
    end
```

Sources: [CONTRIBUTING.md:1-32](), [.github/workflows/protect_files.yml:1-24](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

---

