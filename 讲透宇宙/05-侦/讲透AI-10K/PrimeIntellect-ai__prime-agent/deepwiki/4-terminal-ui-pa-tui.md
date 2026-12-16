<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 4 Terminal UI (pa-tui) · fetched 2026-11-19 -->

# Terminal UI (pa-tui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-tui/README.md](crates/pa-tui/README.md)
- [crates/pa-tui/src/agents_view/heartbeats.rs](crates/pa-tui/src/agents_view/heartbeats.rs)
- [crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs](crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs)
- [crates/pa-tui/src/heartbeats_picker/data.rs](crates/pa-tui/src/heartbeats_picker/data.rs)
- [crates/pa-tui/src/prompt_stash.rs](crates/pa-tui/src/prompt_stash.rs)
- [crates/pa-tui/src/view.rs](crates/pa-tui/src/view.rs)
- [crates/pa-tui/src/view/tests.rs](crates/pa-tui/src/view/tests.rs)
- [crates/pa-tui/tests/agents_view_heartbeat_badge_headless.rs](crates/pa-tui/tests/agents_view_heartbeat_badge_headless.rs)

</details>



The purpose of the **Terminal UI (`pa-tui`)** crate is to provide the terminal-based user interface layer for Prime Agent [crates/pa-tui/README.md:1-5](). It is responsible for rendering interactive views, managing a rich view model, handling user input, and presenting dashboards such as the agents view.

This page offers a high-level overview of the `pa-tui` crate, outlining its major sub-systems and UI areas. Detailed technical aspects are delegated to child pages focusing on rendering, input, interactive session UI, and agents view.

---

## Overview of pa-tui Architecture

The `pa-tui` crate encapsulates several complementary UI facets:

- **Rendering and View Model**: The core rendering engine constructs a virtual view tree representing the UI state, which it diffs and efficiently updates on the terminal [crates/pa-tui/src/view.rs:1-4](). It handles multiline chat transcripts, markdown formatting, hyperlinks, and rich inline content. The `AgentView` struct holds the state for the fullscreen chat frame, including the transcript, editor, and various overlay panels [crates/pa-tui/src/view.rs:53-110]().
- **Interactive Session UI**: The main user session interface supports interactive input, prompts, command submission, and real-time streaming of agent responses. It manages session lifecycle operations like attach, fork, and resumption.
- **Agents Dashboard and Pickers**: A dedicated agents view displays live and saved sessions in a forest structure with lineage, heartbeat badges, and search [crates/pa-tui/src/heartbeats_picker/data.rs:9-28](). Supplementary UI components implement configuration selectors, model and effort pickers, authentication panels, and theming.
- **Input Handling and Editor**: A sophisticated input layer processes enhanced keyboard sequences, supports multiline editing, prompt history navigation, and custom keybindings tailored to interactive agent workflows. The `PromptStashStore` manages per-session editor drafts, allowing them to be saved and restored across session switches [crates/pa-tui/src/prompt_stash.rs:88-96]().

```mermaid
graph TD
  PA_TUI["pa-tui Crate"]

  subgraph "Rendering Engine and View Model"
    RENDER["View Tree, Snapshot Rendering, Markdown, Hyperlinks"]
    AGENT_VIEW_STRUCT["AgentView (crates/pa-tui/src/view.rs)"]
  end

  subgraph "Interactive Session UI"
    SESSION["Interactive Loop, Session Commands, Lifecycle, Streaming"]
  end

  subgraph "Agents Dashboard and Pickers"
    AGENTS["Agents Forest, Lineage, Heartbeats, Search, Rename"]
    PICKERS["Config, Model/Effort Pickers, Auth Panel, Themes"]
    HEARTBEAT_JOB_STRUCT["HeartbeatJob (crates/pa-tui/src/heartbeats_picker/data.rs)"]
  end

  subgraph "Input Handling"
    INPUT["Keyboard Parsing, Input Component, Keybindings, Editor"]
    PROMPT_STASH_STORE["PromptStashStore (crates/pa-tui/src/prompt_stash.rs)"]
  end

  PA_TUI --> RENDER
  PA_TUI --> SESSION
  PA_TUI --> AGENTS
  PA_TUI --> PICKERS
  PA_TUI --> INPUT
  AGENTS --> PICKERS
  SESSION --> INPUT
  SESSION --> RENDER
  RENDER --> AGENT_VIEW_STRUCT
  AGENTS --> HEARTBEAT_JOB_STRUCT
  INPUT --> PROMPT_STASH_STORE
```
*Figure 4.1: High-level architectural layout of the `pa-tui` crate subsystems.*

