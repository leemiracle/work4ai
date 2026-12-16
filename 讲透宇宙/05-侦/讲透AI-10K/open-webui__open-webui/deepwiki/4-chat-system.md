<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 4 Chat System · fetched 2026-11-19 -->

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/chat/Chat.svelte](src/lib/components/chat/Chat.svelte)
- [src/lib/components/chat/ChatPlaceholder.svelte](src/lib/components/chat/ChatPlaceholder.svelte)
- [src/lib/components/chat/MessageInput.svelte](src/lib/components/chat/MessageInput.svelte)
- [src/lib/components/chat/Placeholder.svelte](src/lib/components/chat/Placeholder.svelte)
- [src/lib/components/chat/Suggestions.svelte](src/lib/components/chat/Suggestions.svelte)

</details>



## Purpose and Scope

The Chat System is the core feature of Open WebUI, facilitating user interactions with AI models through conversational interfaces. It manages message input, conversation history, multi-model responses, file attachments, real-time streaming, and advanced features like variable substitution and voice modes.

This page provides a high-level overview of the chat system's architecture, core components, and data model. For detailed technical and implementation specifics, refer to the linked child pages.

Sources: [src/lib/components/chat/Chat.svelte:1-50]()

---

## Architecture Overview

The chat system is structured as a Svelte-based component hierarchy with `Chat.svelte` serving as the main orchestrator [src/lib/components/chat/Chat.svelte:1-50](). It connects user interface elements, backend APIs, and real-time event handling to deliver responsive and feature-rich conversation experiences.

The main `Chat.svelte` orchestrates several key sub-components:

- **MessageInput.svelte**: Captures user text, files, commands, and controls [src/lib/components/chat/MessageInput.svelte:1-50]().
- **Messages.svelte**: Displays message history in a tree-structured view supporting branching.
- **Placeholder.svelte**: Displays initial model greetings and suggested prompt chips [src/lib/components/chat/Placeholder.svelte:1-50]().

Diagram: Chat System Component Hierarchy
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Chat["Chat Orchestration"]
        MessageInput["Message Input & Attachments"]
        Placeholder["Placeholder and Suggestions"]
    end

    subgraph "CodeEntitySpace"
        Code_Chat["Chat.svelte"]
        Code_Input["MessageInput.svelte"]
        Code_Placeholder["Placeholder.svelte"]
    end

    Chat --> Code_Chat
    MessageInput --> Code_Input
    Placeholder --> Code_Placeholder
```
Sources: [src/lib/components/chat/Chat.svelte:1-135](), [src/lib/components/chat/MessageInput.svelte:1-50](), [src/lib/components/chat/Placeholder.svelte:1-50]()

---

## Core Components and Responsibilities

### Chat Component Architecture

`Chat.svelte` serves as the primary conversation orchestrator [src/lib/components/chat/Chat.svelte:1-50](). It coordinates the lifecycle of a chat session, model selection, error handling, and real-time data flow. For deep technical details, see [Chat Component Architecture](#4.1).

Sources: [src/lib/components/chat/Chat.svelte:1-150]()

### Message Input System

`MessageInput.svelte` handles rich text composition, command suggestions, variable prompts, and file uploads [src/lib/components/chat/MessageInput.svelte:1-100](). For details on attachments, commands, and input menus, see [Message Input System](#4.2).

Sources: [src/lib/components/chat/MessageInput.svelte:1-100]()

### Message History Tree

The conversation history is structured as a directed tree where each message points to a parent and can have multiple children to support branching and parallel model responses. For details, see [Message History Tree](#4.3).

Sources: [src/lib/components/chat/Chat.svelte:1-100]()

### File Upload and Processing

Manages local file attachments, previews, content extraction via API helpers, and terminal file browser integration [src/lib/components/chat/Chat.svelte:110-130](). For details, see [File Upload and Processing](#4.4).

Sources: [src/lib/components/chat/Chat.svelte:110-130]()

### WebSocket Event Handling

Handles real-time streaming tokens, status indicators, and tool executions via Socket.IO bindings [src/lib/components/chat/Chat.svelte:30-40](). For details, see [WebSocket Event Handling](#4.5).

Sources: [src/lib/components/chat/Chat.svelte:30-40]()

### Variable Substitution and Chat Variables

Processes template variables like `{{char}}`, `{{user}}`, and file/video insertion tokens via utility functions. For details, see [Variable Substitution and Chat Variables](#4.6).

Sources: [src/lib/components/chat/Chat.svelte:65-80]()

### Voice and Call Mode

Supports audio recording, Speech-to-Text (STT), Text-to-Speech (TTS), and real-time audio bridge features [src/lib/components/chat/Chat.svelte:75-85](). For details, see [Voice and Call Mode](#4.7).

Sources: [src/lib/components/chat/Chat.svelte:75-85]()

---

## Natural Language to Code Entity Mapping

Diagram: Natural Language to Code Mapping for Chat Modules
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS_Chat["Chat Orchestrator"]
        NLS_Input["Input and Commands"]
        NLS_Placeholder["Placeholder and Suggestions"]
    end

    subgraph "CodeEntitySpace"
        Code_Chat["Chat.svelte"]
        Code_Input["MessageInput.svelte"]
        Code_Placeholder["Placeholder.svelte"]
    end

    NLS_Chat --> Code_Chat
    NLS_Input --> Code_Input
    NLS_Placeholder --> Code_Placeholder
```
Sources: [src/lib/components/chat/Chat.svelte:1-135](), [src/lib/components/chat/MessageInput.svelte:1-50](), [src/lib/components/chat/Placeholder.svelte:1-50]()

---

## Summary of Child Pages

- **4.1 Chat Component Architecture** — [Chat Component Architecture](#4.1) orchestration, controls, navbar, placeholder.
- **4.2 Message Input System** — [Message Input System](#4.2): attachments, commands, input menus, rich text.
- **4.3 Message History Tree** — [Message History Tree](#4.3) supporting branching and multi-model responses.
- **4.4 File Upload and Processing** — [File Upload and Processing](#4.4): previews, content extraction, terminal browser.
- **4.5 WebSocket Event Handling** — [WebSocket Event Handling](#4.5): streaming, status, tool executions.
- **4.6 Variable Substitution and Chat Variables** — [Variable Substitution and Chat Variables](#4.6): template and chat variables.
- **4.7 Voice and Call Mode** — [Voice and Call Mode](#4.7): recording, STT, CallOverlay, TTS engines.

Sources: [src/lib/components/chat/Chat.svelte:1-50]()

---

