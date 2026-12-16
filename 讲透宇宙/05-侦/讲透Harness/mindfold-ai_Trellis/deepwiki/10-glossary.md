<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/common/workflow_phase.py](.trellis/scripts/common/workflow_phase.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [.trellis/workflow.md](.trellis/workflow.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/feishu-group-qr.jpg](assets/feishu-group-qr.jpg)
- [assets/trellis-demo-zh.gif](assets/trellis-demo-zh.gif)
- [assets/trellis-demo.gif](assets/trellis-demo.gif)
- [assets/wx_link11.jpg](assets/wx_link11.jpg)
- [assets/wx_link6.jpg](assets/wx_link6.jpg)
- [assets/wx_link7.jpg](assets/wx_link7.jpg)
- [packages/cli/src/migrations/manifests/0.5.7.json](packages/cli/src/migrations/manifests/0.5.7.json)
- [packages/cli/src/migrations/manifests/0.6.5.json](packages/cli/src/migrations/manifests/0.6.5.json)
- [packages/cli/src/templates/shared-hooks/index.ts](packages/cli/src/templates/shared-hooks/index.ts)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py](packages/cli/src/templates/trellis/scripts/common/workflow_phase.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/src/templates/trellis/workflow.md](packages/cli/src/templates/trellis/workflow.md)
- [packages/cli/test/registry-invariants.test.ts](packages/cli/test/registry-invariants.test.ts)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)
- [packages/cli/test/templates/shared-hooks.test.ts](packages/cli/test/templates/shared-hooks.test.ts)
- [packages/cli/test/templates/trellis.test.ts](packages/cli/test/templates/trellis.test.ts)

</details>



This page defines the technical terms, abbreviations, and domain concepts used throughout the Trellis codebase. It serves as a reference for onboarding engineers to understand the mapping between conceptual terminology and the underlying implementation details, data flow, and key functions.

---

## Core System Concepts

### Spec (Specification)
A Spec is the centralized store of project-specific coding conventions, architectural rules, and quality guidelines. Specs are stored as Markdown documents in `.trellis/spec/` and are automatically injected into AI sessions to provide on-demand contextual instructions without manual repetition.

- **Implementation**: Specs are organized by package names and layered by concern (e.g., `backend`, `frontend`), and cross-package thinking guides under `guides/`.
- **Data Flow**: The `get_context.py` script extracts relevant specs dynamically for AI context injection.
- **Examples**:
  - `.trellis/spec/<package>/<layer>/index.md` contains linked detailed guidelines.
  - `.trellis/spec/guides/index.md` holds cross-layer engineering thinking guides.

Sources:  
- [packages/cli/src/templates/trellis/workflow.md:29-32]()  
- [README.md:43-43]()

---

### Task
The fundamental unit of work tracked by Trellis. Each Task corresponds to a dedicated directory under `.trellis/tasks/` named by a timestamp and slug, and contains a `task.json` metadata file along with supporting documents such as `prd.md` (product requirements), context JSONL files, and optional design or implementation plans.

- **State Management**: Tasks have status fields (`planning`, `in_progress`, `completed`) managed primarily by the `task.py` script.
- **Key Artifacts**: `task.json` holds metadata including branch info, base branch, scope, assignee, priority, and subtasks.
- **Lifecycle Operations**: Creating, starting, finishing, archiving, and modifying tasks are performed through commands implemented in `task.py` and further modularized in `task_store.py` and `task_context.py`.
- **Subtasks**: Task hierarchy (parent-child relationships) is tracked via explicit linking commands.
  
Sources:  
- [.trellis/scripts/task.py:1-24]()  
- [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190]()  
- [README.md:44-45]()  
- [packages/cli/src/templates/trellis/workflow.md:42-54]()

---

### Workspace Journal
A personal, developer-scoped record of AI sessions and interactions stored under `.trellis/workspace/<developer>/`. Journals preserve history across AI sessions to provide continued context and project memory.

