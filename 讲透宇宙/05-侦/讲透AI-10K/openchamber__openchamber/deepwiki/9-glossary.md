<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/clack-cli-patterns/SKILL.md](.agents/skills/clack-cli-patterns/SKILL.md)
- [.agents/skills/desktop-shell/SKILL.md](.agents/skills/desktop-shell/SKILL.md)
- [.agents/skills/drag-to-reorder/SKILL.md](.agents/skills/drag-to-reorder/SKILL.md)
- [.agents/skills/openchamber-change-discipline/SKILL.md](.agents/skills/openchamber-change-discipline/SKILL.md)
- [.agents/skills/performance-engineering/SKILL.md](.agents/skills/performance-engineering/SKILL.md)
- [.agents/skills/relay-transport/SKILL.md](.agents/skills/relay-transport/SKILL.md)
- [.agents/skills/settings-ui-patterns/SKILL.md](.agents/skills/settings-ui-patterns/SKILL.md)
- [.agents/skills/sync-state-invariants/SKILL.md](.agents/skills/sync-state-invariants/SKILL.md)
- [.agents/skills/theme-system/SKILL.md](.agents/skills/theme-system/SKILL.md)
- [.agents/skills/ui-api-decoupling/SKILL.md](.agents/skills/ui-api-decoupling/SKILL.md)
- [.agents/skills/update-changelog/SKILL.md](.agents/skills/update-changelog/SKILL.md)
- [.agents/skills/writing-for-agents/SKILL.md](.agents/skills/writing-for-agents/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [package.json](package.json)
- [packages/electron/entry.mjs](packages/electron/entry.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/components/chat/ModelControls.tsx](packages/ui/src/components/chat/ModelControls.tsx)
- [packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx](packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx)
- [packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx](packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx)
- [packages/ui/src/lib/browser/url.test.ts](packages/ui/src/lib/browser/url.test.ts)
- [packages/ui/src/lib/browser/url.ts](packages/ui/src/lib/browser/url.ts)
- [packages/ui/src/lib/opencode/client.test.ts](packages/ui/src/lib/opencode/client.test.ts)
- [packages/ui/src/lib/opencode/client.ts](packages/ui/src/lib/opencode/client.ts)
- [packages/ui/src/lib/opencode/events.test.ts](packages/ui/src/lib/opencode/events.test.ts)
- [packages/ui/src/lib/opencode/events.ts](packages/ui/src/lib/opencode/events.ts)
- [packages/ui/src/lib/sessionEvents.ts](packages/ui/src/lib/sessionEvents.ts)
- [packages/ui/src/stores/DOCUMENTATION.md](packages/ui/src/stores/DOCUMENTATION.md)
- [packages/ui/src/stores/useConfigStore.test.ts](packages/ui/src/stores/useConfigStore.test.ts)
- [packages/ui/src/stores/useConfigStore.ts](packages/ui/src/stores/useConfigStore.ts)
- [packages/ui/src/sync/DOCUMENTATION.md](packages/ui/src/sync/DOCUMENTATION.md)
- [packages/ui/src/sync/__tests__/issue-2039.test.ts](packages/ui/src/sync/__tests__/issue-2039.test.ts)
- [packages/ui/src/sync/__tests__/session-switch-resync.test.ts](packages/ui/src/sync/__tests__/session-switch-resync.test.ts)
- [packages/ui/src/sync/event-pipeline.test.ts](packages/ui/src/sync/event-pipeline.test.ts)
- [packages/ui/src/sync/event-pipeline.ts](packages/ui/src/sync/event-pipeline.ts)
- [packages/ui/src/sync/session-actions.test.ts](packages/ui/src/sync/session-actions.test.ts)
- [packages/ui/src/sync/session-actions.ts](packages/ui/src/sync/session-actions.ts)
- [packages/ui/src/sync/session-ui-store.test.js](packages/ui/src/sync/session-ui-store.test.js)
- [packages/ui/src/sync/session-ui-store.ts](packages/ui/src/sync/session-ui-store.ts)
- [packages/ui/src/sync/sync-context.tsx](packages/ui/src/sync/sync-context.tsx)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/web/package.json](packages/web/package.json)

</details>



