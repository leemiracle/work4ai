<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 4 Core Features · fetched 2026-11-13 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/chat/resourceList/AgentResourceList.tsx](src/renderer/components/chat/resourceList/AgentResourceList.tsx)
- [src/renderer/components/chat/resourceList/AssistantResourceList.tsx](src/renderer/components/chat/resourceList/AssistantResourceList.tsx)
- [src/renderer/components/chat/resourceList/ResourceEntityRail.tsx](src/renderer/components/chat/resourceList/ResourceEntityRail.tsx)
- [src/renderer/components/chat/resourceList/__tests__/EntityResourceListActions.test.tsx](src/renderer/components/chat/resourceList/__tests__/EntityResourceListActions.test.tsx)
- [src/renderer/components/chat/resourceList/__tests__/ResourceEntityRail.test.tsx](src/renderer/components/chat/resourceList/__tests__/ResourceEntityRail.test.tsx)
- [src/renderer/components/history/AgentHistoryRecords.tsx](src/renderer/components/history/AgentHistoryRecords.tsx)
- [src/renderer/components/history/AssistantHistoryRecords.tsx](src/renderer/components/history/AssistantHistoryRecords.tsx)
- [src/renderer/components/history/__tests__/HistoryRecordsView.agent.test.tsx](src/renderer/components/history/__tests__/HistoryRecordsView.agent.test.tsx)
- [src/renderer/components/history/__tests__/HistoryRecordsView.assistant.test.tsx](src/renderer/components/history/__tests__/HistoryRecordsView.assistant.test.tsx)
- [src/renderer/components/history/components/HistoryTableParts.tsx](src/renderer/components/history/components/HistoryTableParts.tsx)
- [src/renderer/pages/agents/components/Sessions.tsx](src/renderer/pages/agents/components/Sessions.tsx)
- [src/renderer/pages/agents/components/__tests__/Sessions.test.tsx](src/renderer/pages/agents/components/__tests__/Sessions.test.tsx)
- [src/renderer/pages/home/Tabs/components/Topics.tsx](src/renderer/pages/home/Tabs/components/Topics.tsx)
- [src/renderer/pages/home/Tabs/components/__tests__/Topics.test.tsx](src/renderer/pages/home/Tabs/components/__tests__/Topics.test.tsx)

</details>



This page provides a high-level technical overview of Cherry Studio's primary user-facing features. It documents the orchestration of assistants, agents, chat interfaces, layout systems, and data structures, explaining their interrelations and how the user experience is architected around them.

---

## Overview of Core Feature Architecture

Cherry Studio's core features center on a few key domain entities:

- **Assistants** represent configurable AI personalities designed to facilitate chat interactions. They can be preset or custom, and they manage topic conversations.
- **Agents** are autonomous AI entities enabling complex workflows, task automation, and enhanced chat capabilities. They control sessions rather than topics.
- **Topics** are conversation containers associated with assistants, storing chat messages in logical groupings.
- **Sessions** are analogous containers for agents, maintaining context and state for multi-turn interactions.
- **Messages and MessageBlocks** form the units of conversation content, structured for rich text, streaming updates, and tool outputs.

The user interface orchestrates these elements inside container shells such as `ChatAppShell` and `RightPaneHost`, which manage layout, multi-tab navigation, and resizable panes.

### Core Entity Relationship Architecture

```mermaid
graph TB
    Assistant["Assistant"]
    Agent["AgentEntity"]
    Topic["Topic"]
    Session["AgentSessionEntity"]
    Message["Message"]
    MessageBlock["MessageBlock"]
    ChatAppShell["ChatAppShell"]

    ChatAppShell -->|"hosts"| Topic
    ChatAppShell -->|"hosts"| Session
    Assistant -->|"owns many"| Topic
    Agent -->|"owns many"| Session
    Topic -->|"contains"| Message
    Session -->|"contains"| Message
    Message -->|"composed of"| MessageBlock

    subgraph "Code Entity Space"
        DataApiService["DataApiService"]
        SqliteDb[("SQLite DB")]
        TopicService["TopicService"]
    end

    Topic -.->|"CRUD via"| DataApiService
    Session -.->|"CRUD via"| DataApiService
    DataApiService -.->|"invokes"| TopicService
    TopicService -.->|"persists into"| SqliteDb
```

