<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 5 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/services/BuiltinCommandLoader.test.ts](packages/cli/src/services/BuiltinCommandLoader.test.ts)
- [packages/cli/src/services/BuiltinCommandLoader.ts](packages/cli/src/services/BuiltinCommandLoader.ts)
- [packages/cli/src/services/CommandService.test.ts](packages/cli/src/services/CommandService.test.ts)
- [packages/cli/src/services/CommandService.ts](packages/cli/src/services/CommandService.ts)
- [packages/cli/src/test-utils/mockCommandContext.ts](packages/cli/src/test-utils/mockCommandContext.ts)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/cli/src/ui/AppContainer.test.tsx](packages/cli/src/ui/AppContainer.test.tsx)
- [packages/cli/src/ui/AppContainer.tsx](packages/cli/src/ui/AppContainer.tsx)
- [packages/cli/src/ui/commands/types.ts](packages/cli/src/ui/commands/types.ts)
- [packages/cli/src/ui/components/ContextSummaryDisplay.tsx](packages/cli/src/ui/components/ContextSummaryDisplay.tsx)
- [packages/cli/src/ui/components/DialogManager.tsx](packages/cli/src/ui/components/DialogManager.tsx)
- [packages/cli/src/ui/contexts/UIActionsContext.tsx](packages/cli/src/ui/contexts/UIActionsContext.tsx)
- [packages/cli/src/ui/contexts/UIStateContext.tsx](packages/cli/src/ui/contexts/UIStateContext.tsx)
- [packages/cli/src/ui/hooks/slashCommandProcessor.test.ts](packages/cli/src/ui/hooks/slashCommandProcessor.test.ts)
- [packages/cli/src/ui/hooks/slashCommandProcessor.ts](packages/cli/src/ui/hooks/slashCommandProcessor.ts)
- [packages/cli/src/ui/noninteractive/nonInteractiveUi.ts](packages/cli/src/ui/noninteractive/nonInteractiveUi.ts)

</details>



The User Interface system provides a terminal-based interactive experience built with **Ink** and **React**. This system manages a dual-mode architecture (interactive vs. non-interactive), multi-line input with intelligent completion, and real-time streaming display of LLM responses and tool executions.

