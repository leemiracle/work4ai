<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 10 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-inspector.yml](.github/workflows/sync-inspector.yml)
- [docs/generate_docs.py](docs/generate_docs.py)
- [docs/inspector/changelog.mdx](docs/inspector/changelog.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx](docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_base.mdx](docs/python/api-reference/mcp_use_agents_adapters_base.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_google.mdx](docs/python/api-reference/mcp_use_agents_adapters_google.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx](docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx)
- [docs/python/api-reference/mcp_use_agents_adapters_openai.mdx](docs/python/api-reference/mcp_use_agents_adapters_openai.mdx)
- [docs/python/api-reference/mcp_use_agents_base.mdx](docs/python/api-reference/mcp_use_agents_base.mdx)
- [docs/python/api-reference/mcp_use_agents_display.mdx](docs/python/api-reference/mcp_use_agents_display.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_base.mdx](docs/python/api-reference/mcp_use_agents_managers_base.mdx)
- [docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx](docs/python/api-reference/mcp_use_agents_managers_server_manager.mdx)
- [docs/typescript/changelog/changelog.mdx](docs/typescript/changelog/changelog.mdx)
- [libraries/python/mcp_use/agents/adapters/base.py](libraries/python/mcp_use/agents/adapters/base.py)
- [libraries/python/mcp_use/agents/display.py](libraries/python/mcp_use/agents/display.py)

</details>



The mcp-use framework provides dual-language implementations in Python and TypeScript. Both SDKs share conceptual parity with parallel APIs for MCP client and agent functionality, though the framework has expanded to include robust server creation capabilities in both languages.

This section provides entry points to detailed API documentation for both implementations:
- **Python API Reference** (page 10.1): Complete documentation of the Python `mcp-use` package.
- **TypeScript API Reference** (page 10.2): Complete documentation of the TypeScript `mcp-use` monorepo packages.

## Package Overview

### Python SDK

The Python SDK is a comprehensive framework for building MCP agents, clients, and servers [libraries/python/pyproject.toml:4](). It leverages LangChain for agent orchestration and Pydantic for schema validation [libraries/python/pyproject.toml:24-27]().

| Package | Version | Description | Install Command |
|---------|---------|-------------|-----------------|
| `mcp-use` | 1.7.0 | Core framework (Agent, Client, Server) [libraries/python/pyproject.toml:2-3]() | `pip install mcp-use` |
| `mcp-use[anthropic]` | - | Anthropic LLM integration [libraries/python/pyproject.toml:49-51]() | `pip install mcp-use[anthropic]` |
| `mcp-use[openai]` | - | OpenAI LLM integration [libraries/python/pyproject.toml:52-54]() | `pip install mcp-use[openai]` |
| `mcp-use[e2b]` | - | E2B sandbox execution [libraries/python/pyproject.toml:58-60]() | `pip install mcp-use[e2b]` |

Sources: [libraries/python/pyproject.toml:1-60](), [docs/python/changelog/changelog.mdx:9-12]()

### TypeScript SDK

The TypeScript SDK is structured as a framework for building, testing, and shipping MCP servers and ChatGPT plugins [README.md:10-12](). It emphasizes a fully typed experience with native View support [README.md:18-19]().

| Package | Description | Install Command |
|---------|-------------|-----------------|
| `mcp-use` | Core framework for servers and React integration [README.md:29-30]() | `npm install mcp-use` |
| `create-mcp-use-app` | Project scaffolding CLI for generating new projects [README.md:71-72]() | `npx create-mcp-use-app` |
| `@mcp-use/react` | Hooks for building interactive MCP App views [README.md:183]() | `npm install @mcp-use/react` |

Sources: [README.md:1-100](), [docs/docs.json:33-40]()

## Conceptual Architecture Comparison

Both SDKs implement a layered architecture. While the Python SDK historically focused on Client/Agent roles, version 1.5.0 introduced a complete `MCPServer` implementation [docs/python/changelog/1_5_0.mdx:22-26]().

**Diagram: Shared Architecture Across Languages**

```mermaid
graph TB
    subgraph "Python SDK (mcp-use)"
        py_agent["MCPAgent<br/>(mcp_use.agents)"]
        py_client["MCPClient<br/>(mcp_use.client)"]
        py_server["MCPServer<br/>(mcp_use.server)"]
        py_router["MCPRouter<br/>(mcp_use.server.router)"]
    end
    
    subgraph "TypeScript SDK (mcp-use)"
        ts_server["MCPServer<br/>(mcp-use)"]
        ts_react["React Hooks<br/>(mcp-use/react)"]
    end
    
    subgraph "Shared MCP Primitives"
        concept_tools["Tools<br/>(Model-called actions)"]
        concept_resources["Resources<br/>(Read-only data)"]
        concept_prompts["Prompts<br/>(User templates)"]
    end
    
    py_server --> concept_tools
    ts_server --> concept_tools
    py_server --> concept_resources
    ts_server --> concept_resources
    
    py_agent --> py_client
    py_server --> py_router
    ts_server --> ts_react
```

