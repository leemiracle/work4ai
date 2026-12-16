<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 8 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/README.md](packages/docs/README.md)
- [packages/docs/docs.json](packages/docs/docs.json)
- [packages/docs/tests/v3-openapi.test.ts](packages/docs/tests/v3-openapi.test.ts)
- [packages/docs/v3/openapi.json](packages/docs/v3/openapi.json)
- [packages/docs/v4/add-ons/fetch.mdx](packages/docs/v4/add-ons/fetch.mdx)
- [packages/docs/v4/add-ons/search.mdx](packages/docs/v4/add-ons/search.mdx)
- [packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx](packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx)
- [packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx](packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx)
- [packages/docs/v4/integrations/agent-frameworks/overview.mdx](packages/docs/v4/integrations/agent-frameworks/overview.mdx)
- [packages/docs/v4/integrations/applications/stripe.mdx](packages/docs/v4/integrations/applications/stripe.mdx)
- [packages/docs/v4/integrations/overview.mdx](packages/docs/v4/integrations/overview.mdx)
- [packages/integrations/README.md](packages/integrations/README.md)
- [packages/integrations/claude-code/README.md](packages/integrations/claude-code/README.md)
- [packages/integrations/codex/README.md](packages/integrations/codex/README.md)
- [packages/integrations/core/src/facade/config.ts](packages/integrations/core/src/facade/config.ts)
- [packages/integrations/crewai/README.md](packages/integrations/crewai/README.md)
- [packages/integrations/eve/README.md](packages/integrations/eve/README.md)
- [packages/integrations/mastra/README.md](packages/integrations/mastra/README.md)
- [packages/integrations/pi/README.md](packages/integrations/pi/README.md)
- [packages/integrations/vercel-ai/README.md](packages/integrations/vercel-ai/README.md)

</details>



The Stagehand Integrations layer provides adapters that expose a persistent, AI-powered browser to popular agent frameworks and coding assistants. Unlike standalone SDKs, these integrations typically follow a facade pattern, exposing a consistent high-level tool contract—namely, the tools `run`, `snapshot`, and `screenshot`. This allows agents or applications to interact with the browser via natural language instructions or structured actions while Stagehand handles the underlying browser session management and lifecycle [packages/integrations/README.md:1-8]().

---

## Integration Architecture and Tool Contract

Most Stagehand integrations build on a shared core located in `packages/integrations/core`. This core implements the facade pattern and manages an MCP (Model Context Protocol) server transport over stdio, offering a consistent bridge between agents and the persistent Stagehand browser runtime. All integrations support the same tool contract (`run`, `snapshot`, and `screenshot`), ensuring uniform capabilities regardless of the underlying agent framework or communication layer [packages/integrations/README.md:1-8]().

This high-level architecture bridges the "Natural Language Space" of agent models with code entities in the Stagehand codebase, and finally the browser execution environment:

```mermaid
%% Title: Integration Tool Execution Flow
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AgentModel"] -- "Natural Language Instruction" --> IntegrationAdapter["IntegrationAdapter"]
    end

    subgraph "CodeEntitySpace"
        IntegrationAdapter -- "JSON-RPC / MCP" --> StagehandFacadeTools["StagehandFacadeTools (packages/integrations/core/src/facade)"]
        StagehandFacadeTools -- "Stagehand.create()" --> StagehandInstance["StagehandInstance (Stagehand class)"]
        StagehandInstance -- "browserbase.launch()" --> BrowserbaseSession["BrowserbaseSession"]
        StagehandFacadeTools -- "run(code/actions)" --> ExtensionRuntime["ExtensionRuntime (Browser Extension Service Worker)"]
    end

    subgraph "BrowserExecutionSpace"
        ExtensionRuntime -- "executeScript" --> WebPage["WebPage (Page, Frame abstractions)"]
        WebPage -- "Accessibility Tree" --> ExtensionRuntime
    end
```
Sources: [packages/integrations/README.md:1-8]()

