<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 7 Developer Tooling: CLI & Studio · fetched 2026-11-16 -->

# Developer Tooling: CLI & Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [packages/cli/src/auth.ts](packages/cli/src/auth.ts)
- [packages/cli/src/commands/auth.command.ts](packages/cli/src/commands/auth.command.ts)
- [packages/cli/src/commands/base.command.ts](packages/cli/src/commands/base.command.ts)
- [packages/cli/src/commands/list.command.ts](packages/cli/src/commands/list.command.ts)
- [packages/cli/src/commands/onedrive-subscribe.command.ts](packages/cli/src/commands/onedrive-subscribe.command.ts)
- [packages/cli/src/commands/schema.command.ts](packages/cli/src/commands/schema.command.ts)
- [packages/cli/src/commands/script.command.ts](packages/cli/src/commands/script.command.ts)
- [packages/cli/src/commands/setup.command.ts](packages/cli/src/commands/setup.command.ts)
- [packages/cli/src/commands/sharepoint-subscribe.command.ts](packages/cli/src/commands/sharepoint-subscribe.command.ts)
- [packages/cli/src/commands/studio.command.test.ts](packages/cli/src/commands/studio.command.test.ts)
- [packages/cli/src/commands/studio.command.ts](packages/cli/src/commands/studio.command.ts)
- [packages/cli/src/commands/subscribe.command.ts](packages/cli/src/commands/subscribe.command.ts)
- [packages/cli/src/commands/subscribe/onedrive.command.ts](packages/cli/src/commands/subscribe/onedrive.command.ts)
- [packages/cli/src/commands/subscribe/outlook.command.ts](packages/cli/src/commands/subscribe/outlook.command.ts)
- [packages/cli/src/commands/subscribe/sharepoint.command.ts](packages/cli/src/commands/subscribe/sharepoint.command.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/setup-credentials.ts](packages/cli/src/lib/setup-credentials.ts)
- [packages/cli/src/utils/corsair-instance.ts](packages/cli/src/utils/corsair-instance.ts)
- [packages/cli/src/utils/format-cli-error.test.ts](packages/cli/src/utils/format-cli-error.test.ts)
- [packages/cli/src/utils/format-cli-error.ts](packages/cli/src/utils/format-cli-error.ts)
- [packages/cli/src/utils/run-cli.test.ts](packages/cli/src/utils/run-cli.test.ts)
- [packages/cli/src/utils/run-cli.ts](packages/cli/src/utils/run-cli.ts)
- [packages/corsair/inspect.ts](packages/corsair/inspect.ts)
- [packages/mcp/src/adapters/anthropic-api.ts](packages/mcp/src/adapters/anthropic-api.ts)
- [packages/mcp/src/adapters/ollama.ts](packages/mcp/src/adapters/ollama.ts)
- [packages/mcp/src/adapters/openai-agents.ts](packages/mcp/src/adapters/openai-agents.ts)
- [packages/mcp/src/core/json-schema.ts](packages/mcp/src/core/json-schema.ts)
- [packages/mcp/src/core/stdio.ts](packages/mcp/src/core/stdio.ts)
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
- [packages/vercel/api.test.ts](packages/vercel/api.test.ts)

</details>



The Corsair developer tooling suite comprises two main surfaces: the terminal-based **Corsair CLI** (`packages/cli`) for lifecycle management, authentication, schema inspection, and local tunneling; and the **Studio Dashboard** (`packages/studio`), a local Vite-powered web app providing visual interfaces for script execution, AI chat integration, database record browsing, and operations testing.

Sources: [packages/cli/src/index.ts:25-52](), [packages/corsair/inspect.ts:32-140]()

---

## 7.1. CLI Commands

The `@corsair-dev/cli` package provides a Commander-based command-line interface [packages/cli/src/index.ts:3-3]() that dynamically discovers and loads the developer's `corsair.ts` configuration [packages/cli/src/index.ts:19-22](). It handles project initialization, credential provisioning, OAuth loopback flows, schema extraction, and local webhook tunneling.

Key command implementations registered in the CLI program include `setup`, `auth`, `list`, `schema`, `script`, `studio`, `http/tunnel`, and provider-specific subscription commands [packages/cli/src/index.ts:31-45](). 

For full details on command patterns, error formatting, and setup helpers, see [CLI Commands](#7.1).

**CLI Execution Flow Diagram**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'corsair studio' or 'corsair setup'"]
    end

    subgraph "Code Entity Space"
        CLI["packages/cli/src/index.ts"]
        Program["createProgram()"]
        StudioCmd["StudioCommand"]
        SetupCmd["SetupCommand"]
        Instance["getCorsairInstance()"]
    end

    User --> CLI
    CLI --> Program
    Program --> StudioCmd
    Program --> SetupCmd
    StudioCmd --> Instance
    SetupCmd --> Instance
```
Sources: [packages/cli/src/index.ts:25-52]()

---

## 7.2. Studio Dashboard

The `@corsair-dev/studio` package provides an interactive local web interface built with React and Vite. It exposes dedicated views for testing integrations and examining local state:
- **Script Page**: Execute arbitrary TypeScript/JavaScript snippets against the live `corsair` client [packages/studio/src/web/pages/ScriptPage.tsx:18-146]().
- **Chat Page**: Interact with AI assistants equipped with Corsair MCP tools, tracking token usage and execution costs [packages/studio/src/web/pages/ChatPage.tsx:226-228]().
- **Database Page**: Browse, search, and sort records across all persisted integration entities [packages/studio/src/web/pages/DatabasePage.tsx:7-544]().
- **Operations Page**: Introspect and execute API endpoints, webhooks, and database queries dynamically using forms or raw JSON [packages/studio/src/web/pages/OperationsPage.tsx:19-341]().

The backend server relies heavily on `corsair/inspect` utilities (`listOperations`, `getSchema`, `getStructuredSchema`) to dynamically render available tools and schemas [packages/corsair/inspect.ts:32-140]().

For deep technical details on the Vite app structure, server handlers, and chat store, see [Studio Dashboard](#7.2).

**Studio Architecture Diagram**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Dev["Developer opens Studio dashboard"]
    end

    subgraph "Code Entity Space"
        OpsPage["OperationsPage.tsx"]
        ScriptPage["ScriptPage.tsx"]
        ChatServer["packages/studio/src/server/handlers/chat.ts"]
        Inspect["corsair/inspect.ts"]
    end

    Dev --> OpsPage
    Dev --> ScriptPage
    OpsPage --> Inspect
    ChatServer --> Inspect
```
Sources: [packages/studio/src/web/pages/ScriptPage.tsx:18-146](), [packages/studio/src/web/pages/OperationsPage.tsx:19-341](), [packages/corsair/inspect.ts:65-140]()

---