Sources: [docs/python/changelog/1_5_0.mdx:57-61](), [README.md:113-167](), [docs/docs.json:129-141]()

## Core Components Mapping

| Concept | Python Implementation | TypeScript Implementation | Notes |
|---------|----------------------|---------------------------|-------|
| **Server** | `MCPServer` [docs/python/changelog/1_5_0.mdx:22]() | `MCPServer` [README.md:114]() | Hosts tools and resources |
| **Agent** | `MCPAgent` [docs/python/changelog/1_4_1.mdx:55]() | `MCPAgent` [docs/docs.json:176]() | Orchestrates LLM tool use |
| **Client** | `MCPClient` [docs/python/changelog/1_4_1.mdx:32]() | `MCPClient` [docs/docs.json:146]() | Connects to external servers |
| **Router** | `MCPRouter` [docs/python/changelog/1_5_0.mdx:57]() | N/A | Modular server organization |
| **Inspector**| Built-in [docs/python/changelog/1_5_0.mdx:188]() | Built-in [README.md:236]() | Web-based debugging UI |

Sources: [docs/python/changelog/1_5_0.mdx:22-61](), [README.md:97-121](), [docs/python/changelog/1_4_1.mdx:32-63]()

## Language-Specific Features

**Diagram: Code Entity Mapping for SDK Features**

```mermaid
graph LR
    subgraph "Python Entities"
        py_server["MCPServer class<br/>(mcp_use.server.MCPServer)"]
        py_router["MCPRouter class<br/>(mcp_use.server.MCPRouter)"]
        py_ctx["Context class<br/>(mcp_use.server.Context)"]
        py_base_adapter["BaseAdapter class<br/>(mcp_use.agents.adapters.base.BaseAdapter)"]
        py_openai_adapter["OpenAIMCPAdapter class<br/>(mcp_use.agents.adapters.openai.OpenAIMCPAdapter)"]
        py_anthropic_adapter["AnthropicMCPAdapter class<br/>(mcp_use.agents.adapters.anthropic.AnthropicMCPAdapter)"]
        py_google_adapter["GoogleMCPAdapter class<br/>(mcp_use.agents.adapters.google.GoogleMCPAdapter)"]
        py_langchain_adapter["LangChainAdapter class<br/>(mcp_use.agents.adapters.langchain_adapter.LangChainAdapter)"]
        py_log_agent_step["log_agent_step function<br/>(mcp_use.agents.display.log_agent_step)"]
        py_log_agent_stream["log_agent_stream function<br/>(mcp_use.agents.display.log_agent_stream)"]
    end
    
    subgraph "TypeScript Entities"
        ts_server["MCPServer class<br/>(mcp-use)"]
        ts_react["useToolContext hook<br/>(mcp-use/react)"]
        ts_zod["z (Zod Schema)<br/>(zod)"]
        ts_cli_servers_list["mcp-use servers list CLI command"]
        ts_cli_servers_env_set["mcp-use servers env set CLI command"]
        ts_cli_client_remove["mcp-use client remove CLI command"]
        ts_cli_screenshot["mcp-use screenshot CLI command"]
        ts_cli_dev["mcp-use dev CLI command"]
        ts_create_ai_sdk_tools["createAiSdkTools function<br/>(@mcp-use/client)"]
        ts_use_mcp["useMcp hook<br/>(@mcp-use/client)"]
        ts_view_renderer["ViewRenderer component<br/>(@mcp-use/client)"]
        ts_oauth_convex_provider["oauthConvexProvider function<br/>(mcp-use/oauth/convex)"]
        ts_list_all_resources["listAllResources function<br/>(@mcp-use/client)"]
        ts_inspector_connection_settings_form["ConnectionSettingsForm component<br/>(@mcp-use/inspector/client)"]
        ts_inspector_use_connection_form_state["useConnectionFormState hook<br/>(@mcp-use/inspector/client)"]
    end
    
    subgraph "System Features"
        feat_sampling["Sampling/Elicitation"]
        feat_modular["Modular Routing"]
        feat_ui["Interactive UI Views"]
        feat_transports["Multi-Transport (Stdio/SSE/HTTP)"]
        feat_llm_adapters["LLM Framework Adapters"]
        feat_cli_management["CLI Management & Debugging"]
        feat_ai_sdk_integration["AI SDK Integration"]
        feat_oauth_providers["OAuth Providers"]
        feat_inspector_extensibility["Inspector Extensibility"]
        feat_agent_display["Agent Output Display"]
    end
    
    py_ctx --> feat_sampling
    py_router --> feat_modular
    ts_react --> feat_ui
    ts_zod --> feat_ui
    py_server --> feat_transports
    ts_server --> feat_transports

    py_base_adapter --> feat_llm_adapters
    py_openai_adapter --> feat_llm_adapters
    py_anthropic_adapter --> feat_llm_adapters
    py_google_adapter --> feat_llm_adapters
    py_langchain_adapter --> feat_llm_adapters

    ts_cli_servers_list --> feat_cli_management
    ts_cli_servers_env_set --> feat_cli_management
    ts_cli_client_remove --> feat_cli_management
    ts_cli_screenshot --> feat_cli_management
    ts_cli_dev --> feat_cli_management

    ts_create_ai_sdk_tools --> feat_ai_sdk_integration
    ts_use_mcp --> feat_ai_sdk_integration
    ts_view_renderer --> feat_ai_sdk_integration

    ts_oauth_convex_provider --> feat_oauth_providers
    ts_list_all_resources --> feat_oauth_providers

    ts_inspector_connection_settings_form --> feat_inspector_extensibility
    ts_inspector_use_connection_form_state --> feat_inspector_extensibility

    py_log_agent_step --> feat_agent_display
    py_log_agent_stream --> feat_agent_display
```

