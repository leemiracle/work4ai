<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 9 Workflows & Nodes · fetched 2026-11-19 -->

# Workflows & Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx](docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx)
- [invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx](invokeai/frontend/webv2/src/workbench/hotkeys/WorkbenchNavigation.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts](invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts)
- [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts](invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts)
- [invokeai/frontend/webv2/src/workbench/palette/entries.ts](invokeai/frontend/webv2/src/workbench/palette/entries.ts)

</details>



## Purpose and Scope

The **Workflows & Nodes** system in InvokeAI provides a visual, node-based automation framework for constructing and executing complex generative media pipelines. Users connect typed operations—ranging from basic prompt generation and model loading to advanced image blending, looping structures, and custom scripts—into executable execution graphs. 

This page serves as a high-level parent overview of the workflow subsystem, which is divided into three major architectural pillars: node schemas and typing, the interactive workflow editor interface, and workflow persistence/library management.

For granular technical details, implementation specifics, and state management, refer to the dedicated child pages:
- **Node Types & Schema** ([Node Types & Schema](#9.1)) — Invocation registration, field types, node discovery, loop nodes, community node packs, and generated node type snapshots.
- **Workflow Editor** ([Workflow Editor](#9.2)) — `WorkflowEditorView`, node context menus, selection runtime, performance constants, and editor hotkeys/palette entries.
- **Workflow Library & Persistence** ([Workflow Library & Persistence](#9.3)) — Workflow library browse/dialog UIs, library cache and browse store, project workflows, and copy-choice flows.

---

## High-Level Architecture

The workflow subsystem bridges user-facing visual nodes with backend graph compilation and session queuing. Users interact with nodes via the workbench interface (`WorkflowEditorView`), which resolves node templates, validates connections against typing rules, and serializes flows into executable graph payloads submitted to the FastAPI backend.

Diagram: Workflow Architecture Bridge to Code Entities
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEdit[""User Edits Workflow Graph""]
        EditorView[""Interactive Workflow Canvas""]
        LibraryBrowse[""Workflow Library & Storage""]
    end

    subgraph "Code Entity Space"
        PaletteEntries[""Palette Entries<br/>invokeai/frontend/webv2/src/workbench/palette/entries.ts""]
        FirstPartyCommands[""First-Party Commands<br/>invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts""]
        HotkeyCatalog[""Hotkey Catalog Definitions<br/>invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts""]
        EditorReference[""Editor Reference Docs<br/>docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx""]
    end

    UserEdit --> EditorView
    EditorView --> PaletteEntries
    EditorView --> FirstPartyCommands
    EditorView --> HotkeyCatalog
    LibraryBrowse --> EditorReference
```
Sources: `invokeai/frontend/webv2/src/workbench/palette/entries.ts:1-177](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:1-163](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:1-180](), [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:1-62]()

---

## 1. Node Types & Schema

Nodes represent individual execution units (invocations) inside InvokeAI. Each node defines strongly typed inputs and outputs (`field` schemas) that dictate how data flows through edges. The system supports dynamic node discovery, conditional branching, loop structures, and community-contributed node packs via generated type snapshots.

For comprehensive details on invocation registration, field validation types, and community node integration, see [Node Types & Schema](#9.1).

Sources: `docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:1-62]()

---

## 2. Workflow Editor

The workflow editor provides a React Flow-based canvas interface where users add, connect, configure, and inspect nodes. It integrates closely with the workbench command palette (`PaletteEntry`, `PaletteSearchProvider`) and keyboard shortcuts defined in the application hotkey catalog (`firstPartyHotkeyCatalog`), enabling rapid navigation, node searching via **Shift+A** or **Space**, and execution triggers (`app.invoke`) [invokeai/frontend/webv2/src/workbench/palette/entries.ts:36-66](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:140-163]().

Diagram: Editor Command and Hotkey Integration
```mermaid
graph LR
    subgraph "User Action"
        HotkeyPress[""Key Chord / Shortcut Pressed""]
        PaletteQuery[""Command Palette Search""]
    end

    subgraph "Code Entity Space"
        Catalog[""Hotkey Catalog<br/>invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts""]
        Commands[""First-Party Commands<br/>invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts""]
        Entries[""Palette Entries<br/>invokeai/frontend/webv2/src/workbench/palette/entries.ts""]
    end

    HotkeyPress --> Catalog
    Catalog --> Commands
    PaletteQuery --> Entries
    Entries --> Commands
```
Sources: `invokeai/frontend/webv2/src/workbench/palette/entries.ts:36-103](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:57-80](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:121-152]()

For deep dives into `WorkflowEditorView`, node context menus, selection runtimes, and performance constants, see [Workflow Editor](#9.2).

Sources: `invokeai/frontend/webv2/src/workbench/palette/entries.ts:36-103](), [invokeai/frontend/webv2/src/workbench/hotkeys/catalog.ts:57-80](), [invokeai/frontend/webv2/src/workbench/hotkeys/firstPartyCommands.ts:121-152]()

---

## 3. Workflow Library & Persistence

Workflows are organized within projects, allowing users to save, switch, and share complex graphs. The workflow library provides browse dialogs, project-scoped storage layers, caching layers, and import/export flows [docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:58-62]().

For further information on library cache stores, dialog UI components, project workflows, and copy-choice mechanisms, see [Workflow Library & Persistence](#9.3).

Sources: `docs/src/content/docs/Users Guide/08.Workflows/editor-reference.mdx:58-62]()

---

