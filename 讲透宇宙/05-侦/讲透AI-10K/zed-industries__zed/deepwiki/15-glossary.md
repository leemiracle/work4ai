<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/agent_ui/Cargo.toml](crates/agent_ui/Cargo.toml)
- [crates/crashes/Cargo.toml](crates/crashes/Cargo.toml)
- [crates/crashes/src/crashes.rs](crates/crashes/src/crashes.rs)
- [crates/gpui/Cargo.toml](crates/gpui/Cargo.toml)
- [crates/miniprofiler_ui/src/miniprofiler_ui.rs](crates/miniprofiler_ui/src/miniprofiler_ui.rs)
- [crates/workspace/src/workspace.rs](crates/workspace/src/workspace.rs)
- [crates/zed/Cargo.toml](crates/zed/Cargo.toml)
- [crates/zed/src/main.rs](crates/zed/src/main.rs)
- [crates/zed/src/reliability.rs](crates/zed/src/reliability.rs)
- [crates/zed/src/visual_test_runner.rs](crates/zed/src/visual_test_runner.rs)
- [crates/zed/src/zed.rs](crates/zed/src/zed.rs)
- [crates/ztracing/Cargo.toml](crates/ztracing/Cargo.toml)
- [crates/ztracing/src/lib.rs](crates/ztracing/src/lib.rs)
- [crates/ztracing/src/web.rs](crates/ztracing/src/web.rs)
- [docs/src/development/glossary.md](docs/src/development/glossary.md)
- [docs/src/performance.md](docs/src/performance.md)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Zed monorepo. It serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities across the GPUI framework, text editor core, AI subsystem, project infrastructure, and extension system.

---

## Core Application Concepts & GPUI

### App & AppContext
The `App` is the singleton representing the running Zed process. `AppContext` (often abbreviated as `cx`) is the primary interface for interacting with Zed's internal state, managing the lifecycle of entities, and scheduling asynchronous tasks.
*   **Implementation**: `App` is a core struct in GPUI [crates/gpui/src/gpui.rs:1-50]().
*   **Data Flow**: Most functions in Zed take a `&mut AppContext` or `&mut WindowContext` to perform side effects like spawning background tasks or updating reactive entities [crates/zed/src/main.rs:127-128]().
*   **Sources**: [crates/gpui/src/gpui.rs:1-50](), [crates/zed/src/main.rs:127-128]().

### Entity
An `Entity` is a long-lived object managed by GPUI's reactive state system (`Entity<T>`). Entities can emit events (via `EventEmitter`) and be subscribed to by other entities or UI elements to trigger rerendering.
*   **Implementation**: `Entity<T>` and the `EventEmitter` trait are central to GPUI's reactive model [crates/gpui/src/gpui.rs:51-100]().
*   **Sources**: [crates/gpui/src/gpui.rs:51-100]().

### GPUI
GPUI is Zed's custom GPU-accelerated UI framework. It manages window creation, event dispatch, layout, style computation, and rendering pipelines entirely within Rust using WGPU.
*   **Implementation**: Rooted in the `gpui` crate [crates/gpui/Cargo.toml:1-50]().
*   **Sources**: [crates/gpui/Cargo.toml:1-50]().

### Taffy
Taffy is GPUI's underlying layout engine, responsible for computing flexbox and grid layouts for visual elements and UI containers.
*   **Implementation**: Integrated via GPUI's layout passes and style computations [crates/gpui/Cargo.toml:94-116]().
*   **Sources**: [crates/gpui/Cargo.toml:94-116]().

---

## Text and Buffer Architecture

### Rope
The fundamental data structure for storing text efficiently in memory. Zed uses a specialized rope implementation that supports fast insertions, deletions, and point-to-offset conversions.
*   **Implementation**: Defined in the `rope` crate [crates/rope/src/rope.rs:1-50]().
*   **Sources**: [crates/rope/src/rope.rs:1-50](), [crates/zed/src/zed.rs:72-72]().

