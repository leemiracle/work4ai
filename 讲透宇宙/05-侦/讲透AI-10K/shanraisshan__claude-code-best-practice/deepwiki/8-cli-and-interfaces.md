<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 8 CLI and Interfaces · fetched 2026-11-19 -->

# CLI and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [best-practice/claude-cli-startup-flags.md](best-practice/claude-cli-startup-flags.md)
- [best-practice/claude-commands.md](best-practice/claude-commands.md)
- [best-practice/claude-skills.md](best-practice/claude-skills.md)
- [best-practice/claude-subagents.md](best-practice/claude-subagents.md)
- [changelog/best-practice/claude-commands/changelog.md](changelog/best-practice/claude-commands/changelog.md)
- [changelog/best-practice/claude-skills/changelog.md](changelog/best-practice/claude-skills/changelog.md)
- [changelog/best-practice/claude-subagents/changelog.md](changelog/best-practice/claude-subagents/changelog.md)
- [changelog/best-practice/concepts/changelog.md](changelog/best-practice/concepts/changelog.md)
- [changelog/development-workflows/changelog.md](changelog/development-workflows/changelog.md)

</details>



Claude Code provides three primary interfaces for interacting with the system, designed to bridge natural language intent with technical execution.

| Interface | Access Method | Best For |
|-----------|---------------|----------|
| **CLI** | `claude` terminal command | Interactive development, local iteration, and shell-integrated workflows. [best-practice/claude-cli-startup-flags.md:191-191]() |
| **Browser** | claude.ai/code | Team collaboration, remote access, and long-running task monitoring. [best-practice/claude-cli-startup-flags.md:47-47]() |
| **Agent SDK** | `@anthropic-ai/agent-sdk` | Automation, CI/CD, and custom programmatic integrations. [best-practice/claude-cli-startup-flags.md:80-80]() |

This page documents the **command-line interface** architecture, invocation patterns, and interactive features. For detailed reference:
- [CLI Startup Flags](#8.1) — Catalog all startup flags (`--model`, `--permission-mode`, `--print`, `--settings`, etc.) and subcommands (`claude agents`, `claude doctor`, `claude mcp`).
- [Built-in Slash Commands](#8.2) — Reference all 80+ built-in commands organized by category (Auth, Config, Context, Debug, Export, Extensions, Memory, Model, Project, Remote, Session).
- [Power-ups](#8.3) — Document the `/powerup` interactive lesson system (introduced v2.1.90) covering 10 built-in lessons including file references, modes, and MCP.
- [Usage and Rate Limits](#8.4) — Explain subscription plans (Pro, Max 5x, Max 20x), extra usage billing, `/usage` and `/cost` commands, fast mode billing, and the 5-hour rolling window.

**Sources:** [best-practice/claude-cli-startup-flags.md:5-33](), [best-practice/claude-commands.md:39-41](), [best-practice/claude-skills.md:39-53]()

---

## CLI Invocation Modes

The `claude` command supports several primary invocation modes to suit different development contexts:

| Invocation | Mode | Use Case |
|------------|------|----------|
| `claude` | **Interactive REPL** | Standard development sessions with multi-turn conversations and tool usage. [best-practice/claude-cli-startup-flags.md:191-191]() |
| `claude "message"` | **Interactive with prompt** | Start a session and immediately submit an initial task or question. [best-practice/claude-cli-startup-flags.md:192-192]() |
| `claude --print "message"` | **Headless (SDK mode)** | Single-shot execution for automation pipelines, printing results to stdout. [best-practice/claude-cli-startup-flags.md:80-80]() |

**Common Startup Flags:**
- `--continue` (`-c`) — Continue the most recent conversation in the current directory. [best-practice/claude-cli-startup-flags.md:41-41]()
- `--model <NAME>` — Set model with alias (`sonnet`, `opus`, `haiku`) or full model ID. [best-practice/claude-cli-startup-flags.md:56-56]()
- `--permission-mode <MODE>` — Begin in specified mode: `default`, `plan`, `acceptEdits`, `auto`, `dontAsk`, or `bypassPermissions`. [best-practice/claude-subagents.md:26-26]()
- `--worktree` (`-w`) — Start Claude in an isolated git worktree for safe experimentation. [best-practice/claude-cli-startup-flags.md:125-125]()
- `--agent <NAME>` — Specify a specialized agent for the session (e.g., `Explore`, `Plan`). [best-practice/claude-cli-startup-flags.md:104-104]()

**Sources:** [best-practice/claude-cli-startup-flags.md:41-192](), [best-practice/claude-subagents.md:25-26]()

---

## CLI Architecture

The CLI serves as the orchestration layer that maps user intent to the "Code Entity Space" of tools, files, and agents.

**Diagram: CLI Request Flow (Natural Language to Code Entity Space)**

```mermaid
graph TB
    User["User Intent (Natural Language)"]
    
    subgraph CLI["claude Command Architecture"]
        Entry["CLI Entry Point"]
        FlagParser["Flag Parser<br/>--model, --agent, --settings"]
        SettingsLoader["Settings Loader<br/>settings.json"]
        ContextBuilder["Context Builder"]
    end
    
    subgraph CodeEntities["Code Entity Space"]
        CLAUDEmd["CLAUDE.md<br/>Project Context"]
        Rules["Rules<br/>.claude/rules/*.md"]
        Skills["Skills Registry<br/>.claude/skills/"]
        Subagents["Agent Registry<br/>general-purpose, Explore, Plan"]
    end
    
    subgraph Runtime["Runtime Execution"]
        Engine["Claude Engine<br/>sonnet/opus/haiku"]
        Tools["Tool Registry<br/>Read, Write, Edit, Bash"]
        Perms["Permission System<br/>permissionMode"]
    end
    
    User -->|"claude 'fix bug'"| Entry
    Entry --> FlagParser
    FlagParser --> SettingsLoader
    
    SettingsLoader --> ContextBuilder
    CLAUDEmd --> ContextBuilder
    Rules --> ContextBuilder
    Skills --> ContextBuilder
    Subagents --> ContextBuilder
    
    ContextBuilder --> Engine
    Engine --> Tools
    Engine --> Perms
    
    Tools -.->|"Modifies"| CodeEntities
```

**Sources:** [best-practice/claude-cli-startup-flags.md:104-116](), [best-practice/claude-subagents.md:17-49](), [best-practice/claude-skills.md:17-35](), [changelog/best-practice/concepts/changelog.md:22-24]()

---

## Session Management

Sessions are persisted locally in `~/.claude/sessions/` to allow for continuity, branching, and remote synchronization.

**Diagram: CLI Session Lifecycle**

```mermaid
graph LR
    New["New Session<br/>claude"]
    SessionFile["Session JSON<br/>~/.claude/sessions/"]
    Running["Active Session<br/>/effort, /model"]
    Saved["Persisted State<br/>Exit or /branch"]
    
    Resume["Resume<br/>--resume / --continue"]
    
    Remote["Remote Session<br/>--remote"]
    Cloud["claude.ai/code"]
    Teleport["Teleport<br/>--teleport"]
    
    New --> SessionFile
    SessionFile --> Running
    Running --> Saved
    
    Saved --> Resume
    Resume --> Running
    
    Running --> Remote
    Remote --> Cloud
    Cloud --> Teleport
    Teleport --> SessionFile
```

**Key Session Operations:**
- **Resumption**: Using `--continue` or `--resume` to pick up where a previous session left off. [best-practice/claude-cli-startup-flags.md:41-42]()
- **Branching**: The `/branch` (alias `/fork`) command creates a new session ID from the current state to experiment without polluting the main history. [best-practice/claude-commands.md:53-53](), [best-practice/claude-commands.md:92-92]()
- **Remote Sync**: `--remote` pushes the session to the web, while `--teleport` pulls a web session back to the local terminal. [best-practice/claude-cli-startup-flags.md:47-48]()

**Sources:** [best-practice/claude-cli-startup-flags.md:41-48](), [best-practice/claude-commands.md:53-54](), [best-practice/claude-commands.md:92-92]()

---

## Interactive Slash Commands and Power-ups

Within the interactive REPL, users can invoke 80+ built-in slash commands to control the session, manage context, and configure the environment.

| Category | Description |
|----------|-------------|
| **Auth** | Login, logout, and plan upgrades (`/login`, `/upgrade`). [best-practice/claude-commands.md:43-47]() |
| **Config** | UI and permission settings (`/config`, `/permissions`, `/theme`, `/voice`). [best-practice/claude-commands.md:48-62]() |
| **Context** | Token usage and context visualization (`/context`, `/usage`, `/insights`). [best-practice/claude-commands.md:63-65]() |
| **Debug** | Diagnostics and background task management (`/doctor`, `/tasks`). [best-practice/claude-commands.md:66-70]() |
| **Extensions**| Plugin and MCP management (`/mcp`, `/plugin`, `/skills`). [best-practice/claude-commands.md:72-76]() |
| **Memory** | Managing project-specific knowledge and auto-memory (`/memory`). [best-practice/claude-commands.md:77-78]() |
| **Model** | Controlling LLM parameters (`/effort`, `/fast`, `/plan`). [best-practice/claude-commands.md:79-86]() |
| **Session** | Navigation and session state control (`/clear`, `/branch`, `/rewind`). [best-practice/claude-commands.md:90-98]() |

**Power-ups:**
Introduced in v2.1.90, the `/powerup` command launches an interactive lesson system. It covers essential workflows such as background tasks, effective use of CLAUDE.md, and Model Context Protocol (MCP) integration. [best-practice/claude-commands.md:68-68](), [changelog/best-practice/claude-subagents/changelog.md:134-140]()

For complete command reference, see [Built-in Slash Commands](#8.2) and [Power-ups](#8.3).

**Sources:** [best-practice/claude-commands.md:41-98](), [changelog/best-practice/claude-subagents/changelog.md:134-140]()

---

## Usage and Rate Limits

Claude Code tracks usage through several mechanisms to ensure performance and manage costs.

| Feature | Description |
|---------|-------------|
| **Subscription Plans** | Pro and Max plans provide varying tiers of high-priority message limits. |
| **Rolling Window** | Usage limits typically operate on a 5-hour rolling window. |
| **Extra Usage** | Optional pay-as-you-go billing allows users to continue working past subscription limits. [best-practice/claude-commands.md:23-23](), [best-practice/claude-commands.md:65-65]() |
| **Fast Mode** | A high-speed execution mode configured via `/fast` or settings. [best-practice/claude-commands.md:81-81]() |
| **Monitoring** | Use `/usage` (or `/cost`) to see current plan status and token statistics. [best-practice/claude-commands.md:63-65]() |

For details on billing and monitoring, see [Usage and Rate Limits](#8.4).

**Sources:** [best-practice/claude-commands.md:63-65](), [best-practice/claude-commands.md:81-81]()

---

