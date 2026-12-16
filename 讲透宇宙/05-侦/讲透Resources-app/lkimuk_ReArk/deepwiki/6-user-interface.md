<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 6 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ui/qml/ReArk/AbcEvidenceDrawer.qml](src/ui/qml/ReArk/AbcEvidenceDrawer.qml)
- [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml](src/ui/qml/ReArk/AbcEvidenceWorkspace.qml)
- [src/ui/qml/ReArk/CompactMenuSeparator.qml](src/ui/qml/ReArk/CompactMenuSeparator.qml)
- [src/ui/qml/ReArk/ImageView.qml](src/ui/qml/ReArk/ImageView.qml)
- [src/ui/qml/ReArk/InfoPanel.qml](src/ui/qml/ReArk/InfoPanel.qml)
- [src/ui/qml/ReArk/MainWorkspace.qml](src/ui/qml/ReArk/MainWorkspace.qml)
- [src/ui/qml/ReArk/MediaIconButton.qml](src/ui/qml/ReArk/MediaIconButton.qml)
- [src/ui/qml/ReArk/MediaView.qml](src/ui/qml/ReArk/MediaView.qml)
- [src/ui/qml/ReArk/MenuBarButton.qml](src/ui/qml/ReArk/MenuBarButton.qml)
- [src/ui/qml/ReArk/RoundIconButton.qml](src/ui/qml/ReArk/RoundIconButton.qml)
- [src/ui/qml/ReArk/WindowTitleBar.qml](src/ui/qml/ReArk/WindowTitleBar.qml)
- [src/ui/qml/ReArk/WindowTitleButton.qml](src/ui/qml/ReArk/WindowTitleButton.qml)

</details>



The User Interface layer of ReArk is implemented using **Qt Quick and QML**, providing a responsive, hardware-accelerated desktop experience designed for complex reverse-engineering workflows. This page serves as a high-level overview of the UI architecture, navigation state machine, workspace views, and shared component library. Detailed technical deep dives for each major UI subsystem are maintained in their respective child pages.

### UI Architecture Overview

The application revolves around a central `ApplicationWindow` host that manages view switching via an `activeView` property [src/ui/qml/ReArk/WindowTitleBar.qml:7-39](). User actions and workspace interactions communicate directly with the C++ backend controller layer (`DecompilerController`, `AgentController`, and `DeviceRuntimeController`) through QML context properties and signal-slot connections.

#### Navigation State Machine
The core view container dynamically toggles between dedicated workspaces based on state:

| View State | Primary Component | Purpose & Description |
| :--- | :--- | :--- |
| `start` | `StartPage.qml` | Landing zone for recent file selection, drop areas, and package initialisation. |
| `workspace` | `MainWorkspace.qml` | Primary static analysis workspace featuring `SourceTreeModel`, tabs, and code/hex views [src/ui/qml/ReArk/MainWorkspace.qml:6-63](). |
| `smartAnalysis` | `SmartAnalysisPage.qml` | AI-assisted agent interface with streaming chat delegates and RAG attachment chips. |
| `deviceRuntime` | `DeviceRuntimeWorkspace.qml` | Live device interaction, layout inspection, and test runner interface. |
| `abcEvidence` | `AbcEvidenceWorkspace.qml` | Dedicated Ark Bytecode (ABC) inspection drawer and evidence exploration [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23](). |

Sources: [src/ui/qml/ReArk/MainWorkspace.qml:6-63](), [src/ui/qml/ReArk/WindowTitleBar.qml:7-39](), [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23]()

### Code Entity Mapping: UI Subsystems to Controllers

The following diagram associates ReArk's user interface areas with their corresponding QML files and C++ controllers.

**UI-to-Controller Code Entity Map**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
    MW["MainWorkspace.qml"]
    SA["SmartAnalysisPage.qml"]
    DW["DeviceRuntimeWorkspace.qml"]
    AE["AbcEvidenceDrawer.qml"]
    end

    subgraph "Code_Entity_Space"
    DC["DecompilerController"]
    AC["AgentController"]
    DRC["DeviceRuntimeController"]
    end

    MW -- "requests compilation / tabs" --> DC
    SA -- "prompts & streaming" --> AC
    DW -- "hdc commands & snapshots" --> DRC
    AE -- "requestAbcLiteralEvidence()" --> DC
