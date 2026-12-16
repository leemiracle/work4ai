<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 4 Agent Sessions and Workflows · fetched 2026-11-19 -->

# Agent Sessions and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)

</details>



## Purpose and Scope

This page provides a high-level overview of how agent sessions are created, advanced, approved, and reviewed across the API, daemon, and UI layers within the HumanLayer (RIPTIDE) monorepo. 

As a parent page, this document summarizes core concepts and links to detailed child pages for each sub-topic. For comprehensive technical details, consult the corresponding child pages:
- [Session Lifecycle](#4.1)
- [Auto-Advance Engine](#4.2)
- [Approvals and Human Oversight](#4.3)
- [RPI Workflow Skills](#4.4)
- [Agent Plugins and Extensions](#4.5)

---

## 4.1 Session Lifecycle

Agent sessions in RIPTIDE represent individual runs of coding agents (such as Claude Code, Codex, OpenCode, or Pi) bound to tasks and project worktrees. Sessions are initiated from tasks via API calls to the daemon, which spawns the underlying agent process, monitors execution, records conversation events, and transitions states until reaching terminal conditions or pausing at `ready_for_input`.

For a thorough breakdown of session states, daemon-side process spawning, status transitions, and automated session summarization, see [Session Lifecycle](#4.1).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

## 4.2 Auto-Advance Engine

The auto-advance engine automatically launches subsequent RPI (Research-Plan-Implement) workflow sessions when a completed session reaches `ready_for_input` and the corresponding task or user setting is enabled. 

### Backend Flow and Transition Logic

The backend evaluation engine checks task configurations, user settings, and worktree timing overrides before triggering downstream sessions [.agents/context-shards/auto-advance.md:1-51]().

```mermaid
flowchart TD
    A["SessionBecomesReadyForInput"] --> B["checkAutoAdvance"]
    B --> C["LoadSessionTaskAndSettings"]
    C --> D["ResolveEffectiveFlags"]
    D --> E["IterateTransitionTable"]
    E --> F{"FlagEnabled"}
    F -- "no" --> E
    F -- "yes" --> G{"SessionHasSourceLabel"}
    G -- "no" --> E
    G -- "yes" --> H{"CompletionDetected"}
    H -- "artifact or next-step" --> I{"DedupSessionExists"}
    H -- "no" --> E
    I -- "yes" --> E
    I -- "no" --> J["CreateNextLaunchSession"]
```
Sources: [.agents/context-shards/auto-advance.md:15-30]()

### Auto-Advance Transition Table

| Flag | Source Label | Default Destination | Skill |
| --- | --- | --- | --- |
| `auto_advance_questions_to_research` | `rpi:research-questions` | `rpi:research` | `rpi:create-research` |
| `auto_advance_research_to_design` | `rpi:research` | `rpi:design` | `rpi:create-design-discussion` |
| `auto_advance_plan_to_worktree` | `rpi:plan` | `rpi:worktree-setup` | `rpi:setup-worktree` |
| `auto_advance_worktree_to_implementation` | `rpi:worktree-setup` | `rpi:implementation` | `rpi:implement-plan` |
| `auto_advance_implementation_to_pr` | `rpi:implementation` | `rpi:describe-pr` | `rpi:describe-pr` |

Sources: [.agents/context-shards/auto-advance.md:32-40]()

### Natural Language Space to Code Entity Space

```mermaid
flowchart LR
    NL["NaturalLanguageAutoAdvanceToggle"] --> UI["SidebarWidgetAutoAdvance.tsx"]
    UI --> Lib["workflow-auto-advance.ts"]
    Lib --> API["check-auto-advance.ts"]
    API --> DB["DatabaseTaskAndUserSettings"]
```
Sources: [.agents/context-shards/auto-advance.md:7-11]()

For full details on transition tables, worktree timing overrides (`now`, `later`, `never`), and UI visibility logic via `getVisibleAutoAdvanceToggles`, see [Auto-Advance Engine](#4.2).

Sources: [.agents/context-shards/auto-advance.md:42-76](), [apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts](), [apps/riptide-ui/src/lib/workflow-auto-advance.ts](), [apps/riptide-ui/src/components/sidebar-widget/SidebarWidgetAutoAdvance.tsx](), [apps/riptide-ui/src/routes/_app/tasks/$taskId.tsx]()

---

## 4.3 Approvals and Human Oversight

When coding agents request permissions to execute sensitive tool calls, the requests flow through the `riptide-api` approvals domain to human oversight surfaces in the web and desktop UI. Humans can review parameters, grant approvals, deny requests, or leave feedback.

For details on how tool-permission requests are routed and handled, see [Approvals and Human Oversight](#4.3).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

## 4.4 RPI Workflow Skills

The RPI (Research-Plan-Implement) framework is implemented via specialized skills located in `apps/riptide-rpi-claude-plugin`. These guide agents through research, design discussion, plan formulation, worktree setup, implementation, and PR description generation.

For details on stage transitions and artifact conventions, see [RPI Workflow Skills](#4.4).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

## 4.5 Agent Plugins and Extensions

External agent integrations are wrapped by plugins and extensions—including `apps/riptide-claude-code-plugin`, `riptide-opencode-plugin`, `apps/riptide-pi-extension`, and `apps/riptide-humanlayer-claude-plugin`. These plugins provide hooks that mirror external agent sessions into the HumanLayer ecosystem.

For details on plugin architecture and event hooks, see [Agent Plugins and Extensions](#4.5).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

