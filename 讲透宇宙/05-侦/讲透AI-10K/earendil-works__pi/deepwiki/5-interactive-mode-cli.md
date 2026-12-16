<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 5 Interactive Mode (CLI) · fetched 2026-11-19 -->

# Interactive Mode (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/docs/extensions.md](packages/coding-agent/docs/extensions.md)
- [packages/coding-agent/examples/extensions/README.md](packages/coding-agent/examples/extensions/README.md)
- [packages/coding-agent/src/core/agent-session.ts](packages/coding-agent/src/core/agent-session.ts)
- [packages/coding-agent/src/core/extensions/index.ts](packages/coding-agent/src/core/extensions/index.ts)
- [packages/coding-agent/src/core/extensions/loader.ts](packages/coding-agent/src/core/extensions/loader.ts)
- [packages/coding-agent/src/core/extensions/runner.ts](packages/coding-agent/src/core/extensions/runner.ts)
- [packages/coding-agent/src/core/extensions/types.ts](packages/coding-agent/src/core/extensions/types.ts)
- [packages/coding-agent/src/core/sdk.ts](packages/coding-agent/src/core/sdk.ts)
- [packages/coding-agent/src/core/slash-commands.ts](packages/coding-agent/src/core/slash-commands.ts)
- [packages/coding-agent/src/index.ts](packages/coding-agent/src/index.ts)
- [packages/coding-agent/src/modes/interactive/interactive-mode.ts](packages/coding-agent/src/modes/interactive/interactive-mode.ts)
- [packages/coding-agent/src/modes/print-mode.ts](packages/coding-agent/src/modes/print-mode.ts)
- [packages/coding-agent/src/modes/rpc/rpc-mode.ts](packages/coding-agent/src/modes/rpc/rpc-mode.ts)
- [packages/coding-agent/test/extensions-discovery.test.ts](packages/coding-agent/test/extensions-discovery.test.ts)
- [packages/coding-agent/test/extensions-runner.test.ts](packages/coding-agent/test/extensions-runner.test.ts)
- [packages/coding-agent/test/interactive-mode-extension-dialogs.test.ts](packages/coding-agent/test/interactive-mode-extension-dialogs.test.ts)
- [packages/coding-agent/test/interactive-mode-status.test.ts](packages/coding-agent/test/interactive-mode-status.test.ts)
- [packages/coding-agent/test/suite/regressions/5943-session-start-notify.test.ts](packages/coding-agent/test/suite/regressions/5943-session-start-notify.test.ts)

</details>



## Purpose and scope

The **Interactive Mode** is the CLI’s terminal-based user interface. It handles TUI rendering and user interaction while delegating session and agent lifecycle responsibilities to the shared `AgentSession` abstraction [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/core/agent-session.ts:1-14](). This page summarizes how the interface, session events, commands, and configuration fit together; it does not detail each component or command.

For details, see the child pages:

- [Interactive Mode Components](#5.1) — UI components, dialogs, overlays, and editor autocomplete.
- [Settings, Themes, and Keybindings](#5.2) — Settings, themes, keybindings, and configuration paths.
- [Slash Commands and Prompt Templates](#5.3) — Slash commands, their registry, and prompt templates.
- [Alternative Execution Modes: Print, JSON, and RPC](#5.4) — Single-shot output, JSON event streams, and RPC.

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/core/agent-session.ts:1-14]()

---

## TUI Layout and Component Hierarchy

Interactive mode connects the terminal UI layer (`@earendil-works/pi-tui`) with interactive-mode components and the shared session abstraction. Its implementation imports TUI primitives including `Container`, `TuiMainScreen`, and `TuiAltScreen`, alongside components such as `AssistantMessageComponent`, `BashExecutionComponent`, `CustomEditor`, and `FooterComponent` [packages/coding-agent/src/modes/interactive/interactive-mode.ts:20-55](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:146-162](). This page identifies the main architectural boundary; component-specific layout and rendering details belong in [Interactive Mode Components](#5.1).

**Diagram: Interactive UI concepts mapped to code entities**

```mermaid
graph TD
  User["User interaction"] --> Editor["CustomEditor"]
  Editor --> Mode["InteractiveMode"]
  Mode --> Session["AgentSession"]
  Session --> Assistant["AssistantMessageComponent"]
  Session --> Bash["BashExecutionComponent"]
  Mode --> Footer["FooterComponent"]
  Assistant --> TUI["TuiMainScreen / TuiAltScreen"]
  Bash --> TUI
  Footer --> TUI
```

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:20-55](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:146-162](), [packages/coding-agent/src/core/agent-session.ts:1-14]()

The component names above are the code-level entry points for exploring the UI. For their responsibilities and relationships, see [Interactive Mode Components](#5.1).

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:146-162]()

---

## Interactive Loop and Event Stream

`AgentSession` is shared across interactive, print, and RPC modes; each mode adds its own I/O layer [packages/coding-agent/src/core/agent-session.ts:1-14](). Interactive mode is therefore the terminal-facing layer around session behavior, rather than a separate implementation of the agent lifecycle [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](). The session abstraction’s documented responsibilities include agent state access, event subscription and persistence, model and thinking-level management, compaction, bash execution, and session switching or branching [packages/coding-agent/src/core/agent-session.ts:4-13]().

**Diagram: Interactive session flow mapped to code entities**

```mermaid
sequenceDiagram
  participant User as "User"
  participant UI as "InteractiveMode"
  participant Session as "AgentSession"
  participant View as "Interactive UI components"
  User->>UI: "Interact with terminal"
  UI->>Session: "Use shared session lifecycle"
  Session-->>UI: "Session events and state"
  UI->>View: "Update terminal presentation"
```

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/core/agent-session.ts:1-14]()

For session APIs and lifecycle details, see [AgentSession and Session Lifecycle](#2.2). For interactive component behavior, see [Interactive Mode Components](#5.1).

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/core/agent-session.ts:1-14]()

---

## Settings, Themes, and Keybindings

Interactive mode imports `KeybindingsManager` and theme-related types alongside its TUI dependencies [packages/coding-agent/src/modes/interactive/interactive-mode.ts:20-31](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:96-99](). The extension UI types also expose a `KeybindingsManager` reference and describe extension-facing UI behavior, including terminal-input handling and footer status updates [packages/coding-agent/src/core/extensions/types.ts:64-68](), [packages/coding-agent/src/core/extensions/types.ts:160-187]().

For settings persistence, theme configuration, keybinding options, and config paths, see [Settings, Themes, and Keybindings](#5.2).

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:20-31](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:96-99](), [packages/coding-agent/src/core/extensions/types.ts:64-68](), [packages/coding-agent/src/core/extensions/types.ts:160-187]()

---

## Slash Commands and Prompt Templates

Interactive mode imports `BUILTIN_SLASH_COMMANDS`, making the built-in command registry part of its interactive-mode dependencies [packages/coding-agent/src/modes/interactive/interactive-mode.ts:119-126](). The session layer also imports prompt-template expansion types and utilities [packages/coding-agent/src/core/agent-session.ts:119-124](). The command set, command handling, and template expansion details are covered in [Slash Commands and Prompt Templates](#5.3).

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:119-126](), [packages/coding-agent/src/core/agent-session.ts:119-124]()

---

## Alternative Execution Modes: Print, JSON, and RPC

The shared `AgentSession` abstraction supports multiple run modes, each of which adds its own I/O layer [packages/coding-agent/src/core/agent-session.ts:1-14](). The print-mode implementation describes single-shot text output and JSON event-stream use cases [packages/coding-agent/src/modes/print-mode.ts:1-7](). RPC mode accepts JSON commands on stdin and writes events and responses as JSON on stdout [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:51-62]().

**Diagram: CLI execution modes mapped to code entities**

```mermaid
graph LR
  TerminalUser["Terminal user"] --> Interactive["InteractiveMode"]
  Interactive --> Session["AgentSession"]
  PrintCaller["Print-mode caller"] --> Print["runPrintMode"]
  Print --> Session
  RpcClient["RPC client"] --> Rpc["runRpcMode"]
  Rpc --> Session
  Rpc --> Jsonl["JSON-line output"]
```

Sources: [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/core/agent-session.ts:1-14](), [packages/coding-agent/src/modes/print-mode.ts:1-7](), [packages/coding-agent/src/modes/print-mode.ts:30-35](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:51-62]()

For protocol behavior and mode-specific details, see [Alternative Execution Modes: Print, JSON, and RPC](#5.4).

Sources: [packages/coding-agent/src/modes/print-mode.ts:1-7](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11]()

---