This glossary defines technical terms, domain-specific jargon, abbreviations, and internal architectural concepts used throughout the OpenChamber codebase. It is designed to bridge natural language concepts used in the user interface and documentation to their exact code implementations across packages.

---

## Core Concepts

### OpenChamber  
The core client application for interacting with AI assistants, managing sessions, worktrees, and providing a rich interface for coding assistance. It supports multiple deployment targets: web, desktop (Electron), VSCode extension, and mobile (Capacitor-based). OpenChamber acts as a front-end and runtime manager, orchestrating communications with the OpenCode backend AI service.

- **Monorepo Structure:** Uses Bun.js for dependency and build management, hosting packages such as `web`, `ui`, `vscode`, `electron`, `mobile`, and `sdk` [package.json:1-15]().
- **Supporting Infrastructure:** Includes configuration and instructions under `.opencode/`, skills under `.agents/skills/`, and project agents under `.agents/`.
- **Code Pointers:**  
  - `packages/web/` – Web app server and client [packages/web/package.json:1-15]()  
  - `packages/ui/` – Shared UI React component library [packages/ui/package.json:1-15]()  
  - `AGENTS.md` – Root agent concept and usage guide [AGENTS.md:1-30]()  
  - `.agents/skills/` – Project skill library definitions [.agents/skills/desktop-shell/SKILL.md:1-20]()

Sources:  
- [package.json:1-15]()  
- [AGENTS.md:1-30]()  
- [.agents/skills/desktop-shell/SKILL.md:1-20]()

---

### OpenCode  
The backend AI runtime and service that handles AI models, skills, agents, and command execution. OpenCode exposes APIs and an SDK client used by OpenChamber for session management and model communication.

- **Communication:** Via the `opencodeClient` SDK wrapper, which manages outgoing requests and processes Server-Sent Events (SSE) streams for updates [packages/ui/src/sync/sync-context.tsx:5-15]().  
- **Capabilities:** Runs skills, agents, commands, and supports the Model Context Protocol (MCP).
- **Code Pointers:**  
  - `@opencode/client` – OpenCode API client wrapper [package.json:125-135]()
  - `CHANGELOG.md` – Documenting OpenCode runtime and protocol updates [CHANGELOG.md:1-60]()

Sources:  
- [package.json:125-135]()  
- [CHANGELOG.md:1-60]()  
- [packages/ui/src/sync/sync-context.tsx:5-15]()

---

### Session  
A persistent conversational context representing a back-and-forth chat with the AI assistant.

- **Structure:** Contains a chronological sequence of messages, user and assistant turns, tool calls, and metadata (e.g., project/worktree association) [packages/ui/src/sync/sync-context.tsx:90-110]().  
- **State Management:** Divided into UI-specific state managed by `useSessionUIStore` and synchronized backend state handled by event reducers and streaming stores [packages/ui/src/sync/session-ui-store.ts:1-15]().  
- **Features:** Supports session goals, subagents, prompt context additions, and multi-run groupings.  
- **Code Pointers:**  
  - Session UI state and actions: [packages/ui/src/sync/session-ui-store.ts:1-40]()
  - Session sync architecture: [packages/ui/src/sync/DOCUMENTATION.md:1-50]()

Sources:  
- [packages/ui/src/sync/session-ui-store.ts:1-40]()  
- [packages/ui/src/sync/DOCUMENTATION.md:1-50]()

---

### Message, Part, and Turn  
- **Message:** The fundamental unit exchanged in a session. It may contain plain text, metadata, or special parts [packages/ui/src/sync/session-actions.ts:5-15]().  
- **Part:** An atomic subdivision of a message such as `UserTextPart`, `AssistantTextPart`, `ReasoningPart`, and `ToolPart`. Parts enable rich rendering and interaction.  
- **Turn:** Groups a user message and the complete assistant response including reasoning, tool interactions, and outputs. Turns aid in message grouping and visualization.  
- **Implementation:** The `TurnGroupingContext` manages grouping logic while components like `MessageBody` and part-specific renderers provide UI presentation.  
- **Code Pointers:**  
  - Message handling: [packages/ui/src/sync/session-actions.ts:5-20]()

Sources:  
- [packages/ui/src/sync/session-actions.ts:5-20]()

