<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/qa/deep-interview-phase-1-validation.md](docs/qa/deep-interview-phase-1-validation.md)
- [src/cli/__tests__/detached-launch-diagnostics-3578.test.ts](src/cli/__tests__/detached-launch-diagnostics-3578.test.ts)
- [src/cli/__tests__/detached-leader-teardown.test.ts](src/cli/__tests__/detached-leader-teardown.test.ts)
- [src/cli/__tests__/error-handling-warnings.test.ts](src/cli/__tests__/error-handling-warnings.test.ts)
- [src/cli/__tests__/exec.test.ts](src/cli/__tests__/exec.test.ts)
- [src/cli/__tests__/index.test.ts](src/cli/__tests__/index.test.ts)
- [src/cli/__tests__/launch-fallback.test.ts](src/cli/__tests__/launch-fallback.test.ts)
- [src/cli/__tests__/windows-popup-loop-contract.test.ts](src/cli/__tests__/windows-popup-loop-contract.test.ts)
- [src/cli/index.ts](src/cli/index.ts)
- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)
- [src/team/__tests__/tmux-test-fixture.test.ts](src/team/__tests__/tmux-test-fixture.test.ts)
- [src/team/__tests__/tmux-test-fixture.ts](src/team/__tests__/tmux-test-fixture.ts)

</details>



## Purpose and Scope

This page provides an architectural overview of the oh-my-codex system. It explains the system's design philosophy, identifies the major architectural layers and components, and describes how oh-my-codex wraps and extends the OpenAI Codex CLI without forking it.