Sources:
- `crates/pa-tui/src/view.rs:1-4`
- `crates/pa-tui/src/view.rs:53-110`
- `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`
- `crates/pa-tui/src/prompt_stash.rs:88-96`
- `crates/pa-tui/README.md:1-5`

---

## Rendering Engine and Markdown

At the core of `pa-tui` is a rendering engine that maintains a virtual view tree representing the current UI layout and content state [crates/pa-tui/src/view.rs:1-4](). The `AgentView` struct [crates/pa-tui/src/view.rs:53-110]() is central to this, holding the state for the fullscreen chat frame, including the scrollable transcript, the editor, and various overlay panels like `model_picker`, `settings_menu`, and `factory_view`. This engine supports efficient incremental frame diffing, interactive element handling (such as clickable text and section expansion), markdown formatting with inline code blocks, hyperlinks, and snapshot rendering for session attach/replay. For example, markdown link targets are resolved relative to the owning view's current working directory [crates/pa-tui/src/view/tests.rs:16-49]().

For implementation details, see the child page: [Rendering Engine and Markdown](#4.1).

Sources: `crates/pa-tui/src/view.rs:1-4`, `crates/pa-tui/src/view.rs:53-110`, `crates/pa-tui/src/view/tests.rs:16-49`

---

## Interactive Session UI

The interactive session UI manages the user-facing terminal experience for working with live agent sessions. It handles the main event loop, processes user commands, and renders streamed agent outputs. The `AgentView` struct [crates/pa-tui/src/view.rs:53-110]() also contains fields like `queued` for input parked behind a running turn and `working` for the current working state, which are crucial for the interactive session. The `detail` field [crates/pa-tui/src/view.rs:68]() controls the level of detail shown in the chat, starting at `Detail::Overview` [crates/pa-tui/src/view/tests.rs:120-130]().

For full details, see the child page: [Interactive Session UI](#4.3).

Sources: `crates/pa-tui/src/view.rs:53-110`, `crates/pa-tui/src/view.rs:68`, `crates/pa-tui/src/view/tests.rs:120-130`

---

## Agents View and Pickers

The **Agents View** is a dashboard for browsing and managing all agent sessions, displaying live and saved sessions organized as a forest with parent-child lineage, status badges, heartbeat activity catalogues [crates/pa-tui/src/heartbeats_picker/data.rs:9-28](), and cost summaries. The `HeartbeatJob` struct [crates/pa-tui/src/heartbeats_picker/data.rs:9-28]() defines the structure of a cron job as needed by the view, parsed from the daemon's `heartbeats_list` wire shape. The `scope_heartbeats` function filters heartbeats relevant to the current session or its RLM children [crates/pa-tui/src/heartbeats_picker/data.rs:128-144](). The agents view also includes auxiliary pickers for models, effort levels, and authentication, which can take input and suppress the editor behind them [crates/pa-tui/src/view/tests.rs:81-96]().

For complete technical coverage, see the child page: [Agents View and Pickers](#4.4).

Sources: `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`, `crates/pa-tui/src/heartbeats_picker/data.rs:128-144`, `crates/pa-tui/src/view/tests.rs:81-96`

---

## Input Handling and Editor

User input handling in `pa-tui` is designed for rich interactive terminal control. It implements enhanced keyboard parsing, multi-line editing, prompt history navigation, and context-sensitive keybindings in session UIs, editors, and pickers. The `PromptStashStore` [crates/pa-tui/src/prompt_stash.rs:88-96]() manages per-session editor drafts, allowing them to be saved and restored across session switches. This ensures that a draft left on a session switch belongs to the session it was typed in [crates/pa-tui/src/prompt_stash.rs:1-5](). Overlays like pickers and menus can consume paste events, preventing them from reaching the underlying editor [crates/pa-tui/src/view/tests.rs:78-113](). The editor also handles special prompts like `!echo` which render in place of the typed prefix [crates/pa-tui/src/view/tests.rs:132-164]().

For concrete implementation, see the child page: [Input, Keys, and Editor](#4.2).

Sources: `crates/pa-tui/src/prompt_stash.rs:88-96`, `crates/pa-tui/src/prompt_stash.rs:1-5`, `crates/pa-tui/src/view/tests.rs:78-113`, `crates/pa-tui/src/view/tests.rs:132-164`

---

## Connecting Concepts: Natural Language to Code Entities

The following diagrams bridge conceptual TUI terms with their corresponding code files and modules within the `pa-tui` crate.

```mermaid
graph TD
  UI["Terminal UI Layer"]
  RENDER["Rendering Engine"]
  SESSION_UI["Interactive Session UI"]
  AGENTS_VIEW["Agents View Dashboard"]
  INPUT_HANDLING["Input Handling & Editor"]

  UI --> RENDER
  UI --> SESSION_UI
  UI --> AGENTS_VIEW
  UI --> INPUT_HANDLING

  RENDER --> ViewModule["view.rs::AgentView"]
  RENDER --> ViewTests["view/tests.rs"]
  SESSION_UI --> ViewModule
  AGENTS_VIEW --> HeartbeatsData["heartbeats_picker/data.rs::HeartbeatJob"]
  AGENTS_VIEW --> AgentsViewHeartbeats["agents_view/heartbeats.rs::spawn_heartbeat_catalog_fetch"]
  AGENTS_VIEW --> AgentsViewHeartbeatBadgeTests["agents_view/tests/heartbeat_badge.rs"]
  INPUT_HANDLING --> PromptStashModule["prompt_stash.rs::PromptStashStore"]
  INPUT_HANDLING --> ViewTests

  subgraph "Code Entity Space"
    ViewModule
    ViewTests
    HeartbeatsData
    AgentsViewHeartbeats
    AgentsViewHeartbeatBadgeTests
    PromptStashModule
  end

  UI -. "Operates via" .-> SESSION_UI
  UI -. "Processes input in" .-> INPUT_HANDLING
```
*Figure 4.2: Mapping conceptual TUI subsystems to code entities in `pa-tui`.*

Sources:
- `crates/pa-tui/src/view.rs:53-110`
- `crates/pa-tui/src/view/tests.rs:16-49`
- `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`
- `crates/pa-tui/src/agents_view/heartbeats.rs:9-28`
- `crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs:33-43`
- `crates/pa-tui/src/prompt_stash.rs:88-96`

---

## Summary and Child Pages

The `pa-tui` crate forms the user interface layer of Prime Agent, uniting a rendering engine, an interactive session frontend, an agents management dashboard, and advanced input processing into a terminal experience.

For detailed technical information and developer guidance, consult the following linked child pages:

- [Rendering Engine and Markdown](#4.1) — Deep dive into the view tree structure, markdown inline rendering, hyperlinks, snapshots, and terminal-level features like exit restore and clipboard.
- [Input, Keys, and Editor](#4.2) — Explore the enhanced terminal keyboard parsing, input components, session keybindings, prompt stash, and history navigation.
- [Interactive Session UI](#4.3) — Covers the session interactive loop, command lifecycle, custom messages, daemon communication, and streaming updates.
- [Agents View and Pickers](#4.4) — Delve into the live session dashboard with forest view, heartbeat badges, search/rename, config/model pickers, auth panels, and theme controls.

---

**Related Pages**
- [Rendering Engine and Markdown](#4.1)
- [Input, Keys, and Editor](#4.2)
- [Interactive Session UI](#4.3)
- [Agents View and Pickers](#4.4)

---

Sources:
- `crates/pa-tui/src/view.rs:1-4`
- `crates/pa-tui/src/view.rs:53-110`
- `crates/pa-tui/src/view/tests.rs:16-49`
- `crates/pa-tui/src/view/tests.rs:78-113`
- `crates/pa-tui/src/view/tests.rs:120-130`
- `crates/pa-tui/src/view/tests.rs:132-164`
- `crates/pa-tui/src/heartbeats_picker/data.rs:9-28`
- `crates/pa-tui/src/heartbeats_picker/data.rs:128-144`
- `crates/pa-tui/src/agents_view/heartbeats.rs:9-28`
- `crates/pa-tui/src/agents_view/tests/heartbeat_badge.rs:33-43`
- `crates/pa-tui/src/prompt_stash.rs:1-5`
- `crates/pa-tui/src/prompt_stash.rs:88-96`
- `crates/pa-tui/README.md:1-5`

---

