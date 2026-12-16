<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 3 Workbench · fetched 2026-11-16 -->

# Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/icons/spark.svg](app/assets/icons/spark.svg)
- [app/src/chat/CommandPalette.tsx](app/src/chat/CommandPalette.tsx)
- [app/src/chat/ContextRing.tsx](app/src/chat/ContextRing.tsx)
- [app/src/chat/MentionPicker.tsx](app/src/chat/MentionPicker.tsx)
- [app/src/chat/Sources.tsx](app/src/chat/Sources.tsx)
- [app/src/chat/favicon.ts](app/src/chat/favicon.ts)
- [app/src/chat/useChat.ts](app/src/chat/useChat.ts)
- [app/src/lib/pick.ts](app/src/lib/pick.ts)
- [app/src/workbench/Pane.tsx](app/src/workbench/Pane.tsx)
- [app/src/workbench/Workbench.tsx](app/src/workbench/Workbench.tsx)
- [app/src/workbench/sidebar/Sections.tsx](app/src/workbench/sidebar/Sections.tsx)
- [app/src/workbench/useDocument.ts](app/src/workbench/useDocument.ts)
- [app/tests/project-window.test.tsx](app/tests/project-window.test.tsx)

</details>



The Workbench is the central analysis workspace of Eleven, serving as an agent-first reverse-engineering desktop environment built with React on GPUI [app/src/workbench/Workbench.tsx:1-50](). It coordinates multi-pane layouts, interactive sidebars, code rendering engines, control flow graphs, annotation transaction logs, and live debugging bridges into a cohesive user interface.

```mermaid
graph TD
  sub5[""Natural Language Space: Core Workbench System""]
  sub6[""Code Entity Space: Implementation Files""]
  
  sub5 --> sub6
  
  WorkbenchContainer[""Workbench Root Container""] --> WorkbenchTs[""app/src/workbench/Workbench.tsx""]
  LayoutAndPanes[""Layout, Panes & Docks""] --> PaneTs[""app/src/workbench/Pane.tsx""]
  SidebarNav[""Sidebar & Navigation""] --> SectionsTs[""app/src/workbench/sidebar/Sections.tsx""]
  CodeRendering[""Code Views & Rendering""] --> ListingTs[""app/src/workbench/Listing.tsx""]
  GraphsAndWalks[""Graphs & Walks""] --> GraphTs[""app/src/workbench/Graph.tsx""]
  AnnotationsEdits[""Annotations & Edits""] --> AnnotateTs[""app/src/workbench/Annotate.tsx""]
  DebuggingDAP[""Debugging (LLDB/DAP)""] --> DebugViewTs[""app/src/workbench/DebugView.tsx""]
  
  WorkbenchTs -.-> PaneTs
  WorkbenchTs -.-> SectionsTs
  WorkbenchTs -.-> ListingTs
  WorkbenchTs -.-> GraphTs
  WorkbenchTs -.-> AnnotateTs
  WorkbenchTs -.-> DebugViewTs

  style WorkbenchContainer fill:none
  style LayoutAndPanes fill:none
  style SidebarNav fill:none
  style CodeRendering fill:none
  style GraphsAndWalks fill:none
  style AnnotationsEdits fill:none
  style DebuggingDAP fill:none
  style WorkbenchTs fill:none
  style PaneTs fill:none
  style SectionsTs fill:none
  style ListingTs fill:none
  style GraphTs fill:none
  style AnnotateTs fill:none
  style DebugViewTs fill:none
```
Sources: [app/src/workbench/Workbench.tsx:1-148](), [app/src/workbench/Pane.tsx:1-48](), [app/src/workbench/sidebar/Sections.tsx:1-41]()

---

## 3.1 Layout, Panes & Docks

The workbench layout engine manages split panes, tab bars, headers, status bars, and dockable tools [app/src/workbench/Workbench.tsx:28-44](). Handled via a pane tree structure (`PaneTree`, `TreePath`), users can split views horizontally or vertically, navigate through a tab hierarchy, and interact with window-level menu actions [app/src/workbench/Workbench.tsx:33-40]().

For details, see [Layout, Panes & Docks](#3.1).
Sources: [app/src/workbench/Workbench.tsx:28-44]()

---

## 3.2 Sidebar & Navigation

The sidebar provides hierarchical resource exploration, function and module listings, thread management, and quick navigation filters [app/src/workbench/sidebar/Sections.tsx:18-81](). It houses user workspaces, recent AI agent chat logs, and specialized indexes for project artifacts [app/src/workbench/sidebar/Sections.tsx:18-60]().

For details, see [Sidebar & Navigation](#3.2).
Sources: [app/src/workbench/sidebar/Sections.tsx:18-81]()

---

## 3.3 Code Views & Rendering

Code views handle the display of disassembled instructions, high-level decompiled pseudocode, source reconstructions, and diff comparisons [app/src/workbench/Pane.tsx:36-47](). They incorporate line-cell computations, syntax highlighting, and integrated finding panels to inspect program routines [app/src/workbench/Pane.tsx:105-124]().

For details, see [Code Views & Rendering](#3.3).
Sources: [app/src/workbench/Pane.tsx:36-47]()

---

## 3.4 Graphs, Walks & Kernel Bar

Control Flow Graph (CFG) construction and rendering allow visual analysis of function blocks [app/src/workbench/Pane.tsx:39](). The walk engine and kernel bar provide interactive navigation primitives and inline conversational threads associated with specific execution paths [app/src/workbench/Workbench.tsx:48]().

For details, see [Graphs, Walks & Kernel Bar](#3.4).
Sources: [app/src/workbench/Workbench.tsx:48](), [app/src/workbench/Pane.tsx:39]()

---

## 3.5 Edits, Patches, Annotations & Suggestions

Annotations, variable renamings, comments, and binary byte patches are tracked through an append-only transaction log (`edits.ts`) [app/src/workbench/Workbench.tsx:15-19](). Project persistence manages saving state and modifications back to `.eleven` project files [app/src/workbench/useDocument.ts:46-81]().

For details, see [Edits, Patches, Annotations & Suggestions](#3.5).
Sources: [app/src/workbench/Workbench.tsx:15-19](), [app/src/workbench/useDocument.ts:46-81]()

---

## 3.6 Debugging (LLDB/DAP)

The debugging subsystem integrates the Debug Adapter Protocol (`dap.ts`) to manage live process execution, breakpoints, stack frame inspections, and variable evaluations directly within workbench panels [app/src/workbench/Pane.tsx:14]().

For details, see [Debugging (LLDB/DAP)](#3.6).
Sources: [app/src/workbench/Pane.tsx:14]()

---

```mermaid
graph TD
  sub7[""Natural Language Space: Analysis Pipeline""]
  sub8[""Code Entity Space: Engine & Program Modules""]
  
  sub7 --> sub8
  
  TargetLoading[""Binary Target Preparation""] --> TargetTs[""app/src/engine/target.ts""]
  ProgramParsing[""Program & Procedure Loading""] --> ProgramTs[""app/src/workbench/program.ts""]
  DocumentPersist[""Project Persistence & Edits""] --> DocumentTs[""app/src/workbench/useDocument.ts""]
  
  TargetTs -.-> ProgramTs
  ProgramTs -.-> DocumentTs

  style TargetLoading fill:none
  style ProgramParsing fill:none
  style DocumentPersist fill:none
  style TargetTs fill:none
  style ProgramTs fill:none
  style DocumentTs fill:none
```
Sources: [app/src/workbench/program.ts:39-40](), [app/src/workbench/useDocument.ts:46-81]()

---

