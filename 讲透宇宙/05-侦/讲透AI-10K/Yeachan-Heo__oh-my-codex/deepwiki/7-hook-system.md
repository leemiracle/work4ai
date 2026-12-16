<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 7 Hook System · fetched 2026-11-19 -->

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/codex-native-hooks.md](docs/codex-native-hooks.md)
- [src/config/__tests__/commit-lore-guard.test.ts](src/config/__tests__/commit-lore-guard.test.ts)
- [src/config/commit-lore-guard.ts](src/config/commit-lore-guard.ts)
- [src/hooks/__tests__/keyword-detector.test.ts](src/hooks/__tests__/keyword-detector.test.ts)
- [src/hooks/__tests__/notify-hook-session-scope.test.ts](src/hooks/__tests__/notify-hook-session-scope.test.ts)
- [src/hooks/__tests__/session.test.ts](src/hooks/__tests__/session.test.ts)
- [src/hooks/__tests__/sunset-routing-contract.test.ts](src/hooks/__tests__/sunset-routing-contract.test.ts)
- [src/hooks/keyword-detector.ts](src/hooks/keyword-detector.ts)
- [src/hooks/session.ts](src/hooks/session.ts)
- [src/hooks/sunset-stub.ts](src/hooks/sunset-stub.ts)
- [src/modes/__tests__/base-autoresearch-contract.test.ts](src/modes/__tests__/base-autoresearch-contract.test.ts)
- [src/scripts/__tests__/codex-native-hook.test.ts](src/scripts/__tests__/codex-native-hook.test.ts)
- [src/scripts/codex-native-hook.ts](src/scripts/codex-native-hook.ts)
- [src/scripts/codex-native-pre-post.ts](src/scripts/codex-native-pre-post.ts)
- [src/scripts/notify-hook.ts](src/scripts/notify-hook.ts)
- [src/scripts/notify-hook/state-io.ts](src/scripts/notify-hook/state-io.ts)
- [src/state/__tests__/workflow-transition.test.ts](src/state/__tests__/workflow-transition.test.ts)
- [src/state/workflow-transition-reconcile.ts](src/state/workflow-transition-reconcile.ts)
- [src/state/workflow-transition.ts](src/state/workflow-transition.ts)

</details>



**Purpose**: Overview of Codex native hooks and the notify-hook system for post-turn processing, auto-nudge, and team coordination [src/scripts/codex-native-hook.ts:1-73](), [src/scripts/notify-hook.ts:1-30]().

**Scope**: This is a parent page providing a high-level overview of the hook system architecture, native dispatching, turn processing, auto-nudge mechanics, team coordination, workflow transitions, and the plugin SDK surface. For detailed technical specifications, refer to the child sections below.

---

## 7.1. Codex Native Hooks

The native hook dispatcher (`[src/scripts/codex-native-hook.ts]`) intercepts official Codex CLI events such as `SessionStart`, `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `PreCompact`, and `Stop` [src/scripts/codex-native-hook.ts:120-145](), [docs/codex-native-hooks.md:72-79](). It normalizes payloads, registers hooks within `hooks.json`, and enforces safety guarantees including tool validation, lore commit checks, and conductor write guards [src/scripts/codex-native-hook.ts:146-178](), [src/scripts/codex-native-pre-post.ts:1-25]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        CodexEngine["Codex CLI Engine"]
        NativeDispatcher["src/scripts/codex-native-hook.ts"]
        PrePostValidators["src/scripts/codex-native-pre-post.ts"]
        SessionManager["src/hooks/session.ts"]
    end

    CodexEngine -->|"Fires Events"| NativeDispatcher
    NativeDispatcher -->|"Normalizes & Validates"| PrePostValidators
    NativeDispatcher -->|"Updates Bookkeeping"| SessionManager

    subgraph "Natural Language Space"
        EventMapping["Event Mapping & Payloads"]
        ToolSanitization["Pre/Post Tool Validation"]
        LoreGuard["Lore Commit & Conductor Guards"]
    end

    NativeDispatcher -.-> EventMapping
    PrePostValidators -.-> ToolSanitization
    NativeDispatcher -.-> LoreGuard
```

**Sources**: [src/scripts/codex-native-hook.ts:120-178](), [src/scripts/codex-native-pre-post.ts:1-25](), [src/hooks/session.ts:1-70]()

