<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 4 Agent System · fetched 2026-11-12 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/index.ts
- apps/server/src/agent/runtime/sessions.ts
- apps/web/src/components/agent/conversation.vue
- apps/web/src/pages/home/index.vue
- packages/nodes/imageGenerationNode/src/index.vue
- packages/nodes/videoGenerationNode/src/index.vue

</details>



The Agent System in Toonflow coordinates complex, multi-step AI-powered workflows across project generation, canvas orchestration, and media creation. Built on top of the `pi-coding-agent` SDK, the agent runtime handles tool-calling loops, streaming NDJSON event payloads, conversation persistence via JSONL files, and multi-agent delegation.

This is a PARENT page. For detailed implementation details, see the child pages:
- [Agent Runtime & Event Streaming](#4.1) — Document run() in `agent/runtime/index.ts`.
- [Sessions & Conversation Persistence](#4.2) — Explain sessions.ts and JSONL session files under `.agent/sessions`.
- [Agent Tools & Sub-Agents](#4.3) — Document built-in agent tools, delegation.ts, and sub-agent lifecycles.
- [Skills & Teams](#4.4) — Explain the Markdown Skill system and storyboardTeam packages.
- [MCP & A2A Integration](#4.5) — Document the packages/mcp server and remote agent-to-agent router.

---

## Agent Runtime & Event Streaming

The server-side agent runtime is anchored by `run()` in `apps/server/src/agent/runtime/index.ts`, which validates user inputs, text attachments, and canvas mentions before assembling the execution tool chain [apps/server/src/agent/runtime/index.ts:47-64](). Model execution is powered by `pi-coding-agent`, streaming real-time events (`text`, `thinking`, `tool`, `question`, `stats`) back to the client over an Express streaming route [apps/server/src/agent/runtime/index.ts:47-64]().

**Agent Request Lifecycle & Streaming Architecture**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Prompt & Attachments"]
    end

    subgraph "Server-Side Routing"
        Route["POST /api/agent<br/>apps/server/src/routes/agent.ts"]
    end

    subgraph "Agent Runtime"
        RunFunc["run()<br/>apps/server/src/agent/runtime/index.ts"]
        PiAgent["pi-coding-agent SDK<br/>@earendil-works/pi-coding-agent"]
    end

    subgraph "Code Entity Space"
        NDJSON["NDJSON Response Stream<br/>res.write(AgentEvent)"]
        UIStream["createReplyStream()<br/>apps/web/src/components/agent/replyStream.ts"]
    end

    UserReq --> Route
    Route --> RunFunc
    RunFunc --> PiAgent
    PiAgent --> NDJSON
    NDJSON --> UIStream
```

Sources: `apps/server/src/agent/runtime/index.ts:47-64()`

For full implementation details, see [Agent Runtime & Event Streaming](#4.1).

---

## Sessions & Conversation Persistence

Conversation histories are persisted as JSONL (JSON Lines) files inside `.agent/sessions` within the active workspace directory [apps/server/src/agent/runtime/sessions.ts:38-43](). The session manager handles active session registries, file-level locking via `lockWorkspaceFiles()`, message/turn deletion markers, and context usage calculations [apps/server/src/agent/runtime/sessions.ts:38-94]().

**Natural Language Space to Code Entity Space: Session & File Locking**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ChatSession["User Chat Session & History"]
    end

    subgraph "Agent Logic"
        ActiveReg["getActiveAgentSession()<br/>apps/server/src/agent/runtime/sessions.ts"]
    end

    subgraph "Code Entity Space"
        JSONL["JSONL File Persistence<br/>.agent/sessions/*.jsonl"]
        Lock["lockWorkspaceFiles()<br/>apps/server/src/utils/workspace/files.ts"]
    end

    ChatSession --> ActiveReg
    ActiveReg --> JSONL
    JSONL --> Lock
```

Sources: `apps/server/src/agent/runtime/sessions.ts:38-94()`

For details on session management, see [Sessions & Conversation Persistence](#4.2).

---

## Agent Tools & Sub-Agents

Agents interact with the workspace and external plugins through a defined tool system (`report`, `subAgent`, `memory`, `canvas`, `askUser`, `webFetch`, `workspace`, etc.) [apps/server/src/agent/runtime/index.ts:17-20](). Complex tasks can be delegated to specialized child agents via `runDelegatedAgent()`, which isolates execution while maintaining parent-child reporting channels through `reportToParent()` [apps/server/src/agent/runtime/sessions.ts:103-116]().

**Natural Language Space to Code Entity Space: Delegation & Tool Dispatch**
```mermaid
graph TB
    subgraph "Natural Language Space"
        TaskPrompt["Delegate asset verification to sub-agent"]
    end

    subgraph "Delegation Logic"
        Delegation["runDelegatedAgent()<br/>apps/server/src/agent/runtime/delegation.ts"]
    end

    subgraph "Code Entity Space"
        SubAgentTool["Sub-Agent Execution<br/>apps/server/src/agent/tools/subAgent.ts"]
        Report["reportToParent()<br/>apps/server/src/agent/runtime/sessions.ts"]
    end

    TaskPrompt --> Delegation
    Delegation --> SubAgentTool
    SubAgentTool --> Report
```

Sources: `apps/server/src/agent/runtime/sessions.ts:103-116()`

For tool development and sub-agent lifecycles, see [Agent Tools & Sub-Agents](#4.3).

---

## Skills & Teams

Toonflow supports markdown-based skills (`packages/skills`) defining workflows, instructions, and reference methods that can be injected into agent contexts. Additionally, multi-agent teams (`packages/teams/storyboardTeam`) define structured roles, configuration via `team.json`, member scopes, and specialized knowledge packages.

**Skills and Teams Architecture**
```mermaid
graph LR
    subgraph "Skills & Teams"
        SkillMd["Markdown Skill System<br/>packages/skills"]
        TeamJson["Team Definition<br/>packages/teams/storyboardTeam/team.json"]
    end

    subgraph "Runtime Integration"
        ServerRuntime["Server Skill Resolution<br/>apps/server/src/routes/skills.ts"]
    end

    SkillMd --> ServerRuntime
    TeamJson --> ServerRuntime
```

Sources: `packages/skills/()`

For comprehensive documentation on authoring skills and teams, see [Skills & Teams](#4.4).

---

## MCP & A2A Integration

The Model Context Protocol (MCP) server package (`packages/mcp`) exposes Toonflow's native capabilities, node tools, and workspace services to external MCP-compliant clients. It includes server-side runtime routes and frontend hooks (`useMcpControl`) for managing server connectivity alongside agent-to-agent (A2A) settings and remote routers.

**MCP & A2A Integration Flow**
```mermaid
graph TB
    subgraph "External Clients"
        ExternalClient["MCP Client / Remote Agent"]
    end

    subgraph "MCP Server Package"
        McpServer["packages/mcp server"]
        SkillDef["toonflow SKILL.md"]
    end

    subgraph "Toonflow Backend"
        McpRoutes["Server-side MCP Runtime & Routes"]
    end

    ExternalClient --> McpServer
    McpServer --> SkillDef
    McpServer --> McpRoutes
```

Sources: `packages/mcp/()`

For setup instructions, A2A settings, and API bindings, see [MCP & A2A Integration](#4.5).

---

