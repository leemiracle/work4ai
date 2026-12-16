<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 9 Commands Reference · fetched 2026-11-16 -->

# Commands Reference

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



This page provides a complete reference for all slash commands and pseudo-tools available in Rikugan. **Slash commands** are user-facing directives entered at the chat prompt (e.g., `/plan`, `/undo`), while **pseudo-tools** are internal functions exposed to the LLM during agent execution (e.g., `save_memory`, `spawn_subagent`). 

For information about the skills system and how to activate skills via commands, see [Skills System](#7.4). For details on exploration and modification workflows triggered by commands, see [Exploration Mode](#7.1) and [Natural Language Patches](#7.2).

---

## Command Overview

Rikugan supports two categories of commands:

| Category | Purpose | Examples |
|----------|---------|----------|
| **Workflow Commands** | Change the agent's execution mode | `/plan`, `/explore`, `/modify` |
| **Utility Commands** | Provide diagnostics and state management | `/memory`, `/undo`, `/mcp`, `/doctor` |
| **Pseudo-Tools** | LLM-callable functions (not user commands) | `save_memory`, `spawn_subagent`, `ask_user` |

**Command Parsing Flow**

```mermaid
graph TB
    Input["User Input"]
    Parser["_parse_user_command()<br/>(loop.py:75)"]
    ParsedCmd["_ParsedCommand"]
    
    DirectCmd{"Direct<br/>Command?"}
    ModeCmd{"Mode<br/>Prefix?"}
    Plain["Plain Message"]
    
    MemHandler["_handle_memory_command()"]
    UndoHandler["_handle_undo_command()"]
    MCPHandler["_handle_mcp_command()"]
    DoctorHandler["_handle_doctor_command()"]
    
    PlanMode["run_plan_mode()"]
    ExploreMode["run_exploration_mode()"]
    NormalMode["run_normal_loop()"]
    
    Input --> Parser
    Parser --> ParsedCmd
    ParsedCmd --> DirectCmd
    
    DirectCmd -->|"/memory"| MemHandler
    DirectCmd -->|"/undo [N]"| UndoHandler
    DirectCmd -->|"/mcp"| MCPHandler
    DirectCmd -->|"/doctor"| DoctorHandler
    
    DirectCmd -->|"No"| ModeCmd
    
    ModeCmd -->|"/plan"| PlanMode
    ModeCmd -->|"/explore"| ExploreMode
    ModeCmd -->|"/modify"| ExploreMode
    ModeCmd -->|"No"| Plain
    
    Plain --> NormalMode
    
    style Parser fill:#f9f9f9
    style DirectCmd fill:#f9f9f9
    style ModeCmd fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:75-106]()

---

## Workflow Commands

Workflow commands modify the agent's execution mode by changing which orchestration function handles the turn cycle. These commands strip their prefix from the user message and set a flag that the agent loop uses to select the appropriate mode handler.

### `/plan` — Multi-Step Planning Mode

**Syntax**: `/plan <task description>`

**Description**: Activates plan mode, where the LLM first generates a numbered plan of steps, waits for user approval, then executes each step sequentially.

**Behavior**:
- Strips `/plan ` prefix from the message
- Sets `use_plan_mode=True` in the parsed command
- Invokes `run_plan_mode()` instead of `run_normal_loop()`
- The plan is parsed by `_parse_plan()` which extracts numbered steps from LLM output
- User must approve the plan via a button click (free-text input is blocked)
- Each step is executed as a mini-turn with full tool access

**Example**:
```
/plan analyze all functions that reference the string "password"
```

**Code Flow**:

```mermaid
graph LR
    ParseCmd["_parse_user_command()"]
    CheckPrefix{{"starts with<br/>'/plan '?"}}
    StripPrefix["Strip '/plan ' prefix<br/>Set use_plan_mode=True"]
    RunPlan["run_plan_mode()<br/>(modes/plan.py)"]
    GeneratePlan["LLM generates plan<br/>numbered steps"]
    Approval["PLAN_GENERATED event<br/>Button-only approval"]
    ExecuteSteps["Execute each step<br/>as mini-turn"]
    
    ParseCmd --> CheckPrefix
    CheckPrefix -->|"Yes"| StripPrefix
    StripPrefix --> RunPlan
    RunPlan --> GeneratePlan
    GeneratePlan --> Approval
    Approval --> ExecuteSteps
    
    style RunPlan fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:84-85](), [rikugan/agent/modes/plan.py]()