Sources: [src/renderer/pages/home/HomePage.tsx:120-121](), [src/renderer/pages/agents/AgentPage.tsx:118-120](), [src/renderer/components/chat/shell/ChatAppShell.tsx:25-38](), [src/renderer/components/chat/shell/RightPaneHost.tsx:55-68]()

---

## Layout and Navigation

Cherry Studio’s UI layout infrastructure is engineered for flexibility and extensibility:

- The `ChatAppShell` serves as the core layout container, coordinating the main conversation surface, sidebar navigation, and overlay hosts for popups or modals.
- `PersistentRightPaneHost` manages inspector panes that can be docked, resized, or maximized, supporting workflows that require contextual details or artifact previews.
- Layout preferences such as sidebar visibility and pane expansions are managed with persistence hooks and context-aware state to support different usage modes (classic vs modern).

This modular layout framework ensures that conversation containers like Topics and Sessions seamlessly integrate with dynamic navigation and inspector panes.

Sources: [src/renderer/components/chat/shell/ChatAppShell.tsx:25-38](), [src/renderer/components/chat/shell/RightPaneHost.tsx:55-68](), [src/renderer/hooks/useClassicLayoutRightPaneOpen.ts:29-32]()

---

## Assistant System

Assistants are pre-configured or custom-configurable AI personas designed for chat interactions. They provide the foundational user-facing experience of Cherry Studio’s conversational AI.

- Assistants are backed by a catalog, allowing users to select from presets or create custom configurations.
- The system supports intelligent topic reuse with the `reuseOrCreateTopic` logic to prevent conversation clutter and provide a smooth UX workflow.
- Assistants manage their own parameters such as temperature, token limits, tool permissions, and knowledge base bindings.
- User interactions via assistant topics exhibit features like pinning, grouping, and renaming.