---

### Agent and Subagent  
- **Agent:** A configured AI persona or assistant profile created via system instructions or user configuration (`.opencode/agent/`). Agents orchestrate tasks and dialogue behavior.  
- **Subagent:** A delegated execution thread spawned by an agent to handle specialized or long-running tasks (e.g., searching, code analysis). Subagents may have isolated sessions with inherited context.  
- **Management:** Agents and subagents appear in UI elements such as the Agent Manager and can run plugins or skills.  
- **Code Pointers:**   
  - Agent guide: `AGENTS.md` [AGENTS.md:1-30]()

Sources:  
- [AGENTS.md:1-30]()  

---

### Worktree  
A Git worktree is a parallel isolated working directory and Git branch. OpenChamber leverages Git worktrees to give AI agents independent sandboxes to make changes or test scenarios without affecting the user's main branch.

- **UI:** Supports dialogs for creating (`NewWorktreeDialog`) and managing worktrees (`BranchPickerDialog`).  
- **Session Association:** Sessions are often tied to a specific worktree.  
- **Git Integration:** Uses simple-git and custom utilities to maintain status, branch management, and session to worktree bindings.  
- **Code Pointers:**  
  - Worktree features in changelog [CHANGELOG.md:70-73]()

Sources:  
- [CHANGELOG.md:70-73]()

---

## Technical Jargon & Abbreviations

| Term                | Definition                                                                                          | Code Pointer                                          |
|---------------------|---------------------------------------------------------------------------------------------------|-------------------------------------------------------|
| **SSE**             | Server-Sent Events used as the core event streaming technology to push AI assistant responses and updates. | `useEventStream` [packages/ui/src/sync/sync-context.tsx:1-20]() |
| **MCP**             | Model Context Protocol, a standard to manage context shared between AI models and external tools or data sources. | Referenced in changelog implementation notes [CHANGELOG.md:110-115]()          |
| **PWA**             | Progressive Web App deployment configuration enabling web installation and offline support.            | `packages/web/package.json` [packages/web/package.json:100-105]()                           |
| **Capacitor**       | Cross-platform mobile runtime used to wrap OpenChamber for iOS and Android native deployments.         | `packages/ui/package.json` [packages/ui/package.json:15-25]()                            |
| **Small Model**     | A lightweight, auxiliary LLM primarily for tasks like session title generation, recap, and auditing.    | `Small model` in changelog [CHANGELOG.md:20-25]()                      |
| **Managed Tunnel / Quick Tunnel** | Cloudflare-based or custom remote tunnels used for securely exposing local OpenChamber instances externally. | Referenced in changelog notes [CHANGELOG.md:70-73]()                          |
| **OpenChamber Relay** | A private relay transport protocol enabling secure communication between mobile clients and desktop/server hosts. | Relay configuration [packages/web/package.json:15-20]() |
| **Pierre**          | A specialized code diff viewer component integrated with UI for displaying rich diff visualizations.    | `@pierre/diffs` [packages/ui/package.json:50-55]()         |
| **Context Surface Rail** | The sidebar UI panel managing navigation between different "context surfaces" like Chat, Git, Diff, Terminal, Diagram, etc. | `ContextPanelRail` [packages/ui/src/sync/sync-context.tsx:30-40]() |
| **Agent Control Tool** | A typed allowlist-based service and CLI mechanism permitting programmatic management of sessions, worktrees, and scheduled tasks by AI agents. | Referenced in changelog and CLI code [CHANGELOG.md:30-35]()                    |
| **Run Fusion**      | An advanced multi-model mode that merges parallel AI model outputs into a single composite reasoning stream. | Documented in changelog [CHANGELOG.md:70-75]()                |
| **I18nKey**         | Strongly typed union of strings defining all supported internationalization keys for localization.    | Localization dictionaries [packages/vscode/package.json:35-40]() |

Sources:  
- [CHANGELOG.md:110-115]()  
- [packages/web/package.json:100-105]()  
- [packages/ui/package.json:15-25]()  
- [CHANGELOG.md:20-25]()  
- [packages/ui/package.json:50-55]()  
- [CHANGELOG.md:30-35]()  
- [packages/vscode/package.json:35-40]()

---

