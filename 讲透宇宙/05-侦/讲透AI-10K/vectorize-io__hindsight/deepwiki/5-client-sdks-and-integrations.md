<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 5 Client SDKs and Integrations · fetched 2026-11-19 -->

# Client SDKs and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hindsight-api-slim/hindsight_api/api/http.py](hindsight-api-slim/hindsight_api/api/http.py)
- [hindsight-api-slim/hindsight_api/engine/memory_engine.py](hindsight-api-slim/hindsight_api/engine/memory_engine.py)
- [hindsight-cli/src/api.rs](hindsight-cli/src/api.rs)
- [hindsight-cli/src/commands/memory.rs](hindsight-cli/src/commands/memory.rs)
- [hindsight-cli/src/main.rs](hindsight-cli/src/main.rs)
- [hindsight-clients/go/api/openapi.yaml](hindsight-clients/go/api/openapi.yaml)
- [hindsight-clients/python/.openapi-generator/FILES](hindsight-clients/python/.openapi-generator/FILES)
- [hindsight-clients/python/hindsight_client/hindsight_client.py](hindsight-clients/python/hindsight_client/hindsight_client.py)
- [hindsight-clients/python/hindsight_client_api/__init__.py](hindsight-clients/python/hindsight_client_api/__init__.py)
- [hindsight-clients/python/hindsight_client_api/models/__init__.py](hindsight-clients/python/hindsight_client_api/models/__init__.py)
- [hindsight-clients/rust/src/lib.rs](hindsight-clients/rust/src/lib.rs)
- [hindsight-clients/typescript/generated/sdk.gen.ts](hindsight-clients/typescript/generated/sdk.gen.ts)
- [hindsight-clients/typescript/generated/types.gen.ts](hindsight-clients/typescript/generated/types.gen.ts)
- [hindsight-clients/typescript/src/index.ts](hindsight-clients/typescript/src/index.ts)
- [hindsight-control-plane/src/lib/api.ts](hindsight-control-plane/src/lib/api.ts)
- [hindsight-docs/docs-integrations/claude-code.md](hindsight-docs/docs-integrations/claude-code.md)
- [hindsight-docs/src/components/IntegrationsBanner.tsx](hindsight-docs/src/components/IntegrationsBanner.tsx)
- [hindsight-docs/src/lib/coding-agent-harnesses.ts](hindsight-docs/src/lib/coding-agent-harnesses.ts)
- [hindsight-docs/src/lib/integrations.ts](hindsight-docs/src/lib/integrations.ts)
- [hindsight-docs/src/pages/integrations/index.module.css](hindsight-docs/src/pages/integrations/index.module.css)
- [hindsight-docs/src/pages/integrations/index.tsx](hindsight-docs/src/pages/integrations/index.tsx)
- [hindsight-docs/static/img/icons/hindsight-desktop.png](hindsight-docs/static/img/icons/hindsight-desktop.png)
- [hindsight-docs/static/img/icons/laravel.svg](hindsight-docs/static/img/icons/laravel.svg)
- [hindsight-docs/static/openapi.json](hindsight-docs/static/openapi.json)
- [skills/hindsight-docs/references/openapi.json](skills/hindsight-docs/references/openapi.json)
- [skills/hindsight-docs/references/sdks/integrations/claude-code.md](skills/hindsight-docs/references/sdks/integrations/claude-code.md)
- [skills/hindsight-docs/references/sdks/integrations/strands.md](skills/hindsight-docs/references/sdks/integrations/strands.md)

</details>



This page provides an overview of the multi-language client ecosystem and integration methods available for interacting with Hindsight. The system follows an **API-first design philosophy**, leveraging an OpenAPI specification as the primary source for generating type-safe SDKs across multiple languages including Python, TypeScript, Go, and Rust. This ensures consistency and interoperability across client libraries and integrations.

For full implementation details, usage instructions, and API references for specific clients and integrations, please refer to the child pages linked below.

Sources: [hindsight-clients/python/hindsight_client/hindsight_client.py:23-61](), [hindsight-clients/typescript/src/index.ts:28-84]()

## Integration Methods Overview

Hindsight offers several primary integration methods that cater to a broad range of usage scenarios, from direct client libraries for application development to specialized protocols for agent integrations:

