<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 4 Agents & Chat · fetched 2026-11-16 -->

# Agents & Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/agents/clis.ts](app/src/agents/clis.ts)
- [app/src/agents/detect.ts](app/src/agents/detect.ts)
- [app/src/agents/goals.ts](app/src/agents/goals.ts)
- [app/src/agents/icons.ts](app/src/agents/icons.ts)
- [app/src/agents/registry.ts](app/src/agents/registry.ts)
- [app/src/agents/session.ts](app/src/agents/session.ts)
- [app/src/bridge/server.ts](app/src/bridge/server.ts)
- [app/src/chat/useThread.ts](app/src/chat/useThread.ts)
- [app/tests/agent-command.test.ts](app/tests/agent-command.test.ts)
- [app/tests/agent-detect.test.ts](app/tests/agent-detect.test.ts)
- [app/tests/goals.test.ts](app/tests/goals.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how Eleven discovers, launches, and converses with Agent Client Protocol (ACP) agents. Eleven acts as an ACP host, coordinating agent sessions, provisioning Model Context Protocol (MCP) servers (such as REA and Eleven's internal tools), managing permissions, rendering chat threads, and bridging natural language commands to internal reverse-engineering functions.

For deep technical details, see the child pages:
- [Agent Registry, Detection & Launch](#4.1)
- [Agent Sessions & Permissions](#4.2)
- [Chat Threads & UI](#4.3)
- [Bridge & MCP Tool Server](#4.4)
- [Skills & Playbooks](#4.5)

---

## 4.1. Agent Registry, Detection & Launch

Eleven discovers available agents by fetching the public ACP agent registry (`https://cdn.agentclientprotocol.com/registry/v1/latest/registry.json`) and merging it with local fallbacks [app/src/agents/registry.ts:7-178](). It scans the host environment using shell detection, login shell adoption (`adoptLoginShell`), and path lookups (`findOnPath`) to locate binaries or global node/python packages [app/src/agents/detect.ts:26-149]().

```mermaid
graph TD
    A["loadAgents() registry.ts"] -->|Fetch/Cache| B["parseRegistry() registry.ts"]
    C["detectInstalled() detect.ts"] -->|Scan PATH & Home| D["standaloneAcp() detect.ts"]
    B --> E["AgentEntry registry.ts"]
    D --> F["NativeCommand detect.ts"]
    E & F --> G["Agent Picker & Launch"]
```
*Sources: `app/src/agents/registry.ts:169-178`, `app/src/agents/detect.ts:26-149`*

For details on agent icons, version parsing, custom command configurations, and fallback pick mechanics, see [Agent Registry, Detection & Launch](#4.1).

---

## 4.2. Agent Sessions & Permissions

Once an agent is selected, Eleven spawns an `AgentSession` process adhering to the ACP specification. Sessions dynamically provision MCP servers via `toolServers()` in `app/src/agents/session.ts`, granting agents access to REA binary analysis tools (`reaServer`), Eleven workbench commands (`elevenServer`), and custom user-defined servers [app/src/agents/session.ts:96-104]().

```mermaid
graph TD
    A["AgentSession session.ts"] -->|Spawn Process| B["ACP Protocol Stream"]
    A -->|Provision MCP| C["reaServer() session.ts"]
    A -->|Provision MCP| D["elevenServer() session.ts"]
    A -->|Control Goals| E["goalControl() goals.ts"]
```
*Sources: `app/src/agents/session.ts:36-138`, `app/src/agents/goals.ts:4-8`*

Specialized tool families are filtered based on target binary types (e.g., Android, Electron, or native binaries) to protect context limits [app/src/agents/session.ts:43-58](). Agent goal controls (such as Codex pause/clear commands) are intercepted directly via `goalControl()` [app/src/agents/goals.ts:4-8](). For details on ACP message handling, permission presets, and prompts, see [Agent Sessions & Permissions](#4.2).

---

## 4.3. Chat Threads & UI

The chat interface manages conversation history, user input compositing, stream buffers, and asynchronous prompt execution via `useThread()` [app/src/chat/useThread.ts:31-48](). When a user submits a prompt, `firstPrompt()` combines the opened target state (`opening()`), strict operating constraints (disallowing external disassemblers like IDA/Hopper), recent transcript history, and user input [app/src/chat/useThread.ts:53-100]().

```mermaid
graph TD
    A["User Input useThread.ts"] -->|firstPrompt()| B["useThread() hook"]
    B -->|Dispatch| C["threadReducer() thread.ts"]
    B -->|Stream Events| D["useStreamBuffer() streamBuffer.ts"]
    D --> E["MessageView / MessageRow UI"]
```
*Sources: `app/src/chat/useThread.ts:31-100`*

For details on the thread state reducer, inline mentions, command palettes, attachments, and UI rendering components, see [Chat Threads & UI](#4.3).

---

## 4.4. Bridge & MCP Tool Server

Eleven establishes a local Unix domain socket or named pipe server via `startBridge()` [app/src/bridge/server.ts:33-58]() to bridge MCP tool executions from the agent back into the running desktop window. The bridge server processes incoming JSON requests, maps them to internal handlers, and returns execution outputs securely.

```mermaid
graph TD
    A["Agent MCP Client"] -->|Local Socket / Pipe| B["startBridge() server.ts"]
    B -->|Parse JSON| C["BridgeHandler server.ts"]
    C -->|Execute & Reply| D["Eleven Window State"]
```
*Sources: `app/src/bridge/server.ts:9-58`*

For details on the bridge protocol, specific `mcp.ts` tool definitions exposed to agents, and `reaProxy` integrations, see [Bridge & MCP Tool Server](#4.4).

---

## 4.5. Skills & Playbooks

Agents can leverage predefined workflows and playbooks stored in `app/skills` (such as decompile, name-functions, and first-look analysis). These playbooks provide structured multi-step instructions for reverse-engineering complex binaries.

```mermaid
graph TD
    A["app/skills SKILL.md"] -->|load.ts| B["shownText() useThread.ts"]
    B --> C["Prompt Context"]
    C --> D["Agent Execution"]
```
*Sources: `app/src/chat/useThread.ts:28`*

For details on loading mechanisms, custom skill formats, and prompt injection guidelines, see [Skills & Playbooks](#4.5).

---