## System Architecture & Data Flow Diagrams

### 1. Natural Language Space to Code Entity Space: Prompt Submission Pipeline
This diagram bridges user-facing prompt composition to the exact code entities and API handlers responsible for execution.

```mermaid
graph TD
    User[""User Prompt Action""] --> ChatInput[""ChatInput.tsx (packages/ui/src/components/chat/ChatInput.tsx)""]
    ChatInput --> BuildMsg[""buildOutgoingMessage.ts""]
    BuildMsg --> Client[""opencodeClient (@opencode/client)""]
    Client --> Server[""Express Server API (packages/web/server/)""]
    Server --> Process[""OpenCode AI Backend Runtime""]
```

**Explanation:**  
The user enters a natural language prompt via `ChatInput`. This input is serialized into an outgoing message via `buildOutgoingMessage`, which transmits payloads through `@opencode/client` to the Express backend server and the OpenCode runtime.

Sources:  
- [packages/ui/src/components/chat/ChatInput.tsx:1-30]()  
- [package.json:125-135]()  
- [packages/web/package.json:1-15]()

---

### 2. Natural Language Space to Code Entity Space: Event Stream & UI Sync Pipeline
This diagram bridges real-time server events (SSE) back to state updates and rendering components.

```mermaid
graph TD
    SSE[""Server-Sent Events Stream""] --> EventPipe[""event-pipeline.ts (packages/ui/src/sync/event-pipeline.ts)""]
    EventPipe --> SyncContext[""sync-context.tsx (packages/ui/src/sync/sync-context.tsx)""]
    SyncContext --> EventReducer[""event-reducer.ts (packages/ui/src/sync/event-reducer.ts)""]
    EventReducer --> Store[""useMessageStore / useGlobalSessionsStore""]
    Store --> Renderer[""MessageBody.tsx (packages/ui/src/components/chat/message/MessageBody.tsx)""]
```

**Explanation:**  
Incoming SSE events are captured by `event-pipeline.ts`, processed through `sync-context.tsx` and `event-reducer.ts`, and committed to Zustand stores. These changes trigger re-renders in UI components like `MessageBody.tsx`.

Sources:  
- [packages/ui/src/sync/sync-context.tsx:1-40]()  
- [packages/ui/src/sync/event-pipeline.ts:1-25]()  
- [packages/ui/src/sync/event-reducer.ts:1-25]()

---

## Domain Concepts & Advanced Features

### Skill  
A reusable AI behavior or command module with a declarative definition. Skills can be installed or developed under the `.agents/skills/` directory and invoked via slash commands or as part of larger agent flows.

- **Implementation:** Skills are presented as Markdown files describing usage, with supporting code. They are registered with OpenCode and exposed via UI registries.  
- **Code Pointers:**  
  - `.agents/skills/` directory [AGENTS.md:80-90]()

Sources:  
- [AGENTS.md:80-90]()  

---

### Multi-Run  
A feature enabling parallel AI model invocation in isolated sessions and worktrees, allowing simultaneous exploration of multiple responses or reasoning paths.

- **Run Fusion:** A mode that merges parallel AI model outputs into a single composite reasoning stream [CHANGELOG.md:70-75]().
- **UI Support:** `MultiRunLauncher` component and associated stores orchestrate creation and control.  

Sources:  
- [CHANGELOG.md:70-75]()  

---

### Goal Mode & Session Goal  
Sessions can be assigned a specific **goal** expressed as a persistent intent or task for the assistant to accomplish. The goal system uses a state machine to track progress and prompt generation.

- **Auditing:** Progress is audited asynchronously by components like the Small Model runtime [packages/ui/src/sync/session-ui-store.ts:85-95]().  
- **UI:** Progress and goal status are visualized in the `WorkStatusPanel`.  

Sources:  
- [packages/ui/src/sync/session-ui-store.ts:85-95]()

---

### MCP (Model Context Protocol)  
A protocol that defines how AI models can interface with external data sources, tools, or specialized processors, enabling richer contextualized reasoning.

- **Usage:** MCP servers may be defined in various agents to connect to custom backends or analytic engines.  
- **Code Pointers:**  
  - Referenced in changelog [CHANGELOG.md:110-115]()