---

### `/explore` — Autonomous Binary Analysis

**Syntax**: `/explore <analysis goal>`

**Description**: Activates exploration mode for autonomous binary analysis. The orchestrator spawns subagents in parallel to analyze different aspects of the binary and synthesizes findings into a knowledge base.

**Behavior**:
- Strips `/explore ` prefix from the message
- Sets `use_exploration_mode=True` and `explore_only=True` flags
- Invokes `run_exploration_mode()` instead of `run_normal_loop()`
- Orchestrator receives pseudo-tools: `exploration_report`, `phase_transition`
- Subagents run in parallel with isolated contexts
- Results are compiled into a `KnowledgeBase` object

**Example**:
```
/explore identify all functions related to authentication
```

**Code Flow**:

```mermaid
graph TB
    ParseCmd["_parse_user_command()"]
    CheckPrefix{{"starts with<br/>'/explore '?"}}
    StripPrefix["Strip '/explore ' prefix<br/>Set explore_only=True"]
    RunExplore["run_exploration_mode()<br/>(modes/exploration.py)"]
    
    InitPhase["PHASE: INIT<br/>Map binary structure"]
    ExplorePhase["PHASE: EXPLORE<br/>Spawn parallel subagents"]
    SynthPhase["PHASE: SYNTHESIS<br/>Build KnowledgeBase"]
    
    ParseCmd --> CheckPrefix
    CheckPrefix -->|"Yes"| StripPrefix
    StripPrefix --> RunExplore
    RunExplore --> InitPhase
    InitPhase --> ExplorePhase
    ExplorePhase --> SynthPhase
    
    style RunExplore fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:88-93](), [rikugan/agent/modes/exploration.py]()

---

### `/modify` — Natural Language Patching

**Syntax**: `/modify <modification goal>`

**Description**: Activates exploration mode for binary modification. The agent explores the binary, plans changes, applies patches, and verifies results.

**Behavior**:
- Strips `/modify ` prefix from the message
- Sets `use_exploration_mode=True` (but `explore_only=False`)
- Proceeds through exploration phases: INIT → EXPLORE → PLAN → PATCH → VERIFY
- Supports `phase_transition` to move from exploration to planning
- Patch results are logged via `exploration_report` with category `patch_result`

**Example**:
```
/modify make this maze game easy, let me pass through walls
```

**Phases**:

| Phase | Purpose | Available Pseudo-Tools |
|-------|---------|------------------------|
| **INIT** | Map binary structure | `exploration_report` |
| **EXPLORE** | Identify modification targets | `exploration_report`, `spawn_subagent` |
| **PLAN** | Generate modification plan | `exploration_report`, `phase_transition` |
| **PATCH** | Apply binary patches | `exploration_report`, patch tools |
| **VERIFY** | Confirm changes work | `exploration_report` |

**Sources**: [rikugan/agent/loop.py:86-87](), [rikugan/agent/exploration_mode.py:23-44]()

---

## Utility Commands

Utility commands provide diagnostic information and state management. These are handled synchronously by dedicated handler methods and return immediately without invoking the LLM.

### `/memory` — View Persistent Memory

**Syntax**: `/memory`

**Description**: Displays the contents of `RIKUGAN.md`, the persistent memory file stored alongside the binary database.

**Behavior**:
- Reads `RIKUGAN.md` from the IDB/BNDB directory
- If the file doesn't exist, shows creation instructions
- Displays full file contents in chat (no truncation)
- Returns immediately without LLM invocation

**Example Output**:
```
**Persistent Memory** (`/path/to/binary/RIKUGAN.md`):

# Rikugan Persistent Memory

## Architecture
- Binary is x86-64 ELF
- Statically linked with musl libc

