<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 6 SDK and Integrations · fetched 2026-11-19 -->

# SDK and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [.releasemetadata](.releasemetadata)
- [CHANGELOG.md](CHANGELOG.md)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/parser.py](headroom/parser.py)
- [headroom/utils.py](headroom/utils.py)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/opencode/package.json](plugins/opencode/package.json)
- [pyproject.toml](pyproject.toml)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [server.json](server.json)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_utils.py](tests/test_utils.py)
- [uv.lock](uv.lock)

</details>



The Headroom ecosystem provides a multi-layered integration strategy designed to fit into any LLM application stack. Whether building a new Python application via `HeadroomClient` [headroom/__init__.py:197](), a TypeScript-based web service using `headroom-ai` [sdk/typescript/package.json:2-3](), or integrating with orchestration frameworks like Agno via `HeadroomAgnoModel` [headroom/integrations/agno/model.py:68](), Headroom offers native SDKs and adapters to optimize context consumption.

The following diagram illustrates the relationship between client spaces and code entities within the codebase.

### SDK and Integration Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PythonApp["Python Application"] --> |"wraps client"| HeadroomPythonSDK["Headroom Python SDK"]
        TSApp["TypeScript Service"] --> |"npm package"| HeadroomTSSDK["Headroom TypeScript SDK"]
        AgentFrameworks["Agent Frameworks"] --> |"adapters"| HeadroomPythonSDK
    end

    subgraph "CodeEntitySpace"
        HeadroomPythonSDK --> HeadroomClientPy["headroom.client:HeadroomClient"]
        HeadroomTSSDK --> SDKTypeScriptIndex["sdk/typescript/package.json"]
        AgentFrameworks --> HeadroomIntegrations["headroom/integrations/"]
    end

    subgraph "CoreLogic"
        HeadroomClientPy --> |"calls"| HeadroomCompressPy["headroom.compress:compress"]
        HeadroomCompressPy --> TransformPipelinePy["headroom.transforms.pipeline:TransformPipeline"]
    end

    SDKTypeScriptIndex -.-> |"HTTP POST /v1/compress"| HeadroomProxy["Headroom Proxy Server"]