### SumTree
An immutable, balanced B-tree augmented with summary data at internal nodes, used extensively across buffers, display maps, and multi-buffers for efficient indexing and coordinate translation.
*   **Implementation**: Defined in the `sum_tree` crate [crates/sum_tree/src/sum_tree.rs:1-50]().
*   **Sources**: [crates/sum_tree/src/sum_tree.rs:1-50]().

### Buffer & MultiBuffer
A `Buffer` represents an in-memory source code file, including its text (via a `Rope`), CRDT version vectors, syntax trees, and diagnostics. A `MultiBuffer` aggregates multiple excerpts from one or more underlying buffers into a single virtual buffer for search results, definitions, and split views.
*   **Implementation**: `Buffer` in [crates/language/src/buffer.rs:100-150](), `MultiBuffer` in [crates/multi_buffer/src/multi_buffer.rs:74-93]().
*   **Sources**: [crates/language/src/buffer.rs:100-150](), [crates/multi_buffer/src/multi_buffer.rs:74-93]().

### Excerpt
A specific range of text from a buffer shown inside a `MultiBuffer`, allowing discontinuous regions of code to be viewed and edited seamlessly together.
*   **Implementation**: `ExcerptRange` in [crates/multi_buffer/src/multi_buffer.rs:1-15]().
*   **Sources**: [crates/multi_buffer/src/multi_buffer.rs:1-15]().

### DisplayMap & Anchor
The `DisplayMap` is a pipeline of transformations that convert raw buffer coordinates (`Anchor`) into visual coordinates (`DisplayPoint`). It handles soft-wrapping, tab expansion, code folding, and inlay hints. An `Anchor` is a coordinate that "sticks" to a specific position in the text, even as edits occur around it.
*   **Implementation**: `Anchor` in [crates/multi_buffer/src/multi_buffer.rs:1-10](), `DisplayMap` in [crates/editor/src/editor.rs:1-15]().
*   **Sources**: [crates/multi_buffer/src/multi_buffer.rs:1-10](), [crates/editor/src/editor.rs:1-15]().

---

## Workspace, Navigation, and Persistence

### Workspace & MultiWorkspace
The `Workspace` is the top-level container for a Zed window, managing active projects, panes, panels, and layout persistence. `MultiWorkspace` extends this to handle multi-root or multiple concurrent project contexts within a sidebar.
*   **Implementation**: `Workspace` in [crates/workspace/src/workspace.rs:1-40](), `MultiWorkspace` in [crates/workspace/src/workspace.rs:33-39]().
*   **Sources**: [crates/workspace/src/workspace.rs:1-40]().

### Pane & Dock
A `Pane` is a workspace subdivision that holds multiple navigable tabs (`Item`s) and supports horizontal or vertical split views. A `Dock` manages collapsible side panels (such as the Project Panel, Terminal Panel, or AI Agent Panel).
*   **Implementation**: `Pane` in [crates/workspace/src/workspace.rs:83-87](), `Dock` in [crates/workspace/src/workspace.rs:51-51]().
*   **Sources**: [crates/workspace/src/workspace.rs:51-51](), [crates/workspace/src/workspace.rs:83-87]().

### Restricted Mode
A security state governing trust in Zed. When opening untrusted worktrees, Restricted Mode gates capabilities (like untrusted task execution, automatic LSP initialization, or shell tool invocation) until worktree trust is explicitly granted.
*   **Implementation**: Managed via `trusted_worktrees` in [crates/workspace/src/workspace.rs:105-105]().
*   **Sources**: [crates/workspace/src/workspace.rs:105-105]().

### sqlez
A lightweight SQLite database abstraction layer used across Zed for persisting workspace sessions, thread histories, window layouts, and settings states.
*   **Implementation**: Defined in the `sqlez` crate [crates/workspace/src/workspace.rs:120-125]().
*   **Sources**: [crates/workspace/src/workspace.rs:120-125]().

---

## Project, Git, and Language Tools

### Worktree & Oid
A `Worktree` is a directory tree indexed by Zed, tracking file metadata, git status, and providing filesystem abstractions locally or remotely. An `Oid` is a Git object identifier (hash) used for commit and tree referencing.
*   **Implementation**: `Worktree` in [crates/workspace/src/workspace.rs:98-106](), `Oid` in [crates/editor/src/element.rs:1-50]().
*   **Sources**: [crates/workspace/src/workspace.rs:98-106](), [crates/editor/src/element.rs:1-50]().

