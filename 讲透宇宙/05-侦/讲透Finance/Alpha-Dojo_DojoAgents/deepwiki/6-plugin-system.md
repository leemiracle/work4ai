<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 6 Plugin System · fetched 2026-11-12 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [VERSION](VERSION)
- [docs/site/en/reference/plugin-manifest.md](docs/site/en/reference/plugin-manifest.md)
- [docs/site/zh/reference/plugin-manifest.md](docs/site/zh/reference/plugin-manifest.md)
- [dojoagents/dashboard/schemas/chat_sessions.py](dojoagents/dashboard/schemas/chat_sessions.py)
- [dojoagents/plugins/registry.py](dojoagents/plugins/registry.py)

</details>



The DojoAgents Plugin System is a flexible architecture designed to extend the core agent runtime without modifying the internal codebase. It enables the registration of new tools, the interception of agent events via lifecycle hooks, the injection of skills, and the integration of external Model Context Protocol (MCP) servers. The system is managed by the `DojoPluginRegistry`, which handles discovery across built-in and user-defined directories.

## Overview of DojoPluginRegistry

The `DojoPluginRegistry` serves as the central management hub for all extensions. It is responsible for scanning directories, parsing manifests, and loading both Python-based imperative plugins and JSON/YAML-based declarative hooks.

### Discovery Logic
The registry scans two primary locations for plugins:
1.  **Built-in Plugins**: Located within the package at `dojoagents/plugins/built_in` [dojoagents/plugins/registry.py:114-115]().
2.  **User Plugins**: Located in the user's home directory at `~/.dojo/plugins` [dojoagents/plugins/registry.py:118-119]().

### Plugin Discovery Flow
The following diagram illustrates how the `DojoPluginRegistry` bridges the physical file system to the runtime entity space.

**Plugin Loading Architecture**
```mermaid
graph TD
    subgraph "File System (Natural Language Space)"
        A["~/.dojo/plugins/my-plugin/"]
        B["dojoagents/plugins/built_in/guardrails/"]
    end

    subgraph "DojoPluginRegistry (Code Entity Space)"
        C["_scan_directory()"]
        D["PluginManifest"]
        E["_load_plugin()"]
        F["DojoPluginContext"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G["_hooks (Dict[str, List[Callable]])"]
    F --> H["_tools (List[ToolSpec])"]
    F --> I["_mcp_configs (Dict)"]

    style C fill:none,stroke-dasharray: 5 5
    style E fill:none,stroke-dasharray: 5 5
```
**Sources:** [dojoagents/plugins/registry.py:73-121](), [dojoagents/plugins/registry.py:123-184]()

## Plugin Loading Mechanisms

DojoAgents supports multiple ways to define plugin behavior, catering to both simple configuration-based extensions and complex Python integrations.

### 1. Declarative Manifests
Plugins are identified by the presence of a `plugin.yaml` or `plugin.json` file [dojoagents/plugins/registry.py:135-137](). These manifests define metadata such as `name`, `version`, and the capabilities the plugin provides (e.g., `provides_tools`, `provides_hooks`) [dojoagents/plugins/registry.py:39-48]().

### 2. Python Imperative Hooks
If a plugin directory contains an `__init__.py`, the registry attempts to load it as a Python module using `importlib` [dojoagents/plugins/registry.py:3-4](). The plugin can then use the `DojoPluginContext` to register dynamic logic:
*   **`register_hook(hook_name, callback)`**: Attaches a Python function to a specific lifecycle event [dojoagents/plugins/registry.py:57-61]().
*   **`register_tool(name, schema, handler)`**: Registers a new tool that the agent can invoke [dojoagents/plugins/registry.py:63-70]().

### 3. Declarative Shell Hooks
Plugins can also define "shell hooks" in a `hooks.json` file. These allow developers to run shell commands or scripts in response to agent events without writing Python code. These hooks often use regex matchers to trigger actions based on LLM output or tool results.

For more details on directory structures and manifest fields, see [Plugin Manifest and Discovery](#6.1).

**Sources:** [dojoagents/plugins/registry.py:142-164](), [docs/site/en/reference/plugin-manifest.md:7-15]()

## Lifecycle Hooks and Event Integration

The plugin system integrates with the `strands-agents` event loop through a set of predefined lifecycle hooks. These hooks allow plugins to inspect or modify data as it flows through the `AgentLoop`.

### Supported Hooks
The registry validates hooks against a set of `VALID_HOOKS` [dojoagents/plugins/registry.py:16-27]():
*   **Session Lifecycle**: `on_session_start`, `on_session_end`.
*   **LLM Interaction**: `pre_llm_call`, `post_llm_call`, `transform_llm_output`.
*   **Tool Execution**: `pre_tool_call`, `post_tool_call`, `transform_tool_result`.

### Claude Compatibility
To support the ecosystem of Claude Desktop plugins, DojoAgents provides a mapping layer `CLAUDE_TO_DOJO_HOOKS` that translates Claude-style hook names (e.g., `UserPromptSubmit`) to native Dojo hooks (e.g., `pre_llm_call`) [dojoagents/plugins/registry.py:29-35]().

**Hook Execution Context**
```mermaid
graph LR
    subgraph "AgentLoop (strands-agents)"
        Loop["run()"]
    end

    subgraph "DojoPluginBridge"
        Trigger["trigger_hooks(hook_name)"]
    end

    subgraph "Plugins"
        H1["on_session_start"]
        H2["pre_tool_call"]
        H3["GuardrailCheck"]
    end

    Loop --> Trigger
    Trigger --> H1
    Trigger --> H2
    H3 -- "GuardrailHaltException" --> Loop
```
**Sources:** [dojoagents/plugins/registry.py:16-35](), [docs/site/en/reference/plugin-manifest.md:30-43]()

For details on implementing these hooks and using the `GuardrailHaltException` for safety, see [Lifecycle Hooks and Guardrails](#6.2).

## Integration Capabilities

Beyond simple hooks and tools, plugins serve as a bridge for several advanced features:

| Capability | Description | Code Reference |
| :--- | :--- | :--- |
| **MCP Servers** | Plugins can define `mcpServers` in their manifests, which are merged into the global agent configuration. | [dojoagents/plugins/registry.py:82]() |
| **Skill Injection** | Plugins can provide directories containing `.md` skill definitions to be loaded by the `SkillManager`. | [dojoagents/plugins/registry.py:81]() |
| **Path Resolution** | Manifests support template variables like `${DOJO_PLUGIN_ROOT}` to ensure portable path references. | [dojoagents/plugins/registry.py:87-92]() |
| **Environment Injection** | Plugins can inject their `bin/` directories into the system `PATH` for the agent's execution environment. | [docs/site/en/reference/plugin-manifest.md:59]() |

**Sources:** [dojoagents/plugins/registry.py:81-97](), [docs/site/en/reference/plugin-manifest.md:45-54]()

---

