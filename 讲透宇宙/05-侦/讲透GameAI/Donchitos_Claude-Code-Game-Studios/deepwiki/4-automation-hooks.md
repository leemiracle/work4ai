<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 4 Automation Hooks · fetched 2026-11-12 -->

# Automation Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/hooks-reference.md
- .claude/hooks/notify.sh
- .claude/settings.json
- design/CLAUDE.md
- docs/CLAUDE.md
- src/.gitkeep
- src/CLAUDE.md

</details>



Automation hooks are the event-driven backbone of the Claude Code Game Studios template. Configured within `.claude/settings.json`, these 12 lifecycle hooks intercept specific system events to enforce project standards, maintain session state, and provide proactive guidance without manual user intervention [.claude/settings.json:34-158]().

By wiring bash scripts to events like `SessionStart`, `PreToolUse`, `SubagentStart`, and `PreCompact`, the system ensures that the agent remains context-aware and compliant with the studio's technical requirements throughout the development lifecycle [.claude/docs/hooks-reference.md:1-18]().

### Hook Architecture Overview

The automation system uses a trigger-matcher-action model defined in the project settings [.claude/settings.json:34-158](). When an event occurs, the system checks for a corresponding `matcher` (such as a specific tool name like `Bash` or `Write`) and executes the associated bash command [.claude/settings.json:54-58]().

#### Event-to-Code Mapping
The following diagram bridges the high-level system events to the specific shell scripts and configuration blocks in the codebase.

**System Event Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Session Begins"]
        Tool["Agent uses Tool"]
        Compact["Context Full"]
        End["Session Ends"]
        SubStart["Spawn Subagent"]
        Notify["System Alert"]
    end

    subgraph "Code Entity Space (settings.json)"
        SS[".hooks.SessionStart"]
        PTU[".hooks.PreToolUse"]
        POST[".hooks.PostToolUse"]
        PC[".hooks.PreCompact"]
        POC[".hooks.PostCompact"]
        STOP[".hooks.Stop"]
        SUB[".hooks.SubagentStart"]
        SUBS[".hooks.SubagentStop"]
        NOTI[".hooks.Notification"]
    end

    subgraph "Automation Scripts (.claude/hooks/)"
        H1["session-start.sh"]
        H2["detect-gaps.sh"]
        H3["validate-commit.sh"]
        H4["validate-push.sh"]
        H5["validate-assets.sh"]
        H6["pre-compact.sh"]
        H7["session-stop.sh"]
        H8["log-agent.sh"]
        H9["validate-skill-change.sh"]
        H10["notify.sh"]
        H11["post-compact.sh"]
        H12["log-agent-stop.sh"]
    end

    Start --> SS
    SS --> H1
    SS --> H2
    
    Tool --> PTU
    PTU -- "Matcher: Bash" --> H3
    PTU -- "Matcher: Bash" --> H4
    
    Tool --> POST
    POST -- "Matcher: Write|Edit" --> H5
    POST -- "Matcher: Write|Edit" --> H9
    
    Compact --> PC
    PC --> H6
    
    POC_Event["After Compact"] --> POC
    POC --> H11
    
    End --> STOP
    STOP --> H7
    
    SubStart --> SUB
    SUB --> H8
    
    SubStop_Event["Subagent Done"] --> SUBS
    SUBS --> H12

    Notify --> NOTI
    NOTI --> H10
