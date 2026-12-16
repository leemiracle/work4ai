<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 5 AI Agent Runtime · fetched 2026-11-12 -->

# AI Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- agent_runtime_profile/.claude/agents/create-episode-script.md
- agent_runtime_profile/.claude/agents/normalize-drama-script.md
- agent_runtime_profile/.claude/agents/split-narration-segments.md
- agent_runtime_profile/.claude/agents/split-reference-video-units.md
- agent_runtime_profile/.claude/references/generation-modes.md
- agent_runtime_profile/.claude/skills/generate-script/SKILL.md
- agent_runtime_profile/CLAUDE.ad.md
- agent_runtime_profile/CLAUDE.drama.md
- agent_runtime_profile/CLAUDE.narration.md
- lib/db/models/session.py
- lib/db/repositories/session_repo.py
- server/agent_runtime/models.py
- server/agent_runtime/sdk_tools/text_generation.py
- server/agent_runtime/service.py
- server/agent_runtime/session_branch.py
- server/agent_runtime/session_manager.py
- server/agent_runtime/session_store.py
- server/routers/assistant.py

</details>



The AI Agent Runtime is the core orchestration layer that integrates the Claude Agent SDK into ArcReel. It provides a stateful, interactive environment where AI agents can examine project workspaces, execute specialized skills, manage drafts, and stream real-time responses to users via Server-Sent Events (SSE).

### High-Level Architecture

The runtime bridges stateless HTTP client requests with stateful, background-running `ClaudeSDKClient` sessions. It maintains session concurrency controls, translates transcripts into application-level turns, and enforces project security boundaries through in-process MCP (Model Context Protocol) tools and access policies.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User Chat Input"]
    end

    subgraph "Code_Entity_Space"
        FE["server/routers/assistant.py:send_message"]
        Svc["server/agent_runtime/service.py:AssistantService"]
        Mgr["server/agent_runtime/session_manager.py:SessionManager"]
        Actor["server/agent_runtime/session_actor.py:SessionActor"]
        SDK["claude_agent_sdk:ClaudeSDKClient"]
    end

    User -->|POST /sessions/send| FE
    FE -->|invokes| Svc
    Svc -->|manages| Mgr
    Mgr -->|spawns| Actor
    Actor -->|wraps| SDK
```
Sources: [server/routers/assistant.py:146-162](), [server/agent_runtime/service.py:84-111](), [server/agent_runtime/session_manager.py:200-214](), [server/agent_runtime/session_actor.py:25-50]()

---

### Core Subsystems and Child Pages

#### 1. Session Manager
The `SessionManager` and `ManagedSession` classes handle the complete lifecycle of Claude agent instances. This includes idle timeout defenses, LRU cache eviction, session ID key-swaps, forced interrupts on startup, and session branch/prefix forking for message rewrites.
- For details, see [Session Manager](#5.1).

Sources: [server/agent_runtime/session_manager.py:200-214](), [server/agent_runtime/service.py:148-156]()

#### 2. Assistant Service and SSE Streaming
`AssistantService` coordinates request parsing, event log persistence, and entry pipeline processing. It delivers real-time assistant output via SSE streams with `Last-Event-ID` resume support, handle `AskUserQuestion` interactions, and project entries onto the frontend assistant store.
- For details, see [Assistant Service and SSE Streaming](#5.2).

Sources: [server/agent_runtime/service.py:84-126](), [server/routers/assistant.py:84-92]()

#### 3. SDK Tools and Remote MCP
Implements the in-process MCP tools (`mcp__arcreel__*`) located in `server/agent_runtime/sdk_tools/` for drafts, script plans, media queueing, and project patching. It handles tool execution runtime safety and sandbox access policies.
- For details, see [SDK Tools and Remote MCP](#5.3).

Sources: [server/agent_runtime/sdk_tools/text_generation.py:65-77](), [agent_runtime_profile/CLAUDE.narration.md:44-48]()

#### 4. Agent Profile, Skills, and Subagents
Defines the runtime profiles (`CLAUDE.narration.md`, `CLAUDE.drama.md`, `CLAUDE.ad.md`), content-mode video workflows, specialized subagents (`split-narration-segments`, `normalize-drama-script`, `split-reference-video-units`, `create-episode-script`), and external distributable skills.
- For details, see [Agent Profile, Skills, and Subagents](#5.4).

Sources: [agent_runtime_profile/CLAUDE.narration.md:1-15](), [agent_runtime_profile/CLAUDE.drama.md:1-15](), [agent_runtime_profile/CLAUDE.ad.md:1-15](), [agent_runtime_profile/.claude/agents/split-reference-video-units.md:1-6]()

#### 5. Agent Configuration and Credentials
Manages agent configuration APIs, Anthropic/Claude credential storage, settings UI tabs (`AgentConfigTab`, `AddCredentialModal`), language rules, and project/user-level agent memory paths.
- For details, see [Agent Configuration and Credentials](#5.5).

Sources: [lib/agent/agent_memory_paths.py:1-15](), [server/agent_runtime/session_manager.py:17-23]()

---

### End-to-End Agent Execution Flow

The following sequence diagram illustrates how a user message flows from the React frontend through the assistant router into the underlying agent runtime and SDK client.

```mermaid
sequenceDiagram
    participant UI as "React Frontend (useAssistantSession)"
    participant Router as "server/routers/assistant.py"
    participant Service as "server/agent_runtime/service.py:AssistantService"
    participant Manager as "server/agent_runtime/session_manager.py:SessionManager"
    participant Actor as "server/agent_runtime/session_actor.py:SessionActor"
    participant SDK as "claude_agent_sdk:ClaudeSDKClient"

    UI->>Router: POST /sessions/send (content, session_id)
    Router->>Service: send_or_create(...)
    Service->>Manager: send_message(...)
    Manager->>Actor: enqueue(SessionCommand)
    Actor->>SDK: query(prompt)
    SDK-->>Actor: stream_event chunks
    Actor->>Manager: process stream events
    Manager->>Service: dispatch via SSE channel
    Service-->>UI: Server-Sent Events (deltas, tool calls)
```
Sources: [server/routers/assistant.py:146-162](), [server/agent_runtime/service.py:84-126](), [server/agent_runtime/session_manager.py:200-214](), [server/agent_runtime/session_actor.py:25-50]()

---

