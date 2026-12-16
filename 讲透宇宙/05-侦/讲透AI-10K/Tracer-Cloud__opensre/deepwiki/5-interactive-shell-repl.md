<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 5 Interactive Shell (REPL) · fetched 2026-11-19 -->

# Interactiveshell (REPL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/prompts/grounding/provider.py](core/agent_harness/prompts/grounding/provider.py)
- [core/agent_harness/spi/__init__.py](core/agent_harness/spi/__init__.py)
- [core/agent_harness/spi/accounting.py](core/agent_harness/spi/accounting.py)
- [core/agent_harness/spi/session_state.py](core/agent_harness/spi/session_state.py)
- [integrations/llm_cli/AGENTS.md](integrations/llm_cli/AGENTS.md)
- [integrations/llm_cli/env_overrides.py](integrations/llm_cli/env_overrides.py)
- [integrations/llm_cli/registry.py](integrations/llm_cli/registry.py)
- [integrations/llm_cli/subprocess_env.py](integrations/llm_cli/subprocess_env.py)
- [surfaces/interactive_shell/AGENTS.md](surfaces/interactive_shell/AGENTS.md)
- [surfaces/interactive_shell/controller.py](surfaces/interactive_shell/controller.py)
- [surfaces/interactive_shell/main.py](surfaces/interactive_shell/main.py)
- [surfaces/interactive_shell/runtime/AGENTS.md](surfaces/interactive_shell/runtime/AGENTS.md)
- [surfaces/interactive_shell/runtime/core/turn_detection.py](surfaces/interactive_shell/runtime/core/turn_detection.py)
- [surfaces/interactive_shell/session/session.py](surfaces/interactive_shell/session/session.py)
- [surfaces/interactive_shell/session/terminal_session.py](surfaces/interactive_shell/session/terminal_session.py)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [tests/integrations/llm_cli/test_pi_adapter.py](tests/integrations/llm_cli/test_pi_adapter.py)

</details>



## Purpose and Scope

The OpenSRE Interactive Shell (REPL) is an asynchronous, zero-exit terminal environment located under `surfaces/interactive_shell/` [surfaces/interactive_shell/AGENTS.md:1-11](). It ties together entrypoint bootstrapping (`main.py`) [surfaces/interactive_shell/main.py:1-69](), runtime orchestration (`controller.py`) [surfaces/interactive_shell/controller.py:170-185](), terminal-specific session state (`Session` and `TerminalSession`) [surfaces/interactive_shell/session/session.py:18-32](), and command registries. 

This page serves as a high-level parent overview of the interactive shell subsystem. For deep technical implementation details, refer to the child pages below:
- [Terminal UI & Rendering](#5.1)
- [Shell Runtime & Turn Execution](#5.2)
- [Slash Command Registry](#5.3)
- [Shell Sessions, Resume & Account Gate](#5.4)

---

## Big Picture: Subsystem Architecture

The interactive shell coordinates multiple decoupled subsystems—terminal UI rendering, event loop scheduling, ReAct agent harness turns, and slash command routing—while maintaining responsiveness for users investigating incidents or managing infrastructure.

```mermaid
graph TD
    EntryPoint["surfaces/interactive_shell/main.py:run_repl_async"] --> Controller["InteractiveShellController"]
    Controller --> TurnHost["surfaces/interactive_shell/runtime/turn_host.py"]
    Controller --> UI["surfaces/interactive_shell/ui/terminal_ui.py"]
    TurnHost --> ShellTurn["surfaces/interactive_shell/runtime/shell_turn_execution.py"]
    ShellTurn --> Harness["core.agent_harness.turns.orchestrator.run_turn"]
    Controller --> SlashRegistry["surfaces/interactive_shell/command_registry/"]
    Controller --> State["surfaces/interactive_shell/runtime/core/state.py:ReplState"]
```
*Sources: [surfaces/interactive_shell/main.py:61-142](), [surfaces/interactive_shell/controller.py:170-198](), [surfaces/interactive_shell/runtime/AGENTS.md:62-97]()*

---

## 5.1 Terminal UI & Rendering

The terminal presentation layer relies on `prompt_toolkit` and Rich to handle live streaming output, multi-line prompt composition (`PromptBuilder`), status spinners, transcript stores, and interactive choice menus. It abstracts theme palettes and manages scrollback safety.

For details on prompt sessions, composers, render regions, streaming buffers, action rendering, and themes, see [Terminal UI & Rendering](#5.1).

*Sources: [surfaces/interactive_shell/AGENTS.md:16-28](), [surfaces/interactive_shell/runtime/AGENTS.md:26-30]*

---

## 5.2 Shell Runtime & Turn Execution

The runtime tier coordinates background workers, asynchronous turn queues, loop scheduling, and startup sequences (including account gates and demo pickers). It binds shell-specific adapters to the core agent harness (`core.agent_harness`), executing ReAct loops while honoring cooperative cancellation and concurrency locks.

For details on turn execution flows, action turn hosts, subprocess runners, and warmup sequences, see [Shell Runtime & Turn Execution](#5.2).

*Sources: [surfaces/interactive_shell/main.py:21-34](), [surfaces/interactive_shell/controller.py:59-72](), [surfaces/interactive_shell/runtime/AGENTS.md:38-60]*

---

## 5.3 Slash Command Registry

Slash commands provide structured controls and shortcut actions within the REPL. The `SLASH_COMMANDS` registry manages dispatch, argument validation, and interactive integrations/tools browsers. It also enforces REPL-to-CLI parity via the `MCP_BY_COMMAND` catalog.

For details on exclusive-stdin menu commands, custom command handlers, and help suggestions, see [Slash Command Registry](#5.3).

*Sources: [surfaces/interactive_shell/AGENTS.md:46-105]*

---

## 5.4 Shell Sessions, Resume & Account Gate

Session management bridges persistent session state (`SessionCore` combined with `TerminalSession`) with interactive shell workflows. It handles session resumes (`/resume`, `/new`), prompt history logs, the sign-in gate, and telemetry capture (`turn_outcome_recorder`).

For details on resume scenarios, pickers, and prompt log lifecycles, see [Shell Sessions, Resume & Account Gate](#5.4).

*Sources: [surfaces/interactive_shell/session/session.py:18-54](), [surfaces/interactive_shell/session/terminal_session.py:65-106]*

---

## Natural Language to Code Entity Mapping

The following diagram bridges user intent (natural language prompts or slash commands) to concrete code entities within the interactive shell subsystem:

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Main as "surfaces/interactive_shell/main.py:run_repl_async"
    participant Ctrl as "InteractiveShellController"
    participant Host as "runtime.turn_host.run_agent_turn"
    participant Exec as "runtime.shell_turn_execution.execute_shell_turn"
    participant Harness as "core.agent_harness.turns.orchestrator.run_turn"

    User->>Main: "Investigate gateway error 500"
    Main->>Ctrl: start_interactive_shell()
    Ctrl->>Host: run_agent_turn(runtime, text)
    Host->>Exec: execute_shell_turn(runtime, text)
    Exec->>Harness: run_turn(session, text)
    Harness-->>Exec: Agent turn outcome
    Exec-->>Host: Rendered response
    Host-->>Ctrl: Turn complete
```
*Sources: [surfaces/interactive_shell/main.py:61-142](), [surfaces/interactive_shell/controller.py:170-200](), [surfaces/interactive_shell/runtime/AGENTS.md:62-97]*

---

