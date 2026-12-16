<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 3 Terminal UI · fetched 2026-11-16 -->

# Terminal UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/binnyart.go](internal/tui/binnyart.go)
- [internal/tui/lines.go](internal/tui/lines.go)
- [internal/tui/model.go](internal/tui/model.go)
- [internal/tui/styles.go](internal/tui/styles.go)

</details>



## Purpose and Scope

This page provides a high-level overview of BINNY's Terminal User Interface (TUI), built on top of the Charmbracelet Bubble Tea framework (`github.com/charmbracelet/bubbletea`) [internal/tui/model.go:15](). The TUI serves as the primary interactive shell for project selection, agent execution control, configuration, and the slash-command REPL transcript. 

As a PARENT page, this document outlines the overarching state machine, screen routing, rendering engine, and message flow. Detailed technical mechanics are delegated to the child pages:
- [Slash Commands & Command Palette](#3.1)
- [Agent Run Control in the TUI](#3.2)
- [Auxiliary Screens: Setup, Settings, Resume, Continue](#3.3)

Sources: [internal/tui/model.go:1-23]()

---

## TUI Architecture & Screen State Machine

The core of the TUI is structured around a central `Model` struct defined in `internal/tui/model.go:56` which implements the `tea.Model` interface. The UI transitions between various distinct views tracked by the `screen` enum type [internal/tui/model.go:25-39]. These screens handle everything from initial project loading and first-run API key setup to the interactive agent REPL and auxiliary management views.

```mermaid
graph TD
    sub-title["Screen State Machine in Code Entity Space"]
    ScreenLoading["screenLoading\ninternal/tui/model.go:29"] --> ScreenPicker["screenPicker\ninternal/tui/model.go:30"]
    ScreenPicker --> ScreenAutonomy["screenAutonomy\ninternal/tui/model.go:35"]
    ScreenAutonomy --> ScreenREPL["screenREPL\ninternal/tui/model.go:31"]
    ScreenStart["screenStart\ninternal/tui/model.go:33"] --> ScreenSettings["screenSettings\ninternal/tui/model.go:34"]
    ScreenStart --> ScreenSetup["screenSetup\ninternal/tui/model.go:32"]
    ScreenREPL --> ScreenResume["screenResume\ninternal/tui/model.go:36"]
    ScreenREPL --> ScreenContinue["screenContinue\ninternal/tui/model.go:37"]
```

Sources: [internal/tui/model.go:25-39], [internal/tui/model.go:56-142]

---

## Rendering, Transcript Lines, and Styling

The REPL interface relies on a scrolling transcript buffer managed via a Bubble Tea `viewport.Model` and `textinput.Model` [internal/tui/model.go:88-89]. Transcript elements are represented as structured `line` entities tagged with specific roles (`roleSys`, `roleUser`, `roleBinny`, `roleTool`, `roleErr`, `roleOK`, `roleWarn`) [internal/tui/lines.go:10-20]. 

Styling is centralized using the `lipgloss` library (`github.com/charmbracelet/lipgloss`) [internal/tui/styles.go:3], ensuring a terminal-safe color palette centered around BINNY's brand yellow (`colAccent`) and designated role colors [internal/tui/styles.go:7-28].

```mermaid
graph LR
    sub-title["Message Flow & Rendering Pipeline"]
    UserInput["User Input\ntextinput.Model"] --> UpdateFunc["Model.Update()\ninternal/tui/model.go"]
    UpdateFunc --> EngineLoop["agent.Engine\ninternal/agent"]
    EngineLoop --> TeaProgram["tea.Program\nstreaming deltas"]
    TeaProgram --> Transcript["Transcript Buffer\nviewport.Model"]
    Transcript --> Lipgloss["Lipgloss Styling\ninternal/tui/styles.go"]
```

Sources: [internal/tui/model.go:88-115], [internal/tui/lines.go:10-75], [internal/tui/styles.go:1-28]

---

## Child Page Links & Overview

### 3.1. Slash Commands & Command Palette
Covers the `handleSlash` command dispatcher, slash menu autocomplete functionality, outputs for help, status, and models, as well as configuration commands for execution mode and focus. 
- For details, see [Slash Commands & Command Palette](#3.1).

### 3.2. Agent Run Control in the TUI
Details the execution lifecycle involving `requestStart`, `beginRun`, and `stepCmd`, handling streaming text deltas, execution checkpoints, spend-cap pauses, and sample auto-attachment.
- For details, see [Agent Run Control in the TUI](#3.2).

### 3.3. Auxiliary Screens: Setup, Settings, Resume, Continue
Examines the screens responsible for first-run API key setup, settings and budget configurations, session resume prompts, and backend report continuations.
- For details, see [Auxiliary Screens: Setup, Settings, Resume, Continue](#3.3).

Sources: [internal/tui/model.go:25-142]()

---