## Function Purposes
- sub_401234: Main authentication routine
- sub_401567: Hash comparison using SHA256
```

**Implementation**:

```mermaid
graph TB
    Input["/memory command"]
    Parse["_parse_user_command()<br/>Sets direct_command='/memory'"]
    Handler["_handle_memory_command()<br/>(loop.py:475)"]
    
    CheckIDB{{"IDB path<br/>available?"}}
    CheckFile{{"RIKUGAN.md<br/>exists?"}}
    
    NoIDB["Yield: No IDB path set"]
    NoFile["Yield: File will be created<br/>when save_memory is used"]
    ReadFile["Read file contents"]
    Display["Yield: TEXT_DONE with<br/>full file contents"]
    
    Input --> Parse
    Parse --> Handler
    Handler --> CheckIDB
    CheckIDB -->|"No"| NoIDB
    CheckIDB -->|"Yes"| CheckFile
    CheckFile -->|"No"| NoFile
    CheckFile -->|"Yes"| ReadFile
    ReadFile --> Display
    
    style Handler fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:475-502]()

---

### `/undo` — Revert Mutations

**Syntax**: `/undo [N]`

**Description**: Reverts the last `N` mutations recorded in the mutation log. Defaults to 1 if `N` is omitted.

**Behavior**:
- Parses count from command (defaults to 1)
- Pops `N` entries from `self._mutation_log`
- Executes each `MutationRecord.reverse_tool` with `reverse_arguments`
- Skips non-reversible mutations with a warning
- Returns summary of undone operations and any errors

**Example**:
```
/undo      # Undo last mutation
/undo 3    # Undo last 3 mutations
```

**Mutation Record Structure**:

| Field | Type | Description |
|-------|------|-------------|
| `description` | `str` | Human-readable description (e.g., "Renamed function") |
| `reversible` | `bool` | Whether the mutation can be undone |
| `reverse_tool` | `str` | Tool name to call for reversal |
| `reverse_arguments` | `dict` | Arguments for reverse tool call |
| `timestamp` | `float` | When the mutation occurred |

**Implementation**:

```mermaid
graph TB
    Input["/undo or /undo N"]
    Parse["_parse_user_command()<br/>Sets direct_command='/undo'<br/>direct_arg contains full text"]
    Handler["_handle_undo_command()<br/>(loop.py:503)"]
    
    ParseCount["Parse count from args<br/>Default: 1"]
    CheckLog{{"Mutation log<br/>empty?"}}
    
    Empty["Yield: Nothing to undo"]
    PopRecord["Pop MutationRecord"]
    CheckReversible{{"reversible<br/>== True?"}}
    
    NotReversible["Append error message"]
    ExecuteReverse["Execute reverse_tool<br/>with reverse_arguments"]
    IncrementCount["undone++"]
    
    CheckMore{{"More records<br/>to undo?"}}
    Summary["Yield summary:<br/>X mutations undone<br/>+ error list"]
    
    Input --> Parse
    Parse --> Handler
    Handler --> ParseCount
    ParseCount --> CheckLog
    CheckLog -->|"Yes"| Empty
    CheckLog -->|"No"| PopRecord
    PopRecord --> CheckReversible
    CheckReversible -->|"No"| NotReversible
    CheckReversible -->|"Yes"| ExecuteReverse
    ExecuteReverse --> IncrementCount
    IncrementCount --> CheckMore
    NotReversible --> CheckMore
    CheckMore -->|"Yes"| PopRecord
    CheckMore -->|"No"| Summary
    
    style Handler fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:503-541](), [rikugan/agent/mutation.py]()

---

### `/mcp` — MCP Server Status

**Syntax**: `/mcp`

**Description**: Displays status information about connected MCP (Model Context Protocol) servers and registered MCP tools.

**Behavior**:
- Queries tool registry for tools with `mcp_` prefix
- Groups tools by server name (extracted from `mcp_<server>_<tool>` naming)
- Displays count of tools per server
- Returns immediately without LLM invocation

**Example Output**:
```
**MCP Server Status**

- **filesystem**: 12 tools registered
- **github**: 8 tools registered
- **sqlite**: 6 tools registered

**Total**: 26 MCP tools available
```

**Tool Naming Convention**:

```
mcp_<server>_<tool>

Examples:
  mcp_filesystem_read_file
  mcp_filesystem_write_file
  mcp_github_create_issue
  mcp_sqlite_query