For in-depth details on the shared facade tools, stdio-server MCP transport, event logs, and browser-based facade tests, see [Integration Architecture and Tool Contract](#8.1).

---

## MCP Server Integration (Browserbase MCP)

The Browserbase MCP Server is a standalone process that implements the Model Context Protocol, exposing browser automation tools such as `navigate`, `act`, `observe`, `extract`, `start`, and `end` to MCP-compliant clients. This server supports transports over STDIO and Streamable HTTP, enabling flexible integration with agent frameworks that support MCP.

See [MCP Server Integration (Browserbase MCP)](#8.2) for more information.

Sources: [packages/integrations/README.md:1-24]()

---

## Claude Code and Codex Integrations

The Claude Code and Codex integrations (`packages/integrations/claude-code` and `packages/integrations/codex`) target developer-focused coding assistants. They embed the respective agents and expose the Stagehand facade tools over stdio MCP servers, typically configured through `.mcp.json` or `config.toml` files [packages/integrations/README.md:14-15]().

These integrations support the "code mode" workflow: the AI actively writes and executes Stagehand scripts in a persistent browser session. They allow fine-grained environment setup and model selection, with security boundaries ensuring agent credentials never reach the browser execution environment [packages/integrations/claude-code/README.md:57-63](), [packages/integrations/codex/README.md:61-68]().

See [Claude Code and Codex Integrations](#8.3) for entry point details (`agent.ts`), environment setup, and usage.

Sources: [packages/integrations/claude-code/README.md:1-63](), [packages/integrations/codex/README.md:1-68](), [packages/integrations/README.md:14-15]()

---

## Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)

Stagehand supports a variety of AI agent frameworks with tailored adapters:

- **CrewAI (Python):** Connects a Python CrewAI agent over MCP/stdin-stdout [packages/integrations/crewai/README.md:1-5]().
- **Mastra and Vercel AI SDK:** TypeScript-native integrations that invoke Stagehand facade tools over stdio MCP without per-framework tool code [packages/integrations/mastra/README.md:1-10](), [packages/integrations/vercel-ai/README.md:1-10]().
- **Eve:** A native in-process integration hosted inside the Eve framework process. It shares a durable Stagehand session directly without an MCP bridge, improving latency and isolation [packages/integrations/eve/README.md:1-6]().
- **Deep Agents:** Supports local MCP execution and managed deployment with native Python tools [packages/integrations/README.md:18]().
- **fx:** Provides MCP/stdio connections for coding agent usage [packages/integrations/README.md:20]().
- **Cursor:** Uses the MCP server integration underneath for browser control [packages/integrations/README.md:17]().

These integrations wrap the shared facade with lightweight framework-specific bindings, preserving tool contract parity while respecting each framework's runtime model.

See [Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)](#8.4) for setup and examples.

Sources: [packages/integrations/README.md:11-23](), [packages/integrations/eve/README.md:1-6](), [packages/integrations/crewai/README.md:1-5]()

---

## Pi Integration

Pi is a framework designed without built-in MCP support; instead, it registers tools directly as extension exports. The Pi integration package (`packages/integrations/pi`) exposes the Stagehand facade tools (`run`, `snapshot`, `screenshot`) natively in the Pi extension model with descriptions, validation, and agent guidance imported from the shared facade [packages/integrations/pi/README.md:1-6]().

Key points:
- No bridge process or MCP required [packages/integrations/pi/README.md:3]().
- Tools run isolated in the Stagehand browser extension’s service worker [packages/integrations/pi/README.md:42-45]().
- Browser session management is implicit and persistent [packages/integrations/pi/README.md:46-49]().

For detailed setup, usage, and extension registration, see [Pi Integration](#8.5).

Sources: [packages/integrations/pi/README.md:1-49]()

---

## Unified Configuration and Security Boundary

All Stagehand integrations share a unified environment-driven configuration schema to determine browser backend selection, session lifetime, and AI model parameters. The key environment variables controlling this setup include:

| Variable                     | Purpose                                                                                                          |
|------------------------------|------------------------------------------------------------------------------------------------------------------|
| `STAGEHAND_BROWSER`           | Selects browser backend: `"local"` for local Chrome or `"browserbase"` for managed cloud sessions [packages/integrations/core/src/facade/config.ts:18-20](). |
| `BROWSERBASE_API_KEY`         | Browserbase API key (required for `browserbase` sessions) [packages/integrations/core/src/facade/config.ts:27]().   |
| `BROWSERBASE_PROJECT_ID`      | Optional Browserbase project identifier [packages/integrations/core/src/facade/config.ts:28]().                    |
| `STAGEHAND_MODEL_NAME`        | Optional model used internally by methods within the facade server [packages/integrations/core/src/facade/config.ts:59](). |
| `STAGEHAND_MODEL_API_KEY`     | API key corresponding to `STAGEHAND_MODEL_NAME` [packages/integrations/core/src/facade/config.ts:60]().            |

This configuration is implemented in the shared facade core's config resolver (`packages/integrations/core/src/facade/config.ts`), which validates and derives correct launch and model parameters from the environment [packages/integrations/core/src/facade/config.ts:24-120]().

**Security Boundary:**

Since the `run` tool executes arbitrary model-authored JavaScript inside the Stagehand browser extension's service worker, the browser extension enforces sandboxing and isolation [packages/integrations/claude-code/README.md:57-63](). This design prevents execution in the host process and confines privileged browser capabilities to the disposable Browserbase cloud environment or the local Chrome instance [packages/integrations/codex/README.md:61-68]().

```mermaid
%% Title: Security Boundary Mapping
classDiagram
    class AgentHostProcess {
        +ANTHROPIC_API_KEY
        +OPENAI_API_KEY
        +OrchestrationLogic
    }
    class IntegrationFacade {
        +STAGEHAND_BROWSER
        +BROWSERBASE_API_KEY
    }
    class BrowserExtensionRuntime {
        <<Service Worker>>
        +run(code)
        +ExtensionPrivileges
    }

    AgentHostProcess --|> IntegrationFacade : "ForwardsConfig"
    IntegrationFacade --|> BrowserExtensionRuntime : "ExecutesSandboxedCode"
    BrowserExtensionRuntime ..> Browserbase : "IsolationBoundary"
```
Sources: [packages/integrations/core/src/facade/config.ts:24-120](), [packages/integrations/claude-code/README.md:57-63](), [packages/integrations/codex/README.md:61-68]()

Agent credentials (e.g. `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) remain in the host process or framework environment and are never forwarded into the browser runtime [packages/integrations/claude-code/README.md:57-63](). Only `STAGEHAND_*` and `BROWSERBASE_*` variables are shared with the child facade process, limiting attack surface and credential exposure [packages/integrations/codex/README.md:61-68]().

Sources: [packages/integrations/core/src/facade/config.ts:24-120](), [packages/integrations/claude-code/README.md:57-63](), [packages/integrations/codex/README.md:61-68]()

---

This page serves as the high-level hub for the Stagehand integrations ecosystem. Detailed implementation, examples, setup instructions, and API contract specifications are covered in dedicated child pages linked below:

- [Integration Architecture and Tool Contract](#8.1)
- [MCP Server Integration (Browserbase MCP)](#8.2)
- [Claude Code and Codex Integrations](#8.3)
- [Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)](#8.4)
- [Pi Integration](#8.5)

---

