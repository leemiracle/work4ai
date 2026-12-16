<!-- source: DeepWiki mcp.deepwiki.com · repo google-gemini/gemini-cli · page 5 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extensions/index.md](docs/extensions/index.md)
- [packages/cli/src/commands/extensions/configure.test.ts](packages/cli/src/commands/extensions/configure.test.ts)
- [packages/cli/src/commands/extensions/configure.ts](packages/cli/src/commands/extensions/configure.ts)
- [packages/cli/src/commands/extensions/utils.ts](packages/cli/src/commands/extensions/utils.ts)
- [packages/cli/src/config/extension-manager-agents.test.ts](packages/cli/src/config/extension-manager-agents.test.ts)
- [packages/cli/src/config/extension-manager-hydration.test.ts](packages/cli/src/config/extension-manager-hydration.test.ts)
- [packages/cli/src/config/extension-manager-scope.test.ts](packages/cli/src/config/extension-manager-scope.test.ts)
- [packages/cli/src/config/extensions/extensionSettings.test.ts](packages/cli/src/config/extensions/extensionSettings.test.ts)
- [packages/cli/src/config/extensions/extensionSettings.ts](packages/cli/src/config/extensions/extensionSettings.ts)
- [packages/cli/src/ui/components/views/ExtensionsList.test.tsx](packages/cli/src/ui/components/views/ExtensionsList.test.tsx)
- [packages/cli/src/ui/components/views/ExtensionsList.tsx](packages/cli/src/ui/components/views/ExtensionsList.tsx)
- [packages/core/src/utils/filesearch/crawlCache.test.ts](packages/core/src/utils/filesearch/crawlCache.test.ts)
- [packages/core/src/utils/filesearch/crawlCache.ts](packages/core/src/utils/filesearch/crawlCache.ts)
- [packages/test-utils/src/file-system-test-helpers.ts](packages/test-utils/src/file-system-test-helpers.ts)

</details>



