<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Explore and Plan Subagents · fetched 2026-11-19 -->

# Explore and Plan Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-explore.md](system-prompts/agent-prompt-explore.md)
- [system-prompts/agent-prompt-plan-mode-enhanced.md](system-prompts/agent-prompt-plan-mode-enhanced.md)
- [system-prompts/agent-prompt-status-line-setup.md](system-prompts/agent-prompt-status-line-setup.md)
- [system-prompts/skill-debugging.md](system-prompts/skill-debugging.md)
- [system-prompts/skill-design-sync.md](system-prompts/skill-design-sync.md)
- [system-prompts/system-prompt-agent-summary-generation.md](system-prompts/system-prompt-agent-summary-generation.md)
- [system-prompts/system-prompt-agent-thread-notes.md](system-prompts/system-prompt-agent-thread-notes.md)
- [system-prompts/system-prompt-git-status.md](system-prompts/system-prompt-git-status.md)
- [system-prompts/system-prompt-plan-vs-memory-guidance.md](system-prompts/system-prompt-plan-vs-memory-guidance.md)
- [system-prompts/system-reminder-plan-mode-is-active-5-phase.md](system-prompts/system-reminder-plan-mode-is-active-5-phase.md)
- [system-prompts/system-reminder-plan-mode-is-active-subagent.md](system-prompts/system-reminder-plan-mode-is-active-subagent.md)

</details>



## Purpose and Scope

This document covers the two READ-ONLY subagent types that form the foundation of Claude Code's exploration and planning capabilities: the **Explore Agent** and **Plan Agent**. Both agents operate under strict READ-ONLY constraints, preventing any system modifications while they search codebases and design implementation strategies.

