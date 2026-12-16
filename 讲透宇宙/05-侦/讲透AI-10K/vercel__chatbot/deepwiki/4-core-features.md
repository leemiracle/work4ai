<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/chatbot · page 4 Core Features · fetched 2026-11-19 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/chat/[id]/page.tsx](app/(chat)/chat/[id]/page.tsx)
- [app/(chat)/layout.tsx](app/(chat)/layout.tsx)
- [app/(chat)/page.tsx](app/(chat)/page.tsx)
- [proxy.ts](proxy.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document provides an overview of the main user-facing features of the chatbot application. It serves as an introduction to the five primary feature areas that enable users to interact with AI models through a conversational interface.

For detailed architectural information about the chat system's server and client implementation, see [Chat System Core](#3.1). For information about database operations and data models, see [Database Layer](#3.3). For specific API endpoint documentation, see [API Reference](#5).

## Purpose and Scope

This section covers the functional capabilities available to end users of the chatbot application. The core features include:

1.  **Chat Interface** - Conversational UI with history and navigation. For details, see [Chat Interface](#4.1).
2.  **Message System** - Message rendering, voting, and multi-branch conversations. For details, see [Message System](#4.2).
3.  **Multimodal Input** - Text and file-based input with model selection and slash commands. For details, see [Multimodal Input](#4.3).
4.  **AI Tools and Function Calling** - AI-initiated actions like weather lookup and document manipulation. For details, see [AI Tools and Function Calling](#4.4).
5.  **Artifacts and Document Editing** - Real-time collaborative document editing and versioning. For details, see [Artifacts and Document Editing](#4.5).

## Feature Component Architecture

The following diagram shows how the main user-facing features map to React components and the high-level layout structure defined in the application shell.

```mermaid
graph TB
    subgraph "Layout Shell [app/(chat)/layout.tsx]"
        SidebarProvider["SidebarProvider [components/ui/sidebar]"]
        AppSidebar["AppSidebar [components/chat/app-sidebar]"]
        ActiveChatProvider["ActiveChatProvider [hooks/use-active-chat]"]
        ChatShell["ChatShell [components/chat/shell]"]
    end

    subgraph "User-Facing Features"
        ChatFeature["Chat Interface"]
        MessageFeature["Message System"]
        InputFeature["Multimodal Input"]
        ArtifactFeature["Artifacts"]
    end
    
    subgraph "Core Components"
        Messages["Messages [components/chat/messages]"]
        MultimodalInput["MultimodalInput [components/chat/multimodal-input]"]
        Artifact["Artifact [components/chat/artifact]"]
    end
    
    SidebarProvider --> AppSidebar
    SidebarProvider --> ActiveChatProvider
    ActiveChatProvider --> ChatShell
    
    ChatFeature --> ChatShell
    MessageFeature --> Messages
    InputFeature --> MultimodalInput
    ArtifactFeature --> Artifact
    
    ChatShell --> Messages
    ChatShell --> MultimodalInput
    ChatShell --> Artifact
```

**Sources:** [app/(chat)/layout.tsx:28-53](), [components/chat/shell.tsx:1-50]()

## Feature-to-Code Mapping

The table below maps each feature to its primary implementation components and the context providers that manage their state:

| Feature | Primary Components | Context / State Management |
| :--- | :--- | :--- |
| **Chat Interface** | `ChatShell`, `AppSidebar`, `ChatHeader` | `ActiveChatProvider` [hooks/use-active-chat.tsx](), `SidebarProvider` |
| **Message System** | `Messages`, `PreviewMessage`, `MessageReasoning` | `useChat` (@ai-sdk/react), `DataStreamProvider` |
| **Multimodal Input** | `MultimodalInput`, `ModelSelector` | `useState` for attachments, `saveChatModelAsCookie` |
| **AI Tools** | `Tool` (ai-elements), `Weather` | `POST /api/chat` tool registration |
| **Artifacts** | `Artifact`, `DocumentPreview`, `Toolbar` | `DataStreamProvider` [components/chat/data-stream-provider.tsx]() |

**Sources:** [app/(chat)/layout.tsx:5-9](), [app/(chat)/layout.tsx:45-47]()

## Core User Flow

The following diagram illustrates how a user interaction flows through the system, from the initial input to the execution of AI tools and artifact rendering.

```mermaid
sequenceDiagram
    participant User
    participant Input as "MultimodalInput [components/chat/multimodal-input]"
    participant Shell as "ChatShell [components/chat/shell]"
    participant Stream as "DataStreamProvider [components/chat/data-stream-provider]"
    participant API as "ChatAPI [app/api/chat/route.ts]"
    participant Artifact as "Artifact [components/chat/artifact]"
    
    User->>Input: Submit message (text/files)
    Input->>Shell: Trigger useChat append()
    Shell->>API: POST /api/chat
    
    loop Stream Processing
        API-->>Stream: textDelta / toolCall / data
        Stream-->>Shell: Update UI via useChat
        alt Artifact Tool Call
            Stream-->>Artifact: codeDelta / textDelta
            Artifact-->>User: Render real-time preview
        end
    end
    
    API-->>Shell: Finish stream & persist to DB
```

**Sources:** [app/(chat)/layout.tsx:19-23](), [app/(chat)/layout.tsx:45-48]()

## Feature Integration Points

The features are integrated through several key mechanisms:

### 1. Application Shell and Layout
The `Layout` component in `app/(chat)/layout.tsx` establishes the environment for all features. It wraps the application in a `DataStreamProvider` to handle real-time updates and an `ActiveChatProvider` to manage the state of the current conversation [app/(chat)/layout.tsx:19-47]().

### 2. Side Navigation and History
The `AppSidebar` component provides access to chat history and user settings. It is integrated into the `SidebarProvider` layout, allowing for a collapsible navigation experience that works in tandem with the main `ChatShell` [app/(chat)/layout.tsx:33-35]().

### 3. Real-time Data Streaming
The `DataStreamProvider` is critical for features like Artifacts and AI Tools. It listens for deltas (like `codeDelta` or `textDelta`) sent from the server and distributes them to the relevant UI components, enabling "live" document editing and tool execution feedback [app/(chat)/layout.tsx:19-23]().

### 4. Authentication and Access Control
Access to features is governed by the `proxy` middleware, which ensures that only authenticated users (including guest accounts) can access chat routes [proxy.ts:16-30](). This protects user history and private artifacts.

**Sources:** [app/(chat)/layout.tsx:1-53](), [proxy.ts:5-39]()

---

