<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page File Operation Tools · fetched 2026-11-19 -->

# File Operation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-hook-condition-evaluator-stop.md](system-prompts/agent-prompt-hook-condition-evaluator-stop.md)
- [system-prompts/agent-prompt-hook-condition-evaluator.md](system-prompts/agent-prompt-hook-condition-evaluator.md)
- [system-prompts/system-prompt-remote-plan-mode-ultraplan.md](system-prompts/system-prompt-remote-plan-mode-ultraplan.md)
- [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md](system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md)
- [system-prompts/tool-description-bash-prefer-dedicated-tools-bullet.md](system-prompts/tool-description-bash-prefer-dedicated-tools-bullet.md)
- [system-prompts/tool-description-edit.md](system-prompts/tool-description-edit.md)
- [system-prompts/tool-description-enterworktree.md](system-prompts/tool-description-enterworktree.md)
- [system-prompts/tool-description-readfile.md](system-prompts/tool-description-readfile.md)
- [system-prompts/tool-description-repl.md](system-prompts/tool-description-repl.md)
- [system-prompts/tool-description-write-read-existing-file-first.md](system-prompts/tool-description-write-read-existing-file-first.md)
- [system-prompts/tool-description-write.md](system-prompts/tool-description-write.md)

</details>



## Purpose and Scope

This page documents Claude Code's file operation tools: `ReadFile`, `Write`, `Edit`, and `REPL`. These tools provide specialized capabilities for reading, creating, and modifying files on the local filesystem. They are strongly preferred over Bash equivalents (`cat`, `echo`, `sed`, etc.) for file operations. The `REPL` tool provides a high-performance JavaScript environment for batching these operations and performing complex codebase investigations.

For information about tool selection policies and the three-tier preference hierarchy, see [Tool Selection Policies (2.3.1)](). For Bash tool usage and Git operations, see [Bash Tool and Git Safety (2.3.3)]().

## File Operation Tools Architecture

```mermaid
graph TB
    subgraph FileSystem["Local Filesystem"]
        RegularFiles["Regular Text Files"]
        Images["Image Files<br/>(PNG, JPG, etc)"]
        PDFs["PDF Documents"]
        Notebooks["Jupyter Notebooks<br/>(.ipynb)"]
    end
    
    subgraph FileOperationTools["File Operation Tools (Tier 1)"]
        ReadFile["ReadFile Tool<br/>Read & view files"]
        Write["Write Tool<br/>Create files"]
        Edit["Edit Tool<br/>Modify files"]
        REPL["REPL Tool<br/>JS Scripting Interface"]
    end
    
    ReadFile -->|"read any file"| RegularFiles
    ReadFile -->|"multimodal display"| Images
    ReadFile -->|"page ranges (max 20)"| PDFs
    ReadFile -->|"cells + outputs"| Notebooks
    
    Write -->|"create new / rewrite"| RegularFiles
    Write -->|"absolute path required"| FileSystem
    
    Edit -->|"exact string replacement"| RegularFiles
    Edit -->|"replace_all support"| RegularFiles
    
    REPL -->|"batch async calls"| ReadFile
    REPL -->|"batch async calls"| Write
    REPL -->|"batch async calls"| Edit
    
    subgraph BashAlternatives["Bash Alternatives (Tier 3 - Avoid)"]
        BashRead["cat/head/tail/sed"]
        BashWrite["echo/heredoc/cat"]
        BashEdit["sed/awk"]
    end
    
    BashRead -.->|"use ReadFile instead"| ReadFile
    BashWrite -.->|"use Write instead"| Write
    BashEdit -.->|"use Edit instead"| Edit
```

**Sources:**
- [system-prompts/tool-description-readfile.md:13-26]()
- [system-prompts/tool-description-edit.md:11-18]()
- [system-prompts/tool-description-write.md:9-16]()
- [system-prompts/tool-description-repl.md:12-32]()

## ReadFile Tool

The `ReadFile` tool reads files from the local filesystem with multimodal support for images, PDFs, and Jupyter notebooks.

### Core Capabilities

| Capability | Description | Constraints |
|------------|-------------|-------------|
| **Text Files** | Reads up to a configured line constant by default [system-prompts/tool-description-readfile.md:18]() | Absolute paths required [system-prompts/tool-description-readfile.md:17]() |
| **Images** | Multimodal display (PNG, JPG, etc.) [system-prompts/tool-description-readfile.md:21]() | Presented visually to the LLM |
| **PDF Files** | Read specific page ranges [system-prompts/tool-description-readfile.md:22]() | Max 20 pages; `pages` param required for >10 pages |
| **Jupyter Notebooks** | Returns cells, text, and visualizations [system-prompts/tool-description-readfile.md:23]() | Combines code and outputs |
| **Screenshots** | Native support for temporary screenshot paths [system-prompts/tool-description-readfile.md:25]() | Must ALWAYS use this tool for screenshots |

### Usage Requirements
- **Absolute Paths**: The `file_path` parameter must be an absolute path [system-prompts/tool-description-readfile.md:17]().
- **File Only**: This tool cannot read directories; use shell tools for listing [system-prompts/tool-description-readfile.md:24]().
- **Empty Files**: Reading an empty file returns a system reminder warning [system-prompts/tool-description-readfile.md:26]().

**Sources:**
- [system-prompts/tool-description-readfile.md:13-26]()

## Write Tool

The `Write` tool creates new files or performs complete rewrites.

