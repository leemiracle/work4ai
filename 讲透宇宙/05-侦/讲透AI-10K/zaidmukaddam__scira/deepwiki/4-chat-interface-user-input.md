<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 4 Chat Interface & User Input · fetched 2026-11-19 -->

# Chat Interface & User Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-interface.tsx](components/chat-interface.tsx)
- [components/ui/form-component.tsx](components/ui/form-component.tsx)

</details>



## Purpose and Scope

This document covers the frontend chat interface system that handles user interactions with Scira. It focuses on the `ChatInterface` component as the central orchestrator, the `FormComponent` for user input handling, and the model/group selection UI components. This page documents how user input flows through the system, from text entry and file attachments to voice recording and AI model selection.

For details on child components, see:
- [ChatInterface Component](#4.1) — Main container and state management.
- [Form Component & Input Handling](#4.2) — Input fields, file uploads, and voice.
- [Model Selection & Group Modes](#4.3) — Model switching and search mode configuration.
- [Voice Mode](#4.4) — Real-time voice agent interface.

## Component Hierarchy Overview

The chat interface system follows a hierarchical structure with `ChatInterface` as the central orchestrator that coordinates user input handling, state management, and AI interactions.

```mermaid
graph TD
    ChatInterface["ChatInterface<br/>components/chat-interface.tsx"]
    FormComponent["FormComponent<br/>components/ui/form-component.tsx"]
    ModelSwitcher["ModelSwitcher"]
    GroupModeToggle["GroupModeToggle"]
    ConnectorSelector["ConnectorSelector"]
    
    subgraph "Input Components"
        TextInput["Textarea Input"]
        AttachmentHandler["File Attachment System"]
        VoiceInput["Voice Recording"]
        PromptEnhancer["Prompt Enhancement"]
    end
    
    subgraph "Selection Components"
        ModelSwitcher
        GroupModeToggle
        ConnectorSelector
    end
    
    subgraph "State Management"
        chatReducer["chatReducer<br/>components/chat-state.ts"]
        useChat["useChat<br/>@ai-sdk/react"]
        useLocalStorage["useLocalStorage"]
    end
    
    ChatInterface --> FormComponent
    ChatInterface --> chatReducer
    ChatInterface --> useChat
    ChatInterface --> useLocalStorage
    
    FormComponent --> TextInput
    FormComponent --> AttachmentHandler
    FormComponent --> VoiceInput
    FormComponent --> PromptEnhancer
    
    FormComponent --> ModelSwitcher
    FormComponent --> GroupModeToggle
    FormComponent --> ConnectorSelector
```

**Sources:** [components/chat-interface.tsx:105-112](), [components/ui/form-component.tsx:2-72]()

## ChatInterface Component Architecture

The `ChatInterface` component in [components/chat-interface.tsx:105-940]() serves as the orchestrator for the entire chat experience. It manages state, coordinates child components, and handles the interaction flow between user input and AI responses.

### Core Responsibilities

| Responsibility | Implementation | Code Reference |
|---|---|---|
| **State Orchestration** | Uses `chatReducer` for UI state, `useLocalStorage` for preferences | [components/chat-interface.tsx:81-81](), [components/chat-interface.tsx:120-120]() |
| **AI Integration** | Configures `useChat` hook with custom transport and stream provider | [components/chat-interface.tsx:293-379](), [components/chat-interface.tsx:82-82]() |
| **User Context** | Manages authentication, subscription via `useUser` | [components/chat-interface.tsx:69-69]() |
| **Input Coordination** | Passes state and handlers to `FormComponent` | [components/chat-interface.tsx:837-871]() |
| **Scroll Management** | Auto-scrolls during streaming with `useOptimizedScroll` | [components/chat-interface.tsx:70-70]() |

### State Management Pattern

The component uses a multi-layered state management approach to avoid closure issues and maintain proper reactivity. It maintains refs ([components/chat-interface.tsx:280-291]()) that are updated on every render to ensure the `useChat` transport always has current values (model, group, connectors), avoiding stale closure issues in async request preparation.

For details, see [ChatInterface Component](#4.1).

**Sources:** [components/chat-interface.tsx:81-83](), [components/chat-interface.tsx:280-291](), [components/chat-interface.tsx:167-185]()

## Form Component & Input Handling

The `FormComponent` in [components/ui/form-component.tsx:2012-2485]() handles all user input including text, file attachments, voice recording, and prompt enhancement. It integrates multiple input subsystems into a unified interface.

### Input Subsystems

- **Text Input:** Uses a controlled `Textarea` with auto-resize and character limits ([components/ui/form-component.tsx:2215-2236]()).
- **File Attachments:** Supports images and PDFs with validation for type, size (5MB), and count (4 max) ([components/ui/form-component.tsx:2307-2401]()).
- **Voice Input:** Uses the browser `MediaRecorder` API to capture audio and convert it to a file attachment ([components/ui/form-component.tsx:2443-2472]()).
- **Prompt Enhancement:** A Pro feature that uses the `enhancePrompt` server action to improve user queries ([components/ui/form-component.tsx:2418-2439]()).

For details, see [Form Component & Input Handling](#4.2).

**Sources:** [components/ui/form-component.tsx:1305-1307](), [components/ui/form-component.tsx:2418-2472]()

## Model Selection & Group Modes

The interface allows users to fine-tune their experience through model and group selection.

### Selection Components

- **ModelSwitcher:** Provides access to over 180 models from various providers. It includes fuzzy search scoring and capability filtering (e.g., Vision, PDF support) ([components/ui/form-component.tsx:74-1272]()).
- **GroupModeToggle:** Manages the search group selection (Web, Academic, YouTube, etc.) and the "Extreme" mode toggle ([components/ui/form-component.tsx:1685-2008]()).
- **ConnectorSelector:** For Pro users, manages document connectors like Google Drive and Notion ([components/ui/form-component.tsx:1538-1681]()).

For details, see [Model Selection & Group Modes](#4.3).

**Sources:** [components/ui/form-component.tsx:160-198](), [components/ui/form-component.tsx:1854-2006]()

## Voice Mode

Scira includes a specialized `/voice` route for real-time audio interactions.

```mermaid
sequenceDiagram
    participant User
    participant VoicePage["/voice Page"]
    participant useVoiceClient["useVoiceClient Hook"]
    participant Grok["Grok Real-time API"]
    
    User->>VoicePage: "Click Voice Mode"
    VoicePage->>useVoiceClient: "Initialize with Voice Selection"
    useVoiceClient->>Grok: "Establish WebSocket Connection"
    User->>VoicePage: "Speak"
    VoicePage->>useVoiceClient: "Stream Audio Chunks"
    useVoiceClient->>Grok: "Send Audio Data"
    Grok-->>useVoiceClient: "Stream AI Voice + Transcript"
    useVoiceClient-->>VoicePage: "Render Transcript & Play Audio"
```

The system supports multiple voices (Ara, Rex, Sal, Eve, Leo) and uses WebSocket streaming for low-latency conversations.

For details, see [Voice Mode](#4.4).

**Sources:** [components/ui/form-component.tsx:2443-2472](), [components/ui/audio-lines.tsx:1-50]()

---