### LspStore
The central coordinator for Language Server Protocol (LSP) communications, managing the process lifecycle of language servers, diagnostics collection, and request routing across worktrees.
*   **Implementation**: `LspStore` coordinator logic in [crates/workspace/src/workspace.rs:101-105]().
*   **Sources**: [crates/workspace/src/workspace.rs:101-105]().

### BufferDiff
Tracks hunk-level git changes within a buffer to drive gutter decorations, diff views, and hunk staging workflows.
*   **Implementation**: `BufferDiff` in [crates/acp_thread/Cargo.toml:70]().
*   **Sources**: [crates/acp_thread/Cargo.toml:70]().

---

## AI Agents, LLMs, and Extensions

### ACP (Agent Client Protocol)
A standardized protocol used for communication between Zed and background AI agents, supporting session lifecycles, tool execution, and structured elicitation cards.
*   **Implementation**: `agent-client-protocol` dependency in [crates/zed/Cargo.toml:71-71]().
*   **Sources**: [crates/zed/Cargo.toml:71-71]().

### Subagent & Skill
A `Subagent` is a spawned child agent thread with constrained depth or scope for delegated task execution. A `Skill` is a model-driven capability or tool discoverable via `SKILL.md` configurations.
*   **Implementation**: Managed via `agent_skills` and `agent` crates [crates/zed/Cargo.toml:72-75]().
*   **Sources**: [crates/zed/Cargo.toml:72-75]().

### Zeta, FIM, and Edit Prediction
Zed's inline edit prediction system. It utilizes a Fill-In-The-Middle (`FIM`) prompt format to query models for inline code completions and ghost text suggestions.
*   **Implementation**: Managed by the `edit_prediction` crate [crates/zed/Cargo.toml:141-141]().
*   **Sources**: [crates/zed/Cargo.toml:141-141]().

### WIT, Seatbelt, and Sandbox
`WIT` (WASM Interface Types) defines the interface schemas for WebAssembly extensions interacting with Zed's host API. The `sandbox` crate enforces security isolation (using platform mechanisms like Seatbelt or bubblewrap) for agent terminal tools.
*   **Implementation**: `extension_api` in [Cargo.toml:75-75](), `sandbox` in [Cargo.toml:189-189]().
*   **Sources**: [Cargo.toml:75-75](), [Cargo.toml:189-189]().

---

## System Architecture Diagrams

### From Concepts to Code: The Editor Stack
This diagram illustrates how a user's view of an editor maps to underlying code entities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["The_Editor_Window"]
        B["The_File_Content"]
        C["Syntax_Highlighting"]
        D["Virtual_Ghost_Text"]
    end

    subgraph CodeEntitySpace
        A1["workspace::Workspace"]
        A2["editor::Editor"]
        B1["language::Buffer"]
        B2["rope::Rope"]
        C1["language::Language"]
        D1["editor::Inlay"]
        D2["editor::display_map::DisplayMap"]
    end

    A --- A1
    A1 --> A2
    B --- B1
    B1 --> B2
    C --- C1
    D --- D1
    D1 --> D2
    A2 --> D2
    D2 --> B1
```
**Sources**: [crates/workspace/src/workspace.rs:1-40](), [crates/editor/src/editor.rs:1-15](), [crates/language/src/buffer.rs:100-150](), [crates/rope/src/rope.rs:1-50]().

### Project and File System Mapping
This diagram shows how files on disk are represented and managed within the Zed project system.

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        FS["Filesystem"]
        PROJ["Project"]
        LSP["Language_Server"]
    end

    subgraph CodeEntitySpace
        WT["project::Worktree"]
        PS["project::Project"]
        LS["project::lsp_store::LspStore"]
        FS_CODE["fs::Fs"]
    end

    FS --- FS_CODE
    FS_CODE --> WT
    WT --> PS
    PROJ --- PS
    PS --> LS
    LSP --> LS
```
**Sources**: [crates/workspace/src/workspace.rs:98-106](), [crates/zed/src/zed.rs:27-30]().

