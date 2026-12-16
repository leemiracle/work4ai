<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 5 Operational Modes · fetched 2026-11-19 -->

# Operational Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/src/main.ts](packages/coding-agent/src/main.ts)
- [packages/coding-agent/src/modes/controllers/command-controller.ts](packages/coding-agent/src/modes/controllers/command-controller.ts)
- [packages/coding-agent/src/modes/controllers/event-controller.ts](packages/coding-agent/src/modes/controllers/event-controller.ts)
- [packages/coding-agent/src/modes/controllers/input-controller.ts](packages/coding-agent/src/modes/controllers/input-controller.ts)
- [packages/coding-agent/src/modes/controllers/selector-controller.ts](packages/coding-agent/src/modes/controllers/selector-controller.ts)
- [packages/coding-agent/src/modes/interactive-mode.ts](packages/coding-agent/src/modes/interactive-mode.ts)
- [packages/coding-agent/src/modes/types.ts](packages/coding-agent/src/modes/types.ts)
- [packages/coding-agent/src/modes/utils/ui-helpers.ts](packages/coding-agent/src/modes/utils/ui-helpers.ts)
- [packages/coding-agent/src/session/session-entries.ts](packages/coding-agent/src/session/session-entries.ts)
- [packages/coding-agent/src/session/session-manager.ts](packages/coding-agent/src/session/session-manager.ts)
- [packages/coding-agent/src/slash-commands/builtin-registry.ts](packages/coding-agent/src/slash-commands/builtin-registry.ts)
- [packages/coding-agent/test/compaction-lifecycle.test.ts](packages/coding-agent/test/compaction-lifecycle.test.ts)
- [packages/coding-agent/test/input-controller-escape.test.ts](packages/coding-agent/test/input-controller-escape.test.ts)
- [packages/coding-agent/test/input-controller-keybindings.test.ts](packages/coding-agent/test/input-controller-keybindings.test.ts)
- [packages/coding-agent/test/interactive-mode-plan-review.test.ts](packages/coding-agent/test/interactive-mode-plan-review.test.ts)
- [packages/coding-agent/test/session-manager/move-to.test.ts](packages/coding-agent/test/session-manager/move-to.test.ts)
- [packages/coding-agent/test/session-manager/title-source-persistence.test.ts](packages/coding-agent/test/session-manager/title-source-persistence.test.ts)

</details>



## Purpose and Scope

`omp` exposes several ways to run an agent session: an interactive terminal UI, RPC or ACP interfaces for external clients, and print-oriented execution for scripts. This page compares their roles and points to child pages for implementation and usage details. CLI mode names include `text`, `json`, `rpc`, `acp`, and `rpc-ui`; print-related options are represented separately in the parsed arguments. [packages/coding-agent/src/main.ts:82-109]()

Sources: `packages/coding-agent/src/main.ts`

## Mode Overview

Choose a mode based on how a person or program will interact with the agent. Interactive mode is centered on terminal input and rendering; RPC and ACP provide protocol-facing entry points; print mode is intended for non-interactive output. The CLI entry point imports the mode option types and `createAgentSession`, while the interactive implementation describes itself as handling TUI interaction and delegating business logic to `AgentSession`. [packages/coding-agent/src/main.ts:82-109]()[packages/coding-agent/src/modes/interactive-mode.ts:1-4]()

| Mode | Best suited to | Code entities to explore |
|---|---|---|
| Interactive | Live terminal work and direct user interaction. [packages/coding-agent/src/modes/interactive-mode.ts:1-4]() | `InteractiveMode`, `AgentSession` [packages/coding-agent/src/modes/interactive-mode.ts:1-4]() |
| RPC | Programmatic clients that need a protocol-based interface. [packages/coding-agent/src/main.ts:84-86]() | `RpcModeOptions`, `claimRpcInput` [packages/coding-agent/src/main.ts:84-87]() |
| ACP | Editor integrations using the Agent Client Protocol. [packages/coding-agent/src/main.ts:82-109]() | ACP mode and its integration details are covered in the child page. [packages/coding-agent/src/main.ts:82-109]() |
| Print | Non-interactive prompt execution and output. [packages/coding-agent/src/main.ts:82-85]() | `PrintModeOptions` [packages/coding-agent/src/main.ts:82-85]() |
| Collab | Sharing an interactive session with other participants. [packages/coding-agent/src/modes/interactive-mode.ts:76-81]() | `CollabController`, collaboration slash-command registry [packages/coding-agent/src/modes/interactive-mode.ts:76-81]()[packages/coding-agent/src/slash-commands/builtin-registry.ts:3-4]() |

### From User Intent to Mode Code

This diagram maps common usage intent to the CLI and mode-related code entities. The mode option names are defined by the CLI argument types and main entry point. [packages/coding-agent/src/main.ts:82-86]()

