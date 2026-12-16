<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 6 User Interface · fetched 2026-11-25 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ControlPanel.tsx](src/components/ControlPanel.tsx)
- [src/components/chat/ChatInput.tsx](src/components/chat/ChatInput.tsx)
- [src/components/chat/ChatMessage.tsx](src/components/chat/ChatMessage.tsx)
- [src/components/chat/ChatView.tsx](src/components/chat/ChatView.tsx)
- [src/components/chat/ConversationList.tsx](src/components/chat/ConversationList.tsx)
- [src/components/chat/types.ts](src/components/chat/types.ts)
- [src/index.css](src/index.css)

</details>



This document covers OpenWhispr's React-based user interface layer running in the Electron renderer process. It details the primary UI windows, component structure, state management patterns, and interaction with the main process via IPC.

## UI Architecture Overview

OpenWhispr implements a multi-window interface using React components that communicate with the Electron main process through the `window.electronAPI` bridge. The UI consists of several key areas:

1.  **Dictation Panel** (`App.jsx`) — A minimal, floating overlay with a microphone button.
2.  **Control Panel** (`ControlPanel.tsx`) — A full history management and workspace window.
3.  **Notes Workspace** (`PersonalNotesView.tsx`) — An integrated environment for AI-powered note-taking.
4.  **Chat Interface** (`ChatView.tsx`) — A conversation-based agent interaction window.
5.  **Settings Page** (`SettingsPage.tsx`) — A comprehensive multi-section configuration interface.

### System Integration Diagram
The following diagram bridges the high-level UI components to their underlying React hooks and service entities.

```mermaid
graph TB
    subgraph "Renderer Process"
        Main["main.jsx<br/>React Root"]
        
        subgraph "Primary Windows"
            AppJSX["App.jsx<br/>Dictation Panel"]
            ControlPanel["ControlPanel.tsx<br/>History & Workspace"]
        end
        
        subgraph "Workspace Views"
            NotesView["PersonalNotesView.tsx<br/>Notes & Folders"]
            ChatView["ChatView.tsx<br/>Agent Interface"]
            HistoryView["HistoryView.tsx<br/>Transcription Log"]
        end
        
        subgraph "Settings & Onboarding"
            SettingsPage["SettingsPage.tsx<br/>Configuration UI"]
            OnboardingFlow["OnboardingFlow.tsx<br/>First-run Setup"]
        end
    end
    
    subgraph "State Management (Zustand)"
        useSettingsStore["useSettingsStore<br/>Global Config"]
        useTranscriptionStore["useTranscriptionStore<br/>Local DB Cache"]
    end
    
    subgraph "Core Hooks & Helpers"
        useAudioRecording["useAudioRecording<br/>Recording FSM"]
        AudioManager["AudioManager.js<br/>Audio Pipeline"]
        useChatPersistence["useChatPersistence<br/>Conversation DB"]
        useChatStreaming["useChatStreaming<br/>AI Stream Management"]
    end
    
    Main --> AppJSX
    Main --> ControlPanel
    ControlPanel --> NotesView
    ControlPanel --> ChatView
    ControlPanel --> HistoryView
    ControlPanel --> SettingsPage
    
    AppJSX --> useAudioRecording
    useAudioRecording --> AudioManager
    ChatView --> useChatPersistence
    ChatView --> useChatStreaming
    SettingsPage --> useSettingsStore
```

**Sources:**
- [src/App.jsx:80-210]()
- [src/components/chat/ChatView.tsx:30-183]()
- [src/hooks/useAudioRecording.js:10-190]()
- [src/helpers/audioManager.js:114-162]()

## Child Pages

For detailed documentation on specific UI areas, see the following pages:

*   **[Dictation Panel and Floating UI](#6.1)** — Covers the floating microphone button states, `VoiceWaveIndicator` animations, and window interactivity logic in `App.jsx`.
*   **[Control Panel and Transcription History](#6.2)** — Details the `ControlPanel.tsx` layout, the `HistoryView` for managing past transcriptions, and usage limit notifications.
*   **[Settings Pages and Configuration UI](#6.3)** — Explains the structure of `SettingsPage.tsx`, including sections for Transcription, AI Models, and Developer settings.
*   **[Onboarding Flow](#6.4)** — Documents the `OnboardingFlow.tsx` multi-step wizard for new users, covering permissions and model setup.
*   **[Model Selection UI](#6.5)** — Describes components like `TranscriptionModelPicker` and `ReasoningModelSelector` used for selecting local vs cloud providers.
*   **[React Hooks and State Management](#6.6)** — Deep dive into custom hooks like `useAudioRecording` and Zustand stores like `useSettingsStore`.
*   **[Notes Workspace](#6.7)** — Documents the `PersonalNotesView`, folder management, and the `NoteEditor` with AI-powered custom actions.
*   **[Chat Interface](#6.8)** — Detailed view of `ChatView.tsx`, `ChatInput.tsx`, and the tool-calling UI for agent interactions.

## Core UI Components

### Dictation Panel (App.jsx)
The Dictation Panel is a frameless overlay that provides immediate feedback during voice capture. It uses the `useAudioRecording` hook to manage the state machine between `idle`, `recording`, and `processing`. It also handles "click-through" logic via `setWindowInteractivity` to ensure the overlay doesn't block background apps when inactive.

**Sources:**
- [src/App.jsx:80-105]()
- [src/App.jsx:167-173]()
- [src/hooks/useAudioRecording.js:88-97]()

### Chat Interface
The Chat Interface (`ChatView.tsx`) provides a robust environment for interacting with AI agents. It integrates tool execution feedback (e.g., `create_note`, `update_note`) directly into the message stream via `ToolCallStep`. The `ConversationList` component manages the display of historical chat sessions, supporting virtualization for performance.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ChatInput` | Handles text input, recording status, and stream cancellation. | [src/components/chat/ChatInput.tsx:56-64]() |
| `ChatMessage` | Renders user/assistant messages and tool execution steps. | [src/components/chat/ChatMessage.tsx:170-174]() |
| `ToolCallStep` | Visualizes the status of active tools (e.g., `create_note`, `web_search`). | [src/components/chat/ChatMessage.tsx:27-127]() |
| `ConversationList` | Manages historical chat sessions with virtualization. | [src/components/chat/ConversationList.tsx:61-68]() |

**Sources:**
- [src/components/chat/ChatView.tsx:30-183]()
- [src/components/chat/ChatMessage.tsx:27-127]()
- [src/components/chat/ChatInput.tsx:72-77]()
- [src/components/chat/ConversationList.tsx:128-133]()

## Theme and Styling
The UI uses Tailwind CSS v4 with a custom theme defined in `index.css`. It features a "Charcoal" dark mode hierarchy and a "Parchment" light mode.

### Styling Entity Map
The following diagram maps the CSS variables and theme configurations to the UI rendering stack.

```mermaid
graph LR
    subgraph "Design Tokens (index.css)"
        Colors["Colors<br/>--color-primary<br/>--color-surface-0 to 3"]
        Radius["Radius<br/>--radius-sm to xl"]
        Shadows["Shadows<br/>--shadow-metallic-dark<br/>--shadow-elevated"]
    end
    
    subgraph "UI Framework"
        Tailwind["Tailwind CSS v4"]
        Lucide["Lucide React Icons"]
    end
    
    subgraph "React Components"
        VoiceWave["LiveWaveform<br/>ChatInput.tsx"]
        ProcessingInd["ProcessingIndicator<br/>ChatInput.tsx"]
    end
    
    Colors --> Tailwind
    Radius --> Tailwind
    Shadows --> Tailwind
    Tailwind --> VoiceWave
    Tailwind --> ProcessingInd
```

**Sources:**
- [src/index.css:5-136]()
- [src/components/chat/ChatInput.tsx:152-156]()
- [src/components/chat/ChatInput.tsx:36-53]()

## State Management Patterns

The UI utilizes a hybrid state management approach:

*   **Zustand**: Used for global application settings (`useSettingsStore`) and transcription history caching.
*   **Custom Hooks**: Domain-specific logic like audio recording (`useAudioRecording`) or chat persistence (`useChatPersistence`).
*   **IPC Bridge**: `window.electronAPI` is used to sync renderer state with the main process (e.g., saving API keys via `getOpenAIKey` or `getCleanupCustomKey`).

**Sources:**
- [src/hooks/useAudioRecording.js:85-190]()
- [src/services/ReasoningService.ts:64-110]()
- [src/stores/settingsStore.ts:13-13]() (referenced by [src/helpers/audioManager.js:13-13]())

---