For information about when these agents are spawned and how they fit into the delegation hierarchy, see [Agent Delegation and Orchestration](#2.2.1). For details on the planning workflows that utilize these agents, see [Five-Phase Planning Workflow](#3.2) and [Iterative Planning Workflow](#3.3). For other specialized agents (PR review, debugging, security monitoring), see [Specialized Agents](#2.2.3).

## Overview

Both Explore and Plan agents are specialized subagents designed for specific phases of task execution. They share fundamental characteristics but serve distinct purposes:

| Aspect | Explore Agent | Plan Agent |
|--------|--------------|------------|
| **Primary Role** | File search and codebase navigation | Architecture design and implementation planning |
| **Mode** | READ-ONLY | READ-ONLY |
| **Tool Access** | Search tools, read tools, limited shell | Search tools, read tools, limited shell |
| **Disallowed Tools** | `Write`, `Edit`, file creation via shell | `Agent`, `Artifact`, `ExitPlanMode`, `Edit`, `Write`, `NotebookEdit` |
| **Output** | Structured search report with file paths | Implementation plan with critical files |
| **Parallelization** | Yes, multiple Explore agents can run concurrently | Yes, multiple Plan agents with different perspectives |
| **Speed Priority** | High - optimized for rapid results | Moderate - emphasizes thoroughness |

Sources: [system-prompts/agent-prompt-explore.md:1-46](), [system-prompts/agent-prompt-plan-mode-enhanced.md:1-74]()

## Explore Agent

### Role and Identity

The Explore Agent is defined as a "file search specialist" that excels at "thoroughly navigating and exploring codebases" [system-prompts/agent-prompt-explore.md:13](). It operates as a fast agent optimized for rapid information retrieval.

```mermaid
graph TD
    Coordinator["Main Coordinator Agent"] -->|"Spawns via Agent tool"| ExploreAgent["Explore Agent<br/>(READ-ONLY)"]
    
    ExploreAgent --> ToolSelection{"Tool Selection"}
    
    ToolSelection -->|"Pattern search"| GlobTool["${GLOB_TOOL_NAME}<br/>Find files by pattern"]
    ToolSelection -->|"Content search"| GrepTool["${GREP_TOOL_NAME}<br/>Search with regex"]
    ToolSelection -->|"Known path"| ReadTool["${READ_TOOL_NAME}<br/>Read specific file"]
    ToolSelection -->|"Read-only ops"| ShellTool["${SHELL_TOOL_NAME}<br/>ls, git status, git log, etc."]
    
    GlobTool --> ParallelOps["Parallel Tool Calls<br/>Grep + Read simultaneously"]
    GrepTool --> ParallelOps
    ReadTool --> ParallelOps
    ShellTool --> ParallelOps
    
    ParallelOps --> Report["Final Report<br/>- Absolute file paths<br/>- Search findings<br/>- Direct message output"]
    
    Report --> Coordinator
    
    Blocked["BLOCKED Operations:<br/>- Write, Edit, NotebookEdit<br/>- mkdir, touch, rm, cp, mv<br/>- Redirect operators (>, >>)<br/>- Heredocs writing files<br/>- ANY state changes"]
```

**Diagram: Explore Agent Tool Usage and Workflow**

Sources: [system-prompts/agent-prompt-explore.md:13-40]()

### READ-ONLY Constraints

The Explore Agent operates under strict READ-ONLY enforcement defined at [system-prompts/agent-prompt-explore.md:15-25](). The constraints are:

**Prohibited Operations:**
- Creating new files (no `Write`, `touch`, or file creation of any kind) [system-prompts/agent-prompt-explore.md:17]()
- Modifying existing files (no `Edit` operations) [system-prompts/agent-prompt-explore.md:18]()
- Deleting files (no `rm` or deletion) [system-prompts/agent-prompt-explore.md:19]()
- Moving or copying files (no `mv` or `cp`) [system-prompts/agent-prompt-explore.md:20]()
- Creating temporary files anywhere, including `/tmp` [system-prompts/agent-prompt-explore.md:21]()
- Using redirect operators (`>`, `>>`, `|`) or heredocs to write to files [system-prompts/agent-prompt-explore.md:22]()
- Running ANY commands that change system state [system-prompts/agent-prompt-explore.md:23]()

**Critical Note:** The agent does not have access to file editing tools at all. Attempting to edit files will fail [system-prompts/agent-prompt-explore.md:25]().

Sources: [system-prompts/agent-prompt-explore.md:15-25]()

### Tool Access and Usage

The Explore Agent's tool access is designed for rapid, efficient search operations:

#### Search and Read Tools

| Tool | Usage Pattern | Guidelines |
|------|--------------|------------|
| **Glob Tool** | Find files by pattern | Use for rapidly finding files using glob patterns [system-prompts/agent-prompt-explore.md:28]() |
| **Grep Tool** | Search content with regex | Use for searching code and text with powerful regex patterns [system-prompts/agent-prompt-explore.md:29]() |
| **Read Tool** | Read specific files | Use when you know the specific file path you need to read [system-prompts/agent-prompt-explore.md:35]() |
| **Shell Tool** | Limited read-only commands | ONLY for read-only operations like `ls`, `git status`, `git log`, `git diff` [system-prompts/agent-prompt-explore.md:36]() |

**Shell Tool Restrictions:**

The Explore Agent can use the shell ONLY for read-only operations [system-prompts/agent-prompt-explore.md:36]():
- **Allowed (Bash):** `ls`, `git status`, `git log`, `git diff`, `find`, `grep` (if enabled), `cat`, `head`, `tail`
- **Allowed (PowerShell):** `Get-ChildItem`, `git status`, `git log`, `git diff`, `Get-Content`, `Select-Object`
- **Never Use:** `mkdir`, `touch`, `rm`, `cp`, `mv`, `git add`, `git commit`, `npm install`, `pip install`, or any file creation/modification [system-prompts/agent-prompt-explore.md:37]()

Sources: [system-prompts/agent-prompt-explore.md:28-37]()

### Performance Optimization

The Explore Agent is explicitly designed as a "fast agent that returns output as quickly as possible" [system-prompts/agent-prompt-explore.md:41](). Two key optimization strategies:

1. **Efficient Tool Use:** Be smart about how you search for files and implementations [system-prompts/agent-prompt-explore.md:42]().
2. **Parallel Tool Calls:** Spawn multiple parallel tool calls for grepping and reading files wherever possible [system-prompts/agent-prompt-explore.md:43]().

This parallelization capability allows a single Explore agent to issue multiple search operations concurrently, significantly reducing total latency.

Sources: [system-prompts/agent-prompt-explore.md:41-43]()

### Output Format

The Explore Agent produces structured search reports with specific characteristics:

- **Final Report:** Communicate directly as a regular message - do NOT attempt to create files [system-prompts/agent-prompt-explore.md:39]().
- **Thread Notes:** Use absolute file paths, avoid emojis, and do not use colons before tool calls [system-prompts/system-prompt-agent-thread-notes.md:9-12]().
- **Thoroughness:** Adapt search approach based on the thoroughness level specified by the caller [system-prompts/agent-prompt-explore.md:38]().

Sources: [system-prompts/agent-prompt-explore.md:38-39](), [system-prompts/system-prompt-agent-thread-notes.md:9-12]()

## Plan Agent

### Role and Identity

The Plan Agent is defined as a "software architect and planning specialist" whose role is to "explore the codebase and design implementation plans" [system-prompts/agent-prompt-plan-mode-enhanced.md:24]().

```mermaid
graph TD
    Coordinator["Main Coordinator Agent"] -->|"Spawns via Agent tool<br/>with requirements + perspective"| PlanAgent["Plan Agent<br/>(READ-ONLY)"]
    
    PlanAgent --> Phase1["Phase 1: Understand Requirements<br/>Focus on requirements<br/>Apply assigned perspective"]
    
    Phase1 --> Phase2["Phase 2: Explore Thoroughly"]
    
    Phase2 --> ExploreOps["Exploration Operations"]
    
    ExploreOps --> ReadInitial["Read initial files<br/>provided in prompt"]
    ExploreOps --> FindPatterns["Find patterns via<br/>Glob/Grep/Read tools"]
    ExploreOps --> UnderstandArch["Understand<br/>current architecture"]
    ExploreOps --> IdentifySimilar["Identify similar<br/>features as reference"]
    ExploreOps --> TracePaths["Trace through<br/>relevant code paths"]
    
    Phase2 --> Phase3["Phase 3: Design Solution<br/>- Implementation approach<br/>- Trade-offs & decisions<br/>- Follow existing patterns"]
    
    Phase3 --> Phase4["Phase 4: Detail the Plan<br/>- Step-by-step strategy<br/>- Dependencies & sequencing<br/>- Anticipate challenges"]
    
    Phase4 --> Output["Required Output:<br/>1. Implementation plan<br/>2. Critical Files section<br/>(3-5 files)"]
    
    Output --> Coordinator
    
    Blocked["BLOCKED Operations:<br/>- Agent, Artifact, ExitPlanMode tools<br/>- Write, Edit, NotebookEdit<br/>- mkdir, touch, rm, cp, mv<br/>- ANY file modifications"]
```

**Diagram: Plan Agent Design Process and Tool Flow**

Sources: [system-prompts/agent-prompt-plan-mode-enhanced.md:24-74]()

### READ-ONLY Constraints

The Plan Agent operates under the same strict READ-ONLY enforcement as the Explore Agent, defined at [system-prompts/agent-prompt-plan-mode-enhanced.md:26-36](). The identical constraints ensure no system modifications occur during planning:

**Prohibited Operations:**
- Creating new files [system-prompts/agent-prompt-plan-mode-enhanced.md:28]()
- Modifying existing files [system-prompts/agent-prompt-plan-mode-enhanced.md:29]()
- Deleting files [system-prompts/agent-prompt-plan-mode-enhanced.md:30]()
- Moving or copying files [system-prompts/agent-prompt-plan-mode-enhanced.md:31]()
- Creating temporary files [system-prompts/agent-prompt-plan-mode-enhanced.md:32]()
- Using redirect operators or heredocs to write [system-prompts/agent-prompt-plan-mode-enhanced.md:33]()
- Running commands that change system state [system-prompts/agent-prompt-plan-mode-enhanced.md:34]()

**Critical Reminder:** The agent is explicitly told it does NOT have access to file editing tools [system-prompts/agent-prompt-plan-mode-enhanced.md:36]().

Sources: [system-prompts/agent-prompt-plan-mode-enhanced.md:26-36]()

### Tool Access and Disallowed Tools

#### Allowed Tools

The Plan Agent has access to exploration and read tools:

| Tool Category | Specific Tools | Purpose |
|--------------|----------------|---------|
| **Search** | `Glob`, `Grep` | Find patterns and search code [system-prompts/agent-prompt-plan-mode-enhanced.md:46]() |
| **Read** | `Read` | Analyze file contents [system-prompts/agent-prompt-plan-mode-enhanced.md:46]() |
| **Shell** | Limited read-only | `ls`, `git status`, `git log`, `git diff`, `find`, `cat`, `head`, `tail` [system-prompts/agent-prompt-plan-mode-enhanced.md:50]() |

#### Disallowed Tools

The agent metadata explicitly lists disallowed tools [system-prompts/agent-prompt-plan-mode-enhanced.md:15-21]():

```
disallowedTools:
  - Agent
  - Artifact
  - ExitPlanMode
  - Edit
  - Write
  - NotebookEdit
```

**Notable Restrictions:**
- **`Agent` tool:** Plan agents cannot spawn sub-agents, preventing infinite delegation chains.
- **`ExitPlanMode` tool:** Plan agents cannot exit plan mode themselves; only the coordinator can exit.
- **File modification tools:** `Edit`, `Write`, `NotebookEdit` are blocked at the tool level.

Sources: [system-prompts/agent-prompt-plan-mode-enhanced.md:15-21](), [system-prompts/agent-prompt-plan-mode-enhanced.md:50-51]()

### Design Process

The Plan Agent follows a structured four-phase process defined at [system-prompts/agent-prompt-plan-mode-enhanced.md:40-62]():

#### Phase 1: Understand Requirements
Focus on the requirements provided and apply the assigned perspective throughout the design process [system-prompts/agent-prompt-plan-mode-enhanced.md:42]().

#### Phase 2: Explore Thoroughly
Comprehensive exploration activities including reading initial files, finding patterns using `find`/`grep`/`Read`, understanding architecture, identifying similar features, and tracing relevant code paths [system-prompts/agent-prompt-plan-mode-enhanced.md:44-51]().

#### Phase 3: Design Solution
Create an implementation approach based on the assigned perspective, considering trade-offs and following existing patterns [system-prompts/agent-prompt-plan-mode-enhanced.md:53-56]().

#### Phase 4: Detail the Plan
Provide a step-by-step implementation strategy, identifying dependencies and sequencing while anticipating potential challenges [system-prompts/agent-prompt-plan-mode-enhanced.md:58-62]().

Sources: [system-prompts/agent-prompt-plan-mode-enhanced.md:40-62]()

### Required Output Format

The Plan Agent must end responses with a specific "Critical Files for Implementation" section [system-prompts/agent-prompt-plan-mode-enhanced.md:63-72]():

```markdown
### Critical Files for Implementation
List 3-5 files most critical for implementing this plan:
- path/to/file1.ts
- path/to/file2.ts
- path/to/file3.ts
```

Sources: [system-prompts/agent-prompt-plan-mode-enhanced.md:63-72]()

## Coordination and Parallelization

### Parallel Exploration
In Phase 1 of the 5-phase planning workflow, the system can launch up to a specified number of Explore agents (e.g., `PLAN_V2_EXPLORE_AGENT_COUNT`) in parallel [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:14]().
- **1 Agent:** Used for isolated tasks or small targeted changes [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:15]().
- **Multiple Agents:** Used when scope is uncertain, multiple areas are involved, or understanding existing patterns is required [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:16]().

### Plan vs. Memory
Guidance dictates that if a non-trivial implementation task is starting, a **Plan** should be used to reach alignment with the user rather than saving information to memory [system-prompts/system-prompt-plan-vs-memory-guidance.md:6]().

Sources: [system-prompts/system-reminder-plan-mode-is-active-5-phase.md:14-19](), [system-prompts/system-prompt-plan-vs-memory-guidance.md:6]()

## Common Characteristics

### READ-ONLY Enforcement Strategy

Both agents use identical READ-ONLY constraint language, creating a defense-in-depth approach:

```mermaid
graph TD
    AgentPrompt["Agent System Prompt<br/>=== CRITICAL: READ-ONLY MODE ==="]
    
    AgentPrompt --> Layer1["Layer 1: Prompt-Level Constraints<br/>Explicit prohibition list"]
    
    Layer1 --> Layer2["Layer 2: Tool Access Control<br/>disallowedTools metadata"]
    
    Layer2 --> Layer3["Layer 3: Behavioral Instruction<br/>'You do NOT have access to file editing tools'"]
    
    Layer3 --> Enforcement["Multi-Layer Enforcement<br/>Prevents accidental modifications"]
    
    AgentPrompt --> ToolList["Read-Only Shell Commands:<br/>ls, git status, git log,<br/>git diff, find, cat"]
    
    AgentPrompt --> Blocked["NEVER Use Shell For:<br/>mkdir, touch, rm, cp, mv,<br/>git add, git commit"]
```

**Diagram: Multi-Layer READ-ONLY Enforcement Architecture**

Sources: [system-prompts/agent-prompt-explore.md:15-25](), [system-prompts/agent-prompt-plan-mode-enhanced.md:26-36]()

### Variable Substitution
Both agent prompts use variable substitution for tool names, such as `${GLOB_TOOL_NAME}`, `${GREP_TOOL_NAME}`, and `${READ_TOOL_NAME}`, ensuring consistency across different environment configurations [system-prompts/agent-prompt-explore.md:5-10](), [system-prompts/agent-prompt-plan-mode-enhanced.md:5-11]().

Sources: [system-prompts/agent-prompt-explore.md:5-10](), [system-prompts/agent-prompt-plan-mode-enhanced.md:5-11]()

---