```
**Sources:** [.claude/settings.json:34-158](), [.claude/docs/hooks-reference.md:5-18]()

---

### Session Lifecycle Hooks
Session hooks manage the "memory" and "health" of the project as the agent enters and exits the workspace. They are responsible for loading the current sprint context, recovering state from previous sessions, and ensuring the project hasn't diverged from its documentation [.claude/docs/hooks-reference.md:10-15]().

Key components include:
*   **Context Recovery:** `session-start.sh` loads active milestones and git activity [.claude/docs/hooks-reference.md:10]().
*   **Integrity Checks:** `detect-gaps.sh` identifies if code exists without corresponding design docs [.claude/docs/hooks-reference.md:11]().
*   **Persistence:** `pre-compact.sh` dumps session state (active.md) into conversation before compaction so it survives summarization [.claude/docs/hooks-reference.md:12]().
*   **Audit Trail:** `log-agent.sh` and `log-agent-stop.sh` track subagent invocation for multi-agent coordination [.claude/docs/hooks-reference.md:16-17]().

For details on state recovery, context preservation, and teardown, see [Session Lifecycle Hooks](#4.1).

**Sources:** [.claude/settings.json:35-51](), [.claude/settings.json:98-157](), [.claude/docs/hooks-reference.md:10-17]()

---

### Validation Hooks
Validation hooks act as automated "gatekeepers" that intercept tool usage to prevent common errors and enforce studio standards. These hooks use matchers to trigger only when the agent attempts specific actions, such as writing to a file or executing a git command [.claude/settings.json:52-85]().

#### Validation Pipeline Logic
```mermaid
flowchart LR
    subgraph "Pre-Execution Gate (Bash Matcher)"
        A["Agent: git commit"] --> B{"validate-commit.sh"}
        B -- "Pass" --> C["Execute Tool"]
        B -- "Fail" --> D["Block & Report Error"]
    end

    subgraph "Post-Execution Audit (Write/Edit Matcher)"
        E["Agent: Edit Skill"] --> F["Execute Tool"]
        F --> G{"validate-skill-change.sh"}
        G -- "Advice" --> H["Suggest /skill-test"]
    end
```

Key validations include:
*   **Commit Standards:** `validate-commit.sh` checks for hardcoded values, JSON validity, and TODO formats [.claude/docs/hooks-reference.md:7]().
*   **Branch Protection:** `validate-push.sh` warns on pushes to protected branches like `main` or `develop` [.claude/docs/hooks-reference.md:8]().
*   **Asset Integrity:** `validate-assets.sh` checks naming conventions and JSON schemas for files in `assets/` [.claude/docs/hooks-reference.md:9]().
*   **Skill Compliance:** `validate-skill-change.sh` monitors edits to `.claude/skills/` to ensure structural integrity [.claude/docs/hooks-reference.md:18]().

For details on the interception model and the permissions allow/deny list, see [Validation Hooks](#4.2).

**Sources:** [.claude/settings.json:52-85](), [.claude/docs/hooks-reference.md:7-9](), [.claude/docs/hooks-reference.md:18]()

---

### Hook Configuration Summary

| Hook Script | Triggering Event | Matcher | Purpose |
| :--- | :--- | :--- | :--- |
| `session-start.sh` | `SessionStart` | N/A | Sprint Context & State Recovery |
| `detect-gaps.sh` | `SessionStart` | N/A | Project Stage & Doc Gap Analysis |
| `validate-commit.sh`| `PreToolUse` | `Bash` | Commit Content & JSON Validation |
| `validate-push.sh` | `PreToolUse` | `Bash` | Protected Branch Gating |
| `validate-assets.sh`| `PostToolUse` | `Write\|Edit`| Asset Naming & Schema Audit |
| `validate-skill-change.sh`| `PostToolUse` | `Write\|Edit`| Skill Integrity Warning |
| `notify.sh` | `Notification` | N/A | Windows Toast Notifications |
| `pre-compact.sh` | `PreCompact` | N/A | Context preservation for `active.md` |
| `post-compact.sh` | `PostCompact` | N/A | State restoration reminder |
| `session-stop.sh` | `Stop` | N/A | Log updates & Accomplishment summary |
| `log-agent.sh` | `SubagentStart`| N/A | Subagent invocation audit trail |
| `log-agent-stop.sh` | `SubagentStop` | N/A | Subagent completion logging |

**Sources:** [.claude/settings.json:34-158](), [.claude/docs/hooks-reference.md:5-18](), [.claude/hooks/notify.sh:1-36]()

---

