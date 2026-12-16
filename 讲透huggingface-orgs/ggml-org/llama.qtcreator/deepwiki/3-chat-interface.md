<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 3 Chat Interface · fetched 2026-11-18 -->

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachateditor.cpp](llamachateditor.cpp)
- [llamachatmanager.cpp](llamachatmanager.cpp)
- [llamachatmanager.h](llamachatmanager.h)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)

</details>



The Chat Interface provides a full-featured LLM interaction environment within Qt Creator. It allows users to engage in multi-modal conversations with an LLM, utilizing a tree-based branching message structure. The interface is split between a central editor for active conversations, a sidebar for management, and a backend manager that orchestrates communication with the `llama.cpp` server.

## System Overview

The chat system is built on four primary components that manage the lifecycle of a conversation from persistence to UI rendering.

| Component | Responsibility |
| :--- | :--- |
| **ChatManager** | A singleton that handles network requests, SSE streaming, and tool execution. |
| **ChatEditor** | A custom Qt Creator editor type (`LLAMACPP_VIEWER_ID`) that hosts the chat UI. |
| **ChatInput** | A specialized widget for text composition and multi-modal file attachments. |
| **ConversationsView** | A sidebar navigation widget for managing and filtering saved conversations. |

### Component Interaction

The following diagram illustrates how user input flows through the UI components into the backend manager and out to the `llama.cpp` server.

**Data Flow: User Input to Server Response**
```mermaid
graph TD
    subgraph "UI Space (Qt Widgets)"
        Input["ChatInput (Widget)"]
        Editor["ChatEditor (IEditor)"]
        MsgWidget["ChatMessage (Widget)"]
    end

    subgraph "Orchestration Space"
        Manager["ChatManager (Singleton)"]
        Storage["Storage (SQLite)"]
    end

    subgraph "External"
        Server["llama.cpp Server"]
    end

    Input -- "sendRequested()" --> Editor
    Editor -- "sendMessage()" --> Manager
    Manager -- "appendMessage()" --> Storage
    Manager -- "HTTP POST /chat/completions" --> Server
    Server -- "SSE Stream (Chunks)" --> Manager
    Manager -- "pendingMessageChanged()" --> Editor
    Editor -- "updateText()" --> MsgWidget
```
Sources: [llamachateditor.cpp:170-171](), [llamachatmanager.cpp:177-181](), [llamachatmanager.cpp:253-260]()

---

## ChatManager — Backend Orchestration

The `ChatManager` class acts as the central hub for all LLM operations. It manages the `QNetworkAccessManager` used for Server-Sent Events (SSE) streaming and tracks the state of active generations via `m_pendingMessages` and `m_abortControllers`.

Key features include:
- **Conversation Lifecycle**: Creating, renaming, and deleting conversations via `m_storage` [llamachatmanager.cpp:555-580]().
- **Streaming**: Handling partial JSON chunks from the server and updating the UI in real-time [llamachatmanager.cpp:322-350]().
- **Tool Pipeline**: Detecting tool calls in the LLM output and executing local code or filesystem operations [llamachatmanager.cpp:450-480]().
- **Server Sync**: Periodically fetching `/props` to determine server capabilities like vision or audio support [llamachatmanager.cpp:132-157]().

For details, see [ChatManager — Backend Orchestration](#3.1).

---

## Chat Editor and Message Widgets

The `ChatEditor` is a specialized implementation of `Core::IEditor` [llamachateditor.cpp:45-48](). Unlike standard text editors, it uses a `QScrollArea` to contain a vertical layout of `ChatMessage` widgets.

- **Branching**: Supports conversation branching. When a user edits an old message, a new branch is created, and the `leafNodeId` is updated [llamachateditor.cpp:345-360]().
- **Message Roles**: Renders different styles for `user`, `assistant`, and `tool` messages.
- **Threading**: Provides navigation controls to switch between sibling messages in a branch.
- **Search**: Includes a `SearchToolbar` for finding text within the conversation history [llamachateditor.cpp:92-114]().

For details, see [Chat Editor and Message Widgets](#3.2).

---

## Chat Input Widget

The `ChatInput` widget is the primary entry point for user interaction. It handles complex input scenarios beyond simple text:

- **Multi-modal Support**: Users can attach images, audio files, or text snippets. Images are encoded as Base64 URLs for the LLM [llamachatmanager.cpp:515-530]().
- **Project Integration**: Supports dragging and dropping files from the Qt Creator project tree directly into the chat [llamachateditor.cpp:172]().
- **State Management**: A state machine manages the "Send" vs "Stop" button behavior based on whether the `ChatManager` is currently generating [llamachatmanager.h:28]().

For details, see [Chat Input Widget](#3.3).

---

## Conversations View and Storage

The `ConversationsView` is integrated into the Qt Creator sidebar (Navigation Pane). It provides a high-level overview of all stored chats.

**Entity Mapping: Storage to UI**
```mermaid
classDiagram
    class Storage {
        <<Singleton>>
        +getMessages(convId)
        +getOneConversation(convId)
        +saveMessage(Message)
    }
    class ConversationsModel {
        <<QAbstractTableModel>>
        +m_conversations: QList~Conversation~
        +data(index, role)
    }
    class ConversationsView {
        <<QWidget>>
        +m_conversationsView: NavigationTreeView
        +newConversation()
    }
    ConversationsView --> ConversationsModel : uses
    ConversationsModel --> Storage : fetches from
```
Sources: [llamaconversationsview.cpp:103-110](), [llamaconversationsmodel.h:15-25](), [llamastorage.h:18-30]()

- **Persistence**: Uses a SQLite backend via the `Storage` class to persist `Conversation` and `Message` entities [llamachatmanager.cpp:100]().
- **Filtering**: A `ConversationsFilterModel` allows users to search through conversation titles [llamaconversationsview.cpp:37-57]().
- **Management**: Context menus provide actions for renaming, deleting, or exporting a conversation as Markdown [llamaconversationsview.cpp:73-80]().

For details, see [Conversations View and Storage](#3.4).

---

