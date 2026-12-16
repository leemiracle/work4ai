<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 9 OpenClaw Plugin · fetched 2026-11-19 -->

# OpenClaw Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [plugins/openclaw/README.md](plugins/openclaw/README.md)
- [plugins/openclaw/openclaw.plugin.json](plugins/openclaw/openclaw.plugin.json)
- [plugins/openclaw/package-lock.json](plugins/openclaw/package-lock.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/openclaw/src/convert.ts](plugins/openclaw/src/convert.ts)
- [plugins/openclaw/src/engine.ts](plugins/openclaw/src/engine.ts)
- [plugins/openclaw/src/gateway-config.ts](plugins/openclaw/src/gateway-config.ts)
- [plugins/openclaw/src/index.ts](plugins/openclaw/src/index.ts)
- [plugins/openclaw/src/plugin/index.ts](plugins/openclaw/src/plugin/index.ts)
- [plugins/openclaw/src/proxy-manager.ts](plugins/openclaw/src/proxy-manager.ts)
- [plugins/openclaw/src/tools/headroom-retrieve.ts](plugins/openclaw/src/tools/headroom-retrieve.ts)
- [plugins/openclaw/test/convert.test.ts](plugins/openclaw/test/convert.test.ts)
- [plugins/openclaw/test/engine-normalization.test.ts](plugins/openclaw/test/engine-normalization.test.ts)
- [plugins/openclaw/test/engine.test.ts](plugins/openclaw/test/engine.test.ts)
- [plugins/openclaw/test/gateway-config.test.ts](plugins/openclaw/test/gateway-config.test.ts)
- [plugins/openclaw/test/plugin-runtime-routing.test.ts](plugins/openclaw/test/plugin-runtime-routing.test.ts)
- [plugins/openclaw/test/proxy-manager.test.ts](plugins/openclaw/test/proxy-manager.test.ts)
- [plugins/openclaw/tsconfig.json](plugins/openclaw/tsconfig.json)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)

</details>



The `@headroom-ai/openclaw` TypeScript plugin integrates Headroom's context optimization capabilities directly into the [OpenClaw](https://github.com/openclaw/openclaw) agent framework. It serves as a specialized `ContextEngine` that compresses tool outputs, source code, and structured data by 70-90% without requiring additional LLM calls [plugins/openclaw/README.md:1-3]().

The plugin operates by intercepting OpenClaw's context assembly process, routing it through a Headroom proxy (local or remote), and applying algorithmic compression strategies like **SmartCrusher** and **CCR** (Compress-Cache-Retrieve) [plugins/openclaw/src/engine.ts:145-155]().

### Plugin Integration Overview

The plugin registers two primary components within the OpenClaw environment:
1.  **HeadroomContextEngine**: A `context-engine` implementation that manages the lifecycle of message assembly and compaction [plugins/openclaw/src/engine.ts:18-24]().
2.  **CCR Retrieval Tool**: An automatically registered tool that allows agents to retrieve the original, uncompressed content of any message via its unique hash [plugins/openclaw/src/plugin/index.ts:128-133]().

### System Component Architecture

The following diagram illustrates how the OpenClaw plugin bridges the agent framework's message space with the Headroom optimization pipeline.

**Diagram: OpenClaw to Headroom Integration Flow**
```mermaid
graph TD
    subgraph "OpenClaw_Space"
        A["OpenClaw_Agent"] -- "Assembles Context" --> B["HeadroomContextEngine"]
        B -- "agentToOpenAI()" --> C["OpenAI_Message_Format"]
    end

    subgraph "Headroom_Code_Space"
        C -- "compress()" --> D["TransformPipeline"]
        D -- "SmartCrusher / CCR" --> E["Optimization_Engine"]
        E -- "openAIToAgent()" --> F["Compressed_AgentMessages"]
    end

    F -- "Returns Context" --> A
    A -- "headroom_retrieve(hash)" --> G["headroom_retrieve_tool"]
    G -- "fetch(/v1/retrieve)" --> E
```
**Sources:** [plugins/openclaw/src/engine.ts:78-92](), [plugins/openclaw/src/convert.ts:1-20](), [plugins/openclaw/src/plugin/index.ts:128-133]()

---

## Installation & Setup

