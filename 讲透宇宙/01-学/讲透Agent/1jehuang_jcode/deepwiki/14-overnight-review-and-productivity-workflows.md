<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 14 Overnight, Review and Productivity Workflows · fetched 2026-11-13 -->

# Overnight, Review and Productivity Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)

</details>



This section provides an architectural overview of long-running autonomous workflows in `jcode`, encompassing overnight self-directed runs, interactive review commands (`/improve`, `/refactor`, `/review`), and productivity tracking metrics. As a parent page, this document outlines the high-level system boundaries and links to child pages for implementation details.

---

### Core Architecture & System Overview

Autonomous workflows transition the agent from a reactive chat assistant into an independent worker. Execution logic is coordinated through TUI slash command handlers located in `crates/jcode-tui/src/tui/app/commands_overnight.rs` [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-70]() alongside improvement and refactoring parsers in `crates/jcode-tui/src/tui/app/commands_improve.rs` [crates/jcode-tui/src/tui/app/commands_improve.rs:11-113]().

#### Architectural Overview Diagram
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Mission Prompt"]
        MorningReport["Morning Report HTML"]
    end

    subgraph "Code_Entity_Space_jcode_overnight_core"
        Manifest["OvernightManifest"]
        TaskCards["OvernightTaskCard"]
    end

    subgraph "Runtime_&_TUI_crates_jcode_tui"
        Cmds["handle_overnight_command [crates/jcode-tui/src/tui/app/commands_overnight.rs]"]
        ImproveCmds["parse_improve_command [crates/jcode-tui/src/tui/app/commands_improve.rs]"]
    end

    UserPrompt -->|"/overnight start"| Cmds
    UserPrompt -->|"/improve"| ImproveCmds
    Cmds --> Manifest
    Manifest --> TaskCards
    TaskCards --> MorningReport
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-70](), [crates/jcode-tui/src/tui/app/commands_improve.rs:11-113]()

---

### 14.1 Overnight Run Lifecycle

An overnight run is initiated via commands like `/overnight start`, configuring run duration, mission parameters, and provider bindings [crates/jcode-tui/src/tui/app/commands_overnight.rs:26-45](). The daemon maintains operational state via manifests, task cards, and scheduled auto-poke loops.

For complete details on manifests, task cards, command execution, run status state machines, coordinator prompt chains, resource sampling, and long-turn notices, see **[Overnight Run Lifecycle](#14.1)**.

#### Lifecycle Flow Diagram
```mermaid
sequenceDiagram
    participant User
    participant App as App [crates/jcode-tui/src/tui/app/commands_overnight.rs]
    participant Manifest as OvernightManifest

    User->>App: "/overnight start"
    App->>Manifest: Initialize run manifest
    App->>App: Enable auto-poke & display card
    Note over App: Autonomous turns execute with guardrails
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:26-65]()

---

### 14.2 Review Commands and Productivity Reporting

Productivity tracking and review workflows aggregate metrics, scan codebase changes, and compile morning summaries. Interactive review commands such as `/improve` and `/refactor` share structured planning and evaluation pipelines [crates/jcode-tui/src/tui/app/commands_improve.rs:11-152]().

For details on auto-poke guards, progress cards, morning report generation, review infrastructure, and productivity scanning aggregation in `jcode-productivity-core`, see **[Review Commands and Productivity Reporting](#14.2)**.

#### Review and Reporting Pipeline Diagram
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ReviewReq["/review or /improve command"]
        ReportOutput["Executive Summary & Gallery"]
    end

    subgraph "Code_Entity_Space_commands"
        ImproveParse["parse_improve_command [crates/jcode-tui/src/tui/app/commands_improve.rs]"]
        RefactorParse["parse_refactor_command [crates/jcode-tui/src/tui/app/commands_improve.rs]"]
        OvernightCmd["handle_overnight_command [crates/jcode-tui/src/tui/app/commands_overnight.rs]"]
    end

    ReviewReq --> ImproveParse
    ReviewReq --> RefactorParse
    ReviewReq --> OvernightCmd
    OvernightCmd --> ReportOutput
    ImproveParse --> ReportOutput
```
Sources: [crates/jcode-tui/src/tui/app/commands_overnight.rs:15-30](), [crates/jcode-tui/src/tui/app/commands_improve.rs:11-113]()

---