For details, see [Codex Native Hooks](#7.1).

---

## 7.2. notify-hook Overview

After each agent turn completes, Codex CLI invokes the notify-hook orchestrator (`[src/scripts/notify-hook.ts]`) [src/scripts/notify-hook.ts:3-19](). This component manages turn deduplication, distinguishes leader versus worker contexts, performs state I/O operations, and updates session metrics [src/scripts/notify-hook.ts:40-75]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        NotifyEntry["src/scripts/notify-hook.ts"]
        StateIO["src/scripts/notify-hook/state-io.js"]
        PayloadParser["src/scripts/notify-hook/payload-parser.js"]
        LogEngine["src/scripts/notify-hook/log.js"]
    end

    NotifyEntry -->|"Parses Payload"| PayloadParser
    NotifyEntry -->|"Reads/Writes State"| StateIO
    NotifyEntry -->|"Records Telemetry"| LogEngine

    subgraph "Natural Language Space"
        TurnDeduplication["Turn Deduplication"]
        LeaderWorkerContext["Leader vs Worker Context"]
        StateUpdates["Incremental State Updates"]
    end

    NotifyEntry -.-> TurnDeduplication
    StateIO -.-> StateUpdates
    PayloadParser -.-> LeaderWorkerContext
```

**Sources**: [src/scripts/notify-hook.ts:3-79](), [src/scripts/notify-hook/state-io.js:1-60]()

For details, see [notify-hook Overview](#7.2).

---

## 7.3. Auto-Nudge and Fallback Watcher

To prevent agents from stalling when asking for permission or lingering idle, the auto-nudge module (`[src/scripts/notify-hook/auto-nudge.ts]`) and fallback watcher (`[src/scripts/notify-fallback-watcher.ts]`) monitor agent activity [src/scripts/notify-hook/auto-nudge.ts:1-115](), [src/scripts/notify-fallback-watcher.ts:1-30](). They detect stall signatures, inject continuation prompts via tmux, govern nudge limits, and advance skill phases autonomously [src/scripts/notify-hook/auto-nudge.ts:111-135]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        FallbackDaemon["src/scripts/notify-fallback-watcher.ts"]
        AutoNudgeEngine["src/scripts/notify-hook/auto-nudge.ts"]
        TmuxInjector["src/scripts/notify-hook/tmux-injection.js"]
    end

    FallbackDaemon -->|"Triggers Watcher Loop"| AutoNudgeEngine
    AutoNudgeEngine -->|"Detects Stall Patterns"| TmuxInjector

    subgraph "Natural Language Space"
        StallDetection["Stall Pattern Detection"]
        TmuxInjection["Tmux Prompt Injection"]
        PhaseTransitions["Skill Phase Transitions"]
    end

    AutoNudgeEngine -.-> StallDetection
    TmuxInjector -.-> TmuxInjection
    FallbackDaemon -.-> PhaseTransitions
```

**Sources**: [src/scripts/notify-hook/auto-nudge.ts:1-135](), [src/scripts/notify-fallback-watcher.ts:1-40]()

For details, see [Auto-Nudge and Fallback Watcher](#7.3).

---

## 7.4. Team Coordination Hooks

Multi-agent team execution relies on coordination hooks (`[src/scripts/notify-hook/team-worker.js]`, `[src/scripts/notify-hook/team-dispatch.js]`, and `[src/scripts/notify-hook/team-leader-nudge.js]`) [src/scripts/notify-hook.ts:60-86](). These components process worker heartbeats, dispatch tasks across team channels, safeguard tmux panes, and detect leader staleness to prompt team leaders when necessary [src/scripts/notify-hook/team-leader-nudge.js:1-30](), [src/scripts/notify-hook/team-worker.js:1-40]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        TeamWorker["src/scripts/notify-hook/team-worker.js"]
        TeamDispatch["src/scripts/notify-hook/team-dispatch.js"]
        LeaderNudge["src/scripts/notify-hook/team-leader-nudge.js"]
    end

    TeamWorker -->|"Updates Heartbeats"| TeamDispatch
    TeamDispatch -->|"Queues Messages"| LeaderNudge

    subgraph "Natural Language Space"
        HeartbeatTracking["Worker Heartbeat Updates"]
        TaskDispatch["Team Dispatch & Mailbox"]
        StalenessMonitoring["Leader Staleness Detection"]
    end

    TeamWorker -.-> HeartbeatTracking
    TeamDispatch -.-> TaskDispatch
    LeaderNudge -.-> StalenessMonitoring
```

**Sources**: [src/scripts/notify-hook/team-worker.js:1-40](), [src/scripts/notify-dispatch.js](), [src/scripts/notify-hook/team-leader-nudge.js:1-30]()

For details, see [Team Coordination Hooks](#7.4).

---

## 7.5. Workflow Transitions and Input Locks

The workflow engine (`[src/state/workflow-transition.ts]`) evaluates transitions between active modes like autopilot, team, and ralph [src/state/workflow-transition.ts:67-135](). Concurrently, deep-interview input locks (`[src/hooks/keyword-detector.ts]`) block unauthorized approval inputs during requirement-gathering phases until explicit release conditions are met [src/hooks/keyword-detector.ts:110-189]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        TransitionEngine["src/state/workflow-transition.ts"]
        TransitionReconcile["src/state/workflow-transition-reconcile.ts"]
        KeywordDetector["src/hooks/keyword-detector.ts"]
    end

    TransitionEngine -->|"Evaluates State"| TransitionReconcile
    KeywordDetector -->|"Enforces Locks"| TransitionReconcile

    subgraph "Natural Language Space"
        WorkflowReconciliation["Transition Reconciliation"]
        DeepInterviewLock["Deep-Interview Input Lock"]
        ReleaseConditions["Blocked Inputs & Release"]
    end

    TransitionReconcile -.-> WorkflowReconciliation
    KeywordDetector -.-> DeepInterviewLock
    KeywordDetector -.-> ReleaseConditions
```

**Sources**: [src/state/workflow-transition.ts:67-162](), [src/state/workflow-transition-reconcile.ts:1-58](), [src/hooks/keyword-detector.ts:110-189]()

For details, see [Workflow Transitions and Input Locks](#7.5).

---

## 7.6. Hooks Extensibility and Plugin SDK

Users and plugin authors can extend native event processing using custom modules located at `.omx/hooks/*.mjs` [src/scripts/codex-native-hook.ts:140-145](). The plugin runtime SDK (`[src/hooks/extensibility/runtime.ts]`) exposes interfaces for tmux management, logging, state read/write, and core omx APIs (`[src/hooks/extensibility/types.ts]`) [src/scripts/codex-native-hook.ts:140-145]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        PluginRuntime["src/hooks/extensibility/runtime.ts"]
        EventBuilder["src/hooks/extensibility/events.ts"]
        HookTypes["src/hooks/extensibility/types.ts"]
    end

    PluginRuntime -->|"Constructs Envelopes"| EventBuilder
    EventBuilder -->|"Typed Dispatch"| HookTypes

    subgraph "Natural Language Space"
        PluginLoader[".omx/hooks/*.mjs Plugin System"]
        SDKSurface["SDK Surface: Tmux, Log, State, OMX APIs"]
        EventModel["Event Types & Enablement Model"]
    end

    PluginRuntime -.-> PluginLoader
    PluginRuntime -.-> SDKSurface
    HookTypes -.-> EventModel
```

**Sources**: [src/scripts/codex-native-hook.ts:140-145](), [src/hooks/extensibility/runtime.ts]()

For details, see [Hooks Extensibility and Plugin SDK](#7.6).

---

## Summary of Hook Components and State

| Subsystem | Primary Script | Core State File | Key Responsibility |
|-----------|----------------|-----------------|--------------------|
| **Native Hooks** | `src/scripts/codex-native-hook.ts` | `session.json` | Synchronous event interception and payload normalization |
| **Notify Hook** | `src/scripts/notify-hook.ts` | `team-state.json` | Post-turn orchestration and telemetry logging |
| **Auto-Nudge** | `src/scripts/notify-hook/auto-nudge.ts` | `skill-active-state.json` | Stall detection and tmux prompt injection |
| **Team Coordination**| `src/scripts/notify-hook/team-worker.js` | `manifest.v2.json` | Worker heartbeat tracking and mailbox dispatch |
| **Workflow Engine** | `src/state/workflow-transition.ts` | `*-state.json` | Mode transition evaluation and deep-interview locks |
| **Plugin SDK** | `src/hooks/extensibility/runtime.ts` | `.omx/hooks/*.mjs` | Extensible third-party hook loading and execution |

**Sources**: [src/scripts/codex-native-hook.ts:1-178](), [src/scripts/notify-hook.ts:1-100](), [src/state/workflow-transition.ts:1-162]()

---