The plugin can be installed using the OpenClaw CLI. Because it possesses the capability to launch a local proxy subprocess, it requires the `--dangerously-force-unsafe-install` flag [plugins/openclaw/README.md:13-20]().

```bash
# Recommended one-command setup
headroom wrap openclaw

# Manual installation
pip install "headroom-ai[proxy]"
openclaw plugins install --dangerously-force-unsafe-install headroom-ai/openclaw
```

### Configuration
Configuration is managed via the `openclaw.json` config file under the `plugins.entries.headroom` key [plugins/openclaw/README.md:58-74]().

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enabled` | `boolean` | `true` | Enables or disables the plugin. |
| `proxyUrl` | `string` | `undefined` | URL of the Headroom proxy. If omitted, auto-detects on localhost. |
| `proxyPort` | `number` | `8787` | Port for local auto-detection/auto-start. |
| `autoStart` | `boolean` | `false` | Whether to launch a local `headroom proxy` if none is detected. |
| `gatewayProviderIds` | `string[]` | `[]` | List of provider IDs to route through the proxy in memory. |

**Sources:** [plugins/openclaw/openclaw.plugin.json:34-84](), [plugins/openclaw/src/gateway-config.ts:3-14]()

---

## Core Components

### [Plugin Architecture & Context Engine](#9.1)
The `HeadroomContextEngine` implements the standard OpenClaw `ContextEngine` interface [plugins/openclaw/src/engine.ts:18-24](). It handles the `assemble()` hook, which is the core entry point for context optimization. During assembly, it converts OpenClaw's internal `AgentMessage` format to OpenAI format using `agentToOpenAI`, calls the `compress()` utility from the `headroom-ai` SDK, and then converts the results back using `openAIToAgent` [plugins/openclaw/src/engine.ts:78-120]().

For more details on message conversion and the assembly lifecycle, see [Plugin Architecture & Context Engine](#9.1).

### [ProxyManager & Gateway Routing](#9.2)
The `ProxyManager` is responsible for ensuring a Headroom proxy is available [plugins/openclaw/src/proxy-manager.ts:60-68](). It follows a "probe-then-launch" sequence:
1.  **Probe**: Checks if a proxy is already running at the configured `proxyUrl` or default local candidates [plugins/openclaw/src/proxy-manager.ts:87-95]().
2.  **Launch**: If `autoStart` is enabled and the URL is local, it attempts to launch the proxy using a prioritized list of launchers (PATH, local npm, global npm, or Python) [plugins/openclaw/src/proxy-manager.ts:180-205]().

Additionally, the plugin performs **In-Memory Gateway Routing**. It rewrites the `baseUrl` of specified providers (like `openai-codex` or `anthropic`) to point to the Headroom proxy origin while preserving protocol-specific path segments (e.g., `/v1`, `/backend-api`) [plugins/openclaw/src/gateway-config.ts:123-143]().

For details on the launcher detection order and URL rewriting logic, see [ProxyManager & Gateway Routing](#9.2).

---

## Runtime Proxy Discovery

The following diagram details the internal logic of `ProxyManager` when attempting to resolve a functional Headroom backend.

**Diagram: Proxy Discovery & Lifecycle**
```mermaid
graph TD
    Start["ProxyManager.start()"] --> Probe["probeHeadroomProxy(url)"]
    Probe -- "Success" --> Ready["Set_proxyUrl"]
    Probe -- "Fail_&_Local" --> AutoStart["startHeadroomProxy()"]
    
    subgraph "Launcher_Search_Order"
        AutoStart --> L1["PATH_headroom"]
        L1 -- "Missing" --> L2["Local_npm_bin"]
        L2 -- "Missing" --> L3["Global_npm_bin"]
        L3 -- "Missing" --> L4["Python_module_headroom"]
    end

    L1 & L2 & L3 & L4 -- "spawn()" --> Wait["waitForHeadroomProxy()"]
    Wait --> Ready
    
    subgraph "In-Memory_Routing"
        Ready --> Route["applyGatewayProviderBaseUrlsInPlace()"]
        Route --> Update["Update_api.config"]
    end
```
**Sources:** [plugins/openclaw/src/proxy-manager.ts:72-139](), [plugins/openclaw/src/proxy-manager.ts:180-205](), [plugins/openclaw/src/gateway-config.ts:67-121]()

---