Sources: [docs/python/changelog/1_5_0.mdx:57-162](), [README.md:80-92](), [libraries/typescript/packages/server/README.md:183-188](), [libraries/python/mcp_use/agents/adapters/base.py:22-29](), [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:24-31](), [docs/python/api-reference/mcp_use_agents_adapters_openai.mdx:20-27](), [docs/python/api-reference/mcp_use_agents_adapters_anthropic.mdx:20-27](), [docs/python/api-reference/mcp_use_agents_adapters_google.mdx:20-27](), [docs/python/api-reference/mcp_use_agents_adapters_langchain_adapter.mdx:22-29](), [docs/python/api-reference/mcp_use_agents_display.mdx:17-20](), [docs/python/api-reference/mcp_use_agents_display.mdx:38-41](), [docs/typescript/changelog/changelog.mdx:22-24](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:57-58](), [docs/typescript/changelog/changelog.mdx:72-73](), [docs/typescript/changelog/changelog.mdx:88-89](), [docs/inspector/changelog.mdx:81-82]()

### Python-Specific Capabilities
- **Modular Routing**: The `MCPRouter` class allows organizing tools and resources into reusable modules, similar to FastAPI's APIRouter [docs/python/changelog/1_5_0.mdx:57-61]().
- **Advanced Context**: The `Context` object provides methods for `sample()` (requesting LLM assistance from the client) and `elicit()` (getting structured input from the user) [docs/python/changelog/1_5_0.mdx:98-133]().
- **Code Mode**: Integration for direct code execution through MCP servers with isolated environments [docs/python/changelog/1_4_1.mdx:16-24]().
- **Middleware Pipeline**: Supports request/response interception, metrics collection, and transformation [docs/python/changelog/1_3_12.mdx:16-21]().
- **LLM Adapters**: `BaseAdapter` and its implementations like `OpenAIMCPAdapter`, `AnthropicMCPAdapter`, `GoogleMCPAdapter`, and `LangChainAdapter` provide a consistent interface for integrating MCP tools with various LLM frameworks [libraries/python/mcp_use/agents/adapters/base.py:22-29](). These adapters handle schema fixing and dynamic loading of tools, resources, and prompts [libraries/python/mcp_use/agents/adapters/base.py:73-95]().
- **Agent Display Utilities**: Functions like `log_agent_step` and `log_agent_stream` provide rich formatting and logging for agent interactions, including JSON and Markdown rendering [libraries/python/mcp_use/agents/display.py:16-183]().

Sources: [docs/python/changelog/1_5_0.mdx:57-162](), [docs/python/changelog/1_4_1.mdx:16-24](), [docs/python/changelog/1_3_12.mdx:16-21](), [libraries/python/mcp_use/agents/adapters/base.py:22-29](), [libraries/python/mcp_use/agents/adapters/base.py:73-95](), [libraries/python/mcp_use/agents/display.py:16-183]()