For details on the full initialization sequence, see [Application Startup Flow](#5.1).

---

## Architecture Overview

The `qwen-code` CLI implements a React-based terminal UI using the [Ink](https://github.com/vadimdemedes/ink) rendering library. The UI converts React components into ANSI escape sequences, supporting complex layouts, real-time streaming, and interactive dialogs.

### UI Component Hierarchy

```mermaid
graph TB
    subgraph "Root & Contexts"
        AppContainer["AppContainer<br/>packages/cli/src/ui/AppContainer.tsx"]
        AppContext["AppContext<br/>packages/cli/src/ui/contexts/AppContext.js"]
        UIStateContext["UIStateContext<br/>packages/cli/src/ui/contexts/UIStateContext.tsx"]
        UIActionsContext["UIActionsContext<br/>packages/cli/src/ui/contexts/UIActionsContext.tsx"]
        StreamingContext["StreamingContext"]
    end

    subgraph "Main Layout"
        App["App<br/>packages/cli/src/ui/App.js"]
        AppHeader["AppHeader<br/>packages/cli/src/ui/components/AppHeader.tsx"]
        MainContent["MainContent<br/>packages/cli/src/ui/components/MainContent.tsx"]
        Footer["Footer<br/>packages/cli/src/ui/components/Footer.tsx"]
    end

    subgraph "Interactive Elements"
        InputPrompt["InputPrompt<br/>packages/cli/src/ui/components/InputPrompt.tsx"]
        HistoryItemDisplay["HistoryItemDisplay<br/>packages/cli/src/ui/components/HistoryItemDisplay.tsx"]
        DialogManager["DialogManager<br/>packages/cli/src/ui/components/DialogManager.tsx"]
        LoadingIndicator["LoadingIndicator<br/>packages/cli/src/ui/components/LoadingIndicator.tsx"]
    end

    AppContainer --> AppContext
    AppContainer --> UIStateContext
    AppContainer --> UIActionsContext

    AppContainer --> App
    App --> AppHeader
    App --> MainContent
    App --> Footer

    MainContent --> HistoryItemDisplay
    MainContent --> InputPrompt
    MainContent --> LoadingIndicator
    App --> DialogManager
```

**Key UI Components:**

| Component | File Path | Responsibility |
|---|---|---|
| `AppContainer` | [packages/cli/src/ui/AppContainer.tsx:102-196]() | Root component; initializes hooks, terminal size listeners, and provides contexts. |
| `AppHeader` | [packages/cli/src/ui/components/AppHeader.tsx]() | Displays version, auth status, and model info. |
| `InputPrompt` | [packages/cli/src/ui/components/InputPrompt.tsx:170-192]() | Handles text input, multi-line buffer, completions, and keyboard shortcuts. |
| `MainContent` | [packages/cli/src/ui/components/MainContent.tsx]() | Manages the scrollable history area, merging compact tool groups and handling progressive replay. |
| `HistoryItemDisplay` | [packages/cli/src/ui/components/HistoryItemDisplay.tsx:76-103]() | Renders individual turns, including user messages and tool results. |
| `DialogManager` | [packages/cli/src/ui/components/DialogManager.tsx]() | Orchestrates modal overlays (Auth, Model, Settings, Theme, and complex nudges). |
| `LoadingIndicator` | [packages/cli/src/ui/hooks/useLoadingIndicator.ts]() | Displays the animated spinner, active thought/phrase, and token counters during streaming. |

Sources: [packages/cli/src/ui/AppContainer.tsx:102-196](), [packages/cli/src/ui/components/HistoryItemDisplay.tsx:76-103](), [packages/cli/src/ui/components/InputPrompt.tsx:170-192](), [packages/cli/src/ui/types.ts:35-39]()

---

## Natural Language Space to Code Entity Mapping

### Diagram 1: Natural Language Interaction to Code Execution
```mermaid
graph TD
    NL1[""User types prompt or slash command""] --> Code1["useSlashCommandProcessor / TextBuffer"]
    NL2[""User triggers file reference @path""] --> Code2["resolveAtCommandQuery / handleAtCommand"]
    NL3[""User approves tool execution""] --> Code3["useReactToolScheduler / ShellConfirmationDialog"]
    NL4[""Model streams markdown/tool chunks""] --> Code4["useLlmStream / HistoryItemDisplay"]

    Code1 --> Service["CommandService & BuiltinCommandLoader"]
    Code2 --> Service
    Code3 --> Service
    Code4 --> Service
```
Sources: [packages/cli/src/ui/hooks/slashCommandProcessor.ts:1-100](), [packages/cli/src/services/BuiltinCommandLoader.ts:1-90]()

### Diagram 2: Terminal Rendering and State Pipeline
```mermaid
graph LR
    State["UIStateContext / UIActionsContext"] --> App["App.tsx / AppContainer.tsx"]
    App --> Layout["DefaultAppLayout / ScreenReaderAppLayout"]
    Layout --> Content["MainContent / HistoryItemDisplay"]
    Content --> Ink["Ink React Renderer Engine"]
    Ink --> Term["ANSI Escape Sequences / Terminal Buffer"]
```
Sources: [packages/cli/src/ui/App.tsx:20-103](), [packages/cli/src/ui/AppContainer.tsx:18-30]()

---

## Subsystem Index

- **5.1 [Application Startup Flow](#5.1)** — Startup sequence from the `qwen` binary: `loadSettings`, `parseArguments`, sandbox gating, `loadCliConfig`, `initializeApp`, and branching to interactive/non-interactive/ACP modes.
- **5.2 [Input Processing and Completion](#5.2)** — `InputPrompt`, `TextBuffer`, `useCommandCompletion` and `useAtCompletion`, file search crawler, clipboard utils, keyboard shortcut bindings, and Vim mode.
- **5.3 [Command System](#5.3)** — Slash command architecture: `useSlashCommandProcessor`, `CommandService`, `ICommandLoader`, `SlashCommand`/`CommandKind` types, `CommandContext`, and conflict resolution.
- **5.4 [Message Display and History](#5.4)** — `HistoryItemDisplay`, `ToolGroupMessage`, `ToolMessage`, markdown/diff/table/ANSI renderers, `MaxSizedBox`, and `HistoryItem` types.
- **5.5 [Shell Mode](#5.5)** — Embedded shell mode: toggling `shellModeActive`, `useShellCommandProcessor`, direct dispatch to `ShellExecutionService`, and output rendering.
- **5.6 [Dialog System](#5.6)** — Modal dialogs: `AuthDialog`/`useAuth`, `ModelDialog`, `ThemeDialog`, `SettingsDialog`, `ApprovalModeDialog`, `PermissionsDialog`, MCP management, `AskUserQuestionDialog`, and `DialogManager` integration.
- **5.7 [Header, Footer and Layout](#5.7)** — `AppHeader`, `Header`, `Footer`, status line, Tips, `ContextUsageDisplay`, `Composer`/`LoadingIndicator`, and layout components (`DefaultAppLayout`, `ScreenReaderAppLayout`).

---

## Input Processing and Completion

The input system uses a custom `TextBuffer` [packages/cli/src/ui/components/shared/text-buffer.ts]() to support multi-line editing and complex terminal interactions like reverse history search and command completion. The `InputPrompt` component manages user input and displays suggestions.

For details, see [Input Processing and Completion](#5.2).

Sources: [packages/cli/src/ui/AppContainer.tsx:119-170](), [packages/cli/src/ui/components/InputPrompt.tsx:170-192]()

---

## Command System

Slash commands are processed through the `CommandService` and `useSlashCommandProcessor` hook [packages/cli/src/ui/hooks/slashCommandProcessor.ts:1-60](). Loaders such as `BuiltinCommandLoader` [packages/cli/src/services/BuiltinCommandLoader.ts:89-100]() register commands into the context.

For details, see [Command System](#5.3).

Sources: [packages/cli/src/ui/hooks/slashCommandProcessor.ts:1-60](), [packages/cli/src/services/BuiltinCommandLoader.ts:89-100]()

---

## Message Display and History

The UI renders a sequence of `HistoryItem` objects [packages/cli/src/ui/types.ts:121-242]() representing prompts, markdown responses, and structured tool execution groups.

For details, see [Message Display and History](#5.4).

Sources: [packages/cli/src/ui/components/HistoryItemDisplay.tsx:110-193](), [packages/cli/src/ui/types.ts:121-242]()

---

## Shell Mode

Embedded shell mode allows direct command execution via `ShellExecutionService` when toggled active (`shellModeActive`) [packages/cli/src/ui/contexts/UIStateContext.tsx:109]().

For details, see [Shell Mode](#5.5).

Sources: [packages/cli/src/ui/contexts/UIStateContext.tsx:109](), [packages/cli/src/ui/AppContainer.tsx:56]()

---

## Dialog System

Modal interactions are managed by `DialogManager` [packages/cli/src/ui/components/DialogManager.tsx:72-85]() and actions exposed via `UIActionsContext` [packages/cli/src/ui/contexts/UIActionsContext.tsx:29-161]().

For details, see [Dialog System](#5.6).

Sources: [packages/cli/src/ui/components/DialogManager.tsx:72-85](), [packages/cli/src/ui/contexts/UIActionsContext.tsx:29-161]()

---

## Header, Footer and Layout

The layout system coordinates `AppHeader`, `MainContent`, and `Footer` using terminal dimensions provided by `useTerminalSize` [packages/cli/src/ui/AppContainer.tsx:173]() and Ink layouts (`DefaultAppLayout`, `ScreenReaderAppLayout`) [packages/cli/src/ui/App.tsx:16-17]().

For details, see [Header, Footer and Layout](#5.7).

Sources: [packages/cli/src/ui/App.tsx:16-17](), [packages/cli/src/ui/AppContainer.tsx:173]()

---

