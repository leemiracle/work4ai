<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 2 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/common.rs](frontend/src-tauri/src/audio/common.rs)
- [frontend/src-tauri/src/audio/decoder.rs](frontend/src-tauri/src/audio/decoder.rs)
- [frontend/src-tauri/src/audio/import.rs](frontend/src-tauri/src/audio/import.rs)
- [frontend/src-tauri/src/audio/mod.rs](frontend/src-tauri/src/audio/mod.rs)
- [frontend/src-tauri/src/audio/retranscription.rs](frontend/src-tauri/src/audio/retranscription.rs)
- [frontend/src/app/layout.tsx](frontend/src/app/layout.tsx)
- [frontend/src/components/ImportAudio/ImportAudioDialog.tsx](frontend/src/components/ImportAudio/ImportAudioDialog.tsx)
- [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx](frontend/src/components/MeetingDetails/RetranscribeDialog.tsx)
- [frontend/src/contexts/ConfigContext.tsx](frontend/src/contexts/ConfigContext.tsx)
- [frontend/src/contexts/RecordingPostProcessingProvider.tsx](frontend/src/contexts/RecordingPostProcessingProvider.tsx)
- [frontend/src/contexts/RecordingStateContext.tsx](frontend/src/contexts/RecordingStateContext.tsx)
- [frontend/src/contexts/TranscriptContext.tsx](frontend/src/contexts/TranscriptContext.tsx)
- [frontend/src/hooks/useRecordingStart.ts](frontend/src/hooks/useRecordingStart.ts)
- [frontend/src/services/configService.ts](frontend/src/services/configService.ts)
- [frontend/src/services/recordingService.ts](frontend/src/services/recordingService.ts)
- [frontend/src/services/storageService.ts](frontend/src/services/storageService.ts)
- [frontend/src/services/transcriptService.ts](frontend/src/services/transcriptService.ts)
- [frontend/src/types/betaFeatures.ts](frontend/src/types/betaFeatures.ts)

</details>



This page describes the Next.js/React frontend that ships as part of the Meetily Tauri desktop application. It covers the page routing structure, the React context-provider stack, how Tauri IPC connects the UI to the Rust backend, and the major UI sections visible to the user.

For details about the Rust backend that the frontend calls into, see the Audio Recording System (page [Audio Recording System](#3)), Transcription Engines (page [Transcription Engines](#4)), AI Summary System (page [AI Summary System](#5)), and Data Layer (page [Data Layer](#6)).

---

## Technology Stack

The frontend lives in the `frontend/` directory. It is a **Next.js 14** application (static export mode) embedded inside a **Tauri 2** shell. The Tauri CLI compiles the Next.js output and bundles it with the Rust backend into a native desktop application.

| Concern | Library |
|---|---|
| Framework | Next.js 14, React 18 |
| Styling | Tailwind CSS, Radix UI primitives |
| Rich text editor | BlockNote 0.36 |
| Animations | Framer Motion |
| Toast notifications | Sonner |
| List virtualization | TanStack Virtual |
| Form validation | React Hook Form + Zod |
| Tauri JS API | `@tauri-apps/api` v2 |

Key scripts defined in `package.json`:

| Script | Purpose |
|---|---|
| `pnpm dev` | Start Next.js dev server on port 3118 |
| `pnpm tauri:dev` | Auto-detect GPU and launch Tauri dev mode |
| `pnpm tauri:build` | Auto-detect GPU and produce a signed bundle |

Sources: [frontend/package.json:1-103]()

---

## Application Shell

`RootLayout` in [frontend/src/app/layout.tsx:66-70]() is the entry point for the entire UI. On mount, it calls the `get_onboarding_status` Tauri command [frontend/src/app/layout.tsx:81-82](). If onboarding has not been completed, it renders `OnboardingFlow` [frontend/src/app/layout.tsx:88-97](); otherwise, it renders the main application shell consisting of `Sidebar` + `MainContent`.

**Application shell initialization diagram**

```mermaid
flowchart TD
    RootLayout["RootLayout (layout.tsx)"]
    invoke1["invoke('get_onboarding_status')"]
    RootLayout --> invoke1
    invoke1 -->|"completed = false"| OnboardingFlow["OnboardingFlow"]
    invoke1 -->|"completed = true"| MainApp["Sidebar + MainContent"]
    MainApp --> Pages["Next.js pages\n/ | /meeting-details | /settings"]
    
    subgraph "Global Features"
        DragDrop["tauri://drag-drop listener"]
        TrayListener["request-recording-toggle listener"]
    end
    
    MainApp --- GlobalFeatures
```

Sources: [frontend/src/app/layout.tsx:79-128](), [frontend/src/app/layout.tsx:160-200]()

---

## Context Provider Stack

`RootLayout` wraps the entire tree in a fixed nesting order of React context providers. Components anywhere in the tree consume these contexts via their custom hooks.

**Provider nesting order (outermost → innermost)**

```mermaid
graph TD
    AP["AnalyticsProvider"]
    RSP["RecordingStateProvider"]
    TP["TranscriptProvider"]
    CP["ConfigProvider"]
    ODP["OllamaDownloadProvider"]
    OP["OnboardingProvider"]
    UCP["UpdateCheckProvider"]
    SP["SidebarProvider"]
    TTP["TooltipProvider"]
    RPPP["RecordingPostProcessingProvider"]
    DPTP["DownloadProgressToastProvider"]
    IDP["ImportDialogProvider"]

    AP --> RSP --> TP --> CP --> ODP --> OP --> UCP --> SP --> TTP --> RPPP --> DPTP --> IDP
```

| Provider | Consumed via hook | Primary state |
|---|---|---|
| `RecordingStateProvider` | `useRecordingState()` | `isRecording`, `isPaused`, `status` |
| `ConfigProvider` | `useConfig()` | `transcriptModelConfig`, `selectedDevices`, `betaFeatures` |
| `ImportDialogProvider` | `useImportDialog()` | Controls visibility of `ImportAudioDialog` |
| `SidebarProvider` | `useSidebar()` | `meetings[]`, `searchResults`, collapse state |
| `RecordingPostProcessingProvider` | internal | post-stop processing orchestration |

For details, see [Application Shell and Onboarding](#2.1).

Sources: [frontend/src/app/layout.tsx:15-26](), [frontend/src/contexts/ConfigContext.tsx:99-178](), [frontend/src/contexts/TranscriptContext.tsx:27-40]()

---

## Page Routing

Next.js file-system routing maps URL paths to page components under `frontend/src/app/`.

**Page component to route mapping**

```mermaid
graph LR
    Root["/  →  page.tsx\nHome"] -->|"recording active"| HC["RecordingControls\nTranscriptPanel\nTranscriptRecovery"]
    MD["/meeting-details  →  page\nMeeting Details"] --> MDP["TranscriptPanel (VirtualizedTranscriptView)\nSummaryPanel (BlockNote)\nRetranscribeDialog"]
    ST["/settings  →  page\nSettings"] --> STP["TranscriptSettings\nModelSettingsModal\nRecordingSettings\nPreferenceSettings"]
```

The sidebar's `renderItem` function constructs these routes dynamically.
- `/` — home / new recording. For details, see [Home Page and Recording UI](#2.2).
- `/meeting-details?id=<uuid>` — existing meeting. For details, see [Meeting Details Page](#2.4).
- `/settings` — application settings. For details, see [Settings Page](#2.5).

Sources: [frontend/src/components/Sidebar/index.tsx:5-6]()

---

## Tauri IPC Bridge

The frontend communicates with the Rust backend through two Tauri primitives:

- **`invoke(command, args?)`** — calls a `#[tauri::command]` function and returns a `Promise`.
- **`listen(event, handler)`** — subscribes to events emitted by Rust via `app_handle.emit(...)`.

### Key `invoke` calls

| JS call site | Tauri command | Purpose |
|---|---|---|
| `ConfigService` | `api_get_model_config` | Load saved LLM provider config |
| `RetranscribeDialog` | `start_retranscription_command` | Reprocess meeting audio with new settings |
| `useImportAudio` | `validate_audio_file` | Check file size/format before import |
| `layout.tsx` | `get_onboarding_status` | First-launch check |
| `Analytics` | `track_event` | PostHog analytics |

Sources: [frontend/src/services/configService.ts:61-63](), [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx:217-223](), [frontend/src/app/layout.tsx:81-82]()

### Key Tauri events received by the frontend

| Event name | Producer (Rust side) | Consumer (JS side) |
|---|---|---|
| `retranscription-progress` | `retranscription.rs` | `RetranscribeDialog` |
| `retranscription-complete` | `retranscription.rs` | `RetranscribeDialog` |
| `import-progress` | `import.rs` | `useImportAudio` hook |
| `request-recording-toggle` | System tray menu | `layout.tsx` |

Sources: [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx:130-188](), [frontend/src-tauri/src/audio/import.rs:73-79](), [frontend/src/app/layout.tsx:111-123]()

---

## Major UI Sections

### Home Page and Recording
The primary recording interface. Includes `RecordingControls` and live `TranscriptView`. Supports `TranscriptRecovery` for interrupted sessions.
For details, see [Home Page and Recording UI](#2.2).

### Sidebar and Navigation
Manages the meeting list, full-text search across transcripts, and global navigation.
For details, see [Sidebar and Meeting Navigation](#2.3).

### Meeting Details
View for past meetings. Features a virtualized transcript list and an AI-generated summary in a BlockNote editor.
For details, see [Meeting Details Page](#2.4).

### Audio Import and Retranscription
A beta feature [frontend/src/types/betaFeatures.ts:24]() allowing users to import external audio files (`.mp4`, `.m4a`, `.wav`, etc.) or re-process existing recordings with different transcription models.
- **`ImportAudioDialog`**: Handles file selection, validation, and metadata extraction [frontend/src/components/ImportAudio/ImportAudioDialog.tsx:67-72]().
- **`RetranscribeDialog`**: Allows re-running transcription on an existing meeting folder [frontend/src/components/MeetingDetails/RetranscribeDialog.tsx:54-60]().

Sources: [frontend/src-tauri/src/audio/import.rs:1-120](), [frontend/src-tauri/src/audio/retranscription.rs:1-137](), [frontend/src/components/ImportAudio/ImportAudioDialog.tsx:187-197]()

### Settings
Centralized configuration for transcription engines (Whisper/Parakeet), LLM providers (OpenAI/Ollama/Anthropic), and audio devices.
For details, see [Settings Page](#2.5).

---

## Analytics and Privacy

Meetily uses anonymous usage analytics via PostHog.
- **`AnalyticsProvider`**: Initializes the analytics session.
- **`AnalyticsConsentSwitch`**: Allows users to opt-in or out of data collection.
- **Data Policy**: No personal content (transcripts, audio, or notes) is ever collected; only anonymous usage patterns are tracked to improve the app.

Sources: [frontend/src/contexts/ConfigContext.tsx:8-9](), [frontend/src/app/layout.tsx:8]()

---