### AI Agent Communication Flow
This diagram maps natural language AI chat to the agent and ACP protocol entities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        U["User_Message"]
        R["AI_Response"]
        T["Agent_Tool_Execution"]
    end

    subgraph CodeEntitySpace
        TV["agent_ui::AgentPanel"]
        AT["acp_thread::AcpThread"]
        NA["agent::Thread"]
        APC["agent-client-protocol"]
    end

    U --- TV
    TV --> AT
    AT --> APC
    APC --> NA
    NA --> T
    R --- NA
```
**Sources**: [crates/zed/src/main.rs:18-18](), [crates/zed/Cargo.toml:71-71]().

---

## Technical Jargon Table

| Term | Definition | Relevant Code Pointer |
| :--- | :--- | :--- |
| **Action** | A serializable command that can be bound to keys or triggered from the UI. | `gpui::Action` [crates/gpui/src/gpui.rs:1-50]() |
| **Anchor** | A coordinate that sticks to a specific text position across buffer mutations. | `multi_buffer::Anchor` [crates/multi_buffer/src/multi_buffer.rs:1-10]() |
| **Buffer** | An in-memory representation of a source file with CRDT support. | `language::Buffer` [crates/language/src/buffer.rs:100-150]() |
| **BufferDiff** | Tracks hunk-level git modifications within a buffer. | `buffer_diff::BufferDiff` [crates/acp_thread/Cargo.toml:70]() |
| **Dock** | Manages collapsible side panels (Project, Terminal, Agent). | `workspace::Dock` [crates/workspace/src/workspace.rs:51-51]() |
| **Entity** | A long-lived reactive object managed by GPUI. | `gpui::Entity` [crates/gpui/src/gpui.rs:51-100]() |
| **Excerpt** | A specific range of text from a buffer shown in a multi-buffer. | `multi_buffer::ExcerptRange` [crates/multi_buffer/src/multi_buffer.rs:1-15]() |
| **FIM** | Fill-In-The-Middle prompt format used for inline predictions. | `edit_prediction` [crates/zed/Cargo.toml:141-141]() |
| **LspStore** | Coordinator for LSP server lifecycles and diagnostics. | `project::lsp_store::LspStore` [crates/workspace/src/workspace.rs:101-105]() |
| **MultiBuffer** | Virtual buffer aggregating multiple text excerpts. | `multi_buffer::MultiBuffer` [crates/multi_buffer/src/multi_buffer.rs:74-93]() |
| **Oid** | Git object identifier (hash) for commits and trees. | `git::Oid` [crates/editor/src/element.rs:1-50]() |
| **Pane** | Workspace container holding navigable tabs and splits. | `workspace::Pane` [crates/workspace/src/workspace.rs:83-87]() |
| **Rope** | Fundamental data structure for efficient string manipulation. | `rope::Rope` [crates/rope/src/rope.rs:1-50]() |
| **Skill** | A model-driven capability or tool discoverable by agents. | `agent_skills` [crates/zed/Cargo.toml:75-75]() |
| **sqlez** | SQLite database abstraction layer for session persistence. | `sqlez` [crates/workspace/src/workspace.rs:120-125]() |
| **SumTree** | Augmented immutable B-tree for fast indexing and lookups. | `sum_tree::SumTree` [crates/sum_tree/src/sum_tree.rs:1-50]() |
| **Worktree** | Directory tree indexed by Zed tracking files and git status. | `workspace::Worktree` [crates/workspace/src/workspace.rs:98-106]() |
| **WIT** | WASM Interface Types for extension boundary contracts. | `extension_api` [Cargo.toml:75-75]() |

**Sources**: [crates/gpui/src/gpui.rs:1-100](), [crates/multi_buffer/src/multi_buffer.rs:1-93](), [crates/language/src/buffer.rs:100-150](), [crates/workspace/src/workspace.rs:51-125](), [crates/rope/src/rope.rs:1-50](), [crates/sum_tree/src/sum_tree.rs:1-50](), [crates/zed/Cargo.toml:71-141](), [Cargo.toml:75-75]().