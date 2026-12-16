<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 5 Hook System · fetched 2026-11-19 -->

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/omo-codex/plugin/hooks/post-compact-resetting-git-bash-mcp-reminder.json](packages/omo-codex/plugin/hooks/post-compact-resetting-git-bash-mcp-reminder.json)
- [packages/omo-codex/plugin/hooks/post-compact-resetting-lsp-diagnostics-cache.json](packages/omo-codex/plugin/hooks/post-compact-resetting-lsp-diagnostics-cache.json)
- [packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json](packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json)
- [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json](packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json)
- [packages/omo-codex/plugin/hooks/post-tool-use-checking-lsp-diagnostics.json](packages/omo-codex/plugin/hooks/post-tool-use-checking-lsp-diagnostics.json)
- [packages/omo-codex/plugin/hooks/post-tool-use-matching-project-rules.json](packages/omo-codex/plugin/hooks/post-tool-use-matching-project-rules.json)
- [packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json](packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json)
- [packages/omo-codex/plugin/hooks/pre-tool-use-recommending-git-bash-mcp.json](packages/omo-codex/plugin/hooks/pre-tool-use-recommending-git-bash-mcp.json)
- [packages/omo-codex/plugin/hooks/session-start-checking-auto-update.json](packages/omo-codex/plugin/hooks/session-start-checking-auto-update.json)
- [packages/omo-codex/plugin/hooks/session-start-loading-project-rules.json](packages/omo-codex/plugin/hooks/session-start-loading-project-rules.json)
- [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json](packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json)

</details>



## Purpose and Scope

The hook system connects lifecycle events—such as session start, tool use, and compaction—to actions that support orchestration and integration. This page summarizes the hook tiers, event lifecycle, and disabling hooks; the linked child pages cover each area in detail.

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17](), [packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json:1-18](), [packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json:1-18]()

---

## System Overview

Hooks are organized by responsibility, with core hooks covering session, tool-guard, and transform behavior, and separate categories for continuation and notifications. The Codex adapter also declares hooks as event-specific command entries, with optional matchers and timeouts. For details on the core composition model, see [Core Hooks](#5.1); for the other categories, see [Continuation Hooks](#5.2) and [Session Notifications](#5.3).

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17](), [packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json:1-18](), [packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json:1-18]()

### Hook Event Examples

| Event | Example responsibility | Example hook descriptor |
|---|---|---|
| `SessionStart` | Record session telemetry, check for updates, or load project rules | `session-start-recording-session-telemetry.json`, `session-start-checking-auto-update.json`, `session-start-loading-project-rules.json` |
| `PreToolUse` | Enforce a goal budget or recommend Git Bash MCP for `Bash` | `pre-tool-use-enforcing-unlimited-goal-budget.json`, `pre-tool-use-recommending-git-bash-mcp.json` |
| `PostToolUse` | Check comments, match project rules, or run LSP diagnostics after relevant tools | `post-tool-use-checking-comments.json`, `post-tool-use-matching-project-rules.json`, `post-tool-use-checking-lsp-diagnostics.json` |
| `PostCompact` | Reset Git Bash reminders, LSP diagnostics cache, or project rule cache | `post-compact-resetting-git-bash-mcp-reminder.json`, `post-compact-resetting-lsp-diagnostics-cache.json`, `post-compact-resetting-project-rule-cache.json` |

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17](), [packages/omo-codex/plugin/hooks/session-start-checking-auto-update.json:1-18](), [packages/omo-codex/plugin/hooks/session-start-loading-project-rules.json:1-17](), [packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json:1-18](), [packages/omo-codex/plugin/hooks/pre-tool-use-recommending-git-bash-mcp.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-matching-project-rules.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-lsp-diagnostics.json:1-18](), [packages/omo-codex/plugin/hooks/post-compact-resetting-git-bash-mcp-reminder.json:1-18](), [packages/omo-codex/plugin/hooks/post-compact-resetting-lsp-diagnostics-cache.json:1-18](), [packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json:1-18]()

### Hook Lifecycle

Codex hook descriptors associate an event with one or more command hooks. Entries can specify a `matcher`, a `timeout`, a `statusMessage`, and a Windows-specific command. For example, `SessionStart` runs telemetry and update-check commands; `PreToolUse` can match `create_goal` or `Bash`; and `PostToolUse` can match editing tools. The event and matcher determine when the configured command is invoked.

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17](), [packages/omo-codex/plugin/hooks/session-start-checking-auto-update.json:1-18](), [packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json:1-18](), [packages/omo-codex/plugin/hooks/pre-tool-use-recommending-git-bash-mcp.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json:1-18]()