Sources:  
- [CHANGELOG.md:110-115]()  

---

### Server-Sent Events (SSE)  
The primary real-time streaming transport used by OpenChamber to receive AI assistant's reply tokens, tool outputs, and status events from the OpenCode backend.

- **Implementation:** Encapsulated in the `useEventStream` hook, which manages connection lifecycle, reconnection, and event routing [packages/ui/src/sync/sync-context.tsx:1-30]().  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:1-30]()

---

### Session Assist  
A server-side runtime feature providing idle timers, suggested recaps, and next-step suggestions to users. It uses background AI tasks to enhance user productivity [packages/ui/src/sync/sync-context.tsx:110-120]().  

- **Implementation:** Communicates with Small Model providers, fetches suggested actions, and injects UI chips and prompts.  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:110-120]()

---

### Dictation  
Speech-to-text integration allowing users to speak to the assistant in real time.

- **Implementation:** Uses a streaming WebSocket to send voice audio to either locally hosted Parakeet ONNX TDT models or OpenAI-compatible fallbacks. Managed by `DictationStreamManager`.  
- **Code Pointers:**  
  - `sherpa-onnx-node` dependency [packages/web/package.json:50-55]()

Sources:  
- [packages/web/package.json:50-55]()

---

### Draft Starter & Magic Prompts  
Utilities that inject dynamic, parameterized prompts into the chat input to help users quickly generate commonly used or structured queries.

- **Magic Prompts:** Templates with variables expanded dynamically when invoked from slash commands or UI buttons.  
- **Draft Starter:** Initial prompt content when starting a new session or message.  

Sources:  
- [packages/ui/src/sync/session-ui-store.ts:1-25]()

---

### Context Panel & ContextSurfaceDescriptor  
- **Context Panel:** Sidebar UI managing various context "surfaces" such as code editors, diff views, terminals, or diagrams.  
- **ContextSurfaceDescriptor:** Metadata registry defining available surfaces, their availability, and rendering strategies.  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:30-45]()  

---

### Runtime APIs & Runtime Key  
- **Runtime APIs:** Interfaces exposed to AI agents or skills to perform operations such as file editing, terminal interaction, or git commands.  
- **Runtime Key:** An opaque token or identifier to control API access and authorize commands within sessions [packages/ui/src/sync/sync-context.tsx:125-135]().  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:125-135]()  

---

### Managed Tunnel / Quick Tunnel  
Mechanisms to expose OpenChamber backend ports via Cloudflare tunnels or custom relay tunnels, enabling remote access securely outside local network constraints.

- **Managed Tunnel:** A persistent enrolled tunnel service by Cloudflare.  
- **Quick Tunnel:** A short-lived or on-demand tunnel.  
- **Code Pointers:**  
  - `OPENCHAMBER_RELAY_HOST` environment variable [packages/web/package.json:15-20]()

Sources:  
- [packages/web/package.json:15-20]()

---

### OpenChamber Relay  
A private relay protocol and transport library enabling secure and encrypted communication between mobile clients, desktop hosts, and server backends.

- **Features:** Flow control, schedulers, protocol encoding, and E2EE.  

Sources:  
- [packages/web/package.json:15-25]()

---

### PWA (Progressive Web App)  
A browser-targeted deployment enabling OpenChamber to be installable on desktop or mobile browsers with offline and background capabilities.

- **Implementation:** Uses Web Manifest, Service Worker, and caching strategies documented in `packages/web`.  
- **Code Pointers:**  
  - `vite-plugin-pwa` [packages/web/package.json:100-105]()

Sources:  
- [packages/web/package.json:100-105]()

---

### Capacitor  
An open-source native runtime wrapper enabling the mobile app builds for iOS and Android platforms.

- **Role:** Hosts the React UI inside a native shell, managing permissions, native APIs (push, keyboard, status bar).  
- **Code Pointers:**  
  - `@capacitor/core` [packages/ui/package.json:15-25]()

Sources:  
- [packages/ui/package.json:15-25]()  

---

### Snippet  
A saved reusable piece of text or code that can be inserted into the chat input or messages, often used with magic prompts or composition helpers.

Sources:  
- [CHANGELOG.md:20-25]()

---

