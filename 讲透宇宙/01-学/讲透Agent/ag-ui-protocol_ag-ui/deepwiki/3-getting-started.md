<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 3 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/development/contributing.mdx](docs/development/contributing.mdx)
- [docs/quickstart/middleware.mdx](docs/quickstart/middleware.mdx)
- [docs/quickstart/server.mdx](docs/quickstart/server.mdx)
- [integrations/community/spring-ai/typescript/README.md](integrations/community/spring-ai/typescript/README.md)
- [skills/ag-ui-a2ui-integration/SKILL.md](skills/ag-ui-a2ui-integration/SKILL.md)
- [skills/ag-ui-a2ui-integration/references/a2ui-runtime-and-renderer.md](skills/ag-ui-a2ui-integration/references/a2ui-runtime-and-renderer.md)
- [skills/ag-ui-a2ui-integration/references/framework-adapters.md](skills/ag-ui-a2ui-integration/references/framework-adapters.md)
- [skills/ag-ui-a2ui-integration/references/verification.md](skills/ag-ui-a2ui-integration/references/verification.md)
- [skills/ag-ui-a2ui-integration/sources.md](skills/ag-ui-a2ui-integration/sources.md)

</details>



This section provides practical guidance for building with the AG-UI protocol [docs/quickstart/server.mdx:8-10](). It covers implementation patterns—standalone HTTP servers and in-process middleware—along with how to build client applications that consume AG-UI event streams [docs/quickstart/server.mdx:26-31](), [docs/quickstart/middleware.mdx:10-13]().

