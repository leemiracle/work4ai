<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 5 Agent Management · fetched 2026-11-16 -->

# Agent Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-agents.ts](apps/web/src/hooks/use-agents.ts)
- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [packages/api/src/routes/agents.ts](packages/api/src/routes/agents.ts)
- [packages/api/src/routes/container-config.ts](packages/api/src/routes/container-config.ts)
- [packages/api/src/services/agent-service.ts](packages/api/src/services/agent-service.ts)
- [packages/api/src/validations/agent.ts](packages/api/src/validations/agent.ts)

</details>



This page serves as the parent overview for agent lifecycle management within OneCLI. Agents represent autonomous AI systems, background workers, or human-driven chat sessions that interact with external APIs through the Rust credential-injection gateway [packages/api/src/services/agent-service.ts:26-45](). 

As a parent page, this document provides a high-level summary of agent identity, token provisioning, and container configuration, while delegating specific operational planes—such as grants, conversations, approvals, and persistent capabilities—to dedicated child pages.

---

## Agent Concept and Data Model

Agents are managed within workspaces and identified by unique URL-safe slugs and `aoc_`-prefixed access tokens [packages/api/src/services/agent-service.ts:26-31](). OneCLI supports both "Bring Your Own" (`byo`) external agents and fully managed "Hosted" (`hosted`) agents running inside sandboxes [packages/api/src/validations/agent.ts:6-7]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Agent Entity Model"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    subgraph "CodeEntitySpace"
        DB["@onecli/db: Agent Model"]
        Validation["packages/api/src/validations/agent.ts:createAgentSchema"]
        Service["packages/api/src/services/agent-service.ts:createAgent"]
    end

    User["Dashboard User / API Client"] -->|POST /v1/agents| Validation
    Validation -->|Parsed Input| Service
    Service -->|Prisma Write| DB
```
**Sources:**
- [packages/api/src/services/agent-service.ts:26-45]()
- [packages/api/src/validations/agent.ts:1-7]()

The `Agent` schema tracks identity metadata, execution harnesses, and instructions for hosted workloads [packages/api/src/validations/agent.ts:33-61](). The legacy concept of a global "default agent" has been retired, requiring all clients to explicitly reference an agent identifier [packages/api/src/routes/agents.ts:118-126]().

---

## Container Configuration and Proxy Authentication

When an agent runtime or runner initializes, it requests environment injection parameters via `GET /container-config` [packages/api/src/routes/container-config.ts:34-39](). The API control plane resolves the agent identifier, verifies workspace permissions, and compiles the necessary proxy URLs, access tokens, and CA certificates [packages/api/src/routes/container-config.ts:48-114]().

```mermaid
sequenceDiagram
    participant SDK as "Agent SDK / Runner"
    participant Route as "packages/api/src/routes/container-config.ts"
    participant Service as "packages/api/src/services/container-config-service.ts"
    
    SDK->>Route: "GET /v1/container-config?agent=my-agent"
    Route->>Service: "resolveContainerConfigAgent(workspaceId, 'my-agent')"
    Service-->>Route: "Agent resolved with accessToken"
    Route->>Service: "buildContainerConfig(agent, workspaceId)"
    Service-->>Route: "Proxy environment & CA cert payload"
    Route-->>SDK: "JSON response (HTTP_PROXY, ONECLI_AGENT_TOKEN)"
```
**Sources:**
- [packages/api/src/routes/container-config.ts:34-126]()
- [packages/api/src/services/container-config-service.ts:48-51]()

---

## Child Pages Overview

Agent capabilities and operational flows branch out into specialized domains. For detailed information, consult the following child pages:

- **[Agent Grants](#5.1)** — Covers per-agent credential access using the attach model, granting connections and secrets, the allow/ask/block tri-state, and how grants compile into gateway policy rules.
- **[Conversations, Turns & Chat](#5.2)** — Explores the conversation plane, including `Conversation` and `Turn` data models, turn lifecycles, sequence numbers, transcript rendering, live replay in the chat UI, and transcript streaming.
- **[Approvals](#5.3)** — Details the human-in-the-loop approval mechanism, handling approval requests from the gateway or agents, dashboard popovers, action rows, and channel-based interactive approval cards.
- **[Agent Memory, Skills & Crons](#5.4)** — Documents persistent agent memories, skill packages (including the built-in gateway skill), and scheduled cron jobs, along with their database models, API routes, and sandbox synchronization routines.

**Sources:**
- [apps/web/src/lib/actions/agents.ts:16-67]()
- [packages/api/src/routes/agents.ts:40-64]()

---