### TypeScript-Specific Capabilities
- **Native Views**: Bind React Views directly to tools to ship interactive apps within ChatGPT or Claude [README.md:87-89]().
- **Zod-Flow Typing**: Zod schemas flow from tool definitions to structured results and View props [README.md:83-85]().
- **High Throughput**: v2 measured 27% higher median throughput (10,982 ops/s) compared to v1 [benchmark.md:15]().
- **Edge Deployment**: Documentation and support for deploying to Supabase and other edge functions [docs/docs.json:110-112]().
- **AI SDK Adapter**: The `createAiSdkTools` function allows exposing MCP tools as AI SDK dynamic tools (v5–v7) without adding an AI SDK dependency [docs/typescript/changelog/changelog.mdx:38-39]().
- **Client Stability**: `useMcp` hook stabilizes `clientInfo` and `proxyConfig` dependencies to prevent unnecessary reconnections [docs/typescript/changelog/changelog.mdx:22-24](). `ViewRenderer` ensures proper cleanup on unmount [docs/typescript/changelog/changelog.mdx:25-26]().
- **OAuth Enhancements**: `oauthConvexProvider` verifies Convex OAuth Provider JWTs [docs/typescript/changelog/changelog.mdx:72-73](). Node OAuth rebinds the loopback listener after a failed bind [docs/typescript/changelog/changelog.mdx:57-58]().
- **CLI Improvements**: CLI commands like `servers list`, `servers env set`, `client remove`, and `screenshot` have received validation and error handling improvements [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:75-79]().
- **Inspector Extensibility**: The `@mcp-use/inspector/client` package exports `ConnectionSettingsForm` and `useConnectionFormState` for embedding Inspector connection forms and configuration state into other applications [docs/inspector/changelog.mdx:81-82]().

Sources: [README.md:80-92](), [benchmark.md:15](), [docs/docs.json:110-112](), [docs/typescript/changelog/changelog.mdx:22-26](), [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:57-58](), [docs/typescript/changelog/changelog.mdx:72-73](), [docs/typescript/changelog/changelog.mdx:75-79](), [docs/inspector/changelog.mdx:81-82]()

## Navigating the API Documentation

The detailed API documentation is split into language-specific sections:

### [Python API Reference](#10.1)
Covers the `mcp-use` package, including:
- `MCPServer`: Production-ready server class with multiple transport support [docs/python/changelog/1_5_0.mdx:22-55]().
- `MCPAgent`: Agent orchestration with LangChain 1.0 support [docs/python/changelog/1_4_0.mdx:98-102]().
- `MCPClient`: Client for managing multi-server connections and SSL verification [docs/python/changelog/1_4_1.mdx:66-77]().
- **Adapters**: `BaseAdapter` and its concrete implementations for various LLM frameworks [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:24-31]().
- **Display Utilities**: Functions for logging and pretty-printing agent steps and streams [docs/python/api-reference/mcp_use_agents_display.mdx:17-20]().

### [TypeScript API Reference](#10.2)
Covers the `mcp-use` library, including:
- `MCPServer`: Typed server implementation using Zod for validation [README.md:114-167]().
- `React Hooks`: `useToolContext` and `useCallTool` for building interactive Views [README.md:183-213]().
- `Deployment`: Guides for deploying to mcp-use, Google, and Supabase [docs/docs.json:105-112]().
- **Client-side Utilities**: `createAiSdkTools`, `useMcp`, `ViewRenderer`, and `listAllResources` for client-side interactions and integrations [docs/typescript/changelog/changelog.mdx:22-26](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:74-75]().
- **CLI Commands**: Detailed reference for `mcp-use` CLI commands for server management, environment variables, and debugging [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:75-79]().
- **Inspector Components**: `ConnectionSettingsForm` and `useConnectionFormState` for extending the Inspector's UI [docs/inspector/changelog.mdx:81-82]().

For details on the Python implementation, see [Python API Reference](#10.1).
For details on the TypeScript implementation, see [TypeScript API Reference](#10.2).

Sources: [docs/python/changelog/1_5_0.mdx:22-162](), [README.md:32-41](), [docs/docs.json:33-200](), [docs/python/api-reference/mcp_use_agents_adapters_base.mdx:24-31](), [docs/python/api-reference/mcp_use_agents_display.mdx:17-20](), [docs/typescript/changelog/changelog.mdx:22-26](), [docs/typescript/changelog/changelog.mdx:27-29](), [docs/typescript/changelog/changelog.mdx:38-39](), [docs/typescript/changelog/changelog.mdx:40-41](), [docs/typescript/changelog/changelog.mdx:74-75](), [docs/typescript/changelog/changelog.mdx:75-79](), [docs/inspector/changelog.mdx:81-82]()

---