### Pierre  
The integrated code diff viewer used in OpenChamber's diff panel and embedded in message tool parts for rich side-by-side diff inspection.

- **Implementation:** Based on `@pierre/diffs`, highly customizable diff rendering with syntax highlighting and line annotations.  
- **Code Pointers:**  
  - `@pierre/diffs` [packages/ui/package.json:50-55]()

Sources:  
- [packages/ui/package.json:50-55]()

---

### PreviewBridge  
A proxy system that enables local development servers or preview URLs to be embedded within OpenChamber’s UI (e.g., browser preview panel).

- **Implementation:** Routes requests through the backend proxy runtime, forwarding data streams transparently into the UI surface.  

Sources:  
- [CHANGELOG.md:100-105]()

---

### AGENTS.md  
A Markdown guide and specification root documenting the design, configuration, and operating instructions for OpenChamber project agents.

- **Role:** Provides canonical instructions for agent behavior and usage conventions.  
- **Location:** Root of the repository.

Sources:  
- [AGENTS.md:1-30]()

---

### Project Skills  
AI behavior modules tailored to specific project needs, built as skills under `.agents/skills/` and invoked local or server-side.

- **Definition:** Markdown skill docs with associated code and permission metadata.  
- **Management:** Skill installation and conflict resolution via the Skills Catalog UI and OpenCode skill servers.  

Sources:  
- [AGENTS.md:80-95]()  

---

### Agent Control Tool  
A backend and CLI-based interface that provides a typed allowlist of permitted actions for agents, enabling programmatic control of sessions, worktrees, and scheduled tasks.

- **Security:** Validates requests and enforces action policy.  
- **CLI Adapter:** Routes authenticated commands to OpenCode APIs.  

Sources:  
- [CHANGELOG.md:30-35]()

---

### Work Status Panel  
A UI component showing current progress, activity, and status indicators for AI session runs including subagents, tool calls, and goal completion.

Sources:  
- [CHANGELOG.md:20-25]()

---

### Project Knowledge  
The integrated knowledge base across projects consisting of notes, todos, plans, and loops that guide agents and enrich context.

- **Loop Files:** Markdown files `.agents/loops` define scheduled tasks and automation.  
- **Persistence:** Context is stored across sessions and worktrees for continuity.  

Sources:  
- [CHANGELOG.md:60-65]()

---

### Walkthrough  
A feature providing guided, stepwise explorations of diffs and code changes, facilitating review and understanding.

- **Sessions:** Use forking and side sessions to isolate walkthrough steps.  
- **Code Pointers:**  
  - Walkthrough updates in changelog [CHANGELOG.md:20-25]()

Sources:  
- [CHANGELOG.md:20-25]()

---

### /btw Side Questions  
Short for “by the way”, this command creates temporary side sessions or context forks to ask side questions without interrupting the main conversation flow.

- **Implementation:** Handled by `/btw` command parsing and session forking.  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:60-70]()

---

### Linear Integration  
Third-party integration with Linear for issue tracking with OAuth, issue pickers, and workflow synchronization.

- **Features:** Issue-to-session conversion, progress reporting, and issue picker dialogs.  

Sources:  
- [CHANGELOG.md:15-20]()  

---

### I18nKey  
A strongly typed union type representing all keys used in the internationalization dictionaries.

- **Purpose:** Ensures compile-time safety for translation key usage.  
- **Dictionaries:** Spread across multiple locales including English (`en.ts`), Ukrainian, Simplified Chinese, Korean, Portuguese, Spanish, Japanese, Turkish, German, French, Traditional Chinese, and Polish.  
- **Code Pointers:**  
  - `l10n` directory [packages/vscode/package.json:30-40]()

Sources:  
- [packages/vscode/package.json:30-40]()  

---

### Guest / Manifest / Surface  
- **Guest:** External extensions or SDK clients embedded into OpenChamber as isolated UI or logic containers (hosted inside iframe or webviews).  
- **Manifest:** A JSON schema describing guest capabilities, permissions, and UI surfaces.  
- **Surface:** The framework concept for embedding guest UI components into predefined UI panels or docks inside OpenChamber.

Sources:  
- [packages/sdk/package.json:1-30]()  
- [AGENTS.md:25-35]()

---

