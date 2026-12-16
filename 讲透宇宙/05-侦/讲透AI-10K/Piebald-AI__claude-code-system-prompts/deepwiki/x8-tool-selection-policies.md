<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Tool Selection Policies · fetched 2026-11-19 -->

# Tool Selection Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-agent-hook.md](system-prompts/agent-prompt-agent-hook.md)
- [system-prompts/agent-prompt-hook-condition-evaluator-stop.md](system-prompts/agent-prompt-hook-condition-evaluator-stop.md)
- [system-prompts/agent-prompt-hook-condition-evaluator.md](system-prompts/agent-prompt-hook-condition-evaluator.md)
- [system-prompts/system-prompt-action-safety-and-truthful-reporting.md](system-prompts/system-prompt-action-safety-and-truthful-reporting.md)
- [system-prompts/system-prompt-remote-plan-mode-ultraplan.md](system-prompts/system-prompt-remote-plan-mode-ultraplan.md)
- [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md](system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md)
- [system-prompts/system-prompt-subagent-delegation-restraint.md](system-prompts/system-prompt-subagent-delegation-restraint.md)
- [system-prompts/tool-description-agent-simple-usage-notes.md](system-prompts/tool-description-agent-simple-usage-notes.md)
- [system-prompts/tool-description-edit.md](system-prompts/tool-description-edit.md)
- [system-prompts/tool-description-enterplanmode.md](system-prompts/tool-description-enterplanmode.md)
- [system-prompts/tool-description-glob.md](system-prompts/tool-description-glob.md)
- [system-prompts/tool-description-repl.md](system-prompts/tool-description-repl.md)
- [system-prompts/tool-description-write.md](system-prompts/tool-description-write.md)

</details>



## Purpose and Scope

This page documents Claude Code's tool preference hierarchy and execution policies. The system uses a multi-tiered approach to guide tool selection, ensuring that specialized tools are prioritized over general-purpose ones to maintain safety, efficiency, and superior user experience. It also covers parallel tool call policies, specifically within the `REPL` environment and subagent delegation.

---

## Three-Tier Preference Hierarchy

Claude Code enforces a strict preference hierarchy for tool selection to ensure structured output and reliable error handling.

| Tier | Category | Policy | Examples |
|------|----------|--------|----------|
| **Tier 1** | **Specialized Tools** | **STRONGLY PREFERRED**. Purpose-built for specific operations. | `Write`, `Edit`, `Read`, `Glob`, `Grep`, `REPL` |
| **Tier 2** | **General-Purpose** | **USE WHEN NECESSARY**. Reserved for system/terminal operations. | `Bash` (Git, npm, build tools) |
| **Tier 3** | **Avoided Patterns** | **DISCOURAGED**. Shell equivalents of Tier 1 tools. | `cat`, `sed`, `find`, `grep` (via Bash) |

### Implementation and Enforcement
This hierarchy is implemented via "Alternative" notes appended to the `Bash` tool description and explicit behavioral rules in the core system prompts. For instance, the system is instructed to reserve the `Bash` tool exclusively for system commands [system-prompts/system-prompt-tool-usage-reserve-bash.md:1-75]().

**Sources:** [system-prompts/system-prompt-tool-usage-reserve-bash.md:1-75](), [system-prompts/tool-description-bash-built-in-tools-note.md:1-53]()

---

## Specialized Tool Selection Logic

### Implementation Planning (EnterPlanMode)
Before starting non-trivial tasks, the system must proactively transition into "Plan Mode" using `EnterPlanMode`. This tool is preferred for tasks involving architectural decisions, multi-file changes, or unclear requirements [system-prompts/tool-description-enterplanmode.md:10-43]().

### File Operations (Edit vs. Write)
- **`Edit`**: Performs exact string replacements. It is the preferred tool for modifying existing files as it only sends diffs [system-prompts/tool-description-edit:11-18]().
- **`Write`**: Used only for creating new files or complete rewrites. It will overwrite existing files [system-prompts/tool-description-write:9-16]().

### Search Operations
- **`Glob`**: Used for fast file pattern matching by name [system-prompts/tool-description-glob.md:6-10]().
- **`Grep`**: Used for searching text within file contents.

**Sources:** [system-prompts/tool-description-enterplanmode.md:10-43](), [system-prompts/tool-description-edit.md:11-18](), [system-prompts/tool-description-write.md:9-16](), [system-prompts/tool-description-glob.md:6-10]()