```

**Sources**: [rikugan/agent/loop.py:542-564](), [rikugan/tools/mcp_integration.py]()

---

### `/doctor` — Diagnostic Check

**Syntax**: `/doctor`

**Description**: Runs a comprehensive diagnostic check of Rikugan's configuration, dependencies, and runtime state.

**Behavior**:
- Checks provider configuration (name, model, API key)
- Validates tool registry (count of registered tools)
- Validates skill registry (count of loaded skills)
- Checks context window size against minimum threshold (8,000 tokens)
- Validates config file with `config.validate()`
- Checks for IDB/BNDB path for persistent memory
- Returns summary of OK items and issues

**Example Output**:
```
**Rikugan Doctor**

**OK:**
  - Provider: Anthropic (claude-opus-4-20250514)
  - API key: configured
  - Tools: 63 registered
  - Skills: 12 loaded
  - Context window: 200,000 tokens
  - Config: valid
  - IDB/BNDB: /path/to/binary.i64

No issues found.
```

**Validation Checks**:

```mermaid
graph TB
    DoctorCmd["/doctor command"]
    Handler["_handle_doctor_command()<br/>(loop.py:566)"]
    
    subgraph Checks
        CheckProvider["Provider configured?<br/>Model set?"]
        CheckAPIKey["API key in config<br/>or environment?"]
        CheckTools["Tools registered > 0?"]
        CheckSkills["Skill registry exists?<br/>Skills loaded?"]
        CheckContext["Context window >= 8000?"]
        CheckConfig["config.validate() passes?"]
        CheckIDB["IDB/BNDB path set?"]
    end
    
    Aggregate["Aggregate OK list<br/>and issues list"]
    Display["Format and display<br/>results in chat"]
    
    DoctorCmd --> Handler
    Handler --> CheckProvider
    Handler --> CheckAPIKey
    Handler --> CheckTools
    Handler --> CheckSkills
    Handler --> CheckContext
    Handler --> CheckConfig
    Handler --> CheckIDB
    
    CheckProvider --> Aggregate
    CheckAPIKey --> Aggregate
    CheckTools --> Aggregate
    CheckSkills --> Aggregate
    CheckContext --> Aggregate
    CheckConfig --> Aggregate
    CheckIDB --> Aggregate
    
    Aggregate --> Display
    
    style Handler fill:#f9f9f9
```

**Minimum Context Window**: The doctor check flags context windows smaller than 8,000 tokens as an issue ([rikugan/agent/loop.py:54]()).

**Sources**: [rikugan/agent/loop.py:566-633](), [rikugan/core/config.py]()

---

## Pseudo-Tools

Pseudo-tools are internal functions exposed to the LLM during agent execution via JSON schema tool definitions. They are **not** user commands but are called by the LLM as part of its reasoning process. The agent loop intercepts these calls and handles them specially.

### Tool Call Interception Flow

```mermaid
graph TB
    LLMResponse["LLM streams response<br/>with tool calls"]
    ToolCallEnd["chunk.is_tool_call_end<br/>(loop.py:860)"]
    
    CheckName{{"Tool name?"}}
    
    SaveMem["save_memory"]
    SpawnSub["spawn_subagent"]
    AskUser["ask_user"]
    ExploreReport["exploration_report"]
    PhaseTransition["phase_transition"]
    RegularTool["Regular tool<br/>(via ToolRegistry)"]
    
    AppendMemory["Append to RIKUGAN.md<br/>(loop.py:109)"]
    RunSubagent["SubagentRunner.run()<br/>(subagent.py)"]
    EmitQuestion["Emit USER_QUESTION event<br/>Wait for answer"]
    LogFinding["Add to ExplorationState<br/>knowledge_base"]
    CheckConstraints["Validate constraints<br/>Update phase"]
    ExecuteTool["tools.execute()"]
    
    LLMResponse --> ToolCallEnd
    ToolCallEnd --> CheckName
    
    CheckName -->|"save_memory"| SaveMem
    CheckName -->|"spawn_subagent"| SpawnSub
    CheckName -->|"ask_user"| AskUser
    CheckName -->|"exploration_report"| ExploreReport
    CheckName -->|"phase_transition"| PhaseTransition
    CheckName -->|"other"| RegularTool
    
    SaveMem --> AppendMemory
    SpawnSub --> RunSubagent
    AskUser --> EmitQuestion
    ExploreReport --> LogFinding
    PhaseTransition --> CheckConstraints
    RegularTool --> ExecuteTool
    
    style CheckName fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:1029-1142]()

