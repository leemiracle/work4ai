<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 11 Terminal Interface (TUI) · fetched 2026-11-13 -->

# Terminal Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/opencode/src/kilocode/session/steering.ts](packages/opencode/src/kilocode/session/steering.ts)
- [packages/tui/src/component/dialog-model.tsx](packages/tui/src/component/dialog-model.tsx)
- [packages/tui/src/component/dialog-workspace-create.tsx](packages/tui/src/component/dialog-workspace-create.tsx)
- [packages/tui/src/component/dialog-workspace-list.tsx](packages/tui/src/component/dialog-workspace-list.tsx)
- [packages/tui/src/component/prompt/autocomplete.tsx](packages/tui/src/component/prompt/autocomplete.tsx)
- [packages/tui/src/component/prompt/index.tsx](packages/tui/src/component/prompt/index.tsx)
- [packages/tui/src/component/use-connected.tsx](packages/tui/src/component/use-connected.tsx)
- [packages/tui/src/context/data.tsx](packages/tui/src/context/data.tsx)
- [packages/tui/src/context/local.tsx](packages/tui/src/context/local.tsx)
- [packages/tui/src/feature-plugins/home/footer.tsx](packages/tui/src/feature-plugins/home/footer.tsx)
- [packages/tui/src/kilocode/steer-label.tsx](packages/tui/src/kilocode/steer-label.tsx)
- [packages/tui/src/kilocode/steer.ts](packages/tui/src/kilocode/steer.ts)
- [packages/tui/src/kilocode/subagent-keys.ts](packages/tui/src/kilocode/subagent-keys.ts)
- [packages/tui/src/kilocode/tool-approval.tsx](packages/tui/src/kilocode/tool-approval.tsx)
- [packages/tui/src/routes/home/session-destination.tsx](packages/tui/src/routes/home/session-destination.tsx)
- [packages/tui/src/routes/session/index.tsx](packages/tui/src/routes/session/index.tsx)
- [packages/tui/src/routes/session/subagent-footer.tsx](packages/tui/src/routes/session/subagent-footer.tsx)
- [packages/tui/test/cli/cmd/tui/model-options.test.ts](packages/tui/test/cli/cmd/tui/model-options.test.ts)
- [packages/tui/test/cli/tui/__snapshots__/inline-tool-wrap-snapshot.test.tsx.snap](packages/tui/test/cli/tui/__snapshots__/inline-tool-wrap-snapshot.test.tsx.snap)
- [packages/tui/test/cli/tui/data.test.tsx](packages/tui/test/cli/tui/data.test.tsx)
- [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx](packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx)
- [packages/tui/test/kilocode/data.test.ts](packages/tui/test/kilocode/data.test.ts)
- [packages/tui/test/kilocode/link-interactions.test.ts](packages/tui/test/kilocode/link-interactions.test.ts)
- [packages/tui/test/kilocode/session-home-end.test.tsx](packages/tui/test/kilocode/session-home-end.test.tsx)
- [packages/tui/test/kilocode/steer.test.ts](packages/tui/test/kilocode/steer.test.ts)
- [packages/tui/test/kilocode/subagent-view.test.tsx](packages/tui/test/kilocode/subagent-view.test.tsx)

</details>



## Purpose and scope

The Terminal User Interface (TUI) is the terminal-facing interface in `packages/tui`. It uses SolidJS components with the `@opentui/core` and `@opentui/solid` rendering stack [packages/tui/src/routes/session/index.tsx:1-27](), [packages/tui/src/component/prompt/index.tsx:1-13](). This parent page summarizes how the TUI fits into the CLI and how its main areas relate; implementation details are covered in the child pages.