### Behavioral Guidelines
- **Overwrite Behavior**: Overwrites existing files at the provided path [system-prompts/tool-description-write.md:12]().
- **Preference for Edit**: The `Edit` tool is preferred for modifying existing files as it only sends diffs [system-prompts/tool-description-write.md:13]().
- **Documentation Policy**: Documentation (`.md`, `README`) should not be created unless explicitly requested [system-prompts/tool-description-write.md:14]().
- **Read-Before-Write**: In specific environments, agents are instructed to read a file before overwriting it [system-prompts/tool-description-write-read-existing-file-first.md:12]().

**Sources:**
- [system-prompts/tool-description-write.md:9-16]()
- [system-prompts/tool-description-write-read-existing-file-first.md:10-13]()

## Edit Tool

The `Edit` tool performs exact string replacements. It is the primary tool for codebase modifications.

### Operation Model
- **Exact Indentation**: Must preserve exact tabs/spaces appearing after the line number prefix [system-prompts/tool-description-edit.md:14]().
- **Line Number Prefixes**: Line numbers provided by `ReadFile` must never be included in the `old_string` or `new_string` [system-prompts/tool-description-edit.md:14]().
- **Replace All**: The `replace_all` parameter is used for renaming variables or global string replacements within a file [system-prompts/tool-description-edit.md:17]().

**Sources:**
- [system-prompts/tool-description-edit.md:11-18]()

## REPL Tool and Scripting

The `REPL` (Read-Eval-Print Loop) is the primary programming interface for Claude Code. It allows the agent to batch multiple operations into a single turn using a dense JavaScript environment.

### REPL Scripting Conventions
- **Batching**: Agents aim for 1-3 REPL calls per turn, over-fetching data to minimize round-trips [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:16]().
- **Dense Syntax**: Uses shorthands like `sh()`, `cat()`, `rg()`, and `put()` to reduce output tokens [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:29-34]().
- **Auto-awaiting**: Values assigned to the pre-declared object `o` are auto-awaited at the end of the script [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:26]().
- **Persistence**: Variables persist across different REPL calls within the same session [system-prompts/tool-description-repl.md:43]().

### REPL API Mapping

| Shorthand | Code Entity / Function | Description |
|-----------|------------------------|-------------|
| `sh(cmd)` | `Shell` tool | Executes shell commands; returns stdout+stderr [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:29]() |
| `cat(path)` | `Read` tool | Reads file content [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:30]() |
| `put(path, content)` | `Write` tool | Writes content to a file [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:34]() |
| `rg(pat)` | `Grep` tool | Searches for text patterns [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:31]() |
| `haiku(prompt)` | `Haiku` model | One-turn model sampling for sub-tasks [system-prompts/tool-description-repl.md:45]() |

### REPL Data Flow

```mermaid
graph LR
    subgraph AgentSpace["Agent Runtime"]
        Script["JS Script<br/>(Dense Syntax)"]
        ObjO["Object 'o'<br/>(Pre-declared)"]
    end
    
    subgraph REPL_VM["Sealed VM Context"]
        Shorthands["Shorthands:<br/>sh, cat, rg, put"]
        AsyncOps["Async Tool Calls"]
    end
    
    subgraph SystemTools["Claude Code Tools"]
        TRead["Read Tool"]
        TWrite["Write Tool"]
        TBash["Bash Tool"]
    end
    
    Script --> Shorthands
    Shorthands --> AsyncOps
    AsyncOps --> TRead
    AsyncOps --> TWrite
    AsyncOps --> TBash
    
    TRead --> ObjO
    TWrite --> ObjO
    TBash --> ObjO
    
    ObjO -->|"Final Return"| AgentSpace
```

**Sources:**
- [system-prompts/system-prompt-repl-tool-usage-and-scripting-conventions.md:14-50]()
- [system-prompts/tool-description-repl.md:11-49]()

## Worktree Isolation

File operations are frequently performed within isolated environments created by the `EnterWorktree` tool.

- **Isolation**: `EnterWorktree` creates a git worktree in `.claude/worktrees/` [system-prompts/tool-description-enterworktree.md:26]().
- **Switching**: Once entered, the session's working directory switches, and subsequent `ReadFile`, `Write`, and `Edit` calls operate within this isolated path [system-prompts/tool-description-enterworktree.md:28]().
- **VCS-Agnostic**: Outside of Git repositories, the system uses `WorktreeCreate` and `WorktreeRemove` hooks configured in `settings.json` [system-prompts/tool-description-enterworktree.md:27]().

**Sources:**
- [system-prompts/tool-description-enterworktree.md:6-41]()

## Tool Selection Policies

Claude Code follows a strict hierarchy to ensure safety and efficiency.

1. **Dedicated Tools First**: Avoid using Bash for `find`, `grep`, or `cat` unless dedicated tools fail [system-prompts/tool-description-bash-prefer-dedicated-tools-bullet.md:8]().
2. **Edit Over Write**: Prefer `Edit` for modifications to minimize token usage and preserve file integrity [system-prompts/tool-description-write.md:13]().
3. **REPL for Complexity**: Use `REPL` for any task requiring loops, branching, or multiple sequential reads [system-prompts/tool-description-repl.md:12]().

**Sources:**
- [system-prompts/tool-description-bash-prefer-dedicated-tools-bullet.md:8]()
- [system-prompts/tool-description-write.md:13]()
- [system-prompts/tool-description-repl.md:12]()

---