- **File Structure**: The journal is split into chunked Markdown files like `journal-N.md` (max ~2000 lines) with automatic rollover to prevent size bloat.
- **Indexing**: An `index.md` tracks total session count, last active time, and available journals.
- **Usage**: Sessions recorded here improve AI contextual awareness over multiple turns and sessions to avoid repeating information.
  
Sources:  
- [README.md:45-46]()  
- [.trellis/workspace/taosu/index.md:1-13]()  
- [.trellis/workspace/taosu/index.md:19-27]()

---

### CLIAdapter
A Python abstraction layer that normalizes the interface of different AI coding platforms (like Claude Code, Cursor, Codex, etc.) for command construction, platform detection, and session identification.

- **Role**: Provides platform detection (`detect_platform`), runtime command construction (`build_run_command`), and utilities like session ID extraction from logs.
  
Sources:  
- [.trellis/spec/cli/backend/platform-integration.md:111-111]()

---

### Lifecycle Hook
Scripts triggered automatically by task lifecycle events such as `after_create`, `after_start`, or `before_finish`. These hooks enable automated behaviors during task transitions, such as updating journals or regenerating specs.

- **Configurable**: Hook execution is controlled via environment variables (`TRELLIS_HOOKS`, `TRELLIS_DISABLE_HOOKS`) to allow early opt-out.
- **Locations**: Hook scripts reside under `.trellis/scripts/` or platform hook directories.

Sources:  
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:43-44]()  
- [.trellis/workspace/taosu/journal-3.md:56-61]()

---

### Managed Path
A designation for files and directories under Trellis control that are automatically created, updated, or cleaned by commands like `trellis update`. Examples include `.trellis/tasks/`, `.trellis/spec/`, and platform configuration directories like `.claude/`, `.cursor/`, and `.codex/`.

- **Enforcement**: Trellis skips modifying protected user paths such as source code, while maintaining full control over managed directories.
  
Sources:  
- [packages/cli/src/configurators/index.js:28-28]()

---

### Migration Manifest
A versioned JSON manifest describing file changes, hash updates, and config transformations to apply during a `trellis update` operation.

- **Purpose**: Ensure backward compatibility and automatic upgrade of Trellis-controlled files when tool versions change.
- **Format**: Declarative, detailing paths to add, modify, or delete with associated hashes.
  
Sources:  
- [packages/cli/src/migrations/manifests/0.5.7.json:1-1]()

---

### Workflow State
A per-turn status breadcrumb automatically injected into AI prompts, indicating the current task phase.

- **Phases**: no_task, task_error, planning, in_progress, completed.
- **Gating**: Controls AI behavior and enforces workflow correctness.
- **Single Source of Truth (SoT)**: Defined centrally in `.trellis/workflow.md` inside `[workflow-state:STATUS]` blocks and parsed by injection hooks.

Sources:  
- [.trellis/workspace/taosu/journal-5.md:10-18]()  
- [packages/cli/src/templates/trellis/workflow.md:102-140]()  
- [.trellis/scripts/task.py:83-169]()

---

### Agent Skills
Small, versioned, and shareable code units that embody AI capabilities such as planning, brainstorming, code review, or spec updating.

- **Location**: Most skills are stored under `.agents/skills/`.
- **Distribution**: Bundled with the CLI and replicated into platform directories.

Sources:  
- [.trellis/workspace/taosu/journal-4.md:90-100]()

---

### Bootstrap Task
The initial task created during the `trellis init` process that helps onboard the AI with starter requirements and context bridging the gap between "no prior context" and structured workflows.

Sources:  
- [.trellis/workspace/taosu/journal-5.md:124-124]()

---

### Neutral Resolver
A special placeholder resolution strategy in the template system producing content byte-identical across multiple platforms, ensuring perfect file parity for shared scripts like `{{CMD_REF}}`.

Sources:  
- [.trellis/workspace/taosu/journal-5.md:151-151]()

---

### Python Candidates
A prioritized list of potential Python binaries(`python`, `python3`, `py -3`) that the CLI attempts to find and use during initialization for hooking and script execution.

Sources:  
- [packages/cli/src/commands/init.ts:174-177]()

---