#### Lifecycle: Natural Language to Code Entities

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    A["A session starts"]
    B["A goal is created"]
    C["The user edits code"]
    D["The session is compacted"]
  end
  subgraph "CodeEntitySpace"
    A --> E["SessionStart"]
    E --> F["session-start-recording-session-telemetry.json"]
    E --> G["session-start-checking-auto-update.json"]
    B --> H["PreToolUse"]
    H --> I["pre-tool-use-enforcing-unlimited-goal-budget.json"]
    C --> J["PostToolUse"]
    J --> K["post-tool-use-checking-comments.json"]
    C --> L["post-tool-use-checking-lsp-diagnostics.json"]
    D --> M["PostCompact"]
    M --> N["post-compact-resetting-project-rule-cache.json"]
  end
```

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17](), [packages/omo-codex/plugin/hooks/session-start-checking-auto-update.json:1-18](), [packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-lsp-diagnostics.json:1-18](), [packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json:1-18]()

#### Tool Matching: Natural Language to Code Entities

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    A["Run Bash"]
    B["Apply a patch"]
    C["Write or edit a file"]
  end
  subgraph "CodeEntitySpace"
    A --> D["PreToolUse"]
    D --> E["matcher: ^Bash$"]
    E --> F["pre-tool-use-recommending-git-bash-mcp.json"]
    B --> G["PostToolUse"]
    G --> H["matcher: ^apply_patch$"]
    H --> I["post-tool-use-matching-project-rules.json"]
    C --> J["PostToolUse"]
    J --> K["matcher: editing tool names"]
    K --> L["post-tool-use-checking-comments.json"]
    K --> M["post-tool-use-checking-lsp-diagnostics.json"]
  end
```

Sources: [packages/omo-codex/plugin/hooks/pre-tool-use-recommending-git-bash-mcp.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-matching-project-rules.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-lsp-diagnostics.json:1-18]()

---

## Core Hooks

Core hooks group session hooks, tool guards, and transforms into the primary runtime extension points. The broader composition model and the role of each tier are covered in [Core Hooks](#5.1).

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17](), [packages/omo-codex/plugin/hooks/pre-tool-use-enforcing-unlimited-goal-budget.json:1-18](), [packages/omo-codex/plugin/hooks/post-tool-use-checking-comments.json:1-18]()

---

## Continuation Hooks

Continuation hooks cover behavior related to continued work, background activity, and compaction. For details on `todoContinuationEnforcer` (Boulder), `atlasHook`, `backgroundNotificationHook`, and compaction hooks, see [Continuation Hooks](#5.2).

Sources: [packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json:1-18](), [packages/omo-codex/plugin/hooks/post-compact-resetting-lsp-diagnostics-cache.json:1-18]()

---

## Session Notifications

Session notifications address notification behavior and session activity, including idle detection and grace periods. For the notification system and `prompt-async-gate`, see [Session Notifications](#5.3).

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17]()

---

## Creating Custom Hooks

Custom hooks can follow the `createXXXHook` factory pattern or use Codex’s `hooks.json` contract. For implementation guidance and contract details, see [Creating Custom Hooks](#5.4).

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17]()

---

## Disabling Hooks

The `disabled_hooks` setting is the configuration mechanism for selectively disabling hooks. Consult [Disabling Features](#6.3) for the configuration reference and [Configuration Reference](#6) for the surrounding `omo.jsonc` settings.

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17]()

---

## Related Documentation

- [Core Hooks](#5.1) — Session hooks, tool guard hooks, transform hooks, and the composition model.
- [Continuation Hooks](#5.2) — Boulder, Atlas, background notification, and compaction hooks.
- [Session Notifications](#5.3) — Session notification behavior and idle handling.
- [Creating Custom Hooks](#5.4) — Hook factories and the Codex `hooks.json` contract.
- [Disabling Features](#6.3) — Configuration options, including disabled hooks.

Sources: [packages/omo-codex/plugin/hooks/session-start-recording-session-telemetry.json:1-17](), [packages/omo-codex/plugin/hooks/post-compact-resetting-project-rule-cache.json:1-18]()

---

