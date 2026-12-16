<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 8 Plugin and Tool System · fetched 2026-11-16 -->

# Plugin and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift](Packages/OsaurusCore/Managers/Plugin/PluginManager.swift)
- [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift](Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift)
- [Packages/OsaurusCore/Services/Keychain/ToolSecretsKeychain.swift](Packages/OsaurusCore/Services/Keychain/ToolSecretsKeychain.swift)
- [Packages/OsaurusCore/Tests/Plugin/PluginAgentScopingTests.swift](Packages/OsaurusCore/Tests/Plugin/PluginAgentScopingTests.swift)
- [Packages/OsaurusCore/Tests/Tool/EnvelopeAssertions.swift](Packages/OsaurusCore/Tests/Tool/EnvelopeAssertions.swift)
- [Packages/OsaurusCore/Tools/PluginABI/osaurus_plugin.h](Packages/OsaurusCore/Tools/PluginABI/osaurus_plugin.h)

</details>



This page provides a high-level overview of the extensibility system in Osaurus, covering the C ABI plugin contract, the central plugin repository, the installation pipeline, runtime loading via `dlopen`, tool registration, execution, and permission policies.

As a PARENT page, this section summarizes the subsystem architecture. For detailed technical specifications, implementation details, and edge cases, please refer to the child pages:
- [Plugin Architecture and C ABI](#8.1) — covers `osaurus_plugin_entry_v2`, `osr_plugin_api`, ABI headers, `PluginManifest`, `ToolSpec`, and plugin scaffolding.
- [Plugin Installation and Runtime Loading](#8.2) — covers `PluginRepositoryService`, `PluginInstallManager`, cryptographic verification, receipts, `InstalledPluginsStore`, and the CLI lifecycle.
- [Tool Registry and Execution](#8.3) — covers `ToolRegistry`, `OsaurusTool`, `ToolEnvelope`, capability loaders, and tool categories.
- [Tool Permissions and Policy](#8.4) — covers `ToolPermissionPromptService`, approval cards, `ToolPermissionPolicy`, and execution surfaces.

---

## Overview of the Extensibility Architecture

The Osaurus extension system allows native C/C++/Rust dynamic libraries (`.dylib`) and remote services to expose custom tools and capabilities to local AI agents. The subsystem bridges natural language user requests with deterministic tool execution through a secure, sandboxed host bridge.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UserPromptOrAgentIntent"] --> B["OsaurusRouterAndChatEngine"]
  end

  subgraph "CodeEntitySpace"
    B --> C["ToolRegistry.shared.invokeTool(name:arguments:agentId:)"]
    C --> D["PluginManager.shared.loadedPlugin(for:)"]
    D --> E["ExternalPlugin.invoke(type:id:payload:)"]
    E --> F["osr_invoke_t"]
    F --> G["PluginHostContext"]
    G --> H["ToolSecretsKeychain"]
  end

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style H fill:none,stroke:#000,stroke-width:2px
```
This diagram illustrates the flow from a natural language request to the execution of a plugin tool. The `ToolRegistry` dispatches to the `PluginManager`, which then calls the `ExternalPlugin`'s `invoke` method, ultimately triggering the C ABI function `osr_invoke_t`. The `PluginHostContext` provides callbacks to the plugin, including access to `ToolSecretsKeychain` for secure storage.

Sources: [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift:150-151](), [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift:33-38](), [Packages/OsaurusCore/Services/Keychain/ToolSecretsKeychain.swift:11-13](), [Packages/OsaurusCore/Tools/PluginABI/osaurus_plugin.h:25-29]()

---

## 8.1 Plugin Architecture and C ABI

Plugins interact with Osaurus through a stable C ABI contract. The entry point `osaurus_plugin_entry_v2` receives a pointer to an `osr_host_api` struct containing host callbacks for database operations, secure configuration storage, LLM inference, and HTTP requests [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift:132-172](), [Packages/OsaurusCore/Tools/PluginABI/osaurus_plugin.h:133-171](). The `osr_host_api` struct defines the host-to-plugin communication interface, including functions like `osr_config_get_t` for retrieving configuration values and `osr_log_t` for logging [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift:70-75](). The layout of this struct is frozen to ensure ABI compatibility across versions [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift:127-130]().

For detailed specifications on ABI versions, manifest definitions, secret specifications, and the `osaurus tools create` scaffolding utility, see [Plugin Architecture and C ABI](#8.1).

Sources: [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift:70-75](), [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift:127-130](), [Packages/OsaurusCore/Models/Plugin/ExternalPlugin.swift:132-172](), [Packages/OsaurusCore/Tools/PluginABI/osaurus_plugin.h:133-171]()

---

## 8.2 Plugin Installation and Runtime Loading

`PluginManager` is responsible for the loading and lifecycle of external plugins [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift:5-8](). It maintains a list of `LoadedPlugin` instances and tracks `FailedPlugin` entries [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift:69-74](). Plugins are discovered via `CentralRepositoryManager` and installed using `PluginInstallManager`. The installation pipeline downloads plugin archives, verifies SHA256 checksums and Minisign cryptographic signatures, extracts contents safely, quarantines resources, and writes execution receipts. At runtime, `PluginManager` loads libraries via `dlopen` [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift:8-9]().

For detailed workflows regarding semantic versioning, receipt generation, `InstalledPluginsStore`, and CLI upgrade/rollback commands, see [Plugin Installation and Runtime Loading](#8.2).

Sources: [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift:5-8](), [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift:8-9](), [Packages/OsaurusCore/Managers/Plugin/PluginManager.swift:69-74]()

---

## 8.3 Tool Registry and Execution

`ToolRegistry` acts as the central hub for registering, querying, and executing built-in and external tools. Tools expose OpenAI-compatible schemas, return standardized `ToolEnvelope` results, and utilize `CapabilityLoadBuffer` for dynamic capability discovery. The `ToolEnvelope` structure is used to encapsulate the results of tool execution, including success payloads and structured error messages [Packages/OsaurusCore/Tests/Tool/EnvelopeAssertions.swift:15-69]().

For detailed information on tool specifications, output compression, denial lists, and work versus folder tool categories, see [Tool Registry and Execution](#8.3).

Sources: [Packages/OsaurusCore/Tests/Tool/EnvelopeAssertions.swift:15-69]()

---

## 8.4 Tool Permissions and Policy

To protect system integrity, tool execution is governed by `ToolPermissionPolicy` and `ToolExecutionSurface`. Sensitive operations require user approval via `ToolPermissionPromptService` and interactive approval cards. The system enforces agent-scoping for plugin-initiated dispatches and inference, ensuring that plugins operate within the context of the agent that invoked them [Packages/OsaurusCore/Tests/Plugin/PluginAgentScopingTests.swift:12-16](). Configuration values stored by plugins are also agent-scoped, with a maximum size limit of 1 MiB to prevent misuse [Packages/OsaurusCore/Tools/PluginABI/osaurus_plugin.h:108-111](), [Packages/OsaurusCore/Tests/Plugin/PluginAgentScopingTests.swift:147-152]().

For details on headless guards, execution surfaces, and auto-approval rules, see [Tool Permissions and Policy](#8.4).

Sources: [Packages/OsaurusCore/Tools/PluginABI/osaurus_plugin.h:108-111](), [Packages/OsaurusCore/Tests/Plugin/PluginAgentScopingTests.swift:12-16](), [Packages/OsaurusCore/Tests/Plugin/PluginAgentScopingTests.swift:147-152]()

---