| Integration | Package / Repository | Primary Use Case | Detailed Docs |
|---|---|---|---|
| **Python Client** | `hindsight-client` | Python applications, AI agents (CrewAI, PydanticAI, AG2) | [Python Client](#5.1) |
| **TypeScript Client** | `@vectorize-io/hindsight-client` | Web applications, Next.js, Vercel AI SDK | [TypeScript Client](#5.2) |
| **Rust CLI** | `hindsight` binary | Terminal usage, shell scripts, TUI | [Rust CLI](#5.3) |
| **Embedded CLI** | `hindsight-embed` | Local-first development, zero-config auto-daemon | [Embedded CLI (hindsight-embed)](#5.4) |
| **MCP Server** | `hindsight-local-mcp` | Model Context Protocol tools for Claude, Cline, Zed, IDEs | [MCP Integration](#5.5) |
| **Coding Agent Integrations** | `hindsight-coding-agents` | Integrations for Claude Code, Codex, Cursor, Copilot CLI, and others | [Coding Agent Integrations](#5.6) |
| **OpenClaw Plugin** | `hindsight-openclaw` | Auto-memory plugin specifically for OpenClaw agents | [OpenClaw Plugin](#5.7) |
| **Skills and Agent SDK**| `hindsight-tools` / `hindsight-agent-sdk` | AI agent skill system and harness-agnostic knowledge tools | [Skills and Agent Knowledge Tools](#5.8) |
| **Framework Integrations** | Various (`@vectorize-io/hindsight-ai-sdk`, etc.) | Python and TypeScript framework integrations e.g., Vercel, LangGraph | [Framework Integrations](#5.9)|
| **Additional Integrations** | Various | Integrations with tools like Obsidian, Zapier, n8n, OpenHands, GitHub Copilot etc. | [Additional Integrations](#5.10) |

Sources: [hindsight-clients/python/hindsight_client/hindsight_client.py:23-61](), [hindsight-clients/typescript/src/index.ts:28-84]()

## System Integration Architecture

The following diagram illustrates the overall integration flow, bridging natural language intents to the internal code entities and API routes that process them.

### Diagram: Hindsight Integration Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Intent[""User intent: Remember this file""]
        Intent2[""User intent: What did we discuss?""]
        Intent3[""User intent: Analyze these facts""]
    end

    subgraph "ClientSDKLayer"
        PySDK["hindsight_client.Hindsight<br/>aretain() / arecall() / areflect()"]
        TSSDK["HindsightClient<br/>retain() / recall() / reflect()"]
    end

    subgraph "CodeEntitySpace"
        MemoryAPI["memory_api.MemoryApi<br/>retain_memories / recall_memories"]
        FilesAPI["files_api.FilesApi<br/>retain_file"]
        BanksAPI["banks_api.BanksApi<br/>create_bank"]
    end

    Intent --> PySDK
    Intent2 --> TSSDK
    Intent3 --> PySDK
    
    PySDK --> MemoryAPI
    TSSDK --> MemoryAPI
    PySDK --> FilesAPI
    PySDK --> BanksAPI
```
Sources: [hindsight-clients/python/hindsight_client/hindsight_client.py:83-172](), [hindsight-clients/typescript/src/index.ts:158-195]()

## SDK Generation and Consistency

Hindsight employs an automated client-generation pipeline to maintain strict parity and consistency across its multi-language client libraries:

1. **Source of Truth**: The official OpenAPI 3.1 specification (`openapi.json`) defines the entire HTTP API contract [skills/hindsight-docs/references/openapi.json:2-14]().
2. **Code Generation**:
   * Python clients are generated into the `hindsight_client_api` package [hindsight-clients/python/hindsight_client/hindsight_client.py:25-27]().
   * TypeScript clients use `@hey-api/openapi-ts` to generate typed SDK methods and types [hindsight-clients/typescript/src/index.ts:28-86]().
   * Go and Rust clients also derive from the same OpenAPI specification.
3. **High-Level Wrappers**: To simplify interactions for developers, idiomatic wrapper classes encapsulate the low-level generated client code:
   * Python: `hindsight_client.Hindsight` class provides synchronous and asynchronous methods that wrap the generated API calls [hindsight-clients/python/hindsight_client/hindsight_client.py:2-61]().
   * TypeScript: `HindsightClient` class offers an async-first interface with type safety [hindsight-clients/typescript/src/index.ts:1-26]().

### SDK Wrapper Comparison

| Feature | Python (`Hindsight`) | TypeScript (`HindsightClient`) |
|---|---|---|
| Primary Class | `hindsight_client.Hindsight` | `HindsightClient` |
| Async Support | Yes, via async methods (`aretain`, `arecall`, `areflect`) and sync wrappers | Yes, async/promises only |
| Sync Support | Yes, sync wrappers use `_run_async` internal helper | No |
| Authentication | API key Bearer token via header | `apiKey` option for Bearer token |
| Low-level Access | Exposed via properties (`client.documents`, `client.banks`, etc.) | Exposed via `client` instance with APIs |

Sources: [hindsight-clients/python/hindsight_client/hindsight_client.py:83-112](), [hindsight-clients/typescript/src/index.ts:158-195]()

## Core Client Operations

All client SDKs and integrations revolve around the three fundamental biomimetic memory operations of Hindsight:

1. **Retain** — Store new information, either textual content or attachments.
   - Python: `Hindsight.retain(bank_id, content, ...)` and async `aretain()` methods.
   - TypeScript: `HindsightClient.retain(bankId, content, ...)`
2. **Recall** — Query for relevant memories and context.
   - Python: `Hindsight.recall(bank_id, query, ...)` and async `arecall()`.
   - TypeScript: `HindsightClient.recall(bankId, query, ...)`
3. **Reflect** — Perform multi-step reasoning using bank personality, directives, and mental models to generate answers.
   - Python: `Hindsight.reflect(bank_id, query, ...)` and async `areflect()`.
   - TypeScript: `HindsightClient.reflect(bankId, query, ...)`

### Client Interaction Model

The following diagram maps high-level method calls to the underlying generated API classes and server endpoints in the codebase.

### Diagram: Client Method Resolution
```mermaid
graph LR
    subgraph "ClientInvocationSpace"
        MethodCall["Hindsight.retain() / HindsightClient.retain()"]
    end

    subgraph "CodeEntitySpace"
        GeneratedAPI["hindsight_client_api.api.memory_api.MemoryApi"]
        FastAPIRoute["hindsight_api.api.http (FastAPI /v1/default/banks/)"]
    end

    MethodCall --> GeneratedAPI
    GeneratedAPI --> FastAPIRoute
```
Sources: [hindsight-clients/python/hindsight_client/hindsight_client.py:49-70](), [hindsight-clients/typescript/src/index.ts:28-42]()

## Child Pages

For full implementation details, usage instructions, and API references for specific clients and integrations, please refer to the following child pages:

* **[Python Client](#5.1)** — Document the Python `Hindsight` class: initialization, sync/async methods, batch operations, mental model and directive management, bank configuration, generated `hindsight_client_api`.
* **[TypeScript Client](#5.2)** — Document the `HindsightClient` class: initialization, async methods, generated types, usage in Next.js/Node/browser.
* **[Rust CLI](#5.3)** — Document the `hindsight` CLI: commands, configuration, knowledge-base sync daemon, TUI, and the Rust client library.
* **[Embedded CLI (hindsight-embed)](#5.4)** — Detail the `hindsight-embed` CLI: auto-daemon spawning, commands, profiles, control center UI, config, daemon lifecycle.
* **[MCP Integration](#5.5)** — Document the Model Context Protocol server: exposed tools, tool filtering, Bearer auth, routing, local MCP mode.
* **[Coding Agent Integrations](#5.6)** — Overview of memory for coding agents, linking to child pages: the unified `hindsight-coding-agents` package and harness-specific integrations.
* **[OpenClaw Plugin](#5.7)** — Deep dive into the OpenClaw plugin: auto-recall, auto-retain, dynamic bank ID derivation, retain queue and backfill, session patterns, setup/doctor scripts, configuration.
* **[Skills and Agent Knowledge Tools](#5.8)** — Document the AI agent skill system: `generate-docs-skill.sh`, `SKILL.md` metadata, the `skills/` directory, and harness-agnostic knowledge tools.
* **[Framework Integrations](#5.9)** — Cover Python/TS framework integrations: LiteLLM, LangGraph, LlamaIndex, OpenAI Agents, AutoGen/AG2, CrewAI, PydanticAI, Agno, Strands, Haystack, SmolAgents, Pipecat, Google ADK, AgentCore, Vercel AI SDK and Chat SDK.
* **[Additional Integrations](#5.10)** — Document remaining integrations: Hermes, NemoClaw, Paperclip, Obsidian, Zapier, n8n, Dify, Flowise, Vapi, Eve/Eliza, Zed, Cline, Cursor, GitHub Copilot, Devin Desktop, OpenHands, Omo, zcode, Composio, Continue, Roo Code, Gemini Spark, Claude Agent SDK, Superagent, Cloudflare OAuth Proxy, Aider, Meta Muse, agent-plugin, grok-bot, agent-framework.

Sources: [hindsight-clients/python/hindsight_client/hindsight_client.py:23-61](), [hindsight-clients/typescript/src/index.ts:28-84]()

---