### Protected Paths
A whitelist of filepaths and directories (`tasks/`, `spec/`, `.trellis/`) that `trellis update` will not modify or delete to protect user data and code.

Sources:  
- [packages/cli/src/constants/paths.js:10-10]()

---

## Important Environment Variables

| Variable | Purpose | Notes |
|---|---|---|
| `TRELLIS_HOOKS` | Enable or disable Trellis lifecycle hooks | If set to `0`, hooks return early without action. |
| `TRELLIS_DISABLE_HOOKS` | Alternative flag to disable hooks | When set to `1`, performs early return. |

Sources:  
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:103-103]()

---

## System Architecture Diagrams

### Diagram: Natural Language Space to Code Entity Space — Context Injection in AI Sessions

This flow illustrates how a high-level user command like "start a task" drives context injection into AI platform sessions to guide AI agents with current workflow state and relevant specs.

```mermaid
graph TD
  User["User Intent: 'trellis task start'"] -->|"calls"| TaskPy["task.py (cmd_start)"]
  TaskPy -->|"invokes"| SetActive["set_active_task()"]
  SetActive -->|"writes"| RuntimeSession[".trellis/.runtime/sessions/<session_id>"]

  subgraph "Context Detection and Injection"
    InjectWorkflow["inject-workflow-state.py Hook"]
    ResolveActive["resolve_active_task()"]
    TaskJson["task.json (current task)"]
    WorkflowMd["workflow.md [workflow-state:*] blocks"]
  end

  InjectWorkflow --> ResolveActive
  ResolveActive --> RuntimeSession
  ResolveActive --> TaskJson
  InjectWorkflow --> WorkflowMd
  InjectWorkflow -->|"emits"| AISession["AI Platform Prompt"]

  style TaskPy stroke-width:2px
  style InjectWorkflow stroke-width:2px
```

Sources:  
- [.trellis/scripts/task.py:83-169]()  
- [packages/cli/src/templates/trellis/workflow.md:102-140]()  
- [.trellis/workspace/taosu/journal-5.md:10-18]()

---

### Diagram: Natural Language Space to Code Entity Space — Platform Integration Layer and CLI Adapter

This diagram maps from user commands and configuration metadata through the Trellis CLI init/update pipeline to platform directories, showing how `CLIAdapter` normalizes interactions with target AI coding platforms.

```mermaid
graph LR
  subgraph "Registry and Config"
    AITOOLS["AI_TOOLS (src/types/ai-tools.ts)"]
    PLATFUNCS["PLATFORM_FUNCTIONS (src/configurators/index.ts)"]
    COMMON_UTILS["Shared Configurator Utilities (shared.ts)"]
  end

  subgraph "CLI Runtime Layer"
    InitCmd["trellis init (src/commands/init.ts)"]
    PlatformConfig["configurePlatform()"]
    CLIAdapter["CLIAdapter (Python abstraction)"]
  end

  subgraph "Output Directories"
    ClaudeDir[".claude/ directory"]
    CursorDir[".cursor/ directory"]
    CodexDir[".codex/ directory"]
    GeminiDir[".gemini/ directory"]
    PiDir[".pi/ directory"]
  end

  InitCmd -->|"reads"| AITOOLS
  InitCmd -->|"calls"| PlatformConfig
  PlatformConfig -->|"writes"| ClaudeDir
  PlatformConfig -->|"writes"| CursorDir
  PlatformConfig -->|"writes"| CodexDir
  PlatformConfig -->|"writes"| GeminiDir
  PlatformConfig -->|"writes"| PiDir

  AISessions["AI Platform Sessions"] -->|"normalized by"| CLIAdapter
```

Sources:  
- [packages/cli/src/commands/init.ts:8-15]()  
- [packages/cli/src/types/ai-tools.ts:11-12]()  
- [.trellis/spec/cli/backend/platform-integration.md:9-16]()

---

## Key Functions & Classes Reference

### CLIAdapter (Python)
- **Location**: `.trellis/spec/cli/backend/platform-integration.md` (line ~111)
- **Description**: Provides platform-agnostic interfaces to detect the environment, build run commands for AI platforms, and parse session identifiers from logs.
- **Usage**: Used internally by platform integrations and CLI commands to abstract differences between AI hosts.

