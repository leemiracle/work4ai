<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 8 MCP & Agent Framework Integrations · fetched 2026-11-16 -->

# MCP & Agent Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/catalog-bot.yml](.github/workflows/catalog-bot.yml)
- [.github/workflows/catalog-hub-sync.yml](.github/workflows/catalog-hub-sync.yml)
- [demo/mcp/corsair.ts](demo/mcp/corsair.ts)
- [demo/mcp/db.ts](demo/mcp/db.ts)
- [demo/mcp/llm.ts](demo/mcp/llm.ts)
- [demo/mcp/package.json](demo/mcp/package.json)
- [demo/mcp/scripts/test-claude-api.ts](demo/mcp/scripts/test-claude-api.ts)
- [demo/mcp/scripts/test-claude-sdk.ts](demo/mcp/scripts/test-claude-sdk.ts)
- [demo/mcp/scripts/test-openai-agents.ts](demo/mcp/scripts/test-openai-agents.ts)
- [demo/mcp/server.ts](demo/mcp/server.ts)
- [demo/mcp/tsconfig.json](demo/mcp/tsconfig.json)
- [docs/llm-gateway.mdx](docs/llm-gateway.mdx)
- [explorer/README.md](explorer/README.md)
- [explorer/package.json](explorer/package.json)
- [explorer/pnpm-lock.yaml](explorer/pnpm-lock.yaml)
- [explorer/pnpm-workspace.yaml](explorer/pnpm-workspace.yaml)
- [explorer/src/catalog.ts](explorer/src/catalog.ts)
- [explorer/src/cli.ts](explorer/src/cli.ts)
- [explorer/src/index.ts](explorer/src/index.ts)
- [explorer/src/server.ts](explorer/src/server.ts)
- [explorer/src/types.ts](explorer/src/types.ts)
- [explorer/tsconfig.build.json](explorer/tsconfig.build.json)
- [packages/corsair/core/inspect/index.ts](packages/corsair/core/inspect/index.ts)
- [packages/corsair/inspect.ts](packages/corsair/inspect.ts)
- [packages/corsair/tests/inspect-job-meta.test.ts](packages/corsair/tests/inspect-job-meta.test.ts)
- [packages/mcp/src/adapters/anthropic-api.ts](packages/mcp/src/adapters/anthropic-api.ts)
- [packages/mcp/src/adapters/ollama.ts](packages/mcp/src/adapters/ollama.ts)
- [packages/mcp/src/adapters/openai-agents.ts](packages/mcp/src/adapters/openai-agents.ts)
- [packages/mcp/src/core/adapters.ts](packages/mcp/src/core/adapters.ts)
- [packages/mcp/src/core/json-schema.ts](packages/mcp/src/core/json-schema.ts)
- [packages/mcp/src/core/stdio.ts](packages/mcp/src/core/stdio.ts)
- [packages/mcp/src/core/tools.ts](packages/mcp/src/core/tools.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/studio/src/server/chat-store.ts](packages/studio/src/server/chat-store.ts)
- [packages/studio/src/server/handlers/chat.ts](packages/studio/src/server/handlers/chat.ts)
- [packages/studio/src/server/handlers/chats.ts](packages/studio/src/server/handlers/chats.ts)
- [packages/studio/src/server/handlers/operations.ts](packages/studio/src/server/handlers/operations.ts)
- [packages/studio/src/server/model-pricing.ts](packages/studio/src/server/model-pricing.ts)
- [packages/studio/src/server/router.ts](packages/studio/src/server/router.ts)
- [packages/studio/src/web/App.tsx](packages/studio/src/web/App.tsx)
- [packages/studio/src/web/api.ts](packages/studio/src/web/api.ts)
- [packages/studio/src/web/components/OperationInputForm.tsx](packages/studio/src/web/components/OperationInputForm.tsx)
- [packages/studio/src/web/components/Sidebar.tsx](packages/studio/src/web/components/Sidebar.tsx)
- [packages/studio/src/web/pages/ChatPage.tsx](packages/studio/src/web/pages/ChatPage.tsx)
- [packages/studio/src/web/pages/DatabasePage.tsx](packages/studio/src/web/pages/DatabasePage.tsx)
- [packages/studio/src/web/pages/OperationsPage.tsx](packages/studio/src/web/pages/OperationsPage.tsx)
- [packages/studio/src/web/pages/PluginDetail.tsx](packages/studio/src/web/pages/PluginDetail.tsx)
- [packages/studio/src/web/pages/ScriptPage.tsx](packages/studio/src/web/pages/ScriptPage.tsx)
- [scripts/build-explorer-catalog.ts](scripts/build-explorer-catalog.ts)
- [scripts/bump-updated-package-patches.mjs](scripts/bump-updated-package-patches.mjs)
- [scripts/catalog-bot.mjs](scripts/catalog-bot.mjs)
- [scripts/catalog-bot.test.mjs](scripts/catalog-bot.test.mjs)
- [scripts/import-plugin-icon.ts](scripts/import-plugin-icon.ts)
- [scripts/plugin-icon-sources/README.md](scripts/plugin-icon-sources/README.md)

