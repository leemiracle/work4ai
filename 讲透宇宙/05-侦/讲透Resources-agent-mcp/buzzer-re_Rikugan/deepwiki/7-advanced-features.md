<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 7 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/clean_ctf.png](assets/clean_ctf.png)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [rikugan/agent/loop.py](rikugan/agent/loop.py)
- [rikugan/ui/panel_core.py](rikugan/ui/panel_core.py)

</details>



This page provides an overview of Rikugan's advanced capabilities that extend beyond basic chat-based reverse engineering. These features enable autonomous binary exploration, multi-step planning workflows, reversible database modifications, persistent knowledge management, and extensible analysis policies.

For basic usage patterns and the standard chat interface, see [Getting Started](#2). For the underlying agent orchestration mechanisms, see [Agent Loop](#3.1). For the complete tool reference, see [Tool System](#6).

---

## Command System

Rikugan implements a slash-command system for activating specialized workflows and querying system state. Commands are parsed at the beginning of the agent turn before LLM invocation.

### Workflow Commands

| Command | Effect | Details |
|---------|--------|---------|
| `/plan <task>` | Activate plan mode | Multi-step planning with user approval. See [Plan Mode](#7.3) |
| `/modify <goal>` | Exploration + patching | Autonomous exploration followed by patch application. See [Natural Language Patches](#7.2) |
| `/explore <goal>` | Exploration only | Map the binary and build knowledge base without patching. See [Exploration Mode](#7.1) |

### Utility Commands

| Command | Effect | Details |
|---------|--------|---------|
| `/memory` | Show `RIKUGAN.md` | Display persistent memory file contents. See [Persistent Memory](#7.6) |
| `/undo [N]` | Undo mutations | Reverse the last N database modifications. See [Mutation Tracking](#7.7) |
| `/mcp` | MCP server status | List active MCP servers and registered tools. See [MCP Integration](#6.4) |
| `/doctor` | System diagnostics | Check provider config, tools, context window, and session state |

**Sources:** [rikugan/agent/loop.py:75-106]()

---

## Agent Operating Modes

The `AgentLoop` routes user input to one of three execution modes based on command prefix. Each mode provides different orchestration behavior and tool availability.

```mermaid
graph TB
    UserInput["User Input"]
    ParseCmd["_parse_user_command()"]
    NormalMode["Normal Mode<br/>run_normal_loop()"]
    PlanMode["Plan Mode<br/>run_plan_mode()"]
    ExploreMode["Exploration Mode<br/>run_exploration_mode()"]
    
    UserInput --> ParseCmd
    
    ParseCmd -->|"no prefix"| NormalMode
    ParseCmd -->|"/plan"| PlanMode
    ParseCmd -->|"/modify or /explore"| ExploreMode
    
    NormalMode --> StreamLLM["Stream LLM<br/>Execute Tools<br/>Yield Events"]
    PlanMode --> GenPlan["Generate Plan"]
    GenPlan --> ApprovalGate["User Approval Gate"]
    ApprovalGate --> ExecSteps["Execute Steps<br/>with Checkpoints"]
    
    ExploreMode --> SpawnOrch["Spawn Orchestrator<br/>Subagent"]
    SpawnOrch --> MapBinary["Map Binary<br/>(imports, exports, strings)"]
    MapBinary --> SpawnWorkers["Spawn Worker Subagents<br/>(parallel analysis)"]
    SpawnWorkers --> SynthKB["Synthesize<br/>KnowledgeBase"]
    SynthKB --> PatchPhase["Patch Phase<br/>(if /modify)"]
    
    style NormalMode fill:#f9f9f9
    style PlanMode fill:#f9f9f9
    style ExploreMode fill:#f9f9f9
```

**Command Parsing Flow**

The `_parse_user_command` function extracts command prefixes and returns a `_ParsedCommand` descriptor that controls mode selection:

- **Normal mode**: Default behavior. Stream LLM responses with interleaved tool execution.
- **Plan mode**: Activated by `/plan` prefix. Generates a numbered plan, requests user approval, then executes steps with error recovery.
- **Exploration mode**: Activated by `/explore` or `/modify` prefixes. Spawns an orchestrator subagent that coordinates parallel analysis.

**Sources:** [rikugan/agent/loop.py:63-106](), [rikugan/agent/modes/normal.py](), [rikugan/agent/modes/plan.py](), [rikugan/agent/modes/exploration.py]()

---

## Pseudo-Tools

Pseudo-tools are function schemas injected into the LLM's tool list but handled internally by the `AgentLoop` rather than dispatched through the `ToolRegistry`. They provide workflow control primitives that are not appropriate as general-purpose tools.

```mermaid
graph LR
    LLM["LLM Provider"]
    AgentLoop["AgentLoop"]
    ToolRegistry["ToolRegistry"]
    
    LLM -->|"tool_call"| AgentLoop
    
    AgentLoop -->|"normal tool"| ToolRegistry
    AgentLoop -->|"save_memory"| MemoryFile["RIKUGAN.md"]
    AgentLoop -->|"spawn_subagent"| SubagentRunner["SubagentRunner"]
    AgentLoop -->|"ask_user"| UserAnswerQueue["_user_answer_queue"]
    AgentLoop -->|"exploration_report"| ExplorationState["ExplorationState"]
    AgentLoop -->|"phase_transition"| PhaseLogic["Phase Transition Logic"]
    
    ToolRegistry --> BinaryDB["Binary Database"]
    SubagentRunner --> NestedLoop["AgentLoop<br/>(subagent)"]
    
    UserAnswerQueue -->|"submit_user_answer()"| ResumeAgent["Resume Agent"]
```

### Pseudo-Tool Inventory

| Tool | Purpose | Availability |
|------|---------|--------------|
| `save_memory` | Append facts to `RIKUGAN.md` | Always |
| `spawn_subagent` | Create isolated subagent for complex subtask | Always |
| `ask_user` | Synchronously request user input | Always |
| `exploration_report` | Log structured finding during exploration | Exploration mode only |
| `phase_transition` | Request phase change (explore → plan) | Exploration mode only |

**Key Implementation Details**

- `save_memory`: Appends content to `RIKUGAN.md` in the IDB/BNDB directory. The first 200 lines of this file are loaded into the system prompt. See [Persistent Memory](#7.6).
- `spawn_subagent`: Creates a `SubagentRunner` with its own `AgentLoop` instance. Subagents share the parent's cancellation event and approval queues but maintain independent message history. Tool execution occurs in the parent's context (same binary database).
- `ask_user`: Yields a `USER_QUESTION` event and blocks on `_user_answer_queue` until the UI submits an answer via `submit_user_answer()`.
- `exploration_report`: Appends a `Finding` to `ExplorationState.knowledge_base`. Findings are categorized (function_purpose, data_structure, hypothesis, etc.) and include relevance scores.
- `phase_transition`: Validates transition requirements (e.g., plan phase requires ≥1 relevant function and ≥1 hypothesis), then triggers the next exploration phase.

**Sources:** [rikugan/agent/loop.py:118-295](), [rikugan/agent/loop.py:896-979](), [rikugan/agent/subagent.py]()

---

## Exploration Mode Architecture

Exploration mode implements a multi-phase workflow inspired by code agent architectures. The orchestrator subagent maps the binary surface, spawns worker subagents for parallel analysis, synthesizes findings into a knowledge base, and optionally applies patches.

```mermaid
sequenceDiagram
    participant User
    participant AgentLoop as "AgentLoop"
    participant Orchestrator as "Orchestrator Subagent"
    participant Workers as "Worker Subagents"
    participant KB as "KnowledgeBase"
    
    User->>AgentLoop: "/modify make this easy"
    AgentLoop->>AgentLoop: "Parse command → use_exploration_mode=True"
    AgentLoop->>Orchestrator: "spawn_subagent(orchestrator_task)"
    
    activate Orchestrator
    Orchestrator->>Orchestrator: "Phase: MAPPING"
    Orchestrator->>Orchestrator: "get_imports(), get_exports(), list_strings()"
    Orchestrator->>KB: "Initial structure mapping"
    
    Orchestrator->>Workers: "spawn_subagent(analyze_function X)"
    Orchestrator->>Workers: "spawn_subagent(analyze_string refs)"
    activate Workers
    Workers->>Workers: "decompile_function(), fetch_xrefs()"
    Workers->>Workers: "exploration_report(findings)"
    Workers-->>Orchestrator: "Concise summary"
    deactivate Workers
    
    Orchestrator->>KB: "Merge findings from workers"
    Orchestrator->>Orchestrator: "Phase: ANALYSIS"
    Orchestrator->>Orchestrator: "Identify patch locations"
    Orchestrator->>Orchestrator: "phase_transition(to_phase='plan')"
    
    Orchestrator->>Orchestrator: "Phase: PLANNING"
    Orchestrator->>Orchestrator: "Generate patch plan"
    Orchestrator->>User: "ask_user(plan approval)"
    User-->>Orchestrator: "approve"
    
    Orchestrator->>Orchestrator: "Phase: PATCHING"
    Orchestrator->>Orchestrator: "patch_bytes(), set_comment()"
    Orchestrator->>KB: "exploration_report(patch_result)"
    Orchestrator-->>AgentLoop: "Final KB + patches applied"
    deactivate Orchestrator
    
    AgentLoop->>AgentLoop: "Store KB in _exploration_state"
```

### Exploration Phases

Exploration mode progresses through defined phases tracked in `ExplorationState`:

| Phase | Purpose | Transition Criteria |
|-------|---------|---------------------|
| `MAPPING` | Surface-level enumeration (imports, exports, strings) | Orchestrator decision |
| `ANALYSIS` | Deep function analysis via worker subagents | Orchestrator decision |
| `PLANNING` | Identify patch locations and form hypotheses | `phase_transition` with ≥1 function and ≥1 hypothesis |
| `PATCHING` | Apply modifications (only in `/modify` mode) | After plan approval |

### Knowledge Base Structure

The `KnowledgeBase` aggregates findings from all subagents:

- **Functions**: `FunctionInfo` objects with address, name, purpose, and decompiled code
- **Findings**: Categorized observations (function_purpose, data_structure, constant, hypothesis, etc.)
- **Patches**: `PatchRecord` objects tracking original bytes, new bytes, and addresses

**Sources:** [rikugan/agent/exploration_mode.py](), [rikugan/agent/modes/exploration.py](), [rikugan/agent/loop.py:346-365]()

---

## Plan Mode

Plan mode activates when the user prefixes their message with `/plan`. The agent generates a numbered plan, requests approval, then executes steps sequentially with error recovery.

**Plan Parsing**

The `_parse_plan` function extracts numbered steps from LLM output:

```
1. First step description
2. Second step description
3. Third step
```

Steps are executed in order. If a step fails, the agent reports the error and the user can choose to retry, skip, or abort.

**Approval Gate**

After plan generation, the `AgentLoop` yields a `PLAN_GENERATED` event containing the step list. The UI renders an approval dialog. User clicks are routed back via `submit_user_answer("approve")` or `submit_user_answer("reject")`.

**Sources:** [rikugan/agent/modes/plan.py](), [rikugan/agent/plan_mode.py:4-27]()

---

## Skills System

Skills are reusable analysis patterns defined as Markdown files with YAML frontmatter. Each skill contains a prompt template that gets injected into the system context when activated. See [Skills System](#7.4) for complete details.

**Activation Methods**

1. **Explicit invocation**: `/deobfuscation analyze this function`
2. **Trigger pattern matching**: User message matches a regex pattern defined in skill frontmatter

**Built-in Skills**

Rikugan ships with 12 built-in skills including:
- Deobfuscation (control flow flattening, opaque predicates, MBA)
- Vulnerability analysis
- Protocol reverse engineering
- Cryptographic primitive identification

**Sources:** [rikugan/agent/loop.py:439-468](), [rikugan/skills/registry.py]()

---

## Analysis Profiles

`AnalysisProfile` objects enforce security policies and data access restrictions. Profiles can hide binary metadata, redact IOCs (IP addresses, domains, file paths), and deny access to specific tools. See [Analysis Profiles](#7.5) for complete details.

**Profile Application**

The active profile is retrieved via `config.get_active_profile()` and used during:
- System prompt construction (hide binary metadata if configured)
- Tool result sanitization (IOC redaction)
- Tool execution (deny list enforcement)

**Sources:** [rikugan/agent/loop.py:402-437](), [rikugan/core/config.py]()

---

## Persistent Memory

The `RIKUGAN.md` file persists knowledge across sessions. The first 200 lines are loaded into the system prompt at the start of each turn.

**Memory File Location**

`RIKUGAN.md` is created in the same directory as the IDB/BNDB file. The path is derived from `SessionState.idb_path`.

**Writing to Memory**

The LLM calls the `save_memory` pseudo-tool with a fact and category. The agent appends the content to `RIKUGAN.md`:

```markdown
## Category: function_purpose
- `sub_401000`: Main game loop, handles input and rendering
```

**Memory Sanitization**

Before loading into the system prompt, memory content passes through `strip_injection_markers` and profile-based IOC filters to prevent prompt injection attacks.

See [Persistent Memory](#7.6) for complete details.

**Sources:** [rikugan/agent/loop.py:109-116](), [rikugan/agent/loop.py:475-501](), [rikugan/agent/system_prompt.py]()

---

## Mutation Tracking and Undo

Database modifications are recorded as `MutationRecord` objects that include reverse operations. The `/undo` command replays reverse operations to restore previous state.

```mermaid
graph TB
    ToolExec["Tool Execution<br/>(patch_bytes, rename_function)"]
    PreState["capture_pre_state()"]
    Execute["Execute Modification"]
    BuildReverse["build_reverse_record()"]
    MutLog["_mutation_log"]
    
    ToolExec --> PreState
    PreState --> Execute
    Execute --> BuildReverse
    BuildReverse --> MutLog
    
    UndoCmd["/undo N"] --> PopRecords["Pop N records from log"]
    PopRecords --> CheckReversible{"reversible?"}
    CheckReversible -->|"yes"| ExecReverse["Execute reverse_tool<br/>with reverse_arguments"]
    CheckReversible -->|"no"| SkipRecord["Skip with warning"]
    
    ExecReverse --> RestoreState["Database restored"]
```

### Reversible Operations

Not all tools are reversible. The `MutationRecord.reversible` flag indicates whether undo is supported:

| Tool | Reversible | Reverse Tool |
|------|------------|--------------|
| `patch_bytes` | Yes | `patch_bytes` (with original bytes) |
| `rename_function` | Yes | `rename_function` (with original name) |
| `set_comment` | Yes | `set_comment` (with original comment or empty) |
| `execute_python` | No | N/A |

**Mutation Log Storage**

The `_mutation_log` is maintained in `AgentLoop` as a list. It is not persisted across sessions—undo only works within the current agent run.

See [Mutation Tracking and Undo](#7.7) for complete implementation details.

**Sources:** [rikugan/agent/loop.py:343-344](), [rikugan/agent/loop.py:503-540](), [rikugan/agent/mutation.py]()

---

## Feature Integration with Agent Loop

All advanced features integrate through the `AgentLoop` orchestration layer:

```mermaid
graph TB
    subgraph "AgentLoop Core"
        ParseCmd["_parse_user_command()"]
        ResolveSkill["_resolve_skill()"]
        BuildPrompt["_build_system_prompt()"]
        StreamLLM["_stream_llm_turn()"]
        HandlePseudo["Handle Pseudo-Tool"]
    end
    
    subgraph "Mode Dispatch"
        RunNormal["run_normal_loop()"]
        RunPlan["run_plan_mode()"]
        RunExplore["run_exploration_mode()"]
    end
    
    subgraph "State Management"
        MutLog["_mutation_log"]
        ExploreState["_exploration_state"]
        Memory["RIKUGAN.md"]
    end
    
    subgraph "Extension Points"
        Skills["SkillRegistry"]
        Profiles["AnalysisProfile"]
        MCP["MCPManager"]
    end
    
    ParseCmd --> ResolveSkill
    ResolveSkill --> Skills
    ResolveSkill --> BuildPrompt
    
    BuildPrompt --> Memory
    BuildPrompt --> Profiles
    BuildPrompt --> StreamLLM
    
    ParseCmd --> RunNormal
    ParseCmd --> RunPlan
    ParseCmd --> RunExplore
    
    StreamLLM --> HandlePseudo
    HandlePseudo -->|"save_memory"| Memory
    HandlePseudo -->|"spawn_subagent"| RunExplore
    HandlePseudo -->|"exploration_report"| ExploreState
    
    RunNormal --> MutLog
    RunPlan --> MutLog
    RunExplore --> ExploreState
```

**Sources:** [rikugan/agent/loop.py:298-1226]()

---

## Related Pages

- **[Exploration Mode](#7.1)**: Detailed exploration phase workflow, knowledge base structure, and subagent coordination
- **[Natural Language Patches](#7.2)**: Complete `/modify` workflow including exploration, planning, and patch verification
- **[Plan Mode](#7.3)**: Plan generation, approval gates, and step-by-step execution with error recovery
- **[Skills System](#7.4)**: Skill definition format, activation mechanisms, and custom skill creation
- **[Analysis Profiles](#7.5)**: Security policies, data filtering, and tool restrictions
- **[Persistent Memory](#7.6)**: Memory file structure, sanitization, and cross-session knowledge persistence
- **[Mutation Tracking and Undo](#7.7)**: Reversible operations, mutation records, and undo implementation

---