---

### `_configure_stream` (Python)
- **Location**: `packages/cli/test/regression.test.ts` (lines 82-142)
- **Description**: Function that fixes stdout and stderr encoding issues on Windows by checking if streams support `reconfigure` or `detach` methods. Ensures Unicode outputs work properly in Python hooks.
- **Significance**: Centralizes encoding fixes to avoid diverse hacks in platform hook scripts.

---

### `cmd_create` (Python)
- **Location**: `.trellis/scripts/task.py` and `common.task_store.py` (around lines 60-70)
- **Description**: Creates a new task directory and state files (including `task.json` and seeded JSONL context manifests). Validates inputs such as package and slug names.
- **Workflow**: Called via CLI to create a structured empty task ready for planning and work.

---

### `cmd_start` / `_record_start_state` (Python)
- **Location**: `.trellis/scripts/task.py` (lines 83-171)
- **Description**: Starts a task by setting it as the active task, flipping its status from `planning` to `in_progress`, and recording the current Git branch.
- **Details**: Ignores broken `task.json` files gracefully; warns if the branch conflicts with the PR base branch.

---

### `run_task_hooks` (Python)
- **Location**: `.trellis/scripts/task.py` and `common.task_utils.py`
- **Description**: Runs lifecycle hooks associated with task events like after creation, start, or finish by executing configured scripts.
- **Config**: Hooks are configured in YAML and implemented as Python scripts or platform-specific hook scripts.

---

## Terminology Table

| Term | Definition | Locations / Key Files |
|---|---|---|
| **Agent** | An AI sub-agent specializing in part of the workflow: implement, check, or research | `.trellis/scripts/inject-subagent-context.py` [various] |
| **Active Task** | The current task flagged for the AI session's focus, persisted in `.trellis/.runtime/sessions/` | `.trellis/scripts/task.py:171-189` |
| **PRD (Product Requirements Document)** | Markdown file (`prd.md`) containing user requirements and rationale for the task | In each `.trellis/tasks/<task>/` |
| **JSONL Context Manifests** | Line-delimited JSON files specifying context entries for AI sub-agents (e.g. `implement.jsonl`, `check.jsonl`) | `.trellis/tasks/<task>/implement.jsonl` and `.check.jsonl` |
| **Workflow.md** | Markdown file centralizing the AI workflow states and progress tags used as a single source of truth (SoT) | `.trellis/workflow.md` |
| **Session Log** | AI interaction logs stored in `.trellis/workspace/<developer>/journal-N.md` | `.trellis/workspace/` |
| **Spec Injection** | Automated inclusion of spec content into AI sessions via hooks or skills | `.trellis/spec/`, hooks scripts |
| **Subtask** | Child task linked to a parent task for hierarchy and progress tracking | Managed via CLI commands `add-subtask` and `remove-subtask` |

---

# Summary

This glossary captures the essential vocabulary, architecture, and code implementation points fundamental to understanding Trellis’s engineering framework. It bridges the user-facing domain concepts like Task, Spec, Workflow State, and Agent with the actual code files, classes, and functions that implement these concepts.

By referencing the key source files provided, any new engineer can locate where each concept is instantiated, manipulated, or described, speeding up deep comprehension and productive contributions.

---

# Sources

- [README.md:39-89]()  
- [.trellis/scripts/task.py:1-189]()  
- [packages/cli/src/templates/trellis/workflow.md:1-138]()  
- [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190]()  
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-188]()  
- [.trellis/spec/cli/backend/platform-integration.md:1-80]()  
- [packages/cli/src/commands/init.ts:170-180]()  
- [packages/cli/src/types/ai-tools.ts:10-15]()  
- [.trellis/workspace/taosu/index.md:1-27]()  
- [.trellis/workspace/taosu/journal-3.md:56-178]()  
- [.trellis/workspace/taosu/journal-4.md:90-100]()  
- [.trellis/workspace/taosu/journal-5.md:10-18]()  
- [packages/cli/test/regression.test.ts:82-142]()