```
Sources: [src/ui/qml/ReArk/MainWorkspace.qml:24-48](), [src/ui/qml/ReArk/AbcEvidenceDrawer.qml:39-65]()

---

### Main Window and Navigation

The top-level window chrome is custom-built to provide a native look across platforms while preserving full control over window state, menu bars, and custom title buttons. `WindowTitleBar.qml` integrates the custom `AppMenuBar`, system window controls via `WindowTitleButton.qml`, and quick-access triggers for AI analysis `[src/ui/qml/ReArk/WindowTitleBar.qml:130-172]()`. 

For details, see [Main Window and Navigation](#6.1).

Sources: [src/ui/qml/ReArk/WindowTitleBar.qml:7-39](), [src/ui/qml/ReArk/WindowTitleButton.qml:5-32]()

---

### Main Workspace: File Tree, Tabs, and Code Views

`MainWorkspace.qml` houses the package hierarchy (`SourceTreeModel`), open tab management (`OpenFileTabsModel`), and content rendering views. Depending on the active file format, it routes content through specialized viewers including `CodeView`, `HexView`, `ImageView.qml`, `MediaView.qml`, and the `AbcStringsTable` `[src/ui/qml/ReArk/MainWorkspace.qml:24-40]`, `[src/ui/qml/ReArk/ImageView.qml:6-16]`, `[src/ui/qml/ReArk/MediaView.qml:7-22]()`.

For details, see [Main Workspace: File Tree, Tabs, and Code Views](#6.2).

Sources: [src/ui/qml/ReArk/MainWorkspace.qml:6-63](), [src/ui/qml/ReArk/ImageView.qml:6-16](), [src/ui/qml/ReArk/MediaView.qml:7-22]()

---

### Smart Analysis Page UI

The AI agent interface provides a real-time conversational workspace capable of rendering Markdown, tool call execution logs, reasoning blocks, and RAG document reference chips. It connects directly to `AgentController` to stream chat tokens and manage asynchronous prompt lifecycles.

For details, see [Smart Analysis Page UI](#6.3).

Sources: [src/ui/qml/ReArk/MainWorkspace.qml:15-30]()

---

### ABC Evidence System and Shared Components

ReArk includes specialized auxiliary UI components for bytecode evidence collection. `AbcEvidenceDrawer.qml` and `AbcEvidenceWorkspace.qml` provide form controls and query triggers to inspect literal pools, string searches, xrefs, and call flow graphs `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:35-65]`, `[src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23]()`.

**ABC Evidence Request Sequence**
```mermaid
sequenceDiagram
    participant User as User (AbcEvidenceDrawer.qml)
    participant Ctrl as DecompilerController
    participant Core as HyleDecompiler

    User->>Ctrl: requestAbcLiteralEvidence(literal, path)
    Ctrl->>Core: readAbcLiteralEvidence(...)
    Core-->>Ctrl: Raw Evidence Payload
    Ctrl-->>User: abcEvidenceContent Property Notify
    User->>User: Render Formatted Output
```
Sources: [src/ui/qml/ReArk/AbcEvidenceDrawer.qml:39-65](), [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23]()

Additionally, a shared component library (`RoundIconButton.qml`, `CompactMenu`, `InfoPanel.qml`) standardizes the design language across all dialogs and panels `[src/ui/qml/ReArk/RoundIconButton.qml:5-25]`, `[src/ui/qml/ReArk/InfoPanel.qml:6-15]()`.

Sources: [src/ui/qml/ReArk/AbcEvidenceDrawer.qml:35-65](), [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23](), [src/ui/qml/ReArk/RoundIconButton.qml:5-25](), [src/ui/qml/ReArk/InfoPanel.qml:6-15]()

---

### Settings, About, and Update Windows

Application-wide configurations, LLM provider secrets, and signing keystores are managed through `SettingsPage.qml`. Auxiliary dialog windows cover update checking, licensing information, and about metadata.

For details, see [Settings, About, and Update Windows](#6.4).

Sources: [src/ui/qml/ReArk/WindowTitleBar.qml:18-26]()

---