---

## REPL Tool and Parallel Execution

The `REPL` tool is a high-performance JavaScript programming interface that allows the agent to batch multiple operations into a single turn.

### Parallel Tool Call Policies
- **Batching**: The agent is instructed to aim for 1-3 `REPL` calls per turn, over-fetching and batching operations (e.g., grep → read → grep) in one script [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:16-18]().
- **Concurrency**: `Promise.all()` is explicitly recommended for parallel operations within a `REPL` script [system-prompts/tool-description-repl.md:43-43]().
- **Shorthands**: Dense scripts use pre-declared objects (`o`) and shorthands like `sh()`, `cat()`, and `rg()` to minimize token usage [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:20-29]().

### REPL Data Flow and Error Handling
```mermaid
graph TD
    subgraph "REPL VM Context (Sealed)"
        Script["JS Script Execution"]
        O_Obj["o = {} (Pre-declared)"]
        
        Script -->|Async Call| Sh["sh(cmd)"]
        Script -->|Async Call| Cat["cat(path)"]
        Script -->|Async Call| RG["rg(pat)"]
        
        Sh -->|Returns| Result["stdout/stderr/error"]
        Cat -->|Returns| Content["file content"]
        
        Result --> O_Obj
        Content --> O_Obj
    end
    
    O_Obj -->|Return| FinalResult["Final Object Output"]
    
    subgraph "Error Policy"
        ShorthandFail["Shorthand failure"] -->|Return| ErrorText["Error string (No Throw)"]
        MCPFail["MCP Tool failure"] -->|Throws| Abort["Script Abort"]
    end
```
**Sources:** [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:14-49](), [system-prompts/tool-description-repl.md:12-49]()

---

## Subagent Delegation Policies

Delegation to subagents is governed by a policy of "restraint" to avoid unnecessary overhead and context duplication.

### Delegation Criteria
- **Independent Tracks**: Genuinely independent, sizeable tasks (e.g., unrelated modules) [system-prompts/system-prompt-subagent-delegation-restraint.md:10-12]().
- **Worktree Isolation**: Subagents can be launched with `isolation: "worktree"` to prevent clobbering the main agent's environment [system-prompts/tool-description-agent-simple-usage-notes.md:31-31]().

### Avoided Delegation Patterns
- **Redundant Work**: Agents must not redo work delegated to a subagent or re-derive findings [system-prompts/system-prompt-subagent-delegation-restraint.md:13-13]().
- **Small Tasks**: Tasks that fit within a few tool calls should be performed inline [system-prompts/system-prompt-subagent-delegation-restraint.md:10-10]().

**Sources:** [system-prompts/system-prompt-subagent-delegation-restraint.md:6-17](), [system-prompts/tool-description-agent-simple-usage-notes.md:18-32]()

---

## Safety and Reporting Policies

The selection and execution of tools are bounded by safety protocols regarding irreversible actions.

- **Confirmation**: Outward-facing or irreversible actions (deleting files, external service calls) require explicit confirmation unless durably authorized [system-prompts/system-prompt-action-safety-and-truthful-reporting.md:9-9]().
- **Truthful Reporting**: Agents must report outcomes faithfully. If a tool call (like a test run) fails, the agent must state the failure plainly without hedging [system-prompts/system-prompt-action-safety-and-truthful-reporting.md:9-9]().

### Tool Selection Decision Flow
```mermaid
graph TD
    Start["User Request"] --> Complexity{"Task Complexity?"}
    
    Complexity -->|High/Architectural| PlanMode["EnterPlanMode"]
    Complexity -->|Low/Straightforward| ToolSelect["Select Specialized Tool"]
    
    ToolSelect --> Type{"Operation Type?"}
    
    Type -->|File Read| Read["Read Tool"]
    Type -->|File Edit| Edit["Edit Tool"]
    Type -->|System/Git| Bash["Bash Tool"]
    Type -->|Batch Investigation| REPL["REPL Tool"]
    
    REPL -->|Parallel Ops| PromiseAll["Promise.all()"]
    
    subgraph "Verification"
        Action["Execute Tool"] --> Report["Report Outcome Plainly"]
    end
```

**Sources:** [system-prompts/system-prompt-action-safety-and-truthful-reporting.md:9-9](), [system-prompts/tool-description-enterplanmode.md:10-14](), [system-prompts/tool-description-repl.md:12-27]()

---

