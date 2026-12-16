<!-- source: DeepWiki mcp.deepwiki.com · repo shanraisshan/claude-code-best-practice · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [best-practice/claude-settings.md](best-practice/claude-settings.md)
- [changelog/agent-collections/changelog.md](changelog/agent-collections/changelog.md)
- [changelog/best-practice/claude-settings/changelog.md](changelog/best-practice/claude-settings/changelog.md)
- [tutorial/day0/README.md](tutorial/day0/README.md)
- [tutorial/day0/assets/login.png](tutorial/day0/assets/login.png)
- [tutorial/day0/linux.md](tutorial/day0/linux.md)
- [tutorial/day0/mac.md](tutorial/day0/mac.md)
- [tutorial/day0/windows.md](tutorial/day0/windows.md)

</details>



This page provides a high-level guide for setting up Claude Code and navigating the `claude-code-best-practice` repository. It covers installation pathways, the repository's structural conventions, and the core configuration hierarchy.

For deep dives into specific subsystems, refer to the child pages:
*   [Installation and Authentication](#2.1) — Detailed OS-specific setup for Linux, macOS, and Windows, plus the three login methods (OAuth, API Key, Team Invite).
*   [Repository Structure](#2.2) — In-depth explanation of the `.claude/` directory, file conventions, and the roles of `best-practice/`, `implementation/`, and `tutorial/` directories.

## Quick Start

To begin using this reference repository, ensure your environment meets the prerequisites and follow the setup steps.

1.  **Install Node.js**: Version 18 or higher is required [[tutorial/day0/README.md:24-24](), [tutorial/day0/linux.md:7-7](), [tutorial/day0/linux.md:87-87]()].
2.  **Install Claude Code**: 
    *   **macOS**: `brew install --cask claude-code` [[tutorial/day0/mac.md:22-22]()].
    *   **Linux/Windows**: `npm install -g @anthropic-ai/claude-code` [[tutorial/day0/linux.md:92-92](), [tutorial/day0/windows.md:22-22]()].
3.  **Authenticate**: Run `claude` and choose between **Claude.ai account** (OAuth), **Anthropic API Key**, or **Team Invite** [[tutorial/day0/README.md:30-61]()].
4.  **Clone & Launch**:
    ```bash
    git clone https://github.com/shanraisshan/claude-code-best-practice.git
    cd claude-code-best-practice
    claude
    ```

**Sources:** [tutorial/day0/README.md:1-61](), [tutorial/day0/linux.md:7-92](), [tutorial/day0/mac.md:20-23](), [tutorial/day0/windows.md:7-22]()

## Repository Structure Overview

The repository follows Claude Code's standard directory conventions, serving as both a documentation source and a functional implementation.

### Directory Structure Diagram

```mermaid
graph TB
    root["Repository Root"]
    
    claude[".claude/"]
    commands[".claude/commands/"]
    agents[".claude/agents/"]
    skills[".claude/skills/"]
    hooks[".claude/hooks/"]
    settings[".claude/settings.json"]
    rules[".claude/rules/"]
    
    weather_cmd["weather-orchestrator.md"]
    weather_agent["weather-agent.md"]
    weather_fetcher["weather-fetcher/SKILL.md"]
    
    claudemd["CLAUDE.md"]
    best_practice["best-practice/"]
    implementation["implementation/"]
    tutorial["tutorial/"]
    
    root --> claude
    root --> claudemd
    root --> best_practice
    root --> implementation
    root --> tutorial
    
    claude --> commands
    claude --> agents
    claude --> skills
    claude --> hooks
    claude --> settings
    claude --> rules
    
    commands --> weather_cmd
    agents --> weather_agent
    skills --> weather_fetcher
```

### Key Components

| Path | Type | Purpose |
|------|------|---------|
| `.claude/commands/` | Directory | User-invocable prompt templates for workflow orchestration [[README.md:27]()] |
| `.claude/agents/` | Directory | Autonomous actors with isolated contexts, custom tools, and persistent identity [[README.md:26]()] |
| `.claude/skills/` | Directory | Reusable knowledge units with context forking and progressive disclosure [[README.md:28]()] |
| `.claude/hooks/` | Directory | Lifecycle event handlers (e.g., `SessionStart`, `PreToolUse`) [[README.md:30]()] |
| `.claude/rules/` | Directory | Path-scoped instructions that extend `CLAUDE.md` [[README.md:35]()] |
| `CLAUDE.md` | File | Primary repository context and persistent memory [[README.md:35]()] |

For a detailed breakdown of every directory, see [Repository Structure](#2.2).

**Sources:** [README.md:22-40](), [best-practice/claude-settings.md:31-58]()

## Code Entity Mapping

This diagram bridges the gap between high-level development concepts and the specific code entities implemented in this repository.

### Mapping: Concepts to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        task["'Execute Weather Workflow'"]
        actor["'The Orchestrator'"]
        tool["'API Data Fetcher'"]
        config["'System Policy'"]
    end
    
    subgraph "Code Entity Space"
        command[".claude/commands/weather-orchestrator.md"]
        agent[".claude/agents/weather-agent.md"]
        skill[".claude/skills/weather-fetcher/SKILL.md"]
        settings[".claude/settings.json"]
    end
    
    task --- command
    actor --- agent
    tool --- skill
    config --- settings
    
    command -.->|"orchestrates"| agent
    agent -.->|"preloads"| skill
```

### Mapping: Infrastructure to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        auth["'Login Method'"]
        perms["'Tool Access'"]
        context["'Project Rules'"]
        history["'Undo/Rewind'"]
    end
    
    subgraph "Code Entity Space"
        oauth["Claude.ai OAuth"]
        permissions["permissions.allow / deny"]
        claudemd["CLAUDE.md"]
        checkpointing["git-based checkpointing"]
    end
    
    auth --- oauth
    perms --- permissions
    context --- claudemd
    history --- checkpointing
```

**Sources:** [README.md:24-36](), [best-practice/claude-settings.md:69](), [tutorial/day0/README.md:30-61]()

## Configuration Hierarchy

Claude Code utilizes a 5-level precedence model for settings. Understanding this is critical for managing team-wide vs. personal configurations and security policies.

```mermaid
graph TD
    managed["1. Managed Settings (IT Policy)<br/>managed-settings.json"]
    cli["2. CLI Arguments<br/>--model, --permission-mode"]
    local["3. Project Local<br/>.claude/settings.local.json"]
    project["4. Project Shared<br/>.claude/settings.json"]
    user["5. Global User<br/>~/.claude/settings.json"]

    managed -->|Overrides| cli
    cli -->|Overrides| local
    local -->|Overrides| project
    project -->|Overrides| user
```

*   **Managed settings**: Organization-enforced policies delivered via MDM (macOS plist `com.anthropic.claudecode`), Registry (Windows `HKLM\SOFTWARE\Policies\ClaudeCode`), or file-based drops (`/etc/claude-code/managed-settings.json`) [[best-practice/claude-settings.md:44-51]()]. This tier includes the `managed-settings.d/` drop-in directory for independent policy fragments (v2.1.83) [[best-practice/claude-settings.md:49]()].
*   **`.claude/settings.json`**: Project-level settings intended to be committed to Git for team consistency [[best-practice/claude-settings.md:41]()].
*   **`.claude/settings.local.json`**: Personal project-specific overrides that are not shared with the team [[best-practice/claude-settings.md:40]()].
*   **Array Merging**: Settings like `permissions.allow` are **concatenated and deduplicated** across all scopes rather than replaced [[best-practice/claude-settings.md:67-68]()].

**Sources:** [best-practice/claude-settings.md:32-68](), [changelog/best-practice/claude-settings/changelog.md:20-20](), [changelog/best-practice/claude-settings/changelog.md:46-46]()

---