</details>



The `@corsair-dev/mcp` package exposes Corsair's ecosystem of 40+ plugins to AI agents using the **Model Context Protocol (MCP)** and native framework adapters. Instead of manually writing custom tool definitions for every third-party API, Corsair dynamically introspects its entire operation tree—including APIs, webhooks, and database queries—converting Zod schemas into standardized agent tools with built-in permission guards.

### System Overview: Natural Language to Code Entity Space

The following diagram maps how natural language prompts from an AI agent translate into executed operations within Corsair's codebase via MCP tools.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLM / AI Agent"] -- "Prompts & Tool Calls" --> B["MCP Client SDK"]
    end

    subgraph "CorsairMCPBridge"
        B -- "JSON-RPC / SSE" --> C["packages/mcp/src/core/base.ts"]
        C -- "Uses" --> D["buildCorsairToolDefs()"]
        D -- "Exposes" --> E["list_operations"]
        D -- "Exposes" --> F["get_schema"]
        D -- "Exposes" --> G["run_script"]
    end

    subgraph "CodeEntitySpace"
        E & F & G -- "Invokes" --> H["createCorsair() Client Instance"]
        H -- "Executes" --> I["packages/corsair/core/plugins/"]
        H -- "Queries" --> J["packages/db/orm"]
    end

    style C stroke-dasharray: 5 5
```
**Sources:** [packages/mcp/src/core/tools.ts:25-108](), [packages/mcp/src/index.ts:1-17]()

---

## MCP Tool Definitions & Server

Corsair implements a discovery-driven design rather than mapping a single tool per API endpoint, which would quickly exhaust an LLM's context window. Through `buildCorsairToolDefs`, agents receive core primitives like `list_operations`, `get_schema`, and `run_script` sandbox execution [packages/mcp/src/core/tools.ts:25-108](). 

Servers can be hosted via standard input/output (`runStdioMcpServer`) for local tooling like Claude Desktop, via HTTP routers (`createMcpRouter`) for SSE-based remote transport [packages/mcp/src/index.ts:12-15](), or via the hosted `mcp.corsair.dev` endpoint.

For detailed information on tool building, sandbox memory restrictions, schema formatting, and transport options, see [MCP Tool Definitions & Server](#8.1).

**Sources:** [packages/mcp/src/core/tools.ts:25-108](), [packages/mcp/src/index.ts:12-15]()

---

## Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)

To support diverse agent development runtimes, Corsair provides adapter modules under `adapters/*` and `packages/mcp/src/adapters` [packages/mcp/src/index.ts:1-10](). These adapters handle framework-specific tool wrappers, form-field-to-Zod schema conversions, and execution loops for systems such as Mastra, Vercel AI SDK, Ollama, LangChain, and LlamaIndex.

### Adapter Execution Flow

```mermaid
graph LR
    subgraph "AgentRuntimes"
        A["Mastra Framework"] -->|ToolProvider| D
        B["Vercel AI SDK"] -->|createVercelAiMcpClient| D
        C["Ollama / LangChain"] -->|OllamaProvider| D
    end

    subgraph "CorsairAdapterLayer"
        D["packages/mcp/src/adapters/"] --> E["buildCorsairToolDefs()"]
        E --> F["CorsairClient"]
    end

    style D stroke-dasharray: 3 3
```
**Sources:** [packages/mcp/src/index.ts:1-10](), [packages/mcp/src/core/tools.ts:25-108]()

For implementation guides, form-field coercion utilities, and framework-specific code snippets, see [Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)](#8.2).

**Sources:** [packages/mcp/src/index.ts:1-10]()

---

## Multi-language Clients (Go, Python, Swift)

Beyond TypeScript and Node.js environments, Corsair provides client SDKs under the `clients/` directory to interface with the Corsair Cloud API and hosted Hub plane. These SDKs maintain strict parity with the OpenAPI specifications defined in `core/cloud`, allowing non-Node services to trigger operations, manage authentication states, and evaluate permissions remotely.

For package layouts, generated contracts, and cross-language integration examples, see [Multi-language Clients (Go, Python, Swift)](#8.3).

**Sources:** [packages/mcp/src/index.ts:1-17]()

---

## Sub-Pages
- **[MCP Tool Definitions & Server](#8.1)** — packages/mcp: list_operations, get_schema, run_script sandbox, request_permission, tool definition building, stdio/bin server, and the hosted mcp.corsair.dev endpoint.
- **[Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)](#8.2)** — adapters/* ToolProvider implementations and packages/mcp/src/adapters: mapping Corsair tool defs to each framework, form-field-to-zod conversion, demo usage.
- **[Multi-language Clients (Go, Python, Swift)](#8.3)** — clients/ SDKs for the Corsair Cloud API: package layouts, generated contracts, and parity with the OpenAPI contract in core/cloud.

---