This section covers advanced features and extensibility mechanisms designed for power users and developers. These topics enable deep customization of Gemini CLI behavior through extensions, MCP servers, hooks, and programmatic integration patterns. For basic configuration and usage, see [Getting Started](#2) and [User Guide](#3). For internal system architecture details, see [Core Systems](#4).

## Architecture Overview

The advanced systems are orchestrated primarily through the `Config` class, which acts as a dependency injection container. The extension and MCP systems enable external capabilities by registering tools, prompts, and resources into core registries.

### Settings Precedence and Merging

The final configuration is a result of a hierarchical merge of multiple sources. The system gathers configurations from system, user, and workspace levels, resolving environment variables and secret tokens within the objects.

### Settings Merge Hierarchical Resolution
```mermaid
graph TB
    subgraph "Layer 1 (lowest priority)"
        Schema["SchemaDefaults"]
    end
    subgraph "Layer 2"
        SysDef["SystemDefaults"]
    end
    subgraph "Layer 3"
        UserSettings["UserSettings"]
    end
    subgraph "Layer 4"
        WorkspaceSettings["WorkspaceSettings"]
    end
    subgraph "Post-merge overlays"
        EnvVars["EnvironmentVariableExpansion"]
        CLIArgs["CLIArgsOverrides"]
    end
    subgraph "Output"
        MergedSettings["MergedSettings"]
        ConfigClass["Config"]
    end

    Schema --> Merger["customDeepMerge"]
    SysDef --> Merger
    UserSettings --> EnvVars
    WorkspaceSettings --> EnvVars
    EnvVars --> Merger
    Merger --> MergedSettings
    CLIArgs -.->|"runtime override"| MergedSettings
    MergedSettings --> ConfigClass
```
Sources: [packages/core/src/tools/mcp-client.ts:88-88](), [packages/cli/src/config/extension.test.ts:32-36](), [packages/cli/src/config/extension.test.ts:218-220]()

---

## 5.1. Extension System

Extensions package prompts, MCP servers, custom commands, themes, hooks, sub-agents, and agent skills into a shareable format. The `ExtensionManager` [packages/cli/src/config/extension-manager.ts:49-49]() orchestrates the discovery, installation, integrity verification, and lifecycle management of extensions across user and workspace scopes.

For detailed documentation on architecture, discovery, loading, lifecycle, installation, updates, and contribution points, see [Extension System](#5.1).

### Extension Management Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ExtMgr["ExtensionManager"]
        Installer["ExtensionInstaller"]
        Storage["ExtensionStorage"]
    end
    subgraph "CodeEntitySpace"
        ExtensionManagerClass["ExtensionManager_packages/cli/src/config/extension-manager.ts"]
        ExtensionStorageClass["ExtensionStorage_packages/cli/src/config/extensions/storage.ts"]
        GitHubFetcher["fetchReleaseFromGithub_packages/cli/src/config/extensions/github.ts"]
    end

    ExtMgr --> ExtensionManagerClass
    Installer --> GitHubFetcher
    Storage --> ExtensionStorageClass
```
Sources: [packages/cli/src/config/extension-manager.ts:49-49](), [packages/cli/src/config/extensions/storage.ts:1-25]()

---

## 5.2. Extension Configuration and Variables

Extensions define required configuration in manifests via `ExtensionConfig` [packages/cli/src/config/extension.ts:24-49](). Settings can be scoped to user or workspace levels, storing sensitive tokens securely using `KeychainTokenStorage` [packages/cli/src/config/extensions/extensionSettings.ts:16-16]() and non-sensitive variables in `.env` files managed by `maybePromptForSettings` [packages/cli/src/config/extensions/extensionSettings.ts:62-68]().

For detailed documentation on manifests, `.env` files, variable resolution, hydration, consent, and settings management, see [Extension Configuration and Variables](#5.2).

Sources: [packages/cli/src/config/extensions/extensionSettings.ts:1-213](), [packages/cli/src/config/extension.ts:24-49]()

---

## 5.3. MCP Server Management

The Model Context Protocol (MCP) integration allows the CLI to connect to external tool and resource providers. The `McpClientManager` [packages/core/src/tools/mcp-client-manager.ts:37-37]() coordinates multiple `McpClient` [packages/core/src/tools/mcp-client.ts:152-152]() instances across Stdio, Server-Sent Events (SSE), and Streamable HTTP transports [packages/core/src/tools/mcp-client.ts:16-23]().

### MCP Client and Tool Registry Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Manager["McpClientManager"]
        Client["McpClient"]
        Registry["ToolRegistry"]
    end
    subgraph "CodeEntitySpace"
        McpMgrClass["McpClientManager_packages/core/src/tools/mcp-client-manager.ts"]
        McpClientClass["McpClient_packages/core/src/tools/mcp-client.ts"]
        ToolRegClass["ToolRegistry_packages/core/src/tools/tool-registry.ts"]
    end

    Manager --> McpMgrClass
    Client --> McpClientClass
    Registry --> ToolRegClass
```
Sources: [packages/core/src/tools/mcp-client-manager.ts:37-37](), [packages/core/src/tools/mcp-client.ts:152-152](), [packages/core/src/tools/tool-registry.ts:231-231]()

For detailed documentation on `McpClientManager`, `McpClient`, transport types, OAuth authentication providers, token storage, dynamic updates, and the resource system, see [MCP Server Management](#5.3).

Sources: [packages/core/src/tools/mcp-client-manager.ts:37-97](), [packages/core/src/tools/mcp-client.ts:16-152]()

---

## 5.4. Telemetry and Observability

To monitor performance, usage patterns, and errors, the CLI integrates observability mechanisms including `ClearcutLogger` for event logging and OpenTelemetry connectors. These systems respect strict user privacy settings and anonymize telemetry payloads.

For detailed documentation on `ClearcutLogger`, OpenTelemetry integration, metrics, event logging, telemetry configuration, and performance/memory monitoring, see [Telemetry and Observability](#5.4).

Sources: [packages/core/src/utils/debugLogger.ts:1-50]()

---

## 5.5. Security and Approval System

The security architecture prevents unauthorized tool execution and safeguards local file integrity. The `PolicyEngine` evaluates rule-based policies and approval modes (DEFAULT, AUTO_EDIT, YOLO) [packages/core/src/tools/tools.ts:170-170](), while folder trust and gitignore safety mechanisms guard workspace operations.

For detailed documentation on `PolicyEngine`, policy rules, approval modes, confirmation flows, checker systems, trust management, folder trust, and gitignore safety, see [Security and Approval System](#5.5).

Sources: [packages/core/src/tools/tools.ts:170-219]()

---

## 5.6. Model Configuration and Routing

Model selection and routing are governed by services that evaluate availability, quotas, and capability requirements. The `ModelRouterService` and `ModelAvailabilityService` handle fallback strategies and route requests between cloud models and local LiteRT-LM instances.

For detailed documentation on model selection, `ModelRouterService`, `ModelAvailabilityService`, quota handling, fallback strategies, and local LiteRT-LM routing, see [Model Configuration and Routing](#5.6).

Sources: [packages/core/src/services/modelRouterService.ts:1-50]()

---

## 5.7. Hooks System

The hooks system provides event-driven extension points throughout the agent lifecycle, such as before/after tool execution or session initialization. Hooks can be registered statically via extension configurations or dynamically at runtime.

For detailed documentation on hook lifecycle events, hook registration, execution, and integration with extensions, see [Hooks System](#5.7).

Sources: [packages/core/src/hooks/index.ts:1-22]()

---

## 5.8. A2A Server and Agent Protocol

The Agent-to-Agent (A2A) server enables multi-agent coordination and communication. It implements the Agent Client Protocol (ACP) to allow remote agents, IDE plugins, and peer instances to exchange messages and delegate tasks.

For detailed documentation on the Agent-to-Agent server, ACP integration, protocol implementation, and agent communication patterns, see [A2A Server and Agent Protocol](#5.8).

Sources: [packages/core/src/a2a/index.ts:1-30]()

---

## 5.9. SDK and Programmatic API

The `@google/gemini-cli-sdk` package exposes the internal capabilities of the Gemini CLI as a programmatic library. Using classes like `GeminiCliAgent` and `GeminiCliSession`, developers can embed CLI features, custom tools, and agent loops into external applications.

For detailed documentation on `@google/gemini-cli-sdk`, `GeminiCliAgent`, `GeminiCliSession`, programmatic tool use, and embedding CLI capabilities, see [SDK and Programmatic API](#5.9).

Sources: [packages/sdk/src/index.ts:1-11]()

---

## 5.10. Browser Agent

The browser automation agent enables the CLI to interact with web applications through visual tools and Chrome DevTools Protocol integration. Managed by `BrowserManager` and `chrome-devtools-mcp`, it provides screenshot capabilities, DOM inspection, and automated browser interaction under strict user consent controls.

For detailed documentation on the browser automation agent, `BrowserManager`, `chrome-devtools-mcp` integration, visual tools, and the browser consent flow, see [Browser Agent](#5.10).

Sources: [packages/core/src/browser/browserManager.ts:1-50]()

---

## 5.11. DevTools and Debugging

The `@google/gemini-cli-devtools` package provides inspection utilities for network traffic, console logs, and internal state. It features a WebSocket server architecture that connects debugging clients to running CLI sessions.

For detailed documentation on `@google/gemini-cli-devtools`, the network/console inspector, WebSocket server architecture, and how to enable devtools for debugging, see [DevTools and Debugging](#5.11).

Sources: [packages/devtools/src/index.ts:1-30]()

---

