<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/chat-area.tsx](components/chat/chat-area.tsx)
- [components/chat/lecture-notes-view.tsx](components/chat/lecture-notes-view.tsx)
- [components/chat/use-chat-sessions.ts](components/chat/use-chat-sessions.ts)
- [components/roundtable/index.tsx](components/roundtable/index.tsx)
- [components/roundtable/presentation-speech-overlay.tsx](components/roundtable/presentation-speech-overlay.tsx)
- [components/settings/agent-settings.tsx](components/settings/agent-settings.tsx)
- [components/stage.tsx](components/stage.tsx)
- [lib/buffer/stream-buffer.ts](lib/buffer/stream-buffer.ts)
- [lib/chat/pi/tools/cue-user.ts](lib/chat/pi/tools/cue-user.ts)
- [lib/orchestration/summarizers/state-context.ts](lib/orchestration/summarizers/state-context.ts)
- [lib/types/chat.ts](lib/types/chat.ts)
- [tests/lib/buffer/stream-buffer.test.ts](tests/lib/buffer/stream-buffer.test.ts)
- [tests/lib/chat/pi/cue-user.test.ts](tests/lib/chat/pi/cue-user.test.ts)
- [tests/lib/chat/use-chat-sessions.test.ts](tests/lib/chat/use-chat-sessions.test.ts)

</details>



This page documents OpenMAIC's React component architecture and the user-facing interface structure. It covers the core component hierarchy, state management stores, layout modes, and how the UI adapts across interaction scenarios like lecture playback, multi-agent discussions, and the MAIC Editor.

