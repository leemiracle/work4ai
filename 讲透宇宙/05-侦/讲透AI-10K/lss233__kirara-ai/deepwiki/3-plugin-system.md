<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · page 3 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dispatch_rules/rules.yaml](data/dispatch_rules/rules.yaml)
- [kirara_ai/__main__.py](kirara_ai/__main__.py)
- [kirara_ai/internal.py](kirara_ai/internal.py)
- [kirara_ai/plugin_manager/plugin_loader.py](kirara_ai/plugin_manager/plugin_loader.py)
- [kirara_ai/plugin_manager/utils.py](kirara_ai/plugin_manager/utils.py)
- [kirara_ai/web/api/plugin/routes.py](kirara_ai/web/api/plugin/routes.py)

</details>



The Plugin System provides a flexible, modular architecture for extending `kirara-ai` functionality through internal and external components. It manages plugin discovery, installation from registries, enable/disable lifecycles, and specialized extensions such as the Model Context Protocol (MCP) and bundled intranet penetration tools.

For details on plugin discovery, package installation, lifecycle hooks, and management APIs, see [Plugin Loader and Lifecycle](#3.1). For information on external context servers and tools, see [MCP Integration](#3.2). For details on the built-in tunneling module, see [Bundled FRPC Plugin](#3.3).

## Plugin Architecture Overview

The plugin subsystem bridges core application registries (`IMRegistry`, `LLMBackendRegistry`, `BlockRegistry`) with modular extensions via `PluginLoader` and `DependencyContainer` [kirara_ai/plugin_manager/plugin_loader.py:18-35]().

```mermaid
graph TB
    subgraph "Core Framework"
        DC["DependencyContainer"]
        EB["EventBus"]
    end
    
    subgraph "Plugin Management"
        PL["PluginLoader"]
        PI["PluginInfo"]
    end
    
    subgraph "Child Modules"
        L["3.1 Plugin Loader & Lifecycle"]
        M["3.2 MCP Integration"]
        F["3.3 Bundled FRPC Plugin"]
    end
    
    DC --> PL
    PL --> PI
    PL --> L
    PL --> M
    PL --> F
```
Sources: [kirara_ai/plugin_manager/plugin_loader.py:18-35](), [kirara_ai/web/api/plugin/routes.py:113-199]()

## Sub-Topics and Child Links

| Topic ID | Module / Area | Description | Child Page Link |
|----------|--------------|-------------|-----------------|
| 3.1 | Plugin Loader & Lifecycle | Discovery, PyPI installation, enable/disable triggers, and management API | [Plugin Loader and Lifecycle](#3.1) |
| 3.2 | MCP Integration | Model Context Protocol servers, managers, models, and REST endpoints | [MCP Integration](#3.2) |
| 3.3 | Bundled FRPC Plugin | Intranet-penetration manager, models, and configuration routes | [Bundled FRPC Plugin](#3.3) |

Sources: [kirara_ai/plugin_manager/plugin_loader.py:51-171](), [kirara_ai/web/api/plugin/routes.py:135-199]()

### 3.1 Plugin Loader and Lifecycle Overview

The `PluginLoader` discovers internal plugins via filesystem directory scanning [kirara_ai/plugin_manager/plugin_loader.py:51-70]() and external plugins via package entry points [kirara_ai/plugin_manager/plugin_loader.py:110-121](). It coordinates runtime instantiation utilizing dependency injection scopes and posts lifecycle events to the event bus [kirara_ai/plugin_manager/plugin_loader.py:151-171]().

For detailed documentation on installation workflows, configuration persistence, and REST endpoints (`/plugins`), see [Plugin Loader and Lifecycle](#3.1).
Sources: [kirara_ai/plugin_manager/plugin_loader.py:51-171](), [kirara_ai/web/api/plugin/routes.py:135-199]()

### 3.2 MCP Integration Overview

The Model Context Protocol (MCP) subsystem enables `kirara-ai` to interface with external context providers, servers, and standardized tool blocks. It incorporates dedicated management utilities and RESTful routes for configuring MCP connections.

For detailed documentation on MCP servers, manager structures, data models, and tool blocks, see [MCP Integration](#3.2).
Sources: [kirara_ai/plugin_manager/plugin_loader.py:18-35]()

### 3.3 Bundled FRPC Plugin Overview

The bundled FRPC plugin supplies native intranet-penetration capabilities directly within the application suite, allowing users to expose local instances via configured tunnels.

For detailed documentation on the FRPC manager, configuration models, and API routes, see [Bundled FRPC Plugin](#3.3).
Sources: [kirara_ai/plugin_manager/plugin_loader.py:18-35]()

---

