<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)
- [install-agents.sh](install-agents.sh)

</details>



This document provides step-by-step instructions for installing, creating, and using subagents in Claude Code. It covers the plugin system, the `install-agents.sh` utility, the `/agents` command interface, and the subagent-catalog CLI tool patterns.

For architectural concepts underlying the subagent system, see **Core Concepts**. For multi-agent workflow examples, see **Common Workflows & Patterns**.

**Sources:** [README.md:45-48](), [README.md:105-150]()

---

## Installation Options

There are four primary ways to install subagents from the Awesome Claude Code Subagents collection.

### 1. As Claude Code Plugin (Recommended)
The most efficient way to manage subagents is via the Claude Code plugin marketplace. This allows for grouped installation by category.

```bash
claude plugin marketplace add VoltAgent/awesome-claude-code-subagents
claude plugin install <plugin-name>
```

**Available Plugin Groups:**
| Plugin Name | Category |
|-------------|----------|
| `voltagent-core-dev` | Core development (Frontend, Backend, API) |
| `voltagent-lang` | Language & Framework specialists |
| `voltagent-infra` | Infrastructure, DevOps, and Cloud |
| `voltagent-meta` | Orchestration and Agent Installers |

**Sources:** [README.md:51-66](), [README.md:107-128]()

### 2. Interactive Installer
The repository includes a specialized bash script for browsing and installing agents locally or from GitHub.

```bash
git clone https://github.com/VoltAgent/awesome-claude-code-subagents.git
cd awesome-claude-code-subagents
./install-agents.sh
```

**Sources:** [README.md:76-82](), [install-agents.sh:1-25]()

### 3. Standalone Remote Installer
If you do not wish to clone the repository, you can run the installer directly via `curl`:

```bash
curl -sO https://raw.githubusercontent.com/VoltAgent/awesome-claude-code-subagents/main/install-agents.sh
chmod +x install-agents.sh
./install-agents.sh
```

**Sources:** [README.md:84-90]()

### 4. Agent-to-Agent Installation
You can use a specialized "Meta" agent to manage your subagent library from within Claude Code.

```bash
curl -s https://raw.githubusercontent.com/VoltAgent/awesome-claude-code-subagents/main/categories/09-meta-orchestration/agent-installer.md -o ~/.claude/agents/agent-installer.md
```
*In Claude Code:* "Use the agent-installer to find PHP agents and install them globally."

**Sources:** [README.md:92-97]()

---

## Storage Architecture

### Agent Storage Locations
Subagents are stored as `.md` files in two locations with specific precedence rules:

| Storage Location | File Path | Scope | Precedence |
|------------------|-----------|-------|------------|
| **Project Agents** | `.claude/agents/` | Current project only | Higher (Overrides global) |
| **Global Agents** | `~/.claude/agents/` | All projects | Lower |

**Sources:** [CLAUDE.md:64-72]()

### Storage Precedence Data Flow

```mermaid
graph TB
    User["User Request"] --> Dispatcher["Claude Code Dispatcher"]
    
    subgraph "Resolution Logic"
        CheckLocal{{"Exists in .claude/agents/?"}}
        CheckGlobal{{"Exists in ~/.claude/agents/?"}}
        LoadLocal["Load Project Agent"]
        LoadGlobal["Load Global Agent"]
    end

    Dispatcher --> CheckLocal
    CheckLocal -- "Yes" --> LoadLocal
    CheckLocal -- "No" --> CheckGlobal
    CheckGlobal -- "Yes" --> LoadGlobal
    CheckGlobal -- "No" --> Default["Standard Claude Response"]

    subgraph "File System Entities"
        LocalDir[".claude/agents/"]
        GlobalDir["~/.claude/agents/"]
        AgentFile["agent-name.md"]
    end

    LoadLocal -.-> AgentFile
    AgentFile --- LocalDir
    LoadGlobal -.-> AgentFile
    AgentFile --- GlobalDir
```

**Sources:** [CLAUDE.md:64-72](), [install-agents.sh:20-21]()

---

## Using the `/agents` Command

The `/agents` command is the primary interface for managing subagents within the Claude Code CLI.

### Command Capabilities
- **Browse:** View all installed agents in the current scope.
- **Selection:** View the `description` and `tools` assigned to each agent.
- **Modification:** Launch the built-in editor (usually via `e` key) to modify the system prompt.
- **Deletion:** Remove agent definitions from the local or global storage.

**Sources:** [README.md:238-255]()

---

## Creating and Invoking Subagents

### Subagent File Format
Each agent must follow a strict Markdown + YAML structure to be recognized by Claude Code.

```yaml
---
name: agent-name
description: When this agent should be invoked (used for auto-selection)
tools: Read, Write, Edit, Bash, Glob, Grep
---
# System Prompt
You are an expert...
```

**Sources:** [CLAUDE.md:25-34]()

### Invocation Patterns
1. **Implicit (Auto-selection):** Claude analyzes the `description` field in all available `.md` files. If the user request matches the description, the agent is loaded.
2. **Explicit:** "Ask the `docker-expert` to optimize my Dockerfile."

**Sources:** [CLAUDE.md:31-32](), [categories/03-infrastructure/docker-expert.md:2-3]()

### Invocation Logic Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant CC as "Claude Code"
    participant AM as "Agent Manager"
    participant AG as "Subagent (e.g. docker-expert)"

    U->>CC: "Optimize my Docker multi-stage build"
    CC->>AM: Scan agents for 'Docker optimization'
    AM->>AM: Match 'description' in docker-expert.md
    AM-->>CC: Load docker-expert
    CC->>AG: Initialize with YAML tools (Read, Write, Edit, Bash)
    AG->>CC: get_container_context (Initial Query)
    CC-->>AG: Returns Dockerfiles and Compose files
    AG->>U: Proposes optimization plan
```

**Sources:** [categories/03-infrastructure/docker-expert.md:1-16](), [categories/03-infrastructure/docker-expert.md:123-132]()

---

## Tool Assignment & Security

Agents are assigned tools based on their role type to maintain a least-privilege security model.

| Role Type | Tool Set |
|-----------|----------|
| **Code Writers** | `Read, Write, Edit, Bash, Glob, Grep` |
| **Reviewers/Auditors** | `Read, Grep, Glob` |
| **Research/Analysis** | `Read, Grep, Glob, WebFetch, WebSearch` |
| **Documentation** | `Read, Write, Edit, Glob, Grep, WebFetch, WebSearch` |

**Sources:** [CLAUDE.md:47-52](), [categories/03-infrastructure/docker-expert.md:4](), [categories/03-infrastructure/terragrunt-expert.md:4]()

---

## The Subagent-Catalog CLI Pattern

The repository uses an interactive installer (`install-agents.sh`) to bridge the gap between the GitHub repository and the local Claude environment.

### Installer Implementation Details
The `install-agents.sh` script performs several key technical functions:
1. **Environment Detection:** Checks for `.claude/` in the current directory to enable "Local" mode [install-agents.sh:35-37]().
2. **Remote Discovery:** Uses the GitHub API (`https://api.github.com/repos/.../contents`) to fetch categories and agent lists without requiring a local clone [install-agents.sh:53-79]().
3. **Validation:** Verifies that `curl` is present before attempting remote operations [install-agents.sh:45-50]().
4. **File Deployment:** Downloads raw Markdown content and writes it to the appropriate `~/.claude/agents/` or `.claude/agents/` directory [install-agents.sh:104-115]().

**Sources:** [install-agents.sh:17-115](), [README.md:76-90]()

---

