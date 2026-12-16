<!-- source: DeepWiki mcp.deepwiki.com · repo dafny-lang/dafny · page 4 Language Server · fetched 2026-11-19 -->

# Language Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyLanguageServer.Test/Unit/TextDocumentLoaderTest.cs](Source/DafnyLanguageServer.Test/Unit/TextDocumentLoaderTest.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs)
- [Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs](Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs)
- [Source/DafnyLanguageServer/Language/LanguageServerExtensions.cs](Source/DafnyLanguageServer/Language/LanguageServerExtensions.cs)
- [Source/DafnyLanguageServer/Workspace/IdeState.cs](Source/DafnyLanguageServer/Workspace/IdeState.cs)
- [Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs](Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs)
- [Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs](Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs)
- [Source/DafnyLanguageServer/Workspace/ProjectManager.cs](Source/DafnyLanguageServer/Workspace/ProjectManager.cs)

</details>



This page provides a high-level overview of the Dafny Language Server (`dafny server`), which implements the Language Server Protocol (LSP) to deliver real-time IDE integration for editors such as VS Code and Helix. For deep technical details, refer to the child pages linked below.

For information about command-line options, see [Command-Line Interface](#1.4). For details on the underlying verification engine, see [Verification System](#2).

## Overview and Architecture

The Dafny Language Server runs as a separate background process, communicating with the editor client via JSON-RPC over standard input/output (`stdio`). It coordinates document synchronization, parsing, resolution, incremental verification, and real-time feedback.

```mermaid
graph TB
    subgraph "Editor Client"
        Editor["Editor (VS Code, Helix)"]
    end
    
    subgraph "Language Server Process"
        Handler["DafnyTextDocumentHandler<br/>(Handlers/DafnyTextDocumentHandler.cs)"]
        ProjMgr["ProjectManager<br/>(Workspace/ProjectManager.cs)"]
        Observer["IdeStateObserver<br/>(Workspace/IdeStateObserver.cs)"]
    end
    
    subgraph "Compilation & State"
        Comp["Compilation<br/>(DafnyCore/Pipeline/Compilation.cs)"]
        State["IdeState<br/>(Workspace/IdeState.cs)"]
    end
    
    Editor -->|"LSP Requests/Events"| Handler
    Handler -->|"Manages"| ProjMgr
    ProjMgr -->|"Creates"| Comp
    Comp -->|"Emits Updates"| State
    State -->|"Observed by"| Observer
    Observer -->|"LSP Notifications"| Editor
```

**Diagram: Language Server Component Interaction**

**Sources:** [Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs:33-113](), [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36-126](), [Source/DafnyLanguageServer/Workspace/IdeState.cs:32-47](), [Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs:15-69]()

---

## 4.1 LSP Implementation

The language server registers handlers using OmniSharp's LSP framework (`LanguageServerExtensions.cs`) to process standard client requests such as text synchronization, document open/change/close events (`DafnyTextDocumentHandler`), code completion (`DafnyCompletionHandler`), hover information, and find-definitions.

For details on individual LSP handlers, diagnostics, code actions, formatting, and extension points, see [LSP Implementation](#4.1).

**Sources:** [Source/DafnyLanguageServer/Handlers/DafnyTextDocumentHandler.cs:33-113](), [Source/DafnyLanguageServer/Handlers/DafnyCompletionHandler.cs:18-56](), [Source/DafnyLanguageServer/Workspace/LanguageServerExtensions.cs:12-57]()

---

## 4.2 Project Management

The `ProjectManager` class tracks the active document versions and project options (such as those configured in `dfyconfig.toml`). When edits occur, the `Migrator` component updates the immutable `IdeState` structure, carrying over valid symbol tables and verification results to maintain responsiveness during active typing.

For details on project files, incremental compilation, caching, and state migration, see [Project Management](#4.2).

**Sources:** [Source/DafnyLanguageServer/Workspace/ProjectManager.cs:36-163](), [Source/DafnyLanguageServer/Workspace/IdeState.cs:32-106]()

---

## 4.3 Verification Feedback

As background compilation and verification tasks finish, verification statuses and diagnostics flow into `IdeState`. The language server translates these results into editor-friendly feedback, including real-time squiggles, status notifications, gutter icons, and hierarchical verification trees.

For details on how verification status reaches IDEs, gutter icons, and real-time diagnostics, see [Verification Feedback](#4.3).

**Sources:** [Source/DafnyLanguageServer/Workspace/IdeState.cs:18-51](), [Source/DafnyLanguageServer/Workspace/IdeStateObserver.cs:51-61]()

---

## 4.4 Legacy Server

Earlier versions of Dafny used a custom JSON-RPC/plaintext protocol via the legacy `DafnyServer` executable. This component has been deprecated and superseded by the modern LSP-compliant language server architecture.

For details on the legacy protocol and migration considerations, see [Legacy Server](#4.4).

**Sources:** [Source/DafnyLanguageServer/LanguageServer.cs:1-100]()

---