For a conceptual introduction to the protocol itself, see the [Protocol Architecture](#2) section. For reference documentation on specific SDK packages, see [TypeScript SDK](#4) and [Python SDK](#5).

---

## Two Implementation Patterns

Every AG-UI integration falls into one of two structural patterns. Choosing the right one depends on whether your agent runs as a separate HTTP service or in-process with your frontend application.

**Implementation Pattern Decision Guide**

| Pattern | Language | When to Use | Entry Point |
|---|---|---|---|
| **Server** | Python (FastAPI) | You control the agent backend directly, or you're building from scratch | HTTP endpoint accepting `RunAgentInput` [docs/quickstart/server.mdx:199-200]() |
| **Middleware** | TypeScript | You're wrapping an existing API or framework, or you want in-process execution | `AbstractAgent.run()` returning `Observable<BaseEvent>` [sdks/typescript/packages/client/src/agent/agent.ts:148]() |

Both patterns emit the same AG-UI event vocabulary. The difference is transport: a server streams events over HTTP (SSE or binary), while middleware generates events in-process via an RxJS `Observable` [sdks/typescript/packages/client/src/agent/agent.ts:148]().

Sources: [docs/quickstart/server.mdx:199-200](), [sdks/typescript/packages/client/src/agent/agent.ts:148]()

---

## Pattern Overview

The following diagram bridges the architectural concepts to the specific code entities used in each pattern.

**AG-UI Implementation Patterns: Code Entity Space**

```mermaid
graph TD
    FrontendApp["FrontendApplication"]

    subgraph "Server_Pattern_Python"
        RunAgentInput_Py["RunAgentInput(ag_ui.core)"]
        EventEncoder_Py["EventEncoder(ag_ui.encoder)"]
        FastAPI_App["FastAPI_App(StreamingResponse)"]
        RunStartedEvent_Py["RunStartedEvent(ag_ui.core)"]
    end

    subgraph "Middleware_Pattern_TS"
        AbstractAgent_TS["AbstractAgent(@ag-ui/client)"]
        RunMethod_TS["run(input: RunAgentInput)"]
        BaseEvent_TS["BaseEvent(@ag-ui/core)"]
    end

    FrontendApp -->|"HTTP POST"| FastAPI_App
    FastAPI_App --> RunAgentInput_Py
    FastAPI_App --> EventEncoder_Py
    EventEncoder_Py -->|"encode()"| RunStartedEvent_Py

    FrontendApp -->|"in-process call"| AbstractAgent_TS
    AbstractAgent_TS --> RunMethod_TS
    RunMethod_TS -->|"observer.next()"| BaseEvent_TS
```

Sources: [docs/quickstart/server.mdx:242-251](), [sdks/typescript/packages/client/src/agent/agent.ts:148](), [docs/quickstart/server.mdx:199-224]()

---

## Prerequisites

Before you can run any AG-UI integration, you need the following tools installed.

**Common Prerequisites by Pattern**

| Prerequisite | Server Pattern | Middleware Pattern |
|---|---|---|
| Node.js v16+ | ✅ (for Dojo) | ✅ |
| pnpm | ✅ [docs/quickstart/server.mdx:66]() | ✅ |
| nx | ✅ [docs/quickstart/server.mdx:62]() | ✅ |
| Python 3.12+ | ✅ [docs/quickstart/server.mdx:39]() | — |
| Poetry | ✅ [docs/quickstart/server.mdx:40]() | — |
| protobuf tools | ✅ [docs/quickstart/server.mdx:58]() | ✅ |

Sources: [docs/quickstart/server.mdx:35-67]()

---

## Quick Start Guide

For a minimal working example demonstrating AG-UI protocol usage with a simple agent, see [Quick Start Guide](#3.1). You can also scaffold a new application using the CLI:
```bash
npx create-ag-ui-app my-agent-app
```
[README.md:24-28]()

Sources: [README.md:24-28]()

---

## Building Client Applications

Frontend applications consume AG-UI events using either CopilotKit or custom clients built on `@ag-ui/client`. The `AbstractAgent` class provides methods like `addMessage` for managing conversation state. For details, see [Building Client Applications](#3.2).

**Custom Client Event Flow**

```mermaid
graph LR
    User["UserInput"] --> MessageQueue["agent.addMessage()"]
    MessageQueue --> RunAgent["agent.runAgent()"]
    RunAgent --> EventHandlers["onTextMessageStartEvent()\nonTextMessageContentEvent()\nonTextMessageEndEvent()"]
    EventHandlers --> Display["stdout.write(delta)"]
```

Sources: [sdks/typescript/packages/client/src/agent/agent.ts:290-300](), [sdks/typescript/packages/client/src/agent/__tests__/agent-mutations.test.ts:86-118]()

---

## Creating Server Implementations

Server implementations allow you to emit AG-UI events directly from an independent backend service using Python and FastAPI [docs/quickstart/server.mdx:8-10](). The `HttpAgent` client connects to these endpoints [sdks/typescript/packages/client/src/agent/http.ts:40](). For step-by-step instructions on implementing servers from scratch, see [Creating Server Implementations](#3.3).

Sources: [docs/quickstart/server.mdx:8-10](), [sdks/typescript/packages/client/src/agent/http.ts:40]()

---

## Creating Middleware Integrations

Middleware implementations bridge existing agent frameworks and custom protocols to AG-UI events in-process [docs/quickstart/middleware.mdx:10-13](). By extending `AbstractAgent`, developers can translate framework responses into observable AG-UI event streams [sdks/typescript/packages/client/src/agent/agent.ts:54-137](). For details, see [Creating Middleware Integrations](#3.4).

Sources: [docs/quickstart/middleware.mdx:10-13](), [sdks/typescript/packages/client/src/agent/agent.ts:54-137]()

---

## Integrating with the Dojo

The Dojo serves as a live test harness. When building a new integration, you register it in two key files:

| File | Purpose |
|---|---|
| `apps/dojo/src/menu.ts` | Configures UI visibility and feature flags [docs/quickstart/server.mdx:107-121]() |
| `apps/dojo/src/agents.ts` | Instantiates the agent class for the Dojo runtime [docs/quickstart/server.mdx:123-141]() |

After registration, add your package to `apps/dojo/package.json` as a `workspace:*` dependency [docs/quickstart/server.mdx:145-170]().

Sources: [docs/quickstart/server.mdx:107-170]()

---

## Supported Integrations

AG-UI supports 15+ agent frameworks through partnerships and 1st party integrations.

| Framework | Status | Directory |
|---|---|---|
| LangGraph | ✅ Supported | `integrations/langgraph/` |
| CrewAI | ✅ Supported | `integrations/crew-ai/` |
| Google ADK | ✅ Supported | `integrations/adk-middleware/` |
| Mastra | ✅ Supported | `integrations/mastra/` |
| AWS Strands | ✅ Supported | `integrations/aws-strands/` |

For full details on each integration, see [Framework Integrations](#7).

Sources: [README.md:89-110](), [docs/integrations.mdx:13-25]()

---

## Child Pages in This Section

| Page | Content |
|---|---|
| [Quick Start Guide](#3.1) | Minimal working example demonstrating AG-UI protocol usage with a simple agent. |
| [Building Client Applications](#3.2) | Guide for creating frontend applications using CopilotKit or custom clients to consume AG-UI events. |
| [Creating Server Implementations](#3.3) | Guide for implementing AG-UI compatible servers and agents from scratch using Python/FastAPI. |
| [Creating Middleware Integrations](#3.4) | Guide for creating middleware to connect existing agent frameworks to AG-UI protocol using TypeScript. |

---

