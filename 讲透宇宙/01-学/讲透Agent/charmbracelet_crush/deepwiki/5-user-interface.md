<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 5 User Interface · fetched 2026-11-13 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [internal/ui/AGENTS.md](internal/ui/AGENTS.md)
- [internal/ui/chat/assistant.go](internal/ui/chat/assistant.go)
- [internal/ui/chat/messages.go](internal/ui/chat/messages.go)
- [internal/ui/chat/tools.go](internal/ui/chat/tools.go)
- [internal/ui/chat/user.go](internal/ui/chat/user.go)
- [internal/ui/model/chat.go](internal/ui/model/chat.go)
- [internal/ui/model/keys.go](internal/ui/model/keys.go)
- [internal/ui/model/ui.go](internal/ui/model/ui.go)
- [internal/ui/styles/quickstyle.go](internal/ui/styles/quickstyle.go)
- [internal/ui/styles/styles.go](internal/ui/styles/styles.go)

</details>



This page introduces the terminal user interface (TUI) layer of crush built on Bubble Tea (`charm.land/bubbletea/v2`) [internal/ui/model/ui.go:27](). It covers the component hierarchy, how the root `UI` model orchestrates sub-components, the state machine governing screen transitions, and the rendering pipeline.

For detailed documentation, refer to the child pages:
- TUI Architecture, lifecycle, and focus → [TUI Architecture](#5.1)
- Chat display and scroll behavior → [Chat Display](#5.2)
- Message item rendering → [Message Rendering](#5.3)
- Mouse interaction → [Mouse Interaction](#5.4)
- Dialog internals → [Dialog System](#5.5) and [Commands and Models Dialogs](#5.6)
- List components → [List Components](#5.7)
- Theme and color system → [Styling System](#5.8)
- Sidebar, header, and onboarding views → [Sidebar, Header, and Onboarding Views](#5.9)

---

## Overview

The TUI layer sits between the backend `app.App` event bus and the terminal screen. The root model is `UI` defined in `internal/ui/model/ui.go` [internal/ui/model/ui.go:182](). It owns all visual sub-components, processes incoming `tea.Msg` events, and delegates rendering to ultraviolet (`github.com/charmbracelet/ultraviolet`) [internal/ui/model/ui.go:62-64]() and lipgloss (`charm.land/lipgloss/v2`) [internal/ui/model/ui.go:29]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        BackendEvents["Backend Event Stream"] -->|Translate| EventMessages["UI Message Dispatch"]
        EventMessages -->|Render| TerminalScreen["Interactive Terminal Screen"]
    end
    subgraph "Code Entity Space"
        appApp["app.App"] -->|app.Subscribe| UIUpdate["UI.Update(msg tea.Msg)"]
        UIUpdate -->|Draw| ScreenBuffer["uv.ScreenBuffer"]
        ScreenBuffer -->|Render| TeaCanvas["canvas.Render()"]
    end
```
Sources: [internal/ui/model/ui.go:27-64](), [internal/ui/model/ui.go:182-216]()

---

## Component Hierarchy

The `UI` model serves as the root of a component tree. It delegates message handling and drawing directly to specialized models for chat, input areas, status pills, and modal overlays without using independent Elm loops for child widgets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RootWindow["Root Application Window"] --> ChatPanel["Chat Message Feed"]
        RootWindow --> InputPrompt["Prompt Editor & Attachments"]
        RootWindow --> ModalDialogs["Modal Overlay Stack"]
    end
    subgraph "Code Entity Space"
        UI["UI (internal/ui/model/ui.go)"] --> Chat["Chat (internal/ui/model/chat.go)"]
        UI --> Textarea["textarea.Model (charm.land/bubbles/v2/textarea)"]
        UI --> Attachments["Attachments (internal/ui/attachments)"]
        UI --> Completions["Completions (internal/ui/completions)"]
        UI --> Dialog["dialog.Overlay (internal/ui/dialog)"]
        UI --> Status["Status (internal/ui/model/ui.go)"]
        UI --> Pills["Pills (internal/ui/model/pills.go)"]
        Chat --> List["list.List (internal/ui/list/list.go)"]
        List --> Items["MessageItems (internal/ui/chat/messages.go)"]
    end
```
Sources: [internal/ui/model/ui.go:182-221](), [internal/ui/model/chat.go:89-106](), [internal/ui/chat/messages.go:53-57]()

---

## `UI` Struct Fields

The `UI` struct manages the active session, layout measurements, focus states, and underlying subsystems [internal/ui/model/ui.go:182-221]().

| Field | Type | Role |
|---|---|---|
| `com` | `*common.Common` | Shared context: configuration, styles, workspace reference [internal/ui/model/ui.go:183]() |
| `session` | `*session.Session` | Currently loaded session [internal/ui/model/ui.go:184]() |
| `state` | `uiState` | Active screen/view mode [internal/ui/model/ui.go:221]() |
| `focus` | `uiFocusState` | Component owning keyboard input [internal/ui/model/ui.go:220]() |
| `dialog` | `*dialog.Overlay` | Active modal dialog stack [internal/ui/model/ui.go:54]() |
| `chat` | `*Chat` | Chat message list and viewport wrapper [internal/ui/model/chat.go:89-140]() |

Sources: [internal/ui/model/ui.go:182-221](), [internal/ui/model/chat.go:89-140]()

---

## UI State Machine

Two orthogonal enums control screen selection (`uiState`) and input focus (`uiFocusState`) [internal/ui/model/ui.go:107-126]().

**`uiState` values**

| Constant | Meaning |
|---|---|
| `uiOnboarding` | Initial onboarding flow [internal/ui/model/ui.go:122]() |
| `uiInitialize` | Project initialization and detection [internal/ui/model/ui.go:123]() |
| `uiLanding` | Landing screen (no active session) [internal/ui/model/ui.go:124]() |
| `uiChat` | Active chat session view [internal/ui/model/ui.go:125]() |

**`uiFocusState` values**

| Constant | Meaning |
|---|---|
| `uiFocusNone` | No component has focus [internal/ui/model/ui.go:112]() |
| `uiFocusEditor` | Prompt textarea receives key events [internal/ui/model/ui.go:113]() |
| `uiFocusMain` | Chat message list receives key events [internal/ui/model/ui.go:114]() |
| `uiFocusSidebar` | Sidebar receives key events [internal/ui/model/ui.go:115]() |

Sources: [internal/ui/model/ui.go:107-126]()

---

## Update and Rendering Pipeline

The `UI` model routes incoming messages in `Update()`. If an overlay dialog is active, it takes precedence over background components. Layout calculations adapt dynamically based on terminal width and height thresholds.

```mermaid
sequenceDiagram
    participant BT as "bubbletea.Program"
    participant UI as "UI.Update()"
    participant DL as "dialog.Overlay"
    participant CH as "Chat"
    participant TX as "textarea.Model"

    BT->>UI: tea.Msg
    alt "dialog.HasDialogs()"
        UI->>DL: HandleMsg(msg)
    else "state == uiChat"
        UI->>CH: Update(msg)
        UI->>TX: Update(msg)
    end
    UI-->>BT: tea.Model, tea.Cmd
```
Sources: [internal/ui/model/ui.go:182-221]()

Key thresholds and bounds governing the interface:

| Constant | Value | Purpose |
|---|---|---|
| `pasteLinesThreshold` | 10 | Pastes exceeding 10 lines become file attachments [internal/ui/model/ui.go:76]() |
| `pasteColsThreshold` | 1000 | Pastes exceeding 1000 columns become attachments [internal/ui/model/ui.go:79]() |
| `TextareaMaxHeight` | 15 | Maximum growth height of prompt textarea [internal/ui/model/ui.go:98]() |
| `TextareaMinHeight` | 3 | Minimum height of prompt textarea [internal/ui/model/ui.go:105]() |

Sources: [internal/ui/model/ui.go:70-106]()

---

## Overview of Child Topics

Each subsystem of the TUI is documented in depth across the child pages:

- **TUI Architecture ([TUI Architecture](#5.1))**: Covers the `UI` struct, Init/Update/View lifecycle, event forwarding, enums, frame caching, workspace cache, and `app.Subscribe` integration.
- **Chat Display ([Chat Display](#5.2))**: Details the `Chat` model, `MessageItems`, viewport/scroll management, draw caching, animation ticks, follow-mode, and status bar.
- **Message Rendering ([Message Rendering](#5.3))**: Explains the `MessageItem` interface, concrete implementations (user, assistant, tool items), `ToolRenderer`, markdown streaming, and syntax highlighting.
- **Mouse Interaction ([Mouse Interaction](#5.4))**: Documents click detection, mapping coordinates to `MessageItems`, attachment hit-testing, clipboard copy, and focus management.
- **Dialog System ([Dialog System](#5.5))**: Describes the modal overlay stack, the `Dialog` interface, actions, and the `RenderContext` layout utility.
- **Commands and Models Dialogs ([Commands and Models Dialogs](#5.6))**: Covers concrete dialog palettes like the commands palette, model picker, sessions, settings, authentication, and question forms.
- **List Components ([List Components](#5.7))**: Details `list.List`, `FilterableList`, `GroupedList`, `LazyList`, completions, fuzzy filtering, and selection.
- **Styling System ([Styling System](#5.8))**: Explains themes, `quickStyle`, gradients, terminal capability detection, logo rendering, exit banners, notifications, and `DiffView`.
- **Sidebar, Header, and Onboarding Views ([Sidebar, Header, and Onboarding Views](#5.9))**: Documents the sidebar (LSP/MCP status), header, landing view, onboarding flow, skills view, and shared helpers.

---

