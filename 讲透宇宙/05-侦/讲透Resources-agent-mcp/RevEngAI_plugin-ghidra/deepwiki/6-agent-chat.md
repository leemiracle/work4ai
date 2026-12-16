<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 6 Agent Chat · fetched 2026-11-16 -->

# Agent Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java](src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java)
- [src/test/java/ai/reveng/AgentChatWindowTest.java](src/test/java/ai/reveng/AgentChatWindowTest.java)

</details>



The Agent Chat module provides an interactive, conversational AI interface embedded directly within Ghidra. It bridges natural language queries with binary analysis contexts, allowing users to ask questions about functions, request AI-driven refactoring or renames, and execute automated tool calls against the active Ghidra program. 

The architecture follows a strict Model-View-Controller (MVC) pattern, decoupling conversation state management, network streaming services, and the Ghidra dockable UI window.

Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:44-50`](), [`src/test/java/ai/reveng/AgentChatWindowTest.java:36-81`]()

---

## High-Level Architecture

The Agent Chat subsystem is partitioned into three principal layers:
1. **Model Layer**: Immutable state containers, message types, and Server-Sent Events (SSE) stream parsers.
2. **Service Layer**: Backend communication contracts and asynchronous execution handlers.
3. **UI and Rendering Layer**: Dockable panel windows, controllers, and HTML/Markdown transcript renderers.

Title: Agent Chat MVC and Pipeline Flow
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserQuery["User Prompt / Query"]
    end

    subgraph Controller_And_UI ["UI & Controller Layer"]
        Window["AgentChatWindow"]
        Controller["ChatController"]
    end

    subgraph Service_Layer ["Service Layer"]
        Service["ChatService / ConversationsApiChatService"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ChatState["ChatState & ChatReducer"]
        GhidraProgram["Ghidra Program & Functions"]
    end

    UserQuery -->|Input text| Window
    Window -->|Dispatches actions| Controller
    Controller -->|Invokes API| Service
    Service -->|Streams events| Controller
    Controller -->|Updates| ChatState
    ChatState -->|Renders transcript| Window
    Controller -->|Applies renames/jumps| GhidraProgram
```
Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:44-84`](), [`src/test/java/ai/reveng/AgentChatWindowTest.java:36-116`]()

---

## 6.1 Chat State Model and SSE Streaming

The chat state architecture manages immutable snapshots of conversation history, active tool confirmations, and streaming token chunks received over Server-Sent Events (SSE). Incoming raw byte streams from the RevEng.AI backend are normalized into discrete event types and processed through pure reducer functions to update the active transcript state.

For details, see [Chat State Model and SSE Streaming](#6.1).

Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:3-7`]()

---

## 6.2 Chat Service Layer

The chat service layer abstracts communication with the RevEng.AI conversation endpoints. It defines a clean API contract for creating conversations, posting user messages, streaming responses, and managing tool execution approvals.

For details, see [Chat Service Layer](#6.2).

Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:9-10`]()

---

## 6.3 Chat UI and Rendering

The user interface is anchored by `AgentChatWindow`, a dockable Ghidra component adapter implementing `ChatView`. It maintains background worker threads for asynchronous communication, coordinates rendering updates through `ChatController`, and handles rich HTML/Markdown transcript rendering along with interactive link resolution.

For details, see [Chat UI and Rendering](#6.3).

Title: Agent Chat Tool Execution and Code Entity Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        AgentResponse["Agent Tool Call (rename / analysis)"]
    end

    subgraph UI_And_Controller ["UI & Controller Layer"]
        ChatWin["AgentChatWindow"]
        ConfirmBar["Confirm Bar UI"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ApplyRenames["AgentChatWindow.applyRenames"]
        GhidraListing["Ghidra Listing & Functions"]
    end

    AgentResponse -->|Triggers confirm| ConfirmBar
    ConfirmBar -->|User approves| ChatWin
    ChatWin -->|Calls static helper| ApplyRenames
    ApplyRenames -->|Updates program symbols| GhidraListing
```
Sources: [`src/main/java/ai/reveng/toolkit/ghidra/chat/ui/AgentChatWindow.java:50-84`](), [`src/test/java/ai/reveng/AgentChatWindowTest.java:118-157`]()

---