For full architecture and operational details, see [Assistant System](#4.1).

Sources: [src/renderer/pages/home/HomePage.tsx:120-130](), [src/renderer/components/chat/resourceList/AssistantResourceList.tsx:1-145]()

---

## Agent System

Agents provide autonomous AI entities that enable multi-step workflows, skills execution, and integrations with external resources.

- Agents manage conversation Sessions (not Topics), which hold persistent state and memory.
- Specialized agents have workspaces (scopes like `user`, `system`) managing file and execution contexts.
- Agent UI components like `AgentPage` and `AgentComposer` support features such as skill mentions, file references, and secure execution guards.
- Agents have job/task lifecycle management for complex reasoning and background workflows.

For comprehensive architectural details, see [Agent System](#4.2).

Sources: [src/renderer/pages/agents/AgentPage.tsx:48-49](), [src/renderer/components/chat/resourceList/AgentResourceList.tsx:1-100]()

---

## Chat Interface

The Chat Interface is central in delivering interactive conversations for both assistants and agents.

```mermaid
graph TD
    HomePage["HomePage"]
    AgentPage["AgentPage"]
    ChatComposer["ChatComposer"]
    AgentComposer["AgentComposer"]
    ComposerSurface["ComposerSurface"]
    Tiptap["Tiptap Editor Kernel"]

    HomePage --> ChatComposer
    AgentPage --> AgentComposer
    ChatComposer --> ComposerSurface
    AgentComposer --> ComposerSurface
    ComposerSurface --> Tiptap
```

- There are two main composer variants:
  - `ChatComposer` for standard assistant chats.
  - `AgentComposer` for agent sessions with enhanced features (skills, file mentions).
- Both extend the `ComposerSurface` component, which is a Tiptap-based rich text editor kernel supporting inline tokenization and rich content embedding.

For a detailed exploration, see [Chat Interface](#4.3).

Sources: [src/renderer/pages/home/HomePage.tsx:49-49](), [src/renderer/pages/agents/AgentPage.tsx:53-53]()

---

## Topic and Session Management

Cherry Studio separates conversation management into two analogous domains:

- **Topics** are containers for Assistant conversations. They support lifecycle operations such as create, rename, delete, and branch. Managed through `TopicService` and mutation hooks like `useTopicMutations`.
- **Sessions** are containers for Agent conversations. Sessions manage stateful interactions and support grouping by agents or projects.

Both Topics and Sessions leverage fractional ordering for display, naming services for user-friendly titles, and active context tracking for seamless UI experience.

For implementation details, see [Topic and Session Management](#4.4).

Sources: [src/renderer/pages/home/HomePage.tsx:37-37](), [src/renderer/components/home/Tabs/components/Topics.tsx:1-150](), [src/renderer/pages/agents/components/Sessions.tsx:1-140]()

---

## Message System

Messages are the atomic conversational units inside Topics or Sessions.

- Messages are persisted in SQLite managed via the Drizzle ORM schema and contain `MessageBlock` structures for segmented content such as text and code.
- The system supports message branching trees enabling complex conversation flows.
- Updates stream over IPC transport, allowing real-time UI rendering.
- Attachments routing and message export functionalities are integral features.

For full technical details, see [Message System](#4.5).

Sources: [src/renderer/pages/home/HomePage.tsx:37-37]()

---

## Knowledge Base and Memory

Cherry Studio integrates advanced context retrieval features:

- The **Knowledge Base System** handles knowledge base indexing, reranking, context injection, and retrieval augmentation generation (RAG).
- The **Memory System** manages persistent user profiles, agent memories, and global memory contexts.

These systems interact closely with assistants and agents to augment AI reasoning with external and user-specific knowledge.

For in-depth architecture, see [Knowledge Base System](#4.6) and [Memory System](#4.7).

Sources: [src/renderer/pages/home/HomePage.tsx:1-1]()

---

## Notes and Rich Text Editor

Notes offer a structured environment for writing, editing, and integrating rich context into assistant workflows.

- The `NotesEditor` is Tiptap-based, providing markdown support and specialized prompt editor fields.
- Notes can be saved directly into knowledge bases for persistent integration.

For comprehensive documentation, see [Notes and Rich Text Editor](#4.8).

Sources: [src/renderer/pages/home/HomePage.tsx:1-1]()

---

# Mapping Natural Language Features to Code Entities

## Diagram 1: Assistants and Topics (Natural Language → Code)

```mermaid
graph LR
    AssistantSystem["Assistant System"]
    TopicManagement["Topic Lifecycle & Management"]
    ChatInterface["Chat Interface"]

    AssistantSystem -->|Manages| Assistants["Assistant (API entity)"]
    Assistants -->|Owns| Topics["Topic (API entity)"]
    Topics -->|Stored with| TopicService["TopicService"]
    Topics -->|Displayed by| HomePage["HomePage (renderer page)"]
    HomePage -->|Uses| Chat["Chat (component)"]
    Chat -->|Uses| ChatComposer["ChatComposer (UI variant)"]
    ChatComposer -->|Extends| ComposerSurface["ComposerSurface (Tiptap editor)"]
```

Sources: [src/renderer/pages/home/HomePage.tsx:26-37](), [src/renderer/components/chat/resourceList/AssistantResourceList.tsx:1-145]()

## Diagram 2: Agents and Sessions (Natural Language → Code)

```mermaid
graph LR
    AgentSystem["Agent System"]
    SessionManagement["Session Lifecycle & Management"]
    AgentChatInterface["Agent Chat Interface"]

    AgentSystem -->|Manages| Agents["AgentEntity (API entity)"]
    Agents -->|Owns| Sessions["AgentSessionEntity"]
    Sessions -->|Stored with| DataApiService["DataApiService"]
    Sessions -->|Displayed by| AgentPage["AgentPage (renderer page)"]
    AgentPage -->|Uses| AgentChat["AgentChat (component)"]
    AgentChat -->|Uses| AgentComposer["AgentComposer (UI variant)"]
    AgentComposer -->|Extends| ComposerSurface["ComposerSurface (Tiptap editor)"]
```

Sources: [src/renderer/pages/agents/AgentPage.tsx:48-54](), [src/renderer/components/chat/resourceList/AgentResourceList.tsx:1-100]()

---

For comprehensive coverage and detailed implementation, please refer to the child pages:

- [Assistant System](#4.1)  
- [Agent System](#4.2)  
- [Chat Interface](#4.3)  
- [Topic and Session Management](#4.4)  
- [Message System](#4.5)  
- [Knowledge Base System](#4.6)  
- [Memory System](#4.7)  
- [Notes and Rich Text Editor](#4.8)  

Sources: [src/renderer/pages/home/HomePage.tsx:1-134](), [src/renderer/pages/agents/AgentPage.tsx:1-135](), [src/renderer/components/chat/shell/ChatAppShell.tsx:1-45](), [src/renderer/components/chat/shell/RightPaneHost.tsx:55-68]()

---

