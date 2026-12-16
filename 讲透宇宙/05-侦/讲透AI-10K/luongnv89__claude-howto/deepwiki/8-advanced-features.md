<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-checkpoints/README.md](08-checkpoints/README.md)
- [09-advanced-features/README.md](09-advanced-features/README.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



Advanced Features extend Claude Code's core capabilities with planning, reasoning, automation, and control mechanisms. These power-user tools enable sophisticated workflows for complex development tasks, CI/CD integration, and fine-grained control over Claude's behavior.

For foundational features like commands and memory, see [Slash Commands](#3.1) and [Memory](#4.1). For reactive automation, see [Hooks](#6.2). For basic CLI usage, see [CLI Interface](#2.1).

---

## Overview

Advanced Features represent the highest level of sophistication in the Claude Code automation hierarchy. They provide capabilities for:

- **Pre-execution planning** via Planning Mode and Extended Thinking
- **Execution control** through Permission Modes and Background Tasks
- **Non-interactive operation** via Headless Mode
- **Multi-context management** through Session Management
- **Developer experience enhancement** with Interactive Features
- **Behavior customization** through hierarchical configuration

These features are designed for power users who need precise control over Claude's behavior, complex workflow orchestration, or integration into automated pipelines.

**Sources:** [README.md:362-461](), [09-advanced-features/README.md:1-36](), [LEARNING-ROADMAP.md:69]()

---

## Feature Categories and Architecture

### Advanced Features Ecosystem

```mermaid
graph TB
    subgraph "Pre-Execution Layer"
        PLAN["/plan command<br/>Planning Mode"]
        THINK["/think command<br/>Extended Thinking"]
    end
    
    subgraph "Execution Control Layer"
        PERM["/permission command<br/>unrestricted|confirm|readonly|custom"]
        TASK["/task commands<br/>Background Tasks<br/>bg-* task IDs"]
    end
    
    subgraph "Session Layer"
        SESS["/session commands<br/>list|new|switch|save|load"]
        HEADLESS["--headless flag<br/>Non-interactive Mode"]
    end
    
    subgraph "Configuration Layer"
        GLOBAL["~/.claude/config.json<br/>Global Settings"]
        PROJECT[".claude/config.json<br/>Project Settings"]
        ENV["CLAUDE_* env vars<br/>Runtime Overrides"]
    end
    
    subgraph "Interactive Layer"
        SHORTCUTS["Ctrl+R, Tab, ↑/↓<br/>Keyboard Shortcuts"]
        MULTI["Backslash continuation<br/>Multi-line Input"]
        HISTORY["Command History<br/>Search & Replay"]
    end
    
    PLAN --> PERM
    THINK --> PERM
    PERM --> TASK
    PERM --> SESS
    SESS --> HEADLESS
    
    GLOBAL --> PROJECT
    PROJECT --> ENV
    ENV -.->|Configures| PLAN
    ENV -.->|Configures| THINK
    ENV -.->|Configures| PERM
    ENV -.->|Configures| TASK
    ENV -.->|Configures| SESS
    
    SHORTCUTS -.->|Available in| SESS
    MULTI -.->|Available in| SESS
    HISTORY -.->|Available in| SESS
```

**Sources:** [09-advanced-features/README.md:23-36](), [README.md:362-461]()

---

## CLI Flags and Commands

### Advanced CLI Flags Reference

```mermaid
graph LR
    subgraph "Planning & Thinking"
        PLAN_FLAG["--permission-mode plan<br/>Planning Mode Entry"]
        BETAS["--betas interleaved-thinking<br/>Extended Thinking API"]
    end
    
    subgraph "Permission Control"
        PERM_FLAG["--permission-mode<br/>unrestricted|confirm|plan"]
        SKIP_PERM["--dangerously-skip-permissions<br/>Bypass All Prompts"]
        TOOLS["--tools<br/>Bash,Edit,Read,Grep,Glob"]
        ALLOWED["--allowedTools<br/>Bash(git log:*)"]
        DISALLOWED["--disallowedTools<br/>Bash(rm:*)"]
    end
    
    subgraph "Execution Mode"
        HEADLESS_FLAG["--headless<br/>Non-interactive Execution"]
        MAX_TURNS["--max-turns<br/>Limit Agentic Actions"]
        SCRIPT["--script file.claude<br/>Task Script Execution"]
    end
    
    subgraph "Session Control"
        SESSION_ID["--session-id UUID<br/>Specific Session"]
        FORK["--fork-session<br/>Branch Conversation"]
        RESUME["-r, --resume name<br/>Resume Named Session"]
        CONTINUE["-c, --continue<br/>Resume Last Session"]
    end
    
    subgraph "Output Control"
        OUTPUT_FMT["--output-format<br/>text|json|stream-json"]
        JSON_SCHEMA["--json-schema<br/>Validate Response"]
        VERBOSE["--verbose<br/>Debug Logging"]
    end
    
    HEADLESS_FLAG --> MAX_TURNS
    HEADLESS_FLAG --> SCRIPT
    HEADLESS_FLAG --> OUTPUT_FMT
    
    PERM_FLAG --> SKIP_PERM
    TOOLS --> ALLOWED
    TOOLS --> DISALLOWED
    
    RESUME --> FORK
    CONTINUE --> SESSION_ID
```

**Sources:** [10-cli/README.md:24-247](), [09-advanced-features/README.md:506-614]()

---

## Planning and Extended Thinking

### Planning Mode Activation

Planning Mode creates detailed implementation plans before execution. It can be invoked explicitly or automatically for complex tasks.

| Activation Method | Command/Trigger | When Used |
|------------------|-----------------|-----------|
| **Explicit** | `/plan <description>` | User requests planning |
| **Automatic** | Complex multi-file task | Claude detects complexity |
| **CLI Flag** | `--permission-mode plan` | Pre-configured planning |

### Planning Mode Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "claude CLI"
    participant PlanMode as "Planning Mode<br/>(planning.autoEnter)"
    participant Agent as "Main Agent"
    
    User->>CLI: "/plan Implement auth system"
    CLI->>PlanMode: Activate planning mode
    
    PlanMode->>PlanMode: Analyze task complexity
    PlanMode->>PlanMode: Break into phases
    PlanMode->>PlanMode: Estimate time & files
    
    PlanMode->>User: "Display Implementation Plan<br/>- Phase 1: Setup<br/>- Phase 2: Backend<br/>- Phase 3: Frontend<br/>Ready to proceed?"
    
    User->>PlanMode: "yes" or "modify plan"
    
    alt User Approves
        PlanMode->>Agent: Execute plan
        Agent->>Agent: Implement Phase 1
        Agent->>Agent: Implement Phase 2
        Agent->>User: Progress updates
    else User Modifies
        User->>PlanMode: Modification instructions
        PlanMode->>PlanMode: Update plan
        PlanMode->>User: Show revised plan
    else User Rejects
        PlanMode->>CLI: Cancel planning
    end
```

**Configuration Keys:**
- `planning.autoEnter` - Auto-activate for complex tasks
- `planning.requireApproval` - Require user approval before execution
- `planning.showTimeEstimates` - Display time estimates

**Sources:** [09-advanced-features/README.md:39-155](), [README.md:368-380]()

### Extended Thinking Activation

Extended Thinking enables deep reasoning for architectural decisions and complex problem-solving.

```mermaid
graph TD
    INPUT["User Query"]
    
    INPUT --> CHECK{Query Complexity?}
    
    CHECK -->|Simple| DIRECT["Direct Response"]
    CHECK -->|Complex| AUTO["Auto-activate<br/>Extended Thinking"]
    CHECK -->|"/think" command| EXPLICIT["Explicit Activation"]
    
    AUTO --> THINK["Extended Thinking Process<br/><extended_thinking>"]
    EXPLICIT --> THINK
    
    THINK --> ANALYZE["1. Context Analysis"]
    ANALYZE --> APPROACHES["2. Evaluate Approaches"]
    APPROACHES --> TRADEOFFS["3. Analyze Trade-offs"]
    TRADEOFFS --> DECISION["4. Recommendation"]
    
    DECISION --> RESPONSE["Response with Reasoning"]
    DIRECT --> RESPONSE
```

**Configuration Keys:**
- `extendedThinking.enabled` - Enable extended thinking
- `extendedThinking.showThinkingProcess` - Display `<extended_thinking>` blocks
- `extendedThinking.minThinkingTime` - Minimum reasoning duration (seconds)

**Sources:** [09-advanced-features/README.md:157-269](), [README.md:381-390]()

For detailed information, see [Planning & Extended Thinking](#8.1).

---

## Permission Control

### Permission Mode Matrix

```mermaid
graph TB
    subgraph "Permission Modes"
        UNRES["unrestricted<br/>Default Mode"]
        CONFIRM["confirm<br/>Ask Before Actions"]
        READONLY["readonly<br/>Analysis Only"]
        CUSTOM["custom<br/>Granular Control"]
    end
    
    subgraph "Tool Access"
        ALL_TOOLS["All Tools<br/>Read,Write,Edit,Bash,Git"]
        READ_TOOLS["Read-Only Tools<br/>Read,Grep,Glob"]
        NO_TOOLS["No Tool Access"]
    end
    
    subgraph "Git Operations"
        GIT_ALL["All Git Commands"]
        GIT_SAFE["Safe Git Commands<br/>log,status,diff"]
        GIT_NONE["No Git Access"]
    end
    
    UNRES --> ALL_TOOLS
    UNRES --> GIT_ALL
    
    CONFIRM --> ALL_TOOLS
    CONFIRM -->|User Approval| GIT_ALL
    
    READONLY --> READ_TOOLS
    READONLY --> GIT_SAFE
    
    CUSTOM -->|permissions.allowed| ALL_TOOLS
    CUSTOM -->|permissions.blocked| NO_TOOLS
    CUSTOM -->|permissions.requireConfirmation| GIT_ALL
```

**CLI Configuration:**

| CLI Flag | Effect | Example |
|----------|--------|---------|
| `--permission-mode` | Set initial mode | `--permission-mode readonly` |
| `--tools` | Limit available tools | `--tools "Read,Grep,Glob"` |
| `--allowedTools` | Execute without prompts | `--allowedTools "Bash(git log:*)"` |
| `--disallowedTools` | Block specific tools | `--disallowedTools "Bash(rm:*)"` |
| `--dangerously-skip-permissions` | Skip all prompts | Use with extreme caution |

**Runtime Commands:**
```
/permission readonly      # Code review mode
/permission confirm       # Learning mode
/permission unrestricted  # Full automation
```

**Sources:** [09-advanced-features/README.md:397-502](), [10-cli/README.md:125-149](), [README.md:406-417]()

---

## Background Tasks

### Background Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Requested: User requests async operation
    Requested --> Starting: Assign task ID (bg-XXXX)
    Starting --> Running: Execute in background
    
    Running --> Running: Progress updates
    Running --> Completed: Success
    Running --> Failed: Error
    Running --> Cancelled: User cancels
    
    Completed --> [*]: Auto-cleanup
    Failed --> [*]: Auto-cleanup
    Cancelled --> [*]: Immediate cleanup
    
    Running --> StatusCheck: /task status bg-XXXX
    StatusCheck --> Running
    
    Running --> ShowOutput: /task show bg-XXXX
    ShowOutput --> Running
    
    Running --> CancelTask: /task cancel bg-XXXX
    CancelTask --> Cancelled
```

**Task Management Commands:**

| Command | Purpose | Example |
|---------|---------|---------|
| `/task list` | Show all active tasks | Lists `bg-1234`, `bg-1235` |
| `/task status <id>` | Check progress | `/task status bg-1234` |
| `/task show <id>` | View live output | `/task show bg-1234` |
| `/task cancel <id>` | Terminate task | `/task cancel bg-1234` |

**Configuration:**
- `backgroundTasks.enabled` - Enable background task execution
- `backgroundTasks.maxConcurrentTasks` - Limit parallel tasks (default: 5)
- `backgroundTasks.notifyOnCompletion` - Show completion notifications
- `backgroundTasks.logOutput` - Save task output to logs

**Sources:** [09-advanced-features/README.md:272-395](), [README.md:393-405]()

For detailed information, see [Permission Modes & Background Tasks](#8.2).

---

## Headless Mode and CI/CD Integration

### Headless Execution Patterns

```mermaid
graph TB
    subgraph "Interactive Mode (Default)"
        INTERACTIVE["claude<br/>Interactive REPL"]
        PROMPT["User Prompts"]
        RESPONSE["Claude Responses"]
        
        INTERACTIVE --> PROMPT
        PROMPT --> RESPONSE
        RESPONSE --> PROMPT
    end
    
    subgraph "Headless Mode"
        HEADLESS_CMD["claude --headless"]
        TASK_INPUT["--task 'description'<br/>or<br/>--script file.claude"]
        EXECUTE["Non-interactive Execution"]
        OUTPUT["Output to stdout/file"]
        EXIT["Exit on completion/error"]
        
        HEADLESS_CMD --> TASK_INPUT
        TASK_INPUT --> EXECUTE
        EXECUTE --> OUTPUT
        OUTPUT --> EXIT
    end
    
    subgraph "CI/CD Integration"
        GHA["GitHub Actions<br/>.github/workflows/*.yml"]
        JENKINS["Jenkins Pipeline<br/>Jenkinsfile"]
        GITLAB["GitLab CI<br/>.gitlab-ci.yml"]
        
        GHA --> HEADLESS_CMD
        JENKINS --> HEADLESS_CMD
        GITLAB --> HEADLESS_CMD
    end
```

**Headless Mode Flags:**

| Flag | Purpose | Default |
|------|---------|---------|
| `--headless` | Enable non-interactive mode | false |
| `--task <description>` | Execute specific task | - |
| `--script <file>` | Execute task script | - |
| `--max-turns` | Limit agentic actions | unlimited |
| `--output-format` | Format output | text |
| `headless.exitOnError` | Exit on first error | true |
| `headless.timeout` | Max execution time (seconds) | 3600 |

**Example CI/CD Configuration:**

```yaml
# .github/workflows/ai-review.yml
- name: AI Code Review
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
  run: |
    claude --headless \
      --task "Review PR changes" \
      --output-format json \
      --max-turns 1 > review.json
```

**Sources:** [09-advanced-features/README.md:506-614](), [10-cli/README.md:306-363](), [README.md:419-427]()

---

## Session Management

### Session Operations

```mermaid
graph LR
    subgraph "Session Creation"
        NEW["/session new 'name'<br/>Create new session"]
        AUTO["Auto-created<br/>on first interaction"]
    end
    
    subgraph "Session Storage"
        SESSION_DIR["~/.claude/sessions/<br/>Session data"]
        SESSION_FILE["session-<uuid>.json<br/>Conversation history"]
        SESSION_INDEX["sessions.index<br/>Session metadata"]
    end
    
    subgraph "Session Control"
        LIST["/session list<br/>Show all sessions"]
        SWITCH["/session switch<br/>Change active session"]
        SAVE["/session save<br/>Checkpoint state"]
        LOAD["/session load<br/>Restore state"]
    end
    
    subgraph "CLI Session Control"
        CLI_RESUME["-r, --resume<br/>Resume by name"]
        CLI_CONTINUE["-c, --continue<br/>Resume last"]
        CLI_SESSION["--session-id<br/>Use specific UUID"]
        CLI_FORK["--fork-session<br/>Branch session"]
    end
    
    NEW --> SESSION_FILE
    AUTO --> SESSION_FILE
    SESSION_FILE --> SESSION_DIR
    SESSION_FILE --> SESSION_INDEX
    
    LIST --> SESSION_INDEX
    SWITCH --> SESSION_INDEX
    
    CLI_RESUME --> SESSION_INDEX
    CLI_CONTINUE --> SESSION_INDEX
    CLI_SESSION --> SESSION_FILE
    CLI_FORK --> SESSION_FILE
```

**Session Configuration:**
- `sessions.autoSave` - Auto-save session state periodically
- `sessions.autoSaveInterval` - Save interval in seconds (default: 300)
- `sessions.maxSessions` - Maximum retained sessions (default: 10)
- `sessions.persistHistory` - Keep command history across sessions

**CLI Session Examples:**
```bash
# Resume last session
claude -c

# Resume named session
claude -r "feature-auth"

# Fork session for experimentation
claude --resume feature-auth --fork-session

# Use specific session UUID
claude --session-id "550e8400-e29b-41d4-a716-446655440000"
```

**Sources:** [09-advanced-features/README.md:616-698](), [10-cli/README.md:214-234](), [README.md:428-438]()

For detailed information, see [Headless Mode & Session Management](#8.3).

---

## Configuration System

### Configuration Hierarchy and Precedence

```mermaid
graph TB
    subgraph "Configuration Sources (Lowest to Highest Priority)"
        DEFAULTS["Built-in Defaults<br/>hardcoded values"]
        GLOBAL["~/.claude/config.json<br/>Global user config"]
        PROJECT[".claude/config.json<br/>Project config"]
        LOCAL[".claude/*.local<br/>Local overrides"]
        ENV["Environment Variables<br/>CLAUDE_* vars"]
        CLI["CLI Flags<br/>--model, --permission-mode, etc"]
    end
    
    subgraph "Configuration Domains"
        PLANNING_CFG["planning.*<br/>autoEnter, requireApproval"]
        THINKING_CFG["extendedThinking.*<br/>enabled, showThinkingProcess"]
        TASKS_CFG["backgroundTasks.*<br/>maxConcurrentTasks"]
        PERMS_CFG["permissions.*<br/>mode, allowed, blocked"]
        SESSIONS_CFG["sessions.*<br/>autoSave, maxSessions"]
        HEADLESS_CFG["headless.*<br/>exitOnError, timeout"]
    end
    
    DEFAULTS --> GLOBAL
    GLOBAL --> PROJECT
    PROJECT --> LOCAL
    LOCAL --> ENV
    ENV --> CLI
    
    CLI -.->|Configures| PLANNING_CFG
    CLI -.->|Configures| THINKING_CFG
    CLI -.->|Configures| TASKS_CFG
    CLI -.->|Configures| PERMS_CFG
    CLI -.->|Configures| SESSIONS_CFG
    CLI -.->|Configures| HEADLESS_CFG
```

### Configuration File Structure

**Complete configuration example** (`.claude/config.json`):

```json
{
  "planning": {
    "autoEnter": true,
    "complexityThreshold": 3,
    "requireApproval": true,
    "showTimeEstimates": true
  },
  "extendedThinking": {
    "enabled": true,
    "showThinkingProcess": true,
    "minThinkingTime": 5,
    "maxThinkingTime": 60
  },
  "backgroundTasks": {
    "enabled": true,
    "maxConcurrentTasks": 5,
    "notifyOnCompletion": true,
    "autoCleanup": true,
    "logOutput": true
  },
  "permissions": {
    "mode": "unrestricted",
    "requireConfirmationFor": ["Bash:rm", "Git:push --force"],
    "blockedCommands": ["dd", "mkfs", "format"]
  },
  "sessions": {
    "autoSave": true,
    "autoSaveInterval": 300,
    "maxSessions": 10,
    "persistHistory": true
  },
  "headless": {
    "exitOnError": true,
    "verbose": true,
    "timeout": 3600,
    "logFile": "./claude-headless.log"
  }
}
```

### Environment Variable Overrides

| Variable | Configuration Key | Example |
|----------|------------------|---------|
| `CLAUDE_MODEL` | `general.model` | `claude-opus-4` |
| `CLAUDE_PLANNING_MODE` | `planning.autoEnter` | `true` |
| `CLAUDE_EXTENDED_THINKING` | `extendedThinking.enabled` | `true` |
| `CLAUDE_PERMISSION_MODE` | `permissions.mode` | `confirm` |
| `CLAUDE_LOG_LEVEL` | `logging.level` | `debug` |
| `ANTHROPIC_API_KEY` | API authentication | `sk-ant-...` |

**Sources:** [09-advanced-features/README.md:801-999](), [10-cli/README.md:79-259]()

---

## Interactive Features

### Keyboard Shortcuts Reference

```mermaid
graph TB
    subgraph "Navigation Shortcuts"
        CTRL_A["Ctrl+A<br/>Move to line start"]
        CTRL_E["Ctrl+E<br/>Move to line end"]
        UP_DOWN["↑ / ↓<br/>Command history"]
        CTRL_R["Ctrl+R<br/>Search history"]
    end
    
    subgraph "Editing Shortcuts"
        CTRL_K["Ctrl+K<br/>Cut to end"]
        CTRL_U["Ctrl+U<br/>Cut to start"]
        CTRL_W["Ctrl+W<br/>Delete word backward"]
        CTRL_Y["Ctrl+Y<br/>Paste (yank)"]
        TAB["Tab<br/>Autocomplete"]
    end
    
    subgraph "Control Shortcuts"
        CTRL_C["Ctrl+C<br/>Cancel operation"]
        CTRL_D["Ctrl+D<br/>Exit Claude Code"]
        CTRL_L["Ctrl+L<br/>Clear screen"]
        CTRL_Z["Ctrl+Z<br/>Suspend (background)"]
    end
    
    subgraph "Multi-line Input"
        BACKSLASH["Backslash (\)<br/>Continue line"]
        END_MARKER["\\end<br/>Finish multi-line"]
    end
```

### Command Completion System

**Tab completion** provides intelligent suggestions for:
- Command names (`/che<Tab>` → `/checkpoint`)
- Subcommands (`/checkpoint <Tab>` → `list`, `save`, `rewind`)
- File paths (context-aware from workspace)
- Session names (from `sessions.index`)
- Checkpoint names (from checkpoint history)

**Command history search** (Ctrl+R):
```
(reverse-i-search)`test': /checkpoint save "Before test refactor"
```

**Sources:** [09-advanced-features/README.md:701-798](), [README.md:438-445]()

---

## Feature Integration Patterns

### Combined Feature Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant Session as "Session Management"
    participant Plan as "Planning Mode"
    participant Perm as "Permission Control"
    participant Task as "Background Tasks"
    participant Check as "Checkpoints"
    
    User->>Session: /session new "refactor-auth"
    Session-->>User: Created session-abc123
    
    User->>Plan: /plan Refactor auth module
    Plan->>Plan: Analyze complexity
    Plan-->>User: Show implementation plan
    
    User->>Plan: Approve plan
    Plan->>Perm: Check permission mode
    Perm-->>Plan: Mode: confirm
    
    Plan->>User: Request approval for Phase 1
    User->>Plan: Approve
    
    Plan->>Task: Start tests in background (bg-5001)
    Task-->>User: Tests running...
    
    Plan->>Check: Auto-checkpoint "Before refactor"
    Plan->>Plan: Execute Phase 1
    
    Task-->>User: Tests completed (bg-5001)
    
    Plan->>User: Phase 1 complete, proceed?
    User->>Plan: Continue
```

**Sources:** [09-advanced-features/README.md:1-36](), [README.md:610-660]()

---

## When to Use Advanced Features

| Scenario | Recommended Features | Configuration |
|----------|---------------------|---------------|
| **Complex multi-file refactoring** | Planning Mode + Checkpoints | `planning.autoEnter: true` |
| **Architectural decisions** | Extended Thinking | `extendedThinking.enabled: true` |
| **Code review** | Permission Mode (readonly) | `--permission-mode readonly` |
| **Learning/pair programming** | Permission Mode (confirm) | `--permission-mode confirm` |
| **CI/CD pipeline** | Headless Mode + JSON output | `--headless --output-format json` |
| **Long test suites** | Background Tasks | `backgroundTasks.enabled: true` |
| **Multiple feature branches** | Session Management | `sessions.autoSave: true` |
| **Safe experimentation** | Checkpoints + Planning | See [Checkpoints](#3.2) |
| **Batch processing** | Headless + CLI scripts | `--script tasks.claude` |
| **Team collaboration** | Project config + hooks | `.claude/config.json` |

**Sources:** [README.md:72-89](), [LEARNING-ROADMAP.md:217-271]()

---

## Best Practices

### Feature Selection Guidelines

**Planning Mode:**
- ✅ Use for multi-file refactoring, new features, architectural changes
- ❌ Avoid for simple bug fixes, formatting, single-file edits
- Configure `planning.complexityThreshold` to control auto-activation

**Extended Thinking:**
- ✅ Use for architectural decisions, complex trade-off analysis
- ❌ Avoid for straightforward implementation tasks
- Set `extendedThinking.showThinkingProcess: true` to learn from reasoning

**Permission Modes:**
- Use `readonly` for code review and security audits
- Use `confirm` for learning and pair programming
- Use `unrestricted` for trusted automation
- Configure `permissions.requireConfirmationFor` for specific dangerous commands

**Background Tasks:**
- ✅ Use for test suites, builds, deployments, long analysis
- ❌ Avoid for tasks requiring immediate results
- Limit `backgroundTasks.maxConcurrentTasks` based on system resources

**Headless Mode:**
- ✅ Use for CI/CD, scheduled tasks, batch processing
- ❌ Avoid for interactive development sessions
- Always set `--max-turns` to prevent runaway execution

**Session Management:**
- Create separate sessions for unrelated features
- Use descriptive names: `feature-auth`, `bug-payment-error`
- Configure `sessions.maxSessions` to manage disk usage

**Sources:** [09-advanced-features/README.md:1003-1033](), [LEARNING-ROADMAP.md:374-396]()

---

## Troubleshooting

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| **Planning mode not activating** | `complexityThreshold` too high | Lower `planning.complexityThreshold` or use `/plan` explicitly |
| **Permission prompts too frequent** | Mode set to `confirm` | Switch to `unrestricted` or use `--allowedTools` |
| **Background task limit reached** | Too many concurrent tasks | Increase `backgroundTasks.maxConcurrentTasks` |
| **Headless mode hangs** | No timeout configured | Set `headless.timeout` or use `--max-turns` |
| **Session not found** | Session expired or deleted | Check `sessions.maxSessions` and retention |
| **Config not loading** | Wrong file location | Verify `.claude/config.json` in project root |

**Sources:** [09-advanced-features/README.md:1-36]()

---

## Related Documentation

- [Planning & Extended Thinking](#8.1) - Detailed guide to planning and reasoning modes
- [Permission Modes & Background Tasks](#8.2) - Execution control and async operations
- [Headless Mode & Session Management](#8.3) - Non-interactive operation and multi-session workflows
- [Checkpoints & Rewind](#3.2) - Safe experimentation with conversation snapshots
- [CLI Interface](#2.1) - Complete command-line reference
- [Hooks System](#6.2) - Event-driven automation and validation
- [Configuration & Extension](#11) - Configuration system and customization

**Sources:** [README.md:1-749](), [LEARNING-ROADMAP.md:1-529]()

---