---

### `save_memory` — Persist Facts

**Schema**: [rikugan/agent/loop.py:208-241]()

```json
{
  "name": "save_memory",
  "description": "Save a fact to persistent memory (RIKUGAN.md)...",
  "parameters": {
    "type": "object",
    "properties": {
      "fact": {
        "type": "string",
        "description": "The fact or finding to remember."
      },
      "category": {
        "type": "string",
        "enum": ["function_purpose", "architecture", "naming_convention", 
                 "prior_analysis", "data_structure", "general"]
      }
    },
    "required": ["fact", "category"]
  }
}
```

**Behavior**:
- Appends fact to `RIKUGAN.md` in the IDB/BNDB directory
- Creates file with header if it doesn't exist
- Facts are loaded into the system prompt (first 200 lines)
- Enables cross-session knowledge retention

**Example LLM Call**:
```json
{
  "id": "toolu_abc123",
  "name": "save_memory",
  "arguments": {
    "fact": "Function sub_401234 implements RSA signature verification using OpenSSL",
    "category": "function_purpose"
  }
}
```

**File Format**:

```markdown
# Rikugan Persistent Memory

This file persists across sessions. The agent reads the first 200 lines into its system prompt.

## Architecture
- Binary is x86-64 ELF, statically linked

## Function Purposes
- sub_401234: RSA signature verification (OpenSSL)
- sub_401567: Main authentication loop
```

**Sources**: [rikugan/agent/loop.py:208-241](), [rikugan/agent/loop.py:109-116](), [rikugan/agent/loop.py:1029-1038]()

---

### `spawn_subagent` — Delegate Subtasks

**Schema**: [rikugan/agent/loop.py:242-269]()

```json
{
  "name": "spawn_subagent",
  "description": "Spawn an isolated subagent to handle a complex subtask...",
  "parameters": {
    "type": "object",
    "properties": {
      "task": {
        "type": "string",
        "description": "The task for the subagent to perform."
      },
      "max_turns": {
        "type": "integer",
        "description": "Maximum turns for the subagent (default: 20)."
      }
    },
    "required": ["task"]
  }
}
```

**Behavior**:
- Creates a new `AgentLoop` instance with isolated context
- Subagent shares tool registry and cancellation event with parent
- Subagent runs synchronously until completion or max turns
- Parent receives a summary of findings (concise, not full transcript)
- Full subagent log is stored in `session.subagent_logs[tool_call_id]`

**Example LLM Call**:
```json
{
  "id": "toolu_def456",
  "name": "spawn_subagent",
  "arguments": {
    "task": "Analyze all functions that reference the string 'password' and determine their security properties",
    "max_turns": 15
  }
}
```

**Subagent Context Isolation**:

| Property | Parent Loop | Subagent Loop |
|----------|-------------|---------------|
| Message History | Independent | Starts empty |
| Context Window | Separate token tracking | Fresh budget |
| Tool Registry | Shared (same instance) | Shared (same instance) |
| Cancellation Event | Shared | Shared |
| Session State | Parent session | Temporary session |

**Sources**: [rikugan/agent/loop.py:242-269](), [rikugan/agent/subagent.py](), [rikugan/agent/loop.py:1039-1062]()

---

### `ask_user` — Request User Input

**Schema**: [rikugan/agent/loop.py:270-296]()

```json
{
  "name": "ask_user",
  "description": "Ask the user a question and wait for their answer...",
  "parameters": {
    "type": "object",
    "properties": {
      "question": {
        "type": "string",
        "description": "The question to ask the user."
      },
      "options": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Optional list of choices for the user."
      }
    },
    "required": ["question"]
  }
}
```

**Behavior**:
- Emits a `USER_QUESTION` event with question text and options
- Blocks agent execution until user responds
- User answer is submitted via `submit_user_answer()` (called by UI)
- Answer is returned as the tool result content

**Example LLM Call**:
```json
{
  "id": "toolu_ghi789",
  "name": "ask_user",
  "arguments": {
    "question": "Should I patch all occurrences or just the first one?",
    "options": ["All", "First only", "Let me choose manually"]
  }
}
```

**UI Flow**:

```mermaid
sequenceDiagram
    participant LLM
    participant Loop as AgentLoop
    participant UI as ChatView
    participant User
    
    LLM->>Loop: ask_user tool call
    Loop->>UI: USER_QUESTION event
    UI->>User: Display UserQuestionWidget<br/>with button options
    Note over Loop: Blocks on<br/>_user_answer_queue.get()
    User->>UI: Click button or type answer
    UI->>Loop: submit_user_answer(answer)
    Loop->>Loop: Unblock from queue
    Loop->>LLM: Return answer as tool result
    LLM->>Loop: Continue reasoning
```

**Sources**: [rikugan/agent/loop.py:270-296](), [rikugan/agent/loop.py:1063-1085](), [rikugan/ui/panel_core.py:894-907]()

---

### `exploration_report` — Log Findings

**Schema**: [rikugan/agent/loop.py:118-179]()

**Description**: Logs structured findings during exploration mode. Used by both the orchestrator and subagents to build the knowledge base.

**Categories**:

| Category | Purpose | Required Fields |
|----------|---------|-----------------|
| `function_purpose` | Document a function's role | `function_name`, `summary`, `evidence` |
| `data_structure` | Describe a data structure | `address`, `summary`, `evidence` |
| `constant` | Log important constants | `address`, `summary` |
| `hypothesis` | Record modification hypothesis | `summary`, `relevance` |
| `string_ref` | Note string reference | `address`, `summary` |
| `import_usage` | Document import usage | `summary`, `evidence` |
| `patch_result` | Record applied patch | `address`, `original_hex`, `new_hex` |
| `general` | Other findings | `summary` |

**Example LLM Call**:
```json
{
  "id": "toolu_jkl012",
  "name": "exploration_report",
  "arguments": {
    "category": "function_purpose",
    "address": 4198964,
    "function_name": "verify_license",
    "summary": "Checks license key against hardcoded value",
    "evidence": "Decompiled code shows memcmp with 16-byte constant",
    "relevance": "high"
  }
}
```

**Knowledge Base Structure**:

```mermaid
graph TB
    KB["KnowledgeBase"]
    Functions["functions: list[FunctionInfo]"]
    Findings["findings: list[Finding]"]
    Patches["patches: list[PatchRecord]"]
    
    FuncInfo["FunctionInfo"]
    FuncFields["address: int<br/>name: str<br/>purpose: str<br/>evidence: str<br/>relevance: str"]
    
    Finding["Finding"]
    FindFields["category: str<br/>address: int<br/>summary: str<br/>evidence: str<br/>relevance: str"]
    
    PatchRec["PatchRecord"]
    PatchFields["address: int<br/>original_hex: str<br/>new_hex: str<br/>description: str"]
    
    KB --> Functions
    KB --> Findings
    KB --> Patches
    
    Functions --> FuncInfo
    FuncInfo --> FuncFields
    
    Findings --> Finding
    Finding --> FindFields
    
    Patches --> PatchRec
    PatchRec --> PatchFields
    
    style KB fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:118-179](), [rikugan/agent/exploration_mode.py:46-140](), [rikugan/agent/loop.py:1086-1120]()

---

### `phase_transition` — Move Between Phases

**Schema**: [rikugan/agent/loop.py:180-207]()

**Description**: Requests a transition to the next exploration phase (EXPLORE → PLAN). Only available during `/modify` workflows.

**Constraints**:
- Requires at least 1 function with `relevance="high"` in knowledge base
- Requires at least 1 hypothesis finding
- Only valid transition is `to_phase="plan"`

**Example LLM Call**:
```json
{
  "id": "toolu_mno345",
  "name": "phase_transition",
  "arguments": {
    "to_phase": "plan",
    "reason": "Identified 3 high-relevance functions and formed hypothesis about jump condition to patch"
  }
}
```

**Phase Transition Validation**:

```mermaid
graph TB
    Request["phase_transition(to_phase='plan')"]
    CheckPhase{{"Current phase<br/>== EXPLORE?"}}
    CheckTarget{{"to_phase<br/>== 'plan'?"}}
    CheckFuncs{{"High-relevance<br/>functions > 0?"}}
    CheckHyp{{"Hypotheses > 0?"}}
    
    InvalidPhase["Error: Can only transition<br/>from EXPLORE phase"]
    InvalidTarget["Error: Invalid target phase"]
    NoFuncs["Error: No high-relevance<br/>functions logged"]
    NoHyp["Error: No hypotheses<br/>logged"]
    
    Accept["Update state:<br/>phase = PLAN"]
    EmitEvent["Emit PHASE_TRANSITION event"]
    
    Request --> CheckPhase
    CheckPhase -->|"No"| InvalidPhase
    CheckPhase -->|"Yes"| CheckTarget
    CheckTarget -->|"No"| InvalidTarget
    CheckTarget -->|"Yes"| CheckFuncs
    CheckFuncs -->|"No"| NoFuncs
    CheckFuncs -->|"Yes"| CheckHyp
    CheckHyp -->|"No"| NoHyp
    CheckHyp -->|"Yes"| Accept
    Accept --> EmitEvent
    
    style Request fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:180-207](), [rikugan/agent/loop.py:1121-1142](), [rikugan/agent/exploration_mode.py:23-44]()