### Isolated Space  
A strong sandboxing environment isolating data, processes, and network calls per project or user context for security and reliability.

- **Implementation:** Backend service layout and security hardening in `packages/web/server/lib/spaces`.  
- **Release lifecycle:** Managed with UI controls and lifecycle hooks.

Sources:  
- [AGENTS.md:95-105]()

---

# Summary Table of Core Terms and Code Entities

| Concept           | Description                                                                  | Relevant Files & Symbols                                                          |
|-------------------|------------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| **OpenChamber**   | Client app coordinating AI-assisted coding, supporting multiple deployment targets | `packages/web/`, `packages/ui/`, `AGENTS.md`, `.agents/skills/`                  |
| **OpenCode**      | AI backend runtime and SDK client                                           | `@opencode/client` [package.json:125-135]()                                      |
| **Session**       | Persistent user-assistant conversation chunk                               | `session-ui-store.ts`, `session-actions.ts`                                      |
| **Message / Part**| Messages formed from atomic parts in a conversation turn                    | `sync-context.ts` [packages/ui/src/sync/sync-context.tsx:1-15]()                   |
| **Agent / Subagent** | AI persona and delegated task handler                                     | `AGENTS.md` [AGENTS.md:1-30]()                                                   |
| **Worktree**      | Git workspace isolation for AI operations                                  | `CHANGELOG.md` [CHANGELOG.md:70-73]()                                            |
| **Skill**         | Reusable AI behavior modules                                                | `.agents/skills/` [AGENTS.md:80-90]()                                            |
| **Multi-Run / Run Fusion** | Parallel multi-model execution and output merging                   | `CHANGELOG.md` [CHANGELOG.md:70-75]()                                            |
| **MCP**           | Model Context Protocol bridging AI and tools                               | `CHANGELOG.md` [CHANGELOG.md:110-115]()                                          |
| **SSE (Server-Sent Events)** | Core streaming event protocol                                         | `useEventStream` [packages/ui/src/sync/sync-context.tsx:1-20]()                    |
| **Session Assist**| Assistant runtime helpers for idle recaps and suggestions                  | `sync-context.ts` [packages/ui/src/sync/sync-context.tsx:110-120]()                |
| **Small Model**   | Lightweight auxiliary LLM                                                   | `CHANGELOG.md` [CHANGELOG.md:20-25]()                                            |
| **Dictation**     | Real-time speech-to-text input                                             | `sherpa-onnx-node` [packages/web/package.json:50-55]()                             |
| **Draft Starter / Magic Prompts** | Templates and helpers for prompt entry                          | `session-ui-store.ts` [packages/ui/src/sync/session-ui-store.ts:1-25]()            |
| **Context Panel / ContextSurfaceDescriptor** | UI management of multi-surface navigation                | `sync-context.ts` [packages/ui/src/sync/sync-context.tsx:30-45]()                  |
| **Agent Control Tool** | Secure programmatic agent action allowlist & CLI                       | `CHANGELOG.md` [CHANGELOG.md:30-35]()                                            |
| **Managed Tunnel / Quick Tunnel** | Remote access tunnels                                      | `OPENCHAMBER_RELAY_HOST` [packages/web/package.json:15-20]()                       |
| **OpenChamber Relay** | Private relay transport for remote client-host communications           | `packages/web/package.json` [packages/web/package.json:15-25]()                    |
| **Pierre**        | Code diff viewer component                                                  | `@pierre/diffs` [packages/ui/package.json:50-55]()                                 |

---

# End of Glossary

Sources:  
- [package.json:1-135]()  
- [CHANGELOG.md:1-115]()  
- [AGENTS.md:1-105]()  
- [packages/web/package.json:1-105]()  
- [packages/ui/package.json:1-55]()  
- [packages/vscode/package.json:1-40]()  
- [packages/ui/src/sync/sync-context.tsx:1-135]()  
- [packages/ui/src/sync/session-ui-store.ts:1-95]()  
- [packages/ui/src/sync/session-actions.ts:1-20]()  
- [packages/ui/src/sync/event-pipeline.ts:1-25]()  
- [packages/ui/src/sync/event-reducer.ts:1-25]()  
- [.agents/skills/desktop-shell/SKILL.md:1-20]()