For detailed implementation of specific areas, refer to the child pages:
- [Home Page & Classroom List](#4.1) — Requirement input, PDF upload, settings, and classroom management.
- [Stage Component](#4.2) — Scene switching, playback control, discussion management, and the edit-mode lock system.
- [Canvas Area & Slide Rendering](#4.3) — Canvas-based editor, scene renderers, visual elements, configs, and ProseMirror rich-text integration.
- [Whiteboard System](#4.4) — SVG-based whiteboard, drawing operations, LaTeX formulas, and agent interactions.
- [Roundtable & Chat Interface](#4.5) — Participant display, speech bubbles, user input (text/voice), and proactive cards.
- [MAIC Editor Agent (AI Editing)](#4.6) — AI-powered editing assistant, EditIntent pipeline, scene regeneration, and agent thread store.
- [Agent Workbench (Pro Mode)](#4.7) — Pro Workbench at `/workspace`, workspace shell, composer, skill loading, and durable session lifecycle.

---

## Component Architecture

OpenMAIC's user interface is built with **React** and **Next.js** [components/stage.tsx:1-4](), utilizing a modular component hierarchy centered around the `Stage` orchestrator [components/stage.tsx:34-61](). The design enforces a clean separation of concerns between top-level orchestration (`Stage`), visual presentation (`CanvasArea`, `Roundtable`), and persistent communication (`ChatArea`).

### Component Hierarchy

```mermaid
graph TB
    Stage["Stage"]
    EditChromeRoot["EditChromeRoot"]
    PlaybackChromeRoot["PlaybackChromeRoot"]
    CanvasArea["CanvasArea"]
    Roundtable["Roundtable"]
    ChatArea["ChatArea"]
    SceneRenderer["SceneRenderer"]
    Whiteboard["Whiteboard"]
    InteractiveIframeHost["InteractiveIframeHost"]

    Stage --> EditChromeRoot
    Stage --> PlaybackChromeRoot
    Stage --> InteractiveIframeHost

    PlaybackChromeRoot --> CanvasArea
    PlaybackChromeRoot --> Roundtable
    PlaybackChromeRoot --> ChatArea

    CanvasArea --> SceneRenderer
    CanvasArea --> Whiteboard
```
Sources: [components/stage.tsx:13-18](), [components/chat/chat-area.tsx:87-113](), [components/roundtable/index.tsx:156-189]()

---

## Natural Language Space to Code Entity Space

This diagram connects educational concepts and user-facing functionalities (Natural Language Space) with their concrete code entities and components (Code Entity Space), enabling developers to trace features down to implementation.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Classroom["ClassroomContainer"]
        NL_Discussion["MultiAgentRoundtableDiscussion"]
        NL_Pacing["TextTypewriterPacing"]
        NL_Editor["AIEditingWorkspace"]
    end

    subgraph "CodeEntitySpace"
        CE_Stage["components/stage.tsx:Stage"]
        CE_Roundtable["components/roundtable/index.tsx:Roundtable"]
        CE_StreamBuffer["lib/buffer/stream-buffer.ts:StreamBuffer"]
        CE_Workbench["components/workbench/session-store.ts:useWorkbenchStore"]
    end

    NL_Classroom --> CE_Stage
    NL_Discussion --> CE_Roundtable
    NL_Pacing --> CE_StreamBuffer
    NL_Editor --> CE_Workbench
```
Sources: [components/stage.tsx:34-61](), [components/roundtable/index.tsx:156-189](), [lib/buffer/stream-buffer.ts:170-204]()

---

## State Management Architecture

OpenMAIC uses the **Zustand** state management library extensively, establishing global and scoped stores to synchronize UI state and orchestrate multi-agent conversations, playback, and editing.

| Store / Context | Purpose | Key Symbols & State | File Location |
|-----------------|---------|---------------------|---------------|
| `useStageStore` | Manages scenes, current scene ID, playback mode, edit/playback states, and ownership flags | `mode`, `scenes`, `currentSceneId`, `isOwner`, `readOnly` | `lib/store/index.ts` |
| `useSettingsStore` | Stores user preferences and playback configurations | `ttsEnabled`, `ttsVolume`, `playbackSpeed`, `asrLanguage` | `lib/store/settings.ts` |
| `useUserProfileStore` | Holds learner profile info such as nickname and avatar | `nickname`, `avatar`, `bio` | `lib/store/user-profile.ts` |
| `useAgentRegistry` | Registers AI agent metadata and participant info | `agents`, `participants` | `lib/orchestration/registry/store.ts` |
| `useWorkbenchStore` | Tracks Pro Workbench session states, tabs, and durable agent sessions | `sessions`, `activeSessionId` | `components/stage.tsx:30-30` |

These stores feed and react to various UI components like the stage, roundtable, chat area, and workbench interface.
Sources: [components/stage.tsx:6-7](), [components/roundtable/index.tsx:25-32](), [components/chat/use-chat-sessions.ts:20-27]()

---

## Core UI Subsystems Overview

### Home Page & Classroom List

The entry point of the user interface, supporting the input of classroom requirements, PDF uploads, general settings, and overview of existing classrooms. This page initializes classroom selection and setup workflows.

For detailed UI components and functions, see [Home Page & Classroom List](#4.1).

Sources: [components/stage.tsx:4-12]()

---

### Stage Component & Mode Dispatch

The `Stage` component is the primary orchestrator for single classrooms or hosted classrooms inside the Pro workspace [components/stage.tsx:34-140](). It controls:

- Mode dispatch: between `edit` mode (`EditChromeRoot`) and `playback` mode (`PlaybackChromeRoot`) [components/stage.tsx:34-51]().
- Scene switching and current scene management [components/stage.tsx:61-89]().
- Playback control, including Lecture and Discussion modes [components/stage.tsx:34-51]().
- Discussion session management and multi-agent turn coordination [components/stage.tsx:34-51]().
- Integration with the MAIC Editor toggle (Pro mode) [components/stage.tsx:13-14]().
- Interaction with the hosted classroom pane and managing edit locks in that context [components/stage.tsx:97-135]().

This component also handles passing down important UI chrome elements like headers and back buttons, adapting to whether the classroom is standalone or hosted within the Pro Workbench.

For the full details of this system and its code design, see [Stage Component](#4.2).

Sources: [components/stage.tsx:34-140]()

---

### Canvas Area & Slide Rendering

The `CanvasArea` renders the currently active scene's visual content, including slides, interactive simulations, and whiteboard. It composes:

- `SceneRenderer` for slide element rendering (text, image, shapes, and embedded interactions).
- `Whiteboard` providing SVG overlays for drawing, annotation, and LaTeX formula display.
- Toolbar controls for navigating slides, toggling whiteboard and discussion, and playback actions.
- Element pick overlays for slide elements, supporting direct element interactions in Pro mode.
- Rich-text editing support through ProseMirror integration in editor mode.

This area adjusts to playback vs. edit mode and presents loading, error states, and course completion visuals.

For full API and usage, see [Canvas Area & Slide Rendering](#4.3).

Sources: [components/stage.tsx:6-7]()

---

### Whiteboard System

Whiteboard functionality is layered within the canvas area using SVG. This system supports:

- Freehand drawing tools and shape operations.
- Rendering and editing LaTeX formula elements inline.
- Runtime folding and validation of drawn elements.
- Interaction handling for agents and the live discussion environment.

The whiteboard integrates tightly with the multi-agent conversation system for synchronized annotations and overlays.

For detail on implementation, see [Whiteboard System](#4.4).

Sources: [components/chat/use-chat-sessions.ts:43-44]()

---

### Roundtable & Chat Interface

The multi-agent conversational UI includes:

- The `Roundtable` area displaying participants with avatars, speech bubbles, and voice waveform animations [components/roundtable/index.tsx:156-189]().
- Live text and voice input handling with ASR and audio recording hooks.
- React components manage session states, speech progress, and discussion pause/resume.
- Proactive cards shown to users for suggested interventions or guidance [components/roundtable/index.tsx:30-30]().
- `ChatArea` component providing tabbed views for lecture notes and live chat sessions, with advanced message pacing and stream buffering to harmonize text and speech [components/chat/chat-area.tsx:87-194]().

This subsystem connects deeply with playback state, chat sessions, and agent-driven interactions for immersive live or playback-based learning.

For detailed usage and components, see [Roundtable & Chat Interface](#4.5).

Sources: [components/roundtable/index.tsx:156-189](), [components/chat/chat-area.tsx:87-194](), [lib/buffer/stream-buffer.ts:170-204]()

---

### MAIC Editor Agent (AI Editing)

This part of the UI supports AI-powered smart editing of classrooms and scenes. It includes:

- `AgentPanel` sidebar for agent-driven edit intent and change suggestions.
- Integration with the EditIntent pipeline to execute natural language slide edits.
- Scene regeneration tools and multi-session agent conversation management.
- A persistent agent thread store tracking editing operations and state.

The agent-powered editing interface enhances course authoring with AI support in a conversational editing experience.

For more detail, see [MAIC Editor Agent (AI Editing)](#4.6).

Sources: [components/stage.tsx:12-17]()

---

### Agent Workbench (Pro Mode)

The Pro Workbench UI operates under the `/workspace` route and offers a comprehensive chat-first course-building experience:

- Workspace shell providing multi-tabbed course tabs and material uploads.
- A composer interface for integrating skills and content assembly.
- Support for skill loading, upload, and durable agent session lifecycles including session creation, status monitoring, and event replay.
- The workbench hosts classrooms as panes with embedded stage instances, supporting Pro edit locks and seamless navigation.

For a full walkthrough and architectural insight, see [Agent Workbench (Pro Mode)](#4.7).

Sources: [components/stage.tsx:26-34]()

---

This high-level overview maps out OpenMAIC's modular UI driven by React components, Zustand stores, and orchestrated multi-agent interaction. Each major UI area is further documented in the dedicated child pages linked above.

# End of User Interface Page

---