---

## Command-to-Code Mapping

This diagram shows the relationship between user-facing commands, parsing logic, and code entities:

```mermaid
graph TB
    subgraph "User Commands"
        PlanCmd["/plan <task>"]
        ExploreCmd["/explore <goal>"]
        ModifyCmd["/modify <change>"]
        MemCmd["/memory"]
        UndoCmd["/undo N"]
        MCPCmd["/mcp"]
        DoctorCmd["/doctor"]
    end
    
    subgraph "Parser: loop.py:75-106"
        Parser["_parse_user_command(text)"]
        ParsedCmd["_ParsedCommand dataclass"]
    end
    
    subgraph "Mode Handlers"
        NormalLoop["run_normal_loop()<br/>modes/normal.py"]
        PlanLoop["run_plan_mode()<br/>modes/plan.py"]
        ExploreLoop["run_exploration_mode()<br/>modes/exploration.py"]
    end
    
    subgraph "Direct Handlers: loop.py"
        MemHandler["_handle_memory_command()<br/>:475-502"]
        UndoHandler["_handle_undo_command()<br/>:503-541"]
        MCPHandler["_handle_mcp_command()<br/>:542-564"]
        DoctorHandler["_handle_doctor_command()<br/>:566-633"]
    end
    
    subgraph "Pseudo-Tool Schemas: loop.py:118-296"
        SaveMemSchema["_SAVE_MEMORY_SCHEMA<br/>:208-241"]
        SpawnSubSchema["_SPAWN_SUBAGENT_SCHEMA<br/>:242-269"]
        AskUserSchema["_ASK_USER_SCHEMA<br/>:270-296"]
        ExploreReportSchema["_EXPLORATION_REPORT_SCHEMA<br/>:118-179"]
        PhaseTransSchema["_PHASE_TRANSITION_SCHEMA<br/>:180-207"]
    end
    
    PlanCmd --> Parser
    ExploreCmd --> Parser
    ModifyCmd --> Parser
    MemCmd --> Parser
    UndoCmd --> Parser
    MCPCmd --> Parser
    DoctorCmd --> Parser
    
    Parser --> ParsedCmd
    
    ParsedCmd -->|"use_plan_mode=True"| PlanLoop
    ParsedCmd -->|"use_exploration_mode=True"| ExploreLoop
    ParsedCmd -->|"no mode flags"| NormalLoop
    
    ParsedCmd -->|"direct_command='/memory'"| MemHandler
    ParsedCmd -->|"direct_command='/undo'"| UndoHandler
    ParsedCmd -->|"direct_command='/mcp'"| MCPHandler
    ParsedCmd -->|"direct_command='/doctor'"| DoctorHandler
    
    ExploreLoop -.->|"adds to tools"| ExploreReportSchema
    ExploreLoop -.->|"adds to tools"| PhaseTransSchema
    NormalLoop -.->|"adds to tools"| SaveMemSchema
    NormalLoop -.->|"adds to tools"| SpawnSubSchema
    NormalLoop -.->|"adds to tools"| AskUserSchema
    
    style Parser fill:#f9f9f9
    style ParsedCmd fill:#f9f9f9
```

**Sources**: [rikugan/agent/loop.py:75-106](), [rikugan/agent/loop.py:118-296](), [rikugan/agent/loop.py:475-633](), [rikugan/agent/modes/]()

---