```mermaid
flowchart LR
    subgraph UserIntent["Natural Language Space"]
        TerminalUser["\"Work interactively in a terminal\""]
        ProgrammaticClient["\"Drive the agent from a client\""]
        EditorClient["\"Integrate with an editor\""]
        ScriptJob["\"Run a prompt without a UI\""]
    end
    subgraph CodeEntities["Code Entity Space"]
        InteractiveMode["\"InteractiveMode\""]
        RpcModeOptions["\"RpcModeOptions\""]
        AcpMode["\"acp mode\""]
        PrintModeOptions["\"PrintModeOptions\""]
    end
    TerminalUser --> InteractiveMode
    ProgrammaticClient --> RpcModeOptions
    EditorClient --> AcpMode
    ScriptJob --> PrintModeOptions
```

Sources: `packages/coding-agent/src/main.ts`, `packages/coding-agent/src/modes/interactive-mode.ts`

### Shared Session and Mode Boundary

Modes are different interaction surfaces around agent execution, not separate descriptions of the agent’s purpose. The interactive implementation explicitly delegates business logic to `AgentSession`; the CLI entry point imports `createAgentSession` alongside the mode option types. [packages/coding-agent/src/modes/interactive-mode.ts:1-4]()[packages/coding-agent/src/main.ts:82-109]()

```mermaid
flowchart TD
    subgraph Entry["\"CLI and Session Entry\""]
        Main["\"packages/coding-agent/src/main.ts\""]
        CreateSession["\"createAgentSession\""]
    end
    subgraph Interfaces["\"Interaction Interfaces\""]
        Interactive["\"InteractiveMode\""]
        RPC["\"RpcModeOptions\""]
        ACP["\"acp mode\""]
        Print["\"PrintModeOptions\""]
    end
    Session["\"AgentSession\""]
    Main --> CreateSession
    Main --> Interactive
    Main --> RPC
    Main --> ACP
    Main --> Print
    Interactive --> Session
```

Sources: `packages/coding-agent/src/main.ts`, `packages/coding-agent/src/modes/interactive-mode.ts`

## Interactive Mode

Interactive mode is the terminal-first option. Its implementation identifies TUI rendering and user interaction as its responsibilities, with business logic delegated to `AgentSession`. [packages/coding-agent/src/modes/interactive-mode.ts:1-4]() Use it for ongoing, hands-on work. For details on controllers, transcript rendering, status lines, and navigation, see [Interactive Mode](#5.2).

Sources: `packages/coding-agent/src/modes/interactive-mode.ts`

## RPC Mode

RPC mode is the protocol-facing option for clients that need to control or observe the agent programmatically. The entry point imports `RpcModeOptions` and `claimRpcInput`. [packages/coding-agent/src/main.ts:84-87]() For protocol framing, event streaming, and the Python client library, see [RPC Mode](#5.5).

Sources: `packages/coding-agent/src/main.ts`

## ACP Mode

ACP is the Agent Client Protocol mode, intended for integrations that speak ACP. For details of the agent adapter, event mapping, permission bridging, and editor integration, see [ACP Mode](#5.6). [packages/coding-agent/src/main.ts:82-109]()

Sources: `packages/coding-agent/src/main.ts`

## Print Mode

Print mode is the non-interactive path for scripting and automation, importing `PrintModeOptions` in the main CLI entry point. [packages/coding-agent/src/main.ts:82-85]() For single-shot execution behavior and output formats, see [Print Mode](#5.7).

Sources: `packages/coding-agent/src/main.ts`

## Collab — Live Session Sharing

Collaboration is an interactive-session feature involving relay architecture and guest TUI rendering. The interactive implementation imports `CollabController` and related modules. [packages/coding-agent/src/modes/interactive-mode.ts:76-81]() For real-time session sharing, encrypted room links, and wire protocols, see [Collab — Live Session Sharing](#5.8).

Sources: `packages/coding-agent/src/modes/interactive-mode.ts`, `packages/coding-agent/src/slash-commands/builtin-registry.ts`

## Links to Child Pages

For implementation details and operational guidance, see:

- [Command-Line Options](#5.1) — CLI arguments, flag tables, extension flags, subcommands (gc, update, install, share, worktree, stats, models), env vars.
- [Interactive Mode](#5.2) — InteractiveMode orchestration, controllers (input, event, selector, command), transcript rendering, status line, navigation.
- [Slash Commands](#5.3) — Built-in slash commands, builtin registry, custom commands.
- [Keyboard Shortcuts](#5.4) — Keyboard shortcuts, keybinding customization, keybindings.json format, migration, custom editor bindings.
- [RPC Mode](#5.5) — JSON-based RPC protocol, framing, event streaming, extension UI context, Python omp-rpc client library.
- [ACP Mode](#5.6) — Agent Client Protocol mode: acp-agent, event mapper, lazy startup, permission bridging, editor integration.
- [Print Mode](#5.7) — Single-shot execution mode for scripting and CI/CD, including output formats.
- [Collab — Live Session Sharing](#5.8) — /collab real-time session sharing: relay architecture, encrypted room links, guest TUI rendering, collab-web React client, wire package.
- [Client SDKs (Go, Python, Rust)](#5.9) — sdk/ directory: omp-rpc client libraries for Go, Python and Rust driving the agent over RPC mode — package layout, connection setup, event types, version compatibility with rpc-types.

Sources: `packages/coding-agent/src/main.ts`, `packages/coding-agent/src/modes/interactive-mode.ts`, `packages/coding-agent/src/slash-commands/builtin-registry.ts`

---