For detailed information on specific subsystems, see the child pages:
- **System Components**: Overview of major subsystems: CLI, team runtime, MCP servers, hooks, state management, and their relationships. For details, see [System Components](#3.1).
- **CLI and Launcher**: Deep dive into `omx` CLI entry points, command dispatch, argument normalization, and launch policies. For details, see [CLI and Launcher](#3.2).
- **Session Lifecycle**: Explain `preLaunch`, `runCodex`, and `postLaunch` phases, session state tracking, and cleanup procedures. For details, see [Session Lifecycle](#3.3).
- **Integration with Codex CLI**: How OMX wraps and enhances Codex CLI: model instructions injection, `config.toml` management, and environment setup. For details, see [Integration with Codex CLI](#3.4).

Sources: [package.json:3-4](), [src/cli/index.ts:24-54]()

---

## Design Philosophy

oh-my-codex is designed as a **non-invasive operational runtime** layered around the Codex CLI [package.json:3-4](). It does not fork or modify the Codex binary. Instead, it:

1.  **Extends via environment and configuration**: Uses Codex's configuration file (`config.toml`) and command-line arguments to inject functionality [src/cli/index.ts:129-131]().
2.  **Orchestrates via guidance documents**: Injects an `AGENTS.md` file that provides orchestration instructions to the language model [src/hooks/agents-overlay.ts:100-105]().
3.  **Monitors via post-turn hooks**: Uses Codex's `notify` hook to process agent turns and implement automation features like auto-nudge [src/cli/index.ts:190-192]().
4.  **Persists via state files**: Uses file-based state management to coordinate between the CLI, tmux workers, and MCP servers [src/mcp/state-paths.ts:67-70]().

This design allows oh-my-codex to add sophisticated multi-agent orchestration while remaining compatible with Codex CLI updates.

Sources: [package.json:3-4](), [src/cli/index.ts:129-131](), [src/hooks/agents-overlay.ts:100-105](), [src/cli/index.ts:190-192](), [src/mcp/state-paths.ts:67-70]()

---

## Architectural Layers

The system is organized into distinct planes, reflecting a separation between control flow, capability extension, state persistence, and reactive automation.

### System Architecture Diagram

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        CLI["omx CLI<br/>dist/cli/omx.js<br/>main()"]
    end
    
    subgraph Orchestration["Orchestration Layer"]
        Launch["Launch System<br/>src/cli/index.ts<br/>resolveCliInvocation()"]
        AgentsMD["AGENTS.md<br/>Operating Contract<br/>src/hooks/agents-overlay.ts"]
    end
    
    subgraph Execution["Execution Plane"]
        CodexCLI["Codex CLI<br/>Single Agent Mode<br/>spawnPlatformCommandSync"]
        TeamRuntime["Team Runtime<br/>src/team/runtime.ts<br/>startTeam()"]
        Sparkshell["Sparkshell<br/>src/cli/sparkshell.ts<br/>Native Helper"]
    end
    
    subgraph State["State Management Plane"]
        StatePaths["State Paths<br/>src/mcp/state-paths.ts<br/>getStateDir()"]
        SessionState["Session State<br/>src/hooks/session.ts<br/>readSessionState()"]
    end
    
    subgraph MCP["MCP Services Layer"]
        CodeIntel["Code Intel Server<br/>omx_code_intel"]
        Memory["Memory Server<br/>omx_memory"]
        Trace["Trace Server<br/>omx_trace"]
        SDK["MCP SDK<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph Integration["Integration & Extension Layer"]
        NotifyHook["Notify Hook<br/>src/cli/index.ts<br/>resolveNotifyHookScript()"]
        Tmux["Tmux Integration<br/>src/team/tmux-session.ts<br/>createTeamSession()"]
    end
    
    CLI -->|dispatch| Launch
    Launch -->|single mode| CodexCLI
    Launch -->|team mode| TeamRuntime
    
    AgentsMD -.->|guidance| CodexCLI
    
    Launch -->|resolve| StatePaths
    Launch -->|track| SessionState
    
    CodexCLI -->|tools| CodeIntel
    CodexCLI -->|persistence| Memory
    CodexCLI -->|observability| Trace
    
    CodeIntel & Memory & Trace -->|protocol| SDK
    
    TeamRuntime -->|coordinate| Tmux
    
    CodexCLI -->|hook events| NotifyHook
    NotifyHook -->|inject| Tmux
```
Sources: [src/cli/index.ts:24-54](), [src/team/runtime.ts:34-46](), [src/mcp/state-paths.ts:67-70](), [src/team/tmux-session.ts:43-56](), [src/cli/index.ts:130-132](), [package.json:97-98]()

### Plane 1: User Interface Layer
The `omx` CLI serves as the primary entry point [package.json:7-9](). It resolves commands via `resolveCliInvocation` and delegates to specialized handlers like `teamCommand`, `hudCommand`, or `autoresearchCommand` [src/cli/index.ts:24-54]().

Sources: [package.json:7-9](), [src/cli/index.ts:24-54]()

### Plane 2: Orchestration Layer
This layer prepares the "Operating Contract" for the LLM. It generates a session-specific `AGENTS.md` overlay using `generateOverlay()` that combines base templates with real-time project state [src/hooks/agents-overlay.ts:100-105]().

Sources: [src/hooks/agents-overlay.ts:100-105]()

### Plane 3: Execution Plane
OMX supports multiple execution modes:
- **Single Agent**: Standard Codex CLI wrapped with OMX enhancements.
- **Team Mode**: Parallel worker panes managed via `tmux` using `teamCommand()` and the `TeamRuntime` [src/cli/index.ts:28](), [src/team/runtime.ts:34-46]().
- **Native Helpers**: Rust-based components like `omx-sparkshell` for high-performance output summarization and `omx-explore-harness` for sandboxed read-only tasks [package.json:11-14](), [Cargo.lock:42-79]().

Sources: [src/cli/index.ts:28](), [src/team/runtime.ts:34-46](), [package.json:11-14](), [Cargo.lock:42-79]()

### Plane 4: State Management Plane
State is persisted in the `.omx/` directory [src/mcp/state-paths.ts:67-70](). This includes session metadata managed by `readSessionState` and mode-specific state files [src/cli/index.ts:107-111]().

Sources: [src/mcp/state-paths.ts:67-70](), [src/cli/index.ts:107-111]()

### Plane 5: MCP Services Layer
A suite of Model Context Protocol (MCP) servers provides tools for state manipulation and cross-agent coordination [package.json:97-98](). These servers include `omx_memory` for persistent project directives and `omx_code_intel` for LSP-like diagnostics [src/cli/index.ts:132]().

Sources: [package.json:97-98](), [src/cli/index.ts:132]()

### Plane 6: Integration & Extension Layer
The `notify-hook` system acts as a reactive controller, firing after agent turns to detect stalls, update heartbeats, and manage session lifecycle [src/cli/index.ts:190-192]().

Sources: [src/cli/index.ts:190-192]()

---

## Launch Request Flow

The following diagram traces a launch request from user input through Codex execution, mapping system names to code entities.

### Single-Agent Launch Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI["omx CLI<br/>src/cli/index.ts"]
    participant Launcher["Launcher Logic<br/>src/cli/index.ts"]
    participant Overlay["agents-overlay.ts<br/>generateOverlay()"]
    participant Codex["Codex CLI<br/>spawnPlatformCommandSync"]
    participant Hook["notify-hook.js<br/>resolveNotifyHookScript()"]

    User->>CLI: omx --xhigh --madmax
    CLI->>Launcher: resolveCliInvocation()
    
    Note over Launcher: Phase 1: Pre-Launch
    Launcher->>Launcher: normalizeCodexLaunchArgs()
    Launcher->>Overlay: generateOverlay()
    Launcher->>Launcher: writeSessionStart()
    
    Note over Launcher: Phase 2: Execution
    Launcher->>Codex: spawn(codex, ["-c", "model_instructions_file=..."])
    
    loop Turn Loop
        Codex->>Hook: notify-hook execution
        Hook->>Hook: Turn processing / auto-nudge
    end
    
    Codex-->>Launcher: Process Exit
    
    Note over Launcher: Phase 3: Post-Launch
    Launcher->>Launcher: writeSessionEnd()
    Launcher->>Overlay: removeSessionModelInstructionsFile()
```
Sources: [src/cli/index.ts:190-192](), [src/hooks/agents-overlay.ts:100-105](), [src/hooks/session.ts:107-111](), [src/cli/__tests__/index.test.ts:11-16]()

---

## Key System Components

| Component | Code Identifier | Responsibility |
| :--- | :--- | :--- |
| **CLI Entry** | `omx.js` | Main binary entry point [package.json:8](). |
| **Argument Normalizer** | `normalizeCodexLaunchArgs` | Maps flags like `--madmax` to Codex-native bypasses [src/cli/__tests__/index.test.ts:11-15](). |
| **Config Repair** | `repairConfigIfNeeded` | Ensures `config.toml` is healthy and contains OMX configurations [src/cli/index.ts:130](). |
| **Team Command** | `teamCommand` | Entry point for spawning parallel worker panes in tmux [src/cli/index.ts:28](). |
| **Native Runtime** | `omx-runtime-core` | Rust-based authority and dispatch primitives [Cargo.lock:66-72](). |

Sources: [package.json:8](), [src/cli/index.ts:130](), [src/cli/__tests__/index.test.ts:11-15](), [src/cli/index.ts:28](), [Cargo.lock:66-72]()

---

