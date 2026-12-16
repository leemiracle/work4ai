<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [README.md](README.md)
- [docs/agentic-protocols.mdx](docs/agentic-protocols.mdx)
- [docs/concepts/generative-ui-specs.mdx](docs/concepts/generative-ui-specs.mdx)
- [docs/integrations.mdx](docs/integrations.mdx)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/quickstart/clients.mdx](docs/quickstart/clients.mdx)
- [integrations/adk-middleware/python/tests/test_capabilities.py](integrations/adk-middleware/python/tests/test_capabilities.py)
- [integrations/adk-middleware/typescript/README.md](integrations/adk-middleware/typescript/README.md)
- [integrations/adk-middleware/typescript/package.json](integrations/adk-middleware/typescript/package.json)
- [integrations/adk-middleware/typescript/src/__tests__/adk-agent.test.ts](integrations/adk-middleware/typescript/src/__tests__/adk-agent.test.ts)
- [integrations/adk-middleware/typescript/src/index.ts](integrations/adk-middleware/typescript/src/index.ts)
- [integrations/adk-middleware/typescript/vitest.config.ts](integrations/adk-middleware/typescript/vitest.config.ts)
- [nx.json](nx.json)
- [package.json](package.json)
- [scripts/check-types.mjs](scripts/check-types.mjs)
- [scripts/release/verify-nx-release-allowlist.sh](scripts/release/verify-nx-release-allowlist.sh)
- [sdks/community/c++/CMakeLists.txt](sdks/community/c++/CMakeLists.txt)
- [sdks/community/c++/README.md](sdks/community/c++/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical introduction to the AG-UI protocol repository (`https://github.com/ag-ui-protocol/ag-ui`) [README.md:2](). It covers the protocol's core purpose, its position in the broader agentic ecosystem (complementing Model Context Protocol and Agent-to-Agent protocols) [README.md:64-69](), [docs/agentic-protocols.mdx:8-18](), the high-level monorepo architecture [package.json:1-45](), [nx.json:1-139](), and key architectural patterns used across SDKs and framework integrations [docs/quickstart/clients.mdx:135-165](), [integrations/adk-middleware/typescript/README.md:1-6](). For deeper dives into specific components, refer to subsequent sections covering protocol architecture, SDKs, and framework integrations.

**Sources:** [README.md:2-5](), [README.md:64-69](), [package.json:1-45](), [nx.json:1-139](), [docs/agentic-protocols.mdx:8-18](), [docs/quickstart/clients.mdx:135-165](), [integrations/adk-middleware/typescript/README.md:1-6]()

## What is AG-UI?

AG-UI (Agent-User Interaction Protocol) is an open, lightweight, event-based protocol that standardizes how AI agents connect to user-facing applications [README.md:4-5](). It provides a general-purpose, bi-directional communication channel between agent backends and frontend applications, standardizing how agent state, UI intents, and user interactions flow between the model/agent runtime and user interfaces [docs/introduction.mdx:9-13]().

### Protocol Positioning

AG-UI complements existing agentic protocols by focusing specifically on the interaction layer between agents and users, sitting alongside MCP and A2A in the agentic stack [docs/introduction.mdx:30-37](), [docs/agentic-protocols.mdx:8-18]():

| Protocol | Purpose | Layer |
|----------|---------|-------|
| **AG-UI** (Agent-User Interaction) | Connects agents to users through applications — enabling real-time, multimodal, interactive experiences | Agent ↔ User |
| **MCP** (Model Context Protocol) | Connects agents securely to external systems, tools, workflows, and data sources | Agent ↔ Tools & Data |
| **A2A** (Agent to Agent) | Defines how agents coordinate and share work across distributed agentic systems | Agent ↔ Agent |

A single agent can and often does use all three protocols simultaneously [README.md:64-69](), [docs/agentic-protocols.mdx:23]().

**Sources:** [README.md:64-69](), [docs/introduction.mdx:30-37](), [docs/agentic-protocols.mdx:1-30]()

### Core Capabilities

AG-UI enables a robust set of real-time features through its event-based architecture [README.md:74-81]():

- **Streaming chat** – Live token and event streaming for responsive multi-turn sessions, with cancel and resume [docs/introduction.mdx:47-53]().
- **Multimodality** – Typed attachments and real-time media (files, images, audio, transcripts); supports voice, previews, annotations, and provenance [docs/introduction.mdx:57-64]().
- **Generative UI** – Render model output as stable, typed components under app control (static) or via a small declarative language for constrained yet open-ended agent UIs [docs/introduction.mdx:69-87](), [docs/concepts/generative-ui-specs.mdx:1-21]().
- **Shared state** – Read-write state synchronization between agent and application [docs/introduction.mdx:91-95]().
- **Human-in-the-loop** – Collaboration patterns where agents pause for user approval or input [README.md:81]().

**Sources:** [README.md:74-81](), [docs/introduction.mdx:42-100](), [docs/concepts/generative-ui-specs.mdx:1-21]()

## Repository Structure

The AG-UI repository is structured as a monorepo managed with **pnpm workspaces** and orchestrated via **Nx** (`nx.json`) [package.json:1-45](), [nx.json:1-139]().

### High-Level Architecture

Diagram: Repository High-Level Architecture
```mermaid
graph TB
    subgraph "Root Workspace"
        ROOT["package.json"]
        NX["nx.json"]
    end
    
    subgraph "apps/"
        DOJO["dojo/<br/>Next.js Demo App"]
    end
    
    subgraph "sdks/typescript/packages/"
        CORE["@ag-ui/core<br/>Types & Events"]
        CLIENT["@ag-ui/client<br/>AbstractAgent"]
        ENCODER["@ag-ui/encoder<br/>SSE Encoding"]
        PROTO["@ag-ui/proto<br/>Protobuf Definitions"]
    end
    
    subgraph "sdks/python/"
        PY_CORE["ag_ui.core<br/>Pydantic Models"]
        PY_ENCODER["ag_ui.encoder<br/>FastAPI Helpers"]
    end
    
    subgraph "integrations/"
        LG["langgraph/"]
        ADK["adk-middleware/"]
        MASTRA["mastra/"]
        STRANDS["aws-strands/"]
        OTHERS["...15+ frameworks"]
    end
    
    ROOT --> DOJO
    ROOT --> CORE
    ROOT --> PY_CORE
    CORE --> CLIENT
    CORE --> ENCODER
    PY_CORE --> PY_ENCODER
    CLIENT --> LG
    CLIENT --> MASTRA
    PY_ENCODER --> ADK
    PY_ENCODER --> STRANDS
```
Sources: [package.json:1-45](), [nx.json:1-139]()

### Key Directories

| Directory | Purpose |
|-----------|---------|
| `apps/dojo/` | The AG-UI Dojo, a feature demonstration and integration testing platform [README.md:35]() |
| `sdks/typescript/` | Core TypeScript SDK packages including `@ag-ui/core`, `@ag-ui/client`, and `@ag-ui/encoder` [nx.json:12-15]() |
| `sdks/python/` | Python SDK providing core protocol models and encoders (`ag_ui.core`, `ag_ui.encoder`) |
| `integrations/` | Framework-specific wrappers (e.g., LangGraph, CrewAI, Google ADK, Mastra) [README.md:96-113]() |
| `middlewares/` | Reusable protocol extensions (e.g., `a2ui-middleware`, `a2a-middleware`) [nx.json:37-40]() |
| `docs/` | Mintlify-based documentation source |

**Sources:** [README.md:32-113](), [package.json:1-45](), [nx.json:1-139]()

## Core Architectural Patterns

### Event-Based Communication

AG-UI defines standard event types that agent backends emit during execution [README.md:43-46](). These events govern how tokens, tool calls, and state updates stream to the client.

Diagram: Event Streaming Flow
```mermaid
sequenceDiagram
    participant UI as "User Application (apps/dojo)"
    participant Agent as "MastraAgent (@ag-ui/mastra)"
    participant Client as "AbstractAgent (@ag-ui/client)"
    participant Core as "@ag-ui/core (EventType)"

    UI->>Agent: "agent.runAgent(input, handlers)"
    Agent->>Client: "this.messages.push(userMsg)"
    Client->>Core: "EventType.TEXT_MESSAGE_START"
    Core-->>UI: "onTextMessageStartEvent()"
    
    Agent->>Core: "EventType.TEXT_MESSAGE_CONTENT"
    Core-->>UI: "onTextMessageContentEvent({ event })"
    
    Agent->>Core: "EventType.TEXT_MESSAGE_END"
    Core-->>UI: "onTextMessageEndEvent()"
```
Sources: [README.md:43-46](), [docs/introduction.mdx:9-13](), [docs/quickstart/clients.mdx:215-229]()

### Integration Pattern: The Wrapper Approach

Framework integrations bridge external agent frameworks to AG-UI via a modular wrapper pattern:

1. **Agent Wrapper**: (e.g., `MastraAgent` [docs/quickstart/clients.mdx:143](), `ADKAgent` [integrations/adk-middleware/typescript/src/index.ts:12]()) Wraps the underlying framework execution loop and maps native events into AG-UI protocol events.
2. **Configuration**: Defines agent parameters, instructions, and memory backends [docs/quickstart/clients.mdx:147-165]().
3. **Transport Helpers**: Exposes the wrapped agent via HTTP/SSE endpoints using serialization utilities (`EventEncoder`).

Diagram: Integration Wrapper Architecture
```mermaid
graph LR
    subgraph "SDK Packages (@ag-ui/client)"
        AA["AbstractAgent"]
    end

    subgraph "Framework Integration (@ag-ui/mastra)"
        MA["MastraAgent"]
    end

    subgraph "External Framework (@mastra/core)"
        FA["Agent"]
    end

    FA --> MA
    MA -- "extends" --> AA
```
Sources: [docs/quickstart/clients.mdx:141-165](), [integrations/adk-middleware/typescript/src/index.ts:1-20]()

## Getting Started

To initialize a new AG-UI application or scaffold client/server implementations, developers can use the create utility or integrate directly [README.md:27-31]():

```bash
npx create-ag-ui-app my-agent-app
```
[README.md:30]()

### Framework Integration Example (TypeScript)
```typescript
import { Agent } from "@mastra/core/agent"
import { MastraAgent } from "@ag-ui/mastra"

export const agent = new MastraAgent({
  resourceId: "cliExample",
  agent: new Agent({
    id: "ag-ui-assistant",
    model: "openai/gpt-4o",
  }),
  threadId: "main-conversation",
})
```
[docs/quickstart/clients.mdx:147-165]()

**Sources:** [README.md:27-31](), [docs/quickstart/clients.mdx:147-165]()

---