- **[TUI Architecture](#11.1)** — TUI startup, renderer, component tree, providers, errors, and Home/Session routing.
- **[TUI Session, Prompt, and Dialogs](#11.2)** — Session content, prompt input, commands, and dialogs.

Sources: [packages/tui/src/routes/session/index.tsx:1-27](), [packages/tui/src/component/prompt/index.tsx:1-13]()

## Role in the CLI and frontend

The TUI is an interactive frontend for working with sessions, prompts, and assistant output in a terminal. Its session route brings together message and tool presentation, sidebar content, prompt input, and dialogs [packages/tui/src/routes/session/index.tsx:19-57](), [packages/tui/src/component/prompt/index.tsx:28-55](). The `tui` CLI command is the entry point for this interface; see **[TUI Architecture](#11.1)** for its startup path and relationship to the renderer.

The diagram connects the user-facing command to the named CLI and package entities. The command-to-entrypoint relationship is part of the CLI structure; package components shown here are the TUI’s session and prompt implementation [packages/tui/src/routes/session/index.tsx:19-57](), [packages/tui/src/component/prompt/index.tsx:28-55]().

**Command and TUI code entities**

```mermaid
flowchart LR
  UserCommand["Natural language: run the TUI"] --> TuiCommand["CLI command: tui"]
  TuiCommand --> SessionRoute["routes/session/index.tsx"]
  SessionRoute --> Prompt["component/prompt/index.tsx"]
```

Sources: [packages/tui/src/routes/session/index.tsx:19-57](), [packages/tui/src/component/prompt/index.tsx:28-55]()

## Session data and rendering

The TUI’s data context maintains reactive session information, messages, permissions, questions, and location-scoped data. It consumes SDK types and events, while the session route uses that data alongside UI components to present the interactive session [packages/tui/src/context/data.tsx:1-49](), [packages/tui/src/context/data.tsx:84-105](), [packages/tui/src/routes/session/index.tsx:19-57](). This forms the high-level link between backend-facing state and terminal presentation.

The session view also incorporates local and shared interface concerns such as theme, synchronization, project context, and SDK access [packages/tui/src/routes/session/index.tsx:19-27](), [packages/tui/src/context/data.tsx:21-27](). For the provider hierarchy and rendering flow, see **[TUI Architecture](#11.1)**.

**Session state to terminal UI entities**

```mermaid
flowchart LR
  UserGoal["Natural language: view and interact with a session"] --> DataProvider["DataProvider"]
  DataProvider --> DataStore["session.info / session.message / session.permission / session.question"]
  DataStore --> SessionRoute["routes/session/index.tsx"]
  SessionRoute --> Sidebar["Sidebar"]
  SessionRoute --> Prompt["component/prompt/index.tsx"]
```

Sources: [packages/tui/src/context/data.tsx:39-49](), [packages/tui/src/context/data.tsx:84-105](), [packages/tui/src/routes/session/index.tsx:19-57]()

## Prompt and interaction surface

The shared `Prompt` component is used by the session route and supports terminal input, prompt history, autocomplete, and editor context. The autocomplete component uses project, SDK, sync, data, and location contexts to provide prompt suggestions, including slash-command and mention-related behavior [packages/tui/src/component/prompt/index.tsx:16-40](), [packages/tui/src/component/prompt/autocomplete.tsx:8-30](), [packages/tui/src/component/prompt/autocomplete.tsx:84-107](). Session-level dialogs and controls complement this input surface; their detailed behavior is covered in **[TUI Session, Prompt, and Dialogs](#11.2)**.

Sources: [packages/tui/src/component/prompt/index.tsx:16-40](), [packages/tui/src/component/prompt/autocomplete.tsx:8-30](), [packages/tui/src/component/prompt/autocomplete.tsx:84-107]()

## Local preferences and session display

`LocalProvider` coordinates local interface state with sync, SDK, project, theme, route, and permission contexts. For example, it maintains agent selection and model-related state used by the interface [packages/tui/src/context/local.tsx:52-64](), [packages/tui/src/context/local.tsx:79-145](), [packages/tui/src/context/local.tsx:146-183](). The session view can display assistant and tool activity, while subagent footer content includes status and usage information [packages/tui/src/routes/session/index.tsx:29-57](), [packages/tui/src/routes/session/subagent-footer.tsx:14-19](), [packages/tui/src/routes/session/subagent-footer.tsx:51-73]().

Sources: [packages/tui/src/context/local.tsx:52-64](), [packages/tui/src/context/local.tsx:79-145](), [packages/tui/src/routes/session/subagent-footer.tsx:14-19](), [packages/tui/src/routes/session/subagent-footer.tsx:51-73]()

## Further reading

- **[TUI Architecture](#11.1)** — Startup, renderer integration, component and provider structure, error handling, and routing.
- **[TUI Session, Prompt, and Dialogs](#11.2)** — Session transcript and sidebar, prompt input and autocomplete, commands, and dialogs.

Sources: [packages/tui/src/routes/session/index.tsx:19-57](), [packages/tui/src/component/prompt/index.tsx:28-55]()

---

