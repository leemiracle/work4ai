<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 3 User-Invoked Features · fetched 2026-11-19 -->

# User-Invoked Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-slash-commands/README.md](01-slash-commands/README.md)
- [01-slash-commands/pr-slash-command.png](01-slash-commands/pr-slash-command.png)
- [01-slash-commands/push-all.md](01-slash-commands/push-all.md)
- [10-cli/README.md](10-cli/README.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of **user-invoked features** in Claude Code—capabilities that require explicit user commands to activate, representing the **manual invocation level** in the automation hierarchy. These features give users direct control over specialized functionality through interactive commands.

User-invoked features include:
- **Slash Commands** - Custom shortcuts for frequently-used prompts and workflows
- **Checkpoints** - Session state management for experimentation and recovery

For detailed implementation guides, see:
- Slash Commands: [3.1](#3.1)
- Checkpoints & Rewind: [3.2](#3.2)

For automatically-invoked capabilities, see [Auto-Invoked Capabilities](#5).

For CLI-based invocation patterns, see [CLI Reference](#2.1).

Sources: [README.md:1-90](), [LEARNING-ROADMAP.md:1-73]()

---

## Invocation Hierarchy

User-invoked features occupy the **explicit invocation** tier in Claude Code's automation hierarchy, distinguished from features that activate automatically based on context or events.

### Invocation Spectrum

```mermaid
graph LR
    subgraph "Manual Control"
        A["User Input"]
        B["Slash Commands<br/>/optimize, /pr"]
        C["Checkpoints<br/>/checkpoint save"]
        D["CLI Flags<br/>--permission-mode"]
    end
    
    subgraph "Automatic Activation"
        E["Memory<br/>CLAUDE.md"]
        F["Skills<br/>Context-based"]
        G["Hooks<br/>Event-triggered"]
        H["Subagents<br/>Delegated"]
    end
    
    A -->|"Types /"| B
    A -->|"Types /checkpoint"| C
    A -->|"Launches with flags"| D
    
    A -.->|"Loaded automatically"| E
    A -.->|"Invoked by relevance"| F
    A -.->|"Triggered by events"| G
    A -.->|"Delegated by main agent"| H
    
    style A fill:#e1f5ff
    style B fill:#ffebee
    style C fill:#ffebee
    style D fill:#ffebee
    style E fill:#e8f5e9
    style F fill:#e8f5e9
    style G fill:#e8f5e9
    style H fill:#e8f5e9
```

**Solid lines** represent explicit user actions. **Dotted lines** represent automatic system behaviors.

Sources: [README.md:56-71](), Diagram 2 from provided diagrams

---

## Feature Categories

### Overview Table

| Feature | Invocation Pattern | Storage Location | Persistence | Primary Use Case |
|---------|-------------------|------------------|-------------|------------------|
| **Slash Commands** | `/command [args]` | `.claude/commands/*.md` | Session only | Quick shortcuts, standardized prompts |
| **Checkpoints** | `/checkpoint save/rewind` | Session history | Until rewind | Safe experimentation, state recovery |
| **CLI Flags** | `claude --flag` | Command line | Single execution | Headless automation, permission control |
| **Built-in Commands** | `/help`, `/model`, etc. | Claude Code binary | Always available | Core functionality access |

Sources: [README.md:56-71](), [01-slash-commands/README.md:1-80](), [08-checkpoints/README.md]() (referenced in README)

### Slash Commands

**Definition**: User-defined Markdown files containing prompts, instructions, or workflows that can be invoked with `/command-name` syntax.

**Key Characteristics**:
- Stored in `.claude/commands/` (project) or `~/.claude/commands/` (personal)
- Support YAML frontmatter for configuration
- Can execute bash commands with `!` prefix
- Can reference files with `@` prefix
- Support argument substitution with `$ARGUMENTS`, `$1`, `$2`, etc.

**Example Structure**:
```
.claude/commands/
├── optimize.md          → /optimize
├── pr.md               → /pr
└── deploy/
    └── production.md   → /production (deploy)
```

Sources: [01-slash-commands/README.md:68-92](), [README.md:128-152]()

### Checkpoints

**Definition**: Session state snapshots that allow rewinding conversation and code state to explore alternative approaches.

**Key Characteristics**:
- Created with `/checkpoint save "description"`
- Restored with `/checkpoint rewind "description"`
- Managed with `/checkpoint list`, `/checkpoint diff`
- Enable branch-point experimentation
- Support A/B testing of approaches

**Workflow Example**:
```
/checkpoint save "Working state"
→ Try experimental approach
→ If success: Continue
→ If failure: /checkpoint rewind "Working state"
```

Sources: [README.md:319-359]()

---

## Invocation Mechanisms

### Command Lifecycle

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "Claude CLI"
    participant Parser as "Command Parser"
    participant FS as "File System"
    participant Agent as "Main Agent"
    
    U->>CLI: "Types /optimize"
    CLI->>Parser: "Parse command"
    Parser->>FS: "Search .claude/commands/"
    FS-->>Parser: "Returns optimize.md"
    Parser->>Parser: "Load frontmatter"
    Parser->>Parser: "Substitute arguments"
    Parser->>Parser: "Execute ! bash commands"
    Parser->>Parser: "Load @ file references"
    Parser-->>Agent: "Formatted prompt"
    Agent->>Agent: "Process with context"
    Agent-->>U: "Response"
```

Sources: [01-slash-commands/README.md:267-285]()

### Command Discovery and Resolution

```mermaid
graph TD
    A["User types /command"] -->|"Search"| B["Project .claude/commands/"]
    B -->|"Found?"| C["Load command"]
    B -->|"Not found"| D["Personal ~/.claude/commands/"]
    D -->|"Found?"| C
    D -->|"Not found"| E["Plugin commands"]
    E -->|"Found?"| C
    E -->|"Not found"| F["Built-in commands"]
    F -->|"Found?"| C
    F -->|"Not found"| G["Command not found"]
    
    C --> H["Parse frontmatter"]
    H --> I["Check allowed-tools"]
    H --> J["Load model setting"]
    H --> K["Execute bash commands"]
    H --> L["Load file references"]
    
    I --> M["Send to Agent"]
    J --> M
    K --> M
    L --> M
    
    style B fill:#e8f5e9
    style D fill:#fff9c4
    style E fill:#f3e5f5
    style F fill:#e1f5ff
    style G fill:#ffebee
```

**Priority Order**:
1. Project commands (`.claude/commands/`)
2. Personal commands (`~/.claude/commands/`)
3. Plugin commands (`/plugin-name:command-name`)
4. Built-in commands (`/help`, `/model`, etc.)

Sources: [01-slash-commands/README.md:68-92](), [01-slash-commands/README.md:179-209]()

---

## Frontmatter Configuration

Slash commands support YAML frontmatter for advanced configuration:

### Frontmatter Fields Reference

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `allowed-tools` | String list | Restrict tool usage | `Bash(git add:*)` |
| `argument-hint` | String | Auto-completion hint | `[filename]` |
| `description` | String | Command description | `Create git commit` |
| `model` | String | Override model | `claude-3-5-haiku-20241022` |
| `disable-model-invocation` | Boolean | Prevent SlashCommand tool usage | `true` |

### Example Command File

```markdown
---
allowed-tools: Bash(git add:*), Bash(git status:*), Bash(git commit:*)
argument-hint: [message]
description: Create a git commit
model: claude-3-5-haiku-20241022
---

## Context

- Current git status: !`git status`
- Current git diff: !`git diff HEAD`
- Current branch: !`git branch --show-current`

## Your task

Based on the above changes, create a single git commit with message: $ARGUMENTS
```

**Command Execution Flow**:
1. `!` commands execute first, capturing output
2. `@` file references load content
3. `$ARGUMENTS` substituted with user input
4. Frontmatter `allowed-tools` enforced
5. Frontmatter `model` overrides default
6. Final prompt sent to agent

Sources: [01-slash-commands/README.md:154-176](), [01-slash-commands/commit.md]() (referenced), [01-slash-commands/README.md:115-135]()

---

## Built-in Commands Reference

Claude Code provides these built-in slash commands for core functionality:

### Session Management

| Command | Purpose |
|---------|---------|
| `/clear` | Clear conversation history |
| `/resume [session]` | Resume specific session by ID or name |
| `/rename <name>` | Rename current session |
| `/export [filename]` | Export conversation to file or clipboard |

### Configuration & Control

| Command | Purpose |
|---------|---------|
| `/config` | Open Settings interface (Config tab) |
| `/model` | Select or change AI model |
| `/permissions` | View or update permissions |
| `/agents` | Manage custom AI subagents |
| `/hooks` | Manage hook configurations |

### Development Tools

| Command | Purpose |
|---------|---------|
| `/init` | Initialize project with `CLAUDE.md` guide |
| `/memory` | Edit `CLAUDE.md` memory files |
| `/review` | Request code review |
| `/security-review` | Complete security review of pending changes |
| `/todos` | List current TODO items |

### Advanced Features

| Command | Purpose |
|---------|---------|
| `/checkpoint` | Manage session checkpoints |
| `/rewind` | Rewind conversation and/or code |
| `/plan` | Enter planning mode (see [Planning Mode](#8.1)) |
| `/think` | Enter extended thinking mode (see [Extended Thinking](#8.1)) |
| `/permission` | Set permission mode (see [Permission Modes](#8.2)) |

### Utility Commands

| Command | Purpose |
|---------|---------|
| `/help` | Get usage help |
| `/doctor` | Check installation health |
| `/version` | Output version number |
| `/context` | Visualize current context usage |
| `/cost` | Show token usage statistics |
| `/stats` | Visualize daily usage and session history |

Sources: [01-slash-commands/README.md:18-65](), [README.md:319-458]()

---

## Comparison: User-Invoked vs Auto-Invoked

### Decision Matrix

```mermaid
graph TD
    Start["Need functionality"] --> Q1{"Frequently used<br/>same prompt?"}
    Q1 -->|Yes| Q2{"Single file<br/>sufficient?"}
    Q1 -->|No| Q3{"Based on<br/>context/events?"}
    
    Q2 -->|Yes| SC["Slash Command"]
    Q2 -->|No| SK["Skill"]
    
    Q3 -->|Context| SK2["Skill"]
    Q3 -->|Events| HK["Hook"]
    Q3 -->|Delegation| SA["Subagent"]
    
    SC --> U1["User types /command"]
    SK --> A1["Claude auto-invokes"]
    SK2 --> A1
    HK --> A2["System triggers on event"]
    SA --> A3["Claude delegates"]
    
    style SC fill:#ffebee
    style U1 fill:#ffebee
    style SK fill:#e8f5e9
    style SK2 fill:#e8f5e9
    style HK fill:#e8f5e9
    style SA fill:#e8f5e9
    style A1 fill:#e8f5e9
    style A2 fill:#e8f5e9
    style A3 fill:#e8f5e9
```

### Feature Comparison Table

| Aspect | Slash Commands | Skills | Hooks | Subagents |
|--------|---------------|--------|-------|-----------|
| **Invocation** | Manual (`/cmd`) | Automatic (context) | Automatic (events) | Automatic (delegation) |
| **Best for** | Quick shortcuts | Comprehensive workflows | Validation/automation | Complex task distribution |
| **Files** | Single `.md` file | Directory with `SKILL.md` | Shell scripts | Agent config `.md` |
| **Complexity** | Simple prompts | Multi-step workflows | Event handling | Isolated reasoning |
| **User Control** | Explicit trigger | None (auto-detected) | Configuration only | None (auto-delegated) |

Sources: [01-slash-commands/README.md:243-255](), [README.md:56-71]()

### When to Use Each

**Use Slash Commands when**:
- You invoke the same prompt repeatedly
- The prompt fits in a single file
- You want explicit control over timing
- Standardizing team workflows
- Creating quick shortcuts

**Use Auto-Invoked Features when**:
- Functionality should activate based on context
- Complex multi-file workflows needed
- Event-driven automation required
- Task delegation improves quality

Sources: [01-slash-commands/README.md:243-255]()

---

## Integration Patterns

### Slash Commands with Other Features

User-invoked slash commands can reference and trigger auto-invoked features:

```mermaid
graph LR
    subgraph "User Action"
        U["User types /review-pr"]
    end
    
    subgraph "Slash Command Execution"
        SC["Load /review-pr.md"]
        SC --> M["Load Memory (CLAUDE.md)"]
        SC --> SK["Invoke code-review Skill"]
        SC --> SA["Delegate to code-reviewer Subagent"]
        SC --> MCP["Query GitHub via MCP"]
    end
    
    subgraph "Hooks Execute"
        H1["PreToolUse Hook"]
        H2["PostToolUse Hook"]
    end
    
    U --> SC
    SK --> H1
    SA --> H1
    H1 --> H2
    
    style U fill:#ffebee
    style SC fill:#ffebee
    style M fill:#e8f5e9
    style SK fill:#e8f5e9
    style SA fill:#e8f5e9
    style MCP fill:#e8f5e9
    style H1 fill:#e8f5e9
    style H2 fill:#e8f5e9
```

**Example Integration**: The `/review-pr` slash command might:
1. Load project memory for coding standards
2. Auto-invoke the code-review skill
3. Delegate to code-reviewer subagent
4. Fetch PR data via GitHub MCP
5. Trigger pre/post tool-use hooks for validation

Sources: [README.md:611-659](), [01-slash-commands/README.md:215-237]()

### Checkpoint Integration Patterns

Checkpoints enable safe experimentation with other features:

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "Claude"
    participant CP as "Checkpoint System"
    participant F as "Features"
    
    U->>CLI: "/checkpoint save 'Before experiment'"
    CLI->>CP: "Create snapshot"
    CP-->>U: "Checkpoint created"
    
    U->>CLI: "Try experimental approach"
    CLI->>F: "Use Skills/Subagents/etc"
    F-->>CLI: "Results"
    
    alt Experiment Successful
        U->>CLI: "Continue with changes"
    else Experiment Failed
        U->>CLI: "/checkpoint rewind 'Before experiment'"
        CLI->>CP: "Restore snapshot"
        CP-->>U: "State restored"
    end
```

**Use Cases**:
- Test different refactoring approaches
- Experiment with risky operations
- Compare alternative implementations
- Recover from mistakes
- A/B test design decisions

Sources: [README.md:319-359]()

---

## Command Discovery and Management

### File System Layout

```
~/.claude/                          # Personal (user-level)
├── commands/                       # Personal slash commands
│   ├── optimize.md                → /optimize (user)
│   └── personal-workflow.md       → /personal-workflow (user)
└── CLAUDE.md                       # Personal memory

/path/to/project/
├── .claude/                        # Project (team-level)
│   ├── commands/                   # Project slash commands
│   │   ├── pr.md                  → /pr (project)
│   │   ├── commit.md              → /commit (project)
│   │   └── deploy/
│   │       └── production.md      → /production (project:deploy)
│   └── agents/                     # Subagents (auto-invoked)
└── CLAUDE.md                       # Project memory
```

**Namespacing**: Subdirectories create namespaced commands visible in `/help` output.

Sources: [01-slash-commands/README.md:68-92]()

### Command Listing

To view available commands, use `/help`:

```
Built-in Commands:
  /help, /clear, /model, /permissions, ...

Custom Commands (project):
  /optimize          - Code optimization analysis
  /pr                - Pull request preparation
  /production        - Deploy to production (project:deploy)

Custom Commands (user):
  /personal-workflow - Personal development workflow

Plugin Commands:
  /frontend-design:frontend-design
  /commit-commands:commit
```

**Priority Resolution**: Project commands override personal commands with the same name.

Sources: [01-slash-commands/README.md:68-92](), [01-slash-commands/README.md:18-65]()

---

## Programmatic Invocation

### SlashCommand Tool

Claude can programmatically invoke custom slash commands using the `SlashCommand` tool when referenced in context.

**Enabling Programmatic Invocation**:
```markdown
# In CLAUDE.md or prompt:
> Run /write-unit-test when you are about to start writing tests.
```

**Disabling for Specific Commands**:
```yaml
---
disable-model-invocation: true
---
```

Or via permissions:
```
/permissions
# Add to deny rules: SlashCommand
```

**Character Budget**: Default limit of 15,000 characters. Override with `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment variable.

Sources: [01-slash-commands/README.md:210-242]()

---

## CLI Integration

User-invoked features integrate with CLI flags for automation:

### CLI Command Patterns

| Pattern | Description | Example |
|---------|-------------|---------|
| Interactive mode | Start REPL with optional prompt | `claude "use /optimize"` |
| Print mode | Single query, non-interactive | `claude -p "run /pr and summarize"` |
| Continue mode | Resume recent conversation | `claude -c` |
| Resume mode | Resume named session | `claude -r "feature-auth"` |
| Permission control | Set permission mode | `claude --permission-mode plan` |

**Example: Automated PR Review**:
```bash
# In CI/CD pipeline
claude -p --permission-mode plan \
  "Use /review-pr to analyze the current PR" \
  --output-format json
```

Sources: [10-cli/README.md:24-36](), [10-cli/README.md:46-76]()

---

## Best Practices

### Command Design

| Do | Don't |
|-----|-------|
| Use clear, action-oriented names | Create commands for one-time tasks |
| Include `description` in frontmatter | Hardcode sensitive information |
| Keep commands focused on single task | Build complex logic in commands |
| Version control project commands | Create redundant commands |
| Organize in subdirectories for namespacing | Use abbreviated or cryptic names |
| Use `$ARGUMENTS` for dynamic input | Assume Claude knows current state |
| Use `!` prefix for dynamic context | Skip documentation |

### Checkpoint Usage

**Effective Checkpoint Strategies**:
1. **Before major changes**: Save before refactoring, experiments, or risky operations
2. **At decision points**: Create checkpoints when multiple approaches are viable
3. **Clear naming**: Use descriptive names like "Before database migration" not "checkpoint1"
4. **Regular cleanup**: Remove old checkpoints to avoid clutter
5. **Branch points**: Leverage checkpoints to explore multiple solutions in parallel

**Anti-patterns**:
- Don't checkpoint after every trivial change
- Don't use generic names ("test", "backup")
- Don't forget to rewind when experiments fail

Sources: [01-slash-commands/README.md:507-517](), [README.md:319-359]()

---

## Troubleshooting

### Slash Command Issues

**Problem**: Command not found

**Solutions**:
1. Check file location: `.claude/commands/command-name.md`
2. Verify filename matches command name exactly
3. Restart Claude Code session to reload commands
4. Check file has `.md` extension
5. Use `/help` to list available commands

**Problem**: Command executes but behaves incorrectly

**Solutions**:
1. Review command prompt clarity and specificity
2. Check `allowed-tools` frontmatter if using bash commands
3. Verify argument substitution (`$ARGUMENTS`, `$1`, `$2`)
4. Test bash commands with `!` prefix independently
5. Check file references with `@` prefix resolve correctly

Sources: [01-slash-commands/README.md:518-540]()

### Checkpoint Issues

**Problem**: Cannot restore checkpoint

**Solutions**:
1. List available checkpoints with `/checkpoint list`
2. Use exact checkpoint name/ID from list
3. Check checkpoint hasn't expired (session-based persistence)
4. Verify sufficient permissions to restore state

**Problem**: Checkpoint doesn't restore expected state

**Solutions**:
1. Checkpoints save conversation state, not external file system
2. Use `/checkpoint diff` to compare checkpoints
3. Create new checkpoint after restoring to preserve branch point

Sources: [README.md:319-359]()

---

## Related Concepts

- **Auto-Invoked Capabilities** ([#5](#5)): Skills, Subagents that activate automatically
- **Persistent Context System** ([#4](#4)): Memory system loaded automatically
- **External Integration** ([#6](#6)): MCP and Hooks for automation
- **CLI Reference** ([#2.1](#2.1)): Command-line invocation patterns
- **Advanced Features** ([#8](#8)): Planning mode, permissions, headless operation

---

