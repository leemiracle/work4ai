<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 10 Best Practices and Troubleshooting · fetched 2026-11-19 -->

# Best Practices and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



Practical guidance for effective Claude Code usage, debugging common issues, and maintaining healthy development workflows. This page maps high-level strategies to specific codebase entities and links to detailed child pages for deep dives.

**Detailed Coverage**: This is a PARENT page. For comprehensive technical details, see:
- **[Context Engineering](#10.1)** — Best practices for `CLAUDE.md` structure, the 150-line limit [CLAUDE.md:94](), when to use Rules vs Skills [best-practice/claude-skills.md:28](), and preventing the 'agent dumb zone' [CLAUDE.md:100]().
- **[Permission Configuration Patterns](#10.2)** — Common permission patterns, wildcard syntax examples [best-practice/claude-settings.md:21-22](), and avoiding `dangerously-skip-permissions` [best-practice/claude-settings.md:19-22]().
- **[Debugging and Diagnostics](#10.3)** — Using `/doctor`, `/context`, `/status`, `/tasks`, and understanding checkpointing with `/rewind` [best-practice/claude-commands.md:63-67]().
- **[LLM Behavior and Non-Determinism](#10.4)** — Understanding that `MEMORY.md` and `constitution.md` provide probabilistic guidance rather than deterministic guarantees [best-practice/claude-settings.md:19-20]().
- **[Community Tips and Resources](#10.5)** — Practical tips from Boris Cherny (Claude Code creator) covering parallelism, model selection, and team practices [README.md:15-16]().

---

## Configuration Validation Workflow

The following diagram bridges natural language intent to the specific code entities used for validation.

```mermaid
graph TD
    "UserIntent"["User Intent"] --> "CheckHealth"["Check System Health"]
    "CheckHealth" --> "claude_doctor"["/doctor command"]
    
    "UserIntent" --> "ManageContext"["Manage Context"]
    "ManageContext" --> "claude_context"["/context command"]
    "claude_context" --> "CLAUDE_md"["CLAUDE.md (Root/Subdir)"]
    "claude_context" --> "claude_compact"["/compact command"]
    
    "UserIntent" --> "ConfigureSecurity"["Configure Security"]
    "ConfigureSecurity" --> "settings_json"["settings.json (permissions field)"]
    "settings_json" --> "claude_permissions"["/permissions command"]
    
    "UserIntent" --> "VerifyAgent"["Verify Agent Setup"]
    "VerifyAgent" --> "agents_dir"[".claude/agents/*.md"]
    "agents_dir" --> "frontmatter"["Frontmatter: permissionMode, skills, memory"]
```

**Sources**: [README.md:24-35](), [best-practice/claude-settings.md:32-59](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-commands.md:52, 63]()

---

## Common Issues Quick Reference

Direct mapping of symptoms to configuration locations and solutions.

| Symptom | Root Cause | Solution | Reference |
|---------|------------|----------|-----------|
| Frequent permission prompts | Missing wildcard patterns | Add `Edit(*)` or `Bash(*)` to `permissions.allow` in `settings.json` | [best-practice/claude-settings.md:21-22]() |
| Agent "Dumb Zone" | Context > 75% full | Run `/compact` manually at ~50% usage | [CLAUDE.md:97, 100]() |
| Hooks fail silently | Timeout or config error | Check `~/.claude/logs/` or verify `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS` | [best-practice/claude-settings.md:60]() |
| Model ignores rules | `CLAUDE.md` > 150 lines | Split into modular `.claude/rules/*.md` files | [CLAUDE.md:94, 33-35]() |
| Subagent forgets progress | `memory` field missing | Set `memory: user` or `memory: project` in agent frontmatter | [best-practice/claude-subagents.md:31]() |
| Agent cannot call agent | Tool restriction | Use `Agent(name)` syntax in the `tools` frontmatter field | [best-practice/claude-subagents.md:23]() |
| Non-identical outputs | Probabilistic nature | Adjust `effort` level settings | [best-practice/claude-subagents.md:33](), [best-practice/claude-commands.md:42]() |
| Monorepo skill missing | Discovery delay | Skills are discovered via `paths` glob patterns in frontmatter | [best-practice/claude-skills.md:34]() |

**Sources**: [best-practice/claude-settings.md:1-110](), [CLAUDE.md:1-115](), [best-practice/claude-subagents.md:17-37](), [best-practice/claude-skills.md:34](), [best-practice/claude-commands.md:41-80]()

---

## Core Best Practices

### 1. Context Engineering
Maintain a lean `CLAUDE.md` (strictly under 150-200 lines) to ensure high adherence [CLAUDE.md:94](). For specialized logic, use `.claude/rules/` for path-scoped instructions [README.md:35](). Perform manual `/compact` operations at ~50% context usage to keep the model sharp [CLAUDE.md:97](). In monorepos, use the `paths` frontmatter field in skills to ensure capabilities only load when relevant [best-practice/claude-skills.md:34]().
*For details, see [Context Engineering](#10.1).*

### 2. Permission Patterns
Avoid using `dangerously-skip-permissions`. Instead, leverage the 5-level hierarchical `settings.json` system to define `permissions.allow` rules [best-practice/claude-settings.md:32-42](). For subagents, use specific `permissionMode` settings like `"acceptEdits"`, `"auto"`, or `"bypassPermissions"` in the YAML frontmatter [best-practice/claude-subagents.md:26](). Use the `Agent(name)` or `MCP(server:tool)` permission patterns for precise control [best-practice/claude-settings.md:22]().
*For details, see [Permission Configuration Patterns](#10.2).*

### 3. Debugging & Diagnostics
Use `/doctor` for environment health and `/context` to monitor token usage [best-practice/claude-commands.md:63](). Leverage the automatic git-based checkpointing system with `/rewind` to recover from undesirable generations [README.md:36](). For long-running tasks, use the `/loop` skill to run commands on a recurring interval [best-practice/claude-skills.md:46]().
*For details, see [Debugging and Diagnostics](#10.3).*

### 4. Managing LLM Behavior
Understand that `CLAUDE.md` and `MEMORY.md` provide probabilistic guidance. Output consistency is not guaranteed due to the nature of LLMs [best-practice/claude-settings.md:19-20](). To improve consistency, explicitly configure `effort` levels (`low`, `medium`, `high`, `max`) in agent frontmatter [best-practice/claude-subagents.md:33]() or via the `/effort` command [best-practice/claude-commands.md:42]().
*For details, see [LLM Behavior and Non-Determinism](#10.4).*

---

## Troubleshooting Entity Map

This diagram associates system behaviors with the specific code files and settings that control them.

```mermaid
graph LR
    subgraph "Claude_Runtime"["Claude Code Runtime"]
        "Session" --> "Checkpoint"["Git Worktree / Checkpoint"]
        "Session" --> "ContextWindow"["1M Context Window"]
    end

    subgraph "Configuration_Space"["Configuration Space"]
        "Checkpoint" --- "rewind_cmd"["/rewind command"]
        "ContextWindow" --- "compact_cmd"["/compact command"]
        "ContextWindow" --- "CLAUDE_file"["CLAUDE.md"]
        
        "Permissions" --- "settings_json"[".claude/settings.json"]
        "Automation" --- "hooks_dir"[".claude/hooks/"]
        "Capabilities" --- "mcp_json"[".mcp.json"]
        "AgentMemory" --- "memory_md"["MEMORY.md"]
    end

    "CLAUDE_file" -- "Limit: 150 lines" --> "ContextWindow"
    "settings_json" -- "permissions.allow" --> "Session"
    "mcp_json" -- "External Tools" --> "Session"
    "memory_md" -- "Persistent State" --> "Session"
```

**Sources**: [README.md:22-35](), [best-practice/claude-settings.md:32-59](), [CLAUDE.md:57-74](), [best-practice/claude-commands.md:52, 63]()

---

## Diagnostic Commands Summary

| Command | File/Entity Impacted | Use Case |
|---------|----------------------|----------|
| `/doctor` | System environment | Troubleshooting installation, auth, or shell issues [README.md:37]() |
| `/context` | `CLAUDE.md`, Memory | Checking why Claude is "forgetting" instructions or rules [best-practice/claude-commands.md:63]() |
| `/rewind` | Git index/Worktree | Reverting a set of file edits that broke the build [README.md:36]() |
| `/permissions` | `settings.json` | Verifying why a tool was blocked; manages allow/ask/deny rules [best-practice/claude-commands.md:52]() |
| `/compact` | Context Window | Manually clearing context to prevent the "dumb zone" [CLAUDE.md:97]() |
| `/status` | Settings Interface | Checking connectivity, account, and active model [best-practice/claude-commands.md:57]() |
| `/usage` | Billing/Account | Monitoring rolling window costs and fast mode status [README.md:52]() |
| `/insights` | Session Analysis | Generate a report analyzing project areas and tool usage [best-practice/claude-commands.md:65]() |

**Sources**: [README.md:22-52](), [CLAUDE.md:90-108](), [best-practice/claude-settings.md:28](), [best-practice/claude-commands.md:41-80]()

---