```
Sources: [headroom/__init__.py:197-198](), [headroom/compress.py:171-179](), [sdk/typescript/package.json:2-3]()

---

## Python SDK

The Python SDK is the primary interface for programmatically interacting with Headroom's compression engine without using the standalone proxy server. The core of the SDK is the `HeadroomClient` [headroom/__init__.py:197](), which wraps existing LLM clients (`OpenAI`, `Anthropic`) to provide transparent optimization.

For simpler use cases, the SDK exposes a "one-function" API: `compress()` [headroom/__init__.py:86]() and `compress_spreadsheet()` [headroom/__init__.py:86](). These functions accept a list of messages or spreadsheet data and return a `CompressResult` [headroom/__init__.py:86]() containing optimized content and savings metrics.

### Key Capabilities:
*   **Transparent Wrapping**: Wrap an existing LLM client using `HeadroomClient` [headroom/__init__.py:197]() to intercept API calls.
*   **Simulation**: Use `client.chat.completions.simulate()` [headroom/__init__.py:50-53]() to calculate potential savings and view planned transforms before sending a request, returning a `SimulationResult` [headroom/__init__.py:121]().
*   **Provider Adapters**: Native support for `OpenAIProvider` [headroom/__init__.py:97]() and `AnthropicProvider` [headroom/__init__.py:98](). The SDK also supports `LiteLLM` [pyproject.toml:56]() for broader compatibility with various LLM APIs.
*   **Backends Layer**: The SDK leverages a backends layer for pricing and model resolution, along with a tokenizer registry [headroom/client.py:28]().
*   **Universal Compression Handler**: The `TransformPipeline` [headroom/transforms/__init__.py:135]() orchestrates the various compression stages.

For details, see [Python SDK](#6.1).

Sources: [headroom/__init__.py:50-53](), [headroom/__init__.py:86](), [headroom/__init__.py:97-98](), [headroom/__init__.py:121](), [headroom/__init__.py:197](), [headroom/client.py:28](), [headroom/transforms/__init__.py:135](), [pyproject.toml:56]()

---

## TypeScript SDK

The TypeScript SDK (`headroom-ai` on npm) provides a lightweight bridge for Node.js and browser-based applications [sdk/typescript/package.json:2-3](). It exports adapters for popular libraries including OpenAI, Anthropic, Gemini, and the Vercel AI SDK [sdk/typescript/package.json:14-65]().

### Integration Points:
*   **`compress()` API**: A direct function to perform context compression.
*   **Provider Adapters**: Native exports for `@ai-sdk/provider`, `@anthropic-ai/sdk`, and `openai` [sdk/typescript/package.json:75-80]().
*   **Path Utilities**: Includes utilities for handling file paths and other common operations.
*   **Delegation to Proxy**: The TypeScript SDK delegates compression requests to the Headroom proxy's HTTP endpoint for processing.
*   **Modular Exports**: Supports both ESM and CommonJS with dedicated entry points for each provider [sdk/typescript/package.json:14-65]().

For details, see [TypeScript SDK](#6.2).

Sources: [sdk/typescript/package.json:2-3](), [sdk/typescript/package.json:14-65](), [sdk/typescript/package.json:75-80]()

---

## Framework Integrations

Headroom provides first-class support for popular LLM orchestration frameworks. These integrations allow developers to add context optimization to complex agentic workflows with minimal code changes.

### Supported Frameworks:
| Framework | Integration Type | Code Pointer |
| :--- | :--- | :--- |
| **LangChain** | Chat Model & Retriever | `headroom.integrations.langchain` |
| **Agno** | Model Adapter | `headroom.integrations.agno.HeadroomAgnoModel` [headroom/integrations/agno/model.py:68]() |
| **LiteLLM** | Callback Hook | `litellm` [pyproject.toml:56]() |
| **ASGI** | Middleware | `headroom.integrations.asgi` |
| **AutoGen/CrewAI** | Integrations | `headroom.integrations.autogen`, `headroom.integrations.crewai` |
| **MCP** | Server Tools | `mcp` [pyproject.toml:81]() |

The Agno integration, specifically `HeadroomAgnoModel` [headroom/integrations/agno/model.py:68](), wraps any Agno model to apply Headroom context optimization before API calls [headroom/integrations/agno/model.py:70-74](). The MCP (Model Context Protocol) integration exposes `headroom_compress`, `headroom_retrieve`, and `stats` as tools that can be called by any MCP-compliant agent [pyproject.toml:81]().

For details, see [Framework Integrations](#6.3).

Sources: [headroom/integrations/agno/model.py:68](), [headroom/integrations/agno/model.py:70-74](), [pyproject.toml:56](), [pyproject.toml:81](), [uv.lock:53-54]()

---

## OpenClaw Plugin

The `headroom-openclaw` plugin [plugins/openclaw/package.json:2]() is a specialized integration for the OpenClaw agent ecosystem. It provides an automated lifecycle for proxy management and engine normalization.

### System Mapping: Code to Plugin Logic

```mermaid
graph LR
    subgraph "NaturalLanguagePluginSpace"
        OC_Hook["OpenClaw Hook"] --> PluginShim["plugins/openclaw/hook-shim"]
        OC_Ext["OpenClaw Extension"] --> DistIndexJS["plugins/openclaw/dist/index.js"]
    end

    subgraph "CodeEntitySpace"
        DistIndexJS --> HeadroomAINPM["headroom-ai (npm)"]
        HeadroomAINPM --> |"delegates to HTTP endpoint"| HeadroomProxy["Headroom Proxy Server"]
    end
```
Sources: [plugins/openclaw/package.json:40-55](), [sdk/typescript/package.json:2-3]()

The plugin utilizes a `ProxyManager` to handle the lifecycle of the optimization layer, ensuring that agent traffic is routed through the `headroom-proxy` while maintaining compatibility with the `headroom-agent-hooks` marketplace [plugins/headroom-agent-hooks/.claude-plugin/plugin.json:1-17](). It also includes utilities for engine normalization and gateway configuration, and integrates with the `headroom-agent-hooks` marketplace plugin. The `OpenCode` plugin and the transport layer are also part of this integration.

For details, see [OpenClaw Plugin](#6.4).

Sources: [plugins/headroom-agent-hooks/.claude-plugin/plugin.json:1-17](), [plugins/openclaw/package.json:2](), [plugins/openclaw/package.json:40-55]()

---

