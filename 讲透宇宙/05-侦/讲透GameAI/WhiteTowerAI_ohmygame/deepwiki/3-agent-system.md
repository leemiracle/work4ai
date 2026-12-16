<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 3 Agent System · fetched 2026-11-12 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/agent-runtimes.md
- docs/coding-agents.md
- scripts/test-agent-runtime-live.ts
- src/daemon/agent-runtimes/acp.ts
- src/daemon/agent-runtimes/claude-code.ts
- src/daemon/agent-runtimes/codex.ts
- src/daemon/agent-runtimes/driver-context.ts
- src/daemon/agent-runtimes/environment.ts
- src/daemon/agent-runtimes/handoff.ts
- src/daemon/agent-runtimes/native-session.ts
- src/daemon/agent-runtimes/opencode.ts
- src/daemon/agent.ts
- src/renderer/agent-timeline.tsx
- src/renderer/state.ts
- src/renderer/turn-display.ts
- test/agent-runtime-drivers.test.ts
- test/agent-runtime-session.test.ts
- test/agent-runtime-units.test.ts
- test/agent-timeline.test.tsx
- test/agent.test.ts
- test/renderer-state.test.ts
- test/turn-display.test.ts

</details>



## Purpose and Scope

This page provides a high-level overview of the OhMyGame coding agent system, which orchestrates conversational loops, manages multi-turn context, dispatches native and direct runtimes, coordinates tool execution, and projects state changes to the desktop UI. 

As a PARENT page, this document outlines the core architecture and cross-cutting subsystems. For deep technical implementation details, consult the child pages:
- [AgentManager, Sessions & Event Bus](#3.1)
- [External Agent Runtimes](#3.2)
- [Agent Tools & Media Tools](#3.3)
- [Agent UI: Timeline, Composer & State](#3.4)

Sources: `src/daemon/agent.ts:1-78`, `docs/agent-runtimes.md:1-50` [()]

---

## Architectural Overview

The agent system bridges natural language prompts with local code execution, canvas updates, asset generation, and external coding CLI drivers. At its core, the daemon hosts an `AgentManager` orchestrating sessions (`CodingSession`) that process prompts, emit structured events via a `RuntimeEventBus`, and execute tools via a bridge.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & UI Space"]
        User["User Prompt & Composer"]
        Timeline["Agent Timeline UI"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RendererReducer["rendererReducer src/renderer/state.ts"]
        AgentManager["AgentManager src/daemon/agent.ts"]
        EventBus["RuntimeEventBus src/shared/events.ts"]
        CodingSession["CodingSession src/daemon/agent.ts"]
        NativeDrivers["NativeDrivers src/daemon/agent-runtimes/"]
    end

    User -->|Prompt| AgentManager
    AgentManager -->|Spawns / Drives| CodingSession
    CodingSession -->|Delegates to| NativeDrivers
    CodingSession -->|Emits Events| EventBus
    EventBus -->|Dispatches RuntimeEvent| RendererReducer
    RendererReducer -->|Updates State| Timeline
```
Sources: `src/daemon/agent.ts:52-78`, `src/renderer/state.ts:44-73`, `docs/agent-runtimes.md:28-41` [()]

---

## Sub-Topics and Child Pages

### 3.1 AgentManager, Sessions & Event Bus
The daemon manages conversation persistence, prompt lifecycles, execution queues, and plan modes via session abstractions. The `CodingSession` interface standardizes operations like `prompt()`, `steer()`, `compact()`, and event subscription [src/daemon/agent.ts:52-71](). 

For full details on prompt serialization, queue management, steering prompts, context compaction, and conversation caching, see [AgentManager, Sessions & Event Bus](#3.1).

Sources: `src/daemon/agent.ts:52-78`, `test/agent.test.ts:1-120` [()]

### 3.2 External Agent Runtimes
OhMyGame supports optional native coding agent CLIs alongside its default Pi runtime, including Claude Code, Codex, OpenCode, and ACP drivers [docs/coding-agents.md:3-8](), [docs/agent-runtimes.md:13-18](). These drivers encapsulate process lifecycles, sandbox permission models, and native session resumption while integrating with OhMyGame's tool bridge.

For complete coverage of native driver protocols, tool bridges, auto-discovery logic, settings services, and error recovery, see [External Agent Runtimes](#3.2).

Sources: `docs/coding-agents.md:1-112`, `docs/agent-runtimes.md:1-110`, `src/daemon/agent-runtimes/claude-code.ts:70-96`, `src/daemon/agent-runtimes/codex.ts:71-94` [()]

### 3.3 Agent Tools & Media Tools
Agents interact with the project workspace and external services through a unified tool architecture. This includes built-in file manipulation, terminal execution, workspace diagnostics, specialized media generation pipelines (image, audio, 3D), playtest controls, and Model Context Protocol (MCP) tool exposure.

For details on tool schemas, execution sandboxes, artifact handling, and MCP integration, see [Agent Tools & Media Tools](#3.3).

Sources: `src/daemon/agent.ts:1-50`, `src/daemon/agent-runtimes/tool-bridge.ts:1-50` [()]

### 3.4 Agent UI: Timeline, Composer & State
The React frontend renders conversational turns, tool outputs, diff cards, and error states via the `AgentTimeline` component [src/renderer/agent-timeline.tsx:87-89]() and the `rendererReducer` state machine [src/renderer/state.ts:44-73](). It handles optimistic prompt submission, inline file change indicators, and account quota displays.

For a thorough walkthrough of renderer actions, projection mapping, timeline rendering, and user input widgets, see [Agent UI: Timeline, Composer & State](#3.4).

Sources: `src/renderer/agent-timeline.tsx:52-93`, `src/renderer/state.ts:1-73`, `test/renderer-state.test.ts:1-70` [()]

---

## Turn Lifecycle and Event Propagation

The following diagram details how runtime events flow from the backend agent engine to the renderer UI state projection during an agent turn.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        Session["CodingSession.prompt src/daemon/agent.ts"]
        Bus["RuntimeEventBus src/shared/events.ts"]
        Reducer["rendererReducer src/renderer/state.ts"]
        Timeline["AgentTimeline src/renderer/agent-timeline.tsx"]
    end

    Session -->|Emits AgentSessionEvent| Bus
    Bus -->|SSE / RuntimeEvent| Reducer
    Reducer -->|Updates turns and items| Timeline
```
Sources: `src/daemon/agent.ts:71`, `src/renderer/state.ts:21-31`, `src/renderer/agent-timeline.tsx:87-93` [()]

---

