<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 9 Sessions, Tasks and Automation · fetched 2026-11-19 -->

# Sessions, Tasks and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/automation_manager.rs](crates/tui/src/automation_manager.rs)
- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/operate.rs](crates/tui/src/operate.rs)
- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/task_manager.rs](crates/tui/src/task_manager.rs)
- [crates/tui/src/tools/automation.rs](crates/tui/src/tools/automation.rs)
- [crates/tui/src/tools/file_search.rs](crates/tui/src/tools/file_search.rs)
- [crates/tui/src/tools/project.rs](crates/tui/src/tools/project.rs)
- [crates/tui/src/tools/search.rs](crates/tui/src/tools/search.rs)
- [crates/tui/src/tools/search/tests.rs](crates/tui/src/tools/search/tests.rs)
- [crates/tui/src/tools/send_later.rs](crates/tui/src/tools/send_later.rs)
- [crates/tui/src/tui/automation_panel.rs](crates/tui/src/tui/automation_panel.rs)
- [crates/tui/src/tui/automation_routing.rs](crates/tui/src/tui/automation_routing.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/hotbar/actions.rs](crates/tui/src/tui/hotbar/actions.rs)
- [crates/tui/src/tui/mention_completion.rs](crates/tui/src/tui/mention_completion.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/views/automations.rs](crates/tui/src/tui/views/automations.rs)
- [crates/tui/src/tui/views/automations/editor.rs](crates/tui/src/tui/views/automations/editor.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/tui/views/workflows_manager.rs](crates/tui/src/tui/views/workflows_manager.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)

</details>



This page provides a high-level overview of work persistence, background processing, recurring automation, multi-agent orchestration, and workflow execution within Codewhale. Codewhale guarantees that user transcripts, asynchronous tasks, and scheduled jobs survive restarts and interact cleanly with interactive sessions and headless exec modes.

For detailed technical specifications, implementation internals, and operational guides, see the child pages:
- [Session Management](#9.1)
- [Tasks and Automations](#9.2)
- [Fleet: Multi-Agent Orchestration](#9.3)
- [Workflows and RLM](#9.4)

---

## Persistence Subsystem Architecture

The following diagram bridges natural language descriptions of persistence concepts to their concrete code entities in the `crates/tui` codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction BT
        NLSession[""Interactive Conversation Session""]
        NLTask[""Durable Background Task""]
        NLAuto[""Recurring Scheduled Automation""]
        NLFleet[""Multi-Agent Worker Fleet""]
    end

    subgraph "CodeEntitySpace"
        direction BT
        SessionMgr[""SessionManager (`crates/tui/src/session_manager.rs`)""]
        TaskMgr[""TaskManager (`crates/tui/src/task_manager.rs`)""]
        AutoMgr[""AutomationManager (`crates/tui/src/automation_manager.rs`)""]
        RuntimeThread[""RuntimeThreadManager (`crates/tui/src/runtime_threads.rs`)""]
    end

    NLSession --> SessionMgr
    NLTask --> TaskMgr
    NLAuto --> AutoMgr
    NLFleet --> RuntimeThread
```
*Figure 1: Mapping persistence domains to their underlying Rust manager structures.*

Sources: `crates/tui/src/session_manager.rs:1-40`, `crates/tui/src/task_manager.rs:1-35`, `crates/tui/src/automation_manager.rs:1-35`

---

## 9.1 Session Management

Codewhale transcripts and conversation states are managed by `SessionManager`, persisting structured message histories, artifacts, and approval logs. Transcripts are bounded by `MAX_SESSIONS` and empty stubs are pruned to prevent accumulation of junk files [crates/tui/src/session_manager.rs:33-43].

Interactive sessions support resumption, forking, and workspace-scoped filtering via `SessionPickerView`. Sessions also maintain local working sets and perform secret scrubbing before hitting disk or LLM endpoints.

For details, see [Session Management](#9.1).

Sources: `crates/tui/src/session_manager.rs:1-50`, `crates/tui/src/tui/session_picker.rs:1-50`

---

## 9.2 Tasks and Automations

Background processing is split between one-shot durable tasks handled by `TaskManager` and recurring cron/rrule jobs managed by `AutomationManager`. Tasks execute within a bounded worker pool (`DEFAULT_WORKERS` to `MAX_WORKERS`) and link directly to runtime threads and turn histories for unified timelines [crates/tui/src/task_manager.rs:1-50].

Automations support delivery modes such as standard background tasks or condition-checking watchers using sentinel values like `AUTOMATION_WATCHER_NO_REPORT_SENTINEL` [crates/tui/src/automation_manager.rs:30-55].

```mermaid
graph TD
    subgraph "AutomationLifecycle"
        Create[""CreateAutomationRequest (`automation_manager.rs`)""] --> Active[""AutomationStatus::Active""]
        Active --> Due[""Scheduler Collects Due Runs""]
        Due --> Enqueue[""NewTaskRequest (`task_manager.rs`)""]
        Enqueue --> Run[""TaskManager Execution Pool""]
        Run --> Terminal[""TaskStatus::Completed / Failed / Canceled""]
    end
```
*Figure 2: Execution flow from scheduled automation to durable task termination.*

Sources: `crates/tui/src/task_manager.rs:80-117`, `crates/tui/src/automation_manager.rs:135-165`

For details, see [Tasks and Automations](#9.2).

Sources: `crates/tui/src/task_manager.rs:1-183`, `crates/tui/src/automation_manager.rs:1-173`

---

## 9.3 Fleet: Multi-Agent Orchestration

Multi-agent workloads scale horizontally across worker runtimes managed by the Fleet subsystem. Workers execute under shared scheduling ledgers, synchronizing state and routing subagent messages through coordinated channels. 

TUI views provide real-time visibility into worker health, resource consumption, and lane assignments.

For details, see [Fleet: Multi-Agent Orchestration](#9.3).

Sources: `crates/tui/src/task_manager.rs:1-50`, `crates/tui/src/automation_manager.rs:1-40`

---

## 9.4 Workflows and RLM

Workflows provide structured multi-step execution graphs authored in JavaScript inside an `rquickjs` virtual machine environment. They support security gates, user elevation prompts, plan approvals, and integration with the Reasoning Language Model (RLM) turn bridge and REPL.

For details, see [Workflows and RLM](#9.4).

Sources: `crates/tui/src/task_manager.rs:1-30`, `crates/tui/src/automation_manager.rs:1-30`

---

