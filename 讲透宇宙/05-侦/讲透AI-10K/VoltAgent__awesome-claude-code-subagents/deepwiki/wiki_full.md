# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document introduces the Awesome Claude Code Subagents repository, a curated collection of production-ready AI agents designed to extend Claude Code's capabilities through specialized task-specific expertise. This overview covers the repository's taxonomic structure, architectural principles, file-based storage system, and operational mechanics.

For step-by-step instructions on installing and invoking subagents, see **Getting Started**. For detailed explanations of architectural principles including context management and tool permissions, see **Core Concepts**. For specific agent documentation, see **Agent Categories**.

**Sources**: [README.md:9-12](), [README.md:45-47]()

## Purpose and Scope

The repository serves as a centralized catalog of specialized AI assistants that augment Claude Code's baseline capabilities. Each subagent is:

- **Production-ready**: Curated for reliability in development environments [README.md:9-12]().
- **Domain-specialized**: Organized into 10 focused categories covering the full software lifecycle [.claude-plugin/marketplace.json:9-10]().
- **Plugin-compatible**: Distributed via the `claude plugin` system for seamless integration [README.md:51-56]().
- **Community-maintained**: Hosted by the VoltAgent Community [.claude-plugin/marketplace.json:3-5]().

The collection currently features over 130 subagents [README.md:17]().

**Sources**: [README.md:9-12](), [README.md:17](), [README.md:45-47](), [.claude-plugin/marketplace.json:1-10]()

## Repository Taxonomy

The repository organizes subagents into 10 hierarchical categories, each mapped to a specific Claude Code plugin identifier:

| Category | Plugin ID | Primary Focus |
|----------|-----------|---------------|
| **01. Core Development** | `voltagent-core-dev` | Essential coding (API, frontend, backend, mobile) [README.md:107-108]() |
| **02. Language Specialists** | `voltagent-lang` | Deep framework knowledge (TS, Python, Go, etc.) [README.md:124-125]() |
| **03. Infrastructure** | `voltagent-infra` | DevOps, Cloud (AWS, Azure, K8s, Terraform) [README.md:154-155]() |
| **04. Quality & Security** | `voltagent-qa-sec` | Testing, security auditing, code quality [README.md:170-171]() |
| **05. Data & AI** | `voltagent-data-ai` | Data pipelines, ML, LLM architecture [README.md:178-179]() |
| **06. Developer Experience** | `voltagent-dev-exp` | CLI tools, documentation, DX optimization [README.md:185-186]() |
| **07. Specialized Domains** | `voltagent-domains` | Blockchain, IoT, Fintech, M365 [README.md:193-194]() |
| **08. Business & Product** | `voltagent-biz` | Strategy, legal, project management [README.md:200-201]() |
| **09. Meta & Orchestration** | `voltagent-meta` | Multi-agent coordination and workflows [README.md:207-208]() |
| **10. Research & Analysis** | `voltagent-research` | Market research and trend forecasting [.claude-plugin/marketplace.json:85-90]() |

**Sources**: [README.md:107-208](), [.claude-plugin/marketplace.json:11-92]()

### Repository Directory Structure

```mermaid
graph TB
    root["Repository Root"]
    categories["categories/"]
    plugin_meta[".claude-plugin/marketplace.json"]
    
    root --> categories
    root --> plugin_meta
    root --> readme["README.md"]
    
    categories --> cat01["01-core-development/"]
    categories --> cat02["02-language-specialists/"]
    categories --> cat09["09-meta-orchestration/"]
    
    cat01 --> agent01a["api-designer.md"]
    cat01 --> agent01b["backend-developer.md"]
    
    cat02 --> agent02a["typescript-pro.md"]
    cat02 --> agent02b["sql-pro.md"]
    
    cat09 --> agent09a["agent-installer.md"]
```

**Figure 1: Repository File Structure**  
The repository maps directory structures to plugin definitions. Each subdirectory under `categories/` contains individual agent Markdown files which serve as the source for the `voltagent-*` plugins defined in `marketplace.json`.

**Sources**: [README.md:107-208](), [.claude-plugin/marketplace.json:11-92]()

## Subagent Definition Format

Each subagent is defined as a Markdown file containing YAML frontmatter and a natural language system prompt.

### File Structure Specification

```mermaid
graph TB
    file["agent-identifier.md"]
    
    subgraph "YAML Metadata"
        yaml_start["---"]
        name_field["name: agent-name"]
        desc_field["description: trigger-logic"]
        tools_field["tools: tool-list"]
        yaml_end["---"]
    end
    
    subgraph "System Instructions"
        role["Role & Persona"]
        protocol["Communication Protocol"]
        workflow["Execution Steps"]
    end
    
    file --> yaml_start
    yaml_start --> name_field
    name_field --> desc_field
    desc_field --> tools_field
    tools_field --> yaml_end
    yaml_end --> role
    role --> protocol
    protocol --> workflow
```

**Figure 2: Subagent File Format**  
The `name` field in the YAML block provides the unique identifier used by Claude Code, while the `description` acts as the semantic trigger for automatic agent selection.

**Sources**: [README.md:93-97](), [.claude-plugin/marketplace.json:11-92]()

## Storage and Precedence Model

Subagents are resolved using a tiered file-system approach. This allows for global standards while permitting project-specific overrides.

```mermaid
graph TD
    subgraph "Resolution Logic"
        start["Agent Call"]
        local_check["Check .claude/agents/"]
        global_check["Check ~/.claude/agents/"]
        execute["Load Agent"]
    end

    start --> local_check
    local_check -- "Found" --> execute
    local_check -- "Not Found" --> global_check
    global_check -- "Found" --> execute
```

**Figure 3: Agent Resolution Precedence**  
Claude Code prioritizes agents found in the local project directory `.claude/agents/` over those in the global user directory `~/.claude/agents/`.

**Sources**: [README.md:68-74]()

### Storage Location Specifications

| Location | Path | Scope | Precedence |
|----------|------|-------|------------|
| **Project Storage** | `.claude/agents/` | Current project | High |
| **Global Storage** | `~/.claude/agents/` | All projects | Low |

**Sources**: [README.md:68-74](), [README.md:93-95]()

## Installation Mechanisms

The repository supports four primary installation methods:

1.  **Plugin Marketplace (Recommended)**: Uses `claude plugin install voltagent-<category>` to pull directly from the curated collections [README.md:51-56]().
2.  **Manual Installation**: Cloning the repo and copying `.md` files to local or global agent directories [README.md:68-74]().
3.  **Interactive Installer**: Running `./install-agents.sh` for a CLI-based selection menu [README.md:76-82]().
4.  **Agent Installer**: Using the `agent-installer.md` subagent within Claude Code to browse and install other agents dynamically [README.md:92-97]().

**Sources**: [README.md:49-97]()

## Operational Architecture

Subagents operate within the Claude Code environment, leveraging built-in tools (like `Read`, `Write`, `Bash`) to perform tasks.

```mermaid
sequenceDiagram
    participant User
    participant Claude as Claude Code
    participant Agent as Subagent (.md)
    participant FS as File System
    
    User->>Claude: "Use frontend-developer to..."
    Claude->>FS: Fetch agent definition
    FS-->>Claude: System Prompt + Tools
    Claude->>Agent: Initialize Session
    Agent->>FS: Read/Edit files
    Agent-->>User: Report Progress
```

**Figure 4: Operational Flow**  
The subagent is instantiated by Claude Code using the instructions and tool permissions defined in the agent's source file.

**Sources**: [README.md:47-48](), [README.md:68-74](), [README.md:92-97]()

---

# Page: Getting Started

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)

</details>



## Purpose and Scope

This document explains the foundational architectural principles that govern the Claude Code subagent system. It covers the file-based definition model, storage hierarchy, lifecycle management, tool permission architecture, and the context-first execution pattern that ensures consistent agent behavior across diverse development tasks.

For detailed information about specific aspects:
- Subagent file structure and YAML configuration details: see [Subagent Architecture](#3.1)
- Inter-agent messaging and context query patterns: see [Communication Protocols](#3.2)
- Granular tool permissions and security model: see [Tool Assignment & Security](#3.3)
- Context-manager integration and project context handling: see [Context Management](#3.4)

---

## The File-Based Definition Model

Subagents are defined as Markdown files with YAML frontmatter, enabling both machine parsing and human readability. Each subagent exists as a single `.md` file containing configuration metadata and behavioral instructions.

### Subagent File Structure

```mermaid
graph TB
    AgentFile["agent-name.md"]
    
    subgraph "YAML Frontmatter"
        NameField["name: unique-identifier"]
        DescField["description: Activation trigger text"]
        ToolsField["tools: Comma-separated permissions"]
    end
    
    subgraph "System Prompt Body"
        RoleSection["## Role Definition"]
        ExpertiseSection["## Expertise Areas"]
        ChecklistSection["## Implementation Checklists"]
        ProtocolSection["## Communication Protocol"]
        WorkflowSection["## Development Workflow"]
        IntegrationSection["## Integration Points"]
    end
    
    AgentFile --> NameField
    AgentFile --> DescField
    AgentFile --> ToolsField
    AgentFile --> RoleSection
    AgentFile --> ExpertiseSection
    AgentFile --> ChecklistSection
    AgentFile --> ProtocolSection
    AgentFile --> WorkflowSection
    AgentFile --> IntegrationSection
    
    NameField --> ClaudeCodeParser["Claude Code Parser"]
    DescField --> ClaudeCodeParser
    ToolsField --> ToolRegistry["Tool Registry"]
    
    ProtocolSection --> MandatoryQuery["MANDATORY: Initial context query"]
    ProtocolSection --> ProgressUpdates["Progress updates in JSON"]
    ProtocolSection --> CompletionSignal["Completion notification"]
```

**Sources**: [CLAUDE.md:25-45]()

### Storage Hierarchy and Precedence

The system supports two storage tiers with clear precedence rules, allowing developers to maintain a global library of experts while overriding them for specific project needs.

| Storage Location | Path | Scope | Precedence | Use Case |
|-----------------|------|-------|------------|----------|
| **Project Subagents** | `.claude/agents/` | Current project only | **Higher** | Project-specific customizations |
| **Global Subagents** | `~/.claude/agents/` | All projects | Lower | Shared across all work |

When a subagent with the same `name` exists in both locations, the project-level definition overrides the global one. This enables project-specific customization without polluting the global namespace.

**Sources**: [CLAUDE.md:64-71](), [README.md:68-74]()

---

## Subagent Lifecycle

The lifecycle follows three distinct phases: creation, invocation, and execution.

### Creation and Registration Flow

```mermaid
sequenceDiagram
    participant User
    participant AgentsCmd["/agents command"]
    participant UI["Agent Manager UI"]
    participant FS["File System"]
    participant Parser["YAML Parser"]
    
    User->>AgentsCmd: Execute /agents
    AgentsCmd->>UI: Open management interface
    
    rect rgb(245, 245, 245)
        Note over User,FS: Creation Phase
        User->>UI: Select "Create New Agent"
        UI->>User: Prompt for scope<br/>(project vs global)
        User->>UI: Provide configuration:<br/>- name<br/>- description<br/>- tools list
        UI->>User: Open prompt editor (press 'e')
        User->>UI: Write system prompt
        UI->>FS: Write to .claude/agents/<br/>OR ~/.claude/agents/
        FS->>FS: Create agent-name.md
    end
    
    rect rgb(245, 245, 245)
        Note over Parser,FS: Registration Phase
        FS->>Parser: Read YAML frontmatter
        Parser->>Parser: Validate name uniqueness
        Parser->>Parser: Parse tools list
        Parser-->>AgentsCmd: Register agent in memory
    end
```

**Sources**: [CLAUDE.md:25-45](), [README.md:68-74]()

### Invocation and Execution

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode["Claude Code"]
    participant AgentLoader["Agent Loader"]
    participant ProjectFS[".claude/agents/"]
    participant GlobalFS["~/.claude/agents/"]
    participant AgentInstance["Subagent Instance"]
    participant ContextMgr["context-manager"]
    participant Tools["Tool Registry"]
    
    User->>ClaudeCode: Natural language request<br/>OR "Have [agent-name] do X"
    ClaudeCode->>AgentLoader: Match request to agent description
    
    rect rgb(245, 245, 245)
        Note over AgentLoader,GlobalFS: Agent Loading (Precedence)
        AgentLoader->>ProjectFS: Check for agent-name.md
        alt Project agent exists
            ProjectFS-->>AgentLoader: Return definition
        else Not found
            AgentLoader->>GlobalFS: Check for agent-name.md
            GlobalFS-->>AgentLoader: Return definition
        end
    end
    
    rect rgb(245, 245, 245)
        Note over AgentInstance,Tools: Instantiation
        AgentLoader->>AgentInstance: Create with YAML config
        AgentInstance->>Tools: Request tools from list
        Tools-->>AgentInstance: Grant permissions
    end
    
    rect rgb(245, 245, 245)
        Note over AgentInstance,ContextMgr: MANDATORY Context Query
        AgentInstance->>ContextMgr: Query project context
        ContextMgr-->>AgentInstance: Return context data
        AgentInstance->>AgentInstance: Execute with context
        AgentInstance->>ClaudeCode: Report progress & results
    end
```

**Sources**: [CLAUDE.md:29-34](), [CLAUDE.md:64-71](), [categories/03-infrastructure/docker-expert.md:11-15]()

---

## YAML Frontmatter Fields

Each subagent's behavior is controlled by three required frontmatter fields:

### Field Specifications

| Field | Type | Purpose | Example | Required |
|-------|------|---------|---------|----------|
| `name` | String | Unique identifier for the agent | `docker-expert` | Yes |
| `description` | String | Activation trigger text (used for auto-selection) | `Use this agent when you need to build... Docker images` | Yes |
| `tools` | CSV String | Comma-separated list of permitted tool names | `Read, Write, Edit, Bash, Glob, Grep` | Yes |

### Tool Field Semantics

The `tools` field implements least-privilege access control. If a subagent is defined with a specific set of tools, it cannot access others outside that list during its execution session.

**Sources**: [CLAUDE.md:29-34](), [categories/03-infrastructure/docker-expert.md:1-6]()

---

## Tool Permission Architecture

The system implements role-based tool assignment following the principle of least privilege. This ensures that a specialized agent like a `security-auditor` cannot accidentally modify files if it only requires read access.

### Standard Permission Sets

| Agent Role | Permitted Tools | Rationale |
|------------|----------------|-----------|
| **Read-only** (reviewers, auditors) | `Read, Grep, Glob` | Analysis without modification capability |
| **Research** (analysts) | `Read, Grep, Glob, WebFetch, WebSearch` | External information gathering without code execution |
| **Code writers** (developers) | `Read, Write, Edit, Bash, Glob, Grep` | Full development and execution capabilities |
| **Documentation** | `Read, Write, Edit, Glob, Grep, WebFetch, WebSearch` | Writing with research capabilities |

**Sources**: [CLAUDE.md:47-52]()

---

## Context-First Architecture

A core concept of this system is the **mandatory initial context query**. All subagents are instructed to query a `context-manager` (or analyze the environment) before beginning work to ensure they understand the project's current state, tech stack, and conventions.

### Mandatory Context Query Pattern

```mermaid
sequenceDiagram
    participant Agent["Any Subagent"]
    participant ContextMgr["context-manager"]
    participant ProjectFiles["Project Files"]
    participant AgentMemory["Agent Working Memory"]
    
    Note over Agent,ContextMgr: MANDATORY First Action
    Agent->>ContextMgr: Initial context query (JSON)
    
    rect rgb(245, 245, 245)
        Note over ContextMgr,ProjectFiles: Context Assembly
        ContextMgr->>ProjectFiles: Analyze project structure
        ContextMgr->>ProjectFiles: Load configuration files
        ContextMgr->>ContextMgr: Aggregate context data
    end
    
    ContextMgr-->>Agent: Return structured context
    
    Agent->>AgentMemory: Store context
    Agent->>Agent: Execute task with context
```

**Sources**: [categories/03-infrastructure/docker-expert.md:11-15](), [categories/03-infrastructure/docker-expert.md:121-132](), [categories/03-infrastructure/terragrunt-expert.md:151-162]()

---

## Progress Tracking Protocol

Subagents report status updates during execution using a structured JSON format. This allows for programmatic tracking of complex, multi-step tasks across different implementation phases.

### Status Update Format

```json
{
  "agent": "docker-expert",
  "status": "optimizing_containers",
  "progress": {
    "dockerfiles_optimized": "12/15",
    "avg_image_size_reduction": "68%",
    "build_time_improvement": "43%",
    "vulnerabilities_resolved": "28/31"
  }
}
```

**Sources**: [categories/03-infrastructure/docker-expert.md:187-199](), [categories/03-infrastructure/terragrunt-expert.md:216-228]()

---

## Summary

The subagent system is built on four core architectural pillars:

1.  **File-based definitions** using Markdown and YAML for portability and readability.
2.  **Hierarchical storage** that allows project-specific overrides of global experts.
3.  **Least-privilege tool assignment** based on the agent's functional role.
4.  **Context-first execution** that mandates environmental awareness before action.

For implementation details of these concepts, see the child pages: [Subagent Architecture](#3.1), [Communication Protocols](#3.2), [Tool Assignment & Security](#3.3), and [Context Management](#3.4).

**Sources**: [CLAUDE.md:5-72](), [README.md:45-103]()

---

# Page: Subagent Architecture

# Subagent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [categories/01-core-development/frontend-developer.md](categories/01-core-development/frontend-developer.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)

</details>



This document details the technical structure of subagent definitions, including the Markdown file format with YAML frontmatter, system prompt composition, and the file-based storage model with precedence rules. For information about how subagents communicate with each other and the context-manager, see [Communication Protocols](#3.2). For tool permission configuration details, see [Tool Assignment & Security](#3.3).

## Overview

Subagent architecture in the Awesome Claude Code Subagents ecosystem is defined by a standardized Markdown-based specification. Each subagent consists of machine-readable YAML frontmatter for metadata and tool permissions, followed by a structured system prompt that defines the agent's persona, communication protocols, and execution phases.

**Sources:** [CLAUDE.md:7-8](), [CLAUDE.md:25-27]()

## File Format Specification

### Anatomy of a Subagent Definition

```mermaid
graph TB
    File["agent-name.md<br/>Subagent Definition File"]
    
    subgraph "YAML Frontmatter<br/>(Lines 1-6)"
        YAMLStart["---"]
        Name["name: string"]
        Desc["description: string"]
        Tools["tools: comma-separated list"]
        Model["model: string (optional)"]
        YAMLEnd["---"]
    end
    
    subgraph "System Prompt<br/>(Remaining lines)"
        Role["Role & Expertise<br/>Opening paragraph"]
        CommProto["## Communication Protocol<br/>Context query pattern"]
        ExecFlow["## Execution Flow / Workflow<br/>Numbered phases"]
        Capabilities["Capability Sections<br/>Domain-specific checklists"]
        Integration["Integration Points<br/>Collaboration patterns"]
    end
    
    File --> YAMLStart
    YAMLStart --> Name
    Name --> Desc
    Desc --> Tools
    Tools --> Model
    Model --> YAMLEnd
    YAMLEnd --> Role
    Role --> CommProto
    CommProto --> ExecFlow
    ExecFlow --> Capabilities
    Capabilities --> Integration
```

**Sources:** [CLAUDE.md:25-45](), [categories/01-core-development/frontend-developer.md:1-6]()

### Physical File Structure Example

The following shows the actual structure from `frontend-developer.md`:

```
frontend-developer.md
├── Lines 1-6:   YAML frontmatter (name, description, tools, model)
├── Line 8:      Role definition (Senior frontend developer specializing in React/Vue/Angular)
├── Lines 10-25: Communication Protocol with JSON context query
├── Lines 27-68: Execution Flow (Context Discovery, Development, Handoff)
├── Lines 83-122: Technical Capabilities (TypeScript, Real-time, Documentation)
└── Lines 123-132: Integration points (UI designer, Backend developer, QA)
```

**Sources:** [categories/01-core-development/frontend-developer.md:1-133]()

## YAML Frontmatter

### Field Specification

The YAML frontmatter must begin and end with `---` delimiters and contain the following fields:

| Field | Type | Required | Purpose | Example |
|-------|------|----------|---------|---------|
| `name` | string | Yes | Unique identifier for agent invocation | `docker-expert` |
| `description` | string | Yes | Activation trigger used by Claude Code for auto-selection | `Use when building or optimizing Docker images` |
| `tools` | list | Yes | Comma-separated list of permitted tool permissions | `Read, Write, Edit, Bash, Glob, Grep` |
| `model` | string | No | Preferred LLM model for the agent | `sonnet` |

**Sources:** [CLAUDE.md:29-34](), [categories/03-infrastructure/docker-expert.md:1-6]()

### Tool Assignment Patterns

Tools are assigned based on the agent's role type to maintain security boundaries:

- **Code Writers**: `Read, Write, Edit, Bash, Glob, Grep` [CLAUDE.md:51-51]()
- **Read-only Reviewers**: `Read, Grep, Glob` [CLAUDE.md:49-49]()
- **Research/Analysts**: `Read, Grep, Glob, WebFetch, WebSearch` [CLAUDE.md:50-50]()
- **Documentation**: `Read, Write, Edit, Glob, Grep, WebFetch, WebSearch` [CLAUDE.md:52-52]()

**Sources:** [CLAUDE.md:47-52]()

## System Prompt Structure

### Standard Sections

```mermaid
graph TB
    Prompt["System Prompt Content"]
    
    Prompt --> S1["Role Statement<br/>Defines persona and expertise"]
    Prompt --> S2["## Communication Protocol"]
    Prompt --> S3["## Execution Flow / Workflow"]
    Prompt --> S4["Checklists & Patterns"]
    
    S2 --> S2A["Required Initial Step:<br/>Context-manager query"]
    S2 --> S2B["JSON message format<br/>For progress/requests"]
    
    S3 --> S3A["### 1. Discovery/Analysis"]
    S3 --> S3B["### 2. Implementation/Execution"]
    S3 --> S3C["### 3. Handoff/Excellence"]
```

**Sources:** [categories/03-infrastructure/docker-expert.md:7-217](), [categories/03-infrastructure/terragrunt-expert.md:7-246]()

### Communication Protocol Section

Every subagent must include a `## Communication Protocol` section that defines the mandatory initial context query. This ensures the agent understands the environment before taking action.

```json
{
  "requesting_agent": "agent-name",
  "request_type": "get_project_context",
  "payload": {
    "query": "Specific domain context needed"
  }
}
```

**Sources:** [categories/01-core-development/frontend-developer.md:12-25](), [categories/03-infrastructure/docker-expert.md:117-132]()

## File-Based Storage Model

### Storage Locations and Precedence

Subagents are stored in specific directories within the filesystem. Claude Code looks for these files to determine available agents.

| Type | Path | Scope | Precedence |
|------|------|-------|------------|
| **Project** | `.claude/agents/` | Current project only | **1 (Highest)** |
| **Global** | `~/.claude/agents/` | All projects | **2** |

**Sources:** [README.md:71-73](), [CLAUDE.md:64-71]()

### Discovery and Loading Process

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Use the frontend-developer<br/>to create a login page'"]
    end
    
    subgraph "Code Entity Space"
        CC["Claude Code Engine"]
        ProjectDir[".claude/agents/frontend-developer.md"]
        GlobalDir["~/.claude/agents/frontend-developer.md"]
    end
    
    UserReq --> CC
    CC -- "1. Search Project" --> ProjectDir
    CC -- "2. Search Global (Fallback)" --> GlobalDir
    
    ProjectDir -- "Load Definition" --> CC
    GlobalDir -- "Load Definition" --> CC
```

**Sources:** [README.md:71-73](), [CLAUDE.md:64-71]()

## Creation and Installation

### Installation Methods

Users can populate their subagent storage through several methods:
1. **Plugin Marketplace**: Using `claude plugin install <plugin-name>` [README.md:54-55]()
2. **Manual Copy**: Cloning the repo and moving files to `.claude/agents/` [README.md:68-74]()
3. **Interactive Installer**: Running `./install-agents.sh` [README.md:76-82]()
4. **Agent-led Installation**: Using the `agent-installer.md` meta-agent [README.md:92-96]()

**Sources:** [README.md:49-97]()

### Contribution Requirements

When adding a new subagent to the repository, the following entities must be updated to maintain the architecture:
1. **Main README.md**: Add link to the appropriate category [CLAUDE.md:58-58]()
2. **Category README.md**: Add detailed description and update the Quick Selection Guide [CLAUDE.md:59-59]()
3. **Agent .md file**: Create the definition using the standard template [CLAUDE.md:60-60]()

**Sources:** [CLAUDE.md:54-62]()

---

# Page: Communication Protocols

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)
- [categories/06-developer-experience/.claude-plugin/plugin.json](categories/06-developer-experience/.claude-plugin/plugin.json)
- [categories/06-developer-experience/README.md](categories/06-developer-experience/README.md)
- [categories/06-developer-experience/readme-generator.md](categories/06-developer-experience/readme-generator.md)
- [categories/06-developer-experience/slack-expert.md](categories/06-developer-experience/slack-expert.md)
- [categories/10-research-analysis/competitive-analyst.md](categories/10-research-analysis/competitive-analyst.md)
- [categories/10-research-analysis/data-researcher.md](categories/10-research-analysis/data-researcher.md)
- [categories/10-research-analysis/market-researcher.md](categories/10-research-analysis/market-researcher.md)
- [categories/10-research-analysis/search-specialist.md](categories/10-research-analysis/search-specialist.md)
- [categories/10-research-analysis/trend-analyst.md](categories/10-research-analysis/trend-analyst.md)

</details>



This document describes the standardized communication patterns and message formats used by subagents within the Awesome Claude Code Subagents system. These protocols ensure consistent, context-aware execution and enable seamless collaboration between multiple agents.

For information about how tools are assigned to agents and security boundaries, see [Tool Assignment & Security](#3.3). For details on the context-manager's role and architecture, see [Context Management](#3.4). For the overall subagent structure, see [Subagent Architecture](#3.1).

## Overview

The communication protocol system implements three core principles:

1.  **Context-First Execution**: All agents must query the context-manager before proceeding with their tasks.
2.  **Structured Message Formats**: Communication uses JSON-formatted messages for machine parseability.
3.  **Transparent Progress Tracking**: Agents provide regular status updates during execution.

These protocols are embedded in each agent's system prompt and enforced through the agent definition structure.

Sources: [categories/01-core-development/ui-designer.md:10-25](), [categories/10-research-analysis/trend-analyst.md:127-142]()

## Context-First Architecture

### The Mandatory Initial Query

Every subagent must begin execution by requesting project context from the `context-manager`. This is a mandatory first step defined in the "Communication Protocol" section of each agent's definition file.

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code"
    participant Agent as "Subagent<br/>(e.g., trend-analyst)"
    participant CM as "context-manager"
    
    User->>Claude: "Analyze emerging AI trends"
    Claude->>Agent: Invoke subagent
    
    rect rgb(240, 240, 240)
        Note over Agent,CM: MANDATORY: Context Query Phase
        Agent->>CM: Context Request (JSON)
        CM->>Agent: Project Context (JSON)
    end
    
    Agent->>Agent: Process context data
    Agent->>Agent: Execute task with context
    Agent->>Claude: Deliver results
    Claude->>User: Present completed work
```

**Diagram: Mandatory Context Query Flow - Every agent must query context-manager before proceeding**

Sources: [categories/01-core-development/ui-designer.md:12-25](), [categories/10-research-analysis/trend-analyst.md:129-142](), [categories/10-research-analysis/search-specialist.md:129-142]()

### Context Request Message Format

The initial context request follows a standardized JSON structure. While the envelope is consistent, the `payload.query` is customized based on the agent's specific domain expertise.

```json
{
  "requesting_agent": "agent-name",
  "request_type": "get_[domain]_context",
  "payload": {
    "query": "Specific context needed: [domain-specific requirements]"
  }
}
```

**Domain-Specific Context Queries:**

| Agent | `request_type` | `payload.query` requirements |
| :--- | :--- | :--- |
| `ui-designer` | `get_design_context` | Brand guidelines, design system, accessibility, demographics. |
| `trend-analyst` | `get_trend_context` | Focus areas, time horizons, strategic objectives, risk tolerance. |
| `search-specialist` | `get_search_context` | Information objectives, quality requirements, source preferences. |
| `market-researcher` | `get_market_context` | Business objectives, target markets, competitive landscape. |
| `data-researcher` | `get_data_research_context` | Research questions, data availability, quality requirements. |

Sources: [categories/01-core-development/ui-designer.md:17-25](), [categories/10-research-analysis/trend-analyst.md:133-142](), [categories/10-research-analysis/search-specialist.md:133-142](), [categories/10-research-analysis/market-researcher.md:133-142](), [categories/10-research-analysis/data-researcher.md:133-142]()

## Execution Lifecycle

### Three-Phase Execution Model

Subagents operate through a systematic three-phase workflow to ensure high-quality, zero-hallucination outputs.

```mermaid
stateDiagram-v2
    [*] --> ContextDiscovery: Agent Invoked
    
    ContextDiscovery --> Implementation: Context Received
    Implementation --> Excellence: Task Complete
    Excellence --> [*]: Delivery Confirmed
    
    ContextDiscovery: 1. Context Discovery / Planning<br/>Query context-manager<br/>Deep repository scans<br/>Identify patterns
    
    Implementation: 2. Implementation Phase<br/>Execute specialized tasks<br/>Send progress updates<br/>Maintain zero-hallucination
    
    Excellence: 3. Excellence / Handoff<br/>Validate results<br/>Notify context-manager<br/>Provide actionable insights
```

**Diagram: Agent Execution Lifecycle with Communication Checkpoints**

Sources: [categories/01-core-development/ui-designer.md:27-82](), [categories/10-research-analysis/trend-analyst.md:144-226](), [categories/06-developer-experience/readme-generator.md:115-196]()

### Phase 1: Context Discovery & Planning

**Objective**: Map the existing landscape to prevent inconsistent or hallucinated results.
For example, the `readme-generator` performs "ultradetailed scanning" of source files, manifests, and tests to extract "exact project reality" before drafting.

Sources: [categories/06-developer-experience/readme-generator.md:7-16](), [categories/06-developer-experience/readme-generator.md:119-142]()

### Phase 2: Implementation & Progress Tracking

**Objective**: Implement the solution while maintaining visibility for the user and other agents.
Agents are required to provide structured progress updates during long-running tasks.

**Progress Update Schema:**
```json
{
  "agent": "agent-identifier",
  "status": "active_status",
  "progress": {
    "metric_1": 123,
    "metric_2": "description",
    "completion_percentage": "85%"
  }
}
```

**Examples of Progress Metrics:**
*   **search-specialist**: `queries_executed`, `sources_searched`, `precision_rate`.
*   **trend-analyst**: `trends_identified`, `signals_analyzed`, `impact_score`.
*   **readme-generator**: `files_scanned_ultradetailed`, `cli_outputs_captured`.

Sources: [categories/10-research-analysis/search-specialist.md:197-208](), [categories/10-research-analysis/trend-analyst.md:197-208](), [categories/06-developer-experience/readme-generator.md:168-179]()

### Phase 3: Excellence & Handoff

**Objective**: Final delivery with quality validation and actionable summaries.
Upon completion, agents send a **Delivery Notification** that summarizes the value delivered and any metrics achieved.

**Example Notification (Market Researcher):**
> "Market research completed. Analyzed 5 market segments surveying 2,400 consumers. Assessed 23 competitors identifying 12 strategic opportunities... Recommended entry strategy with projected 23% market share."

Sources: [categories/10-research-analysis/market-researcher.md:224-226](), [categories/06-developer-experience/readme-generator.md:195-196]()

## Inter-Agent Communication Patterns

Agents are designed to collaborate across domain boundaries. The "Integration with Other Agents" section in each agent's definition specifies these touchpoints.

```mermaid
graph TB
    subgraph "Research & Analysis Group"
        MA["market-researcher"]
        CA["competitive-analyst"]
        TR["trend-analyst"]
        
        MA <-->|"Competitor dynamics"| CA
        MA <-->|"Future market shifts"| TR
    end
    
    subgraph "Implementation Group"
        UI["ui-designer"]
        FE["frontend-developer"]
        BE["backend-developer"]
        
        UI -->|"Design specs"| FE
        FE <-->|"API contracts"| BE
    end
    
    MA -.->|"User insights"| UI
    CA -.->|"Positioning strategy"| BE
```

**Diagram: Cross-Domain Agent Collaboration Mapping**

**Common Collaboration Touchpoints:**

| Requesting Agent | Collaborator | Data/Support Exchanged |
| :--- | :--- | :--- |
| `ui-designer` | `frontend-developer` | Provides visual specs and component tokens. |
| `readme-generator` | `documentation-engineer` | Collaborates on broad docs-site architecture. |
| `slack-expert` | `backend-engineer` | Collaborates on API design and OAuth implementation. |
| `data-researcher` | `data-engineer` | Guides data pipeline requirements. |
| `competitive-analyst` | `product-manager` | Supports competitive positioning strategy. |

Sources: [categories/01-core-development/ui-designer.md:164-173](), [categories/06-developer-experience/readme-generator.md:228-237](), [categories/06-developer-experience/slack-expert.md:224-231](), [categories/10-research-analysis/data-researcher.md:277-286](), [categories/10-research-analysis/competitive-analyst.md:277-286]()

## Protocol Enforcement

The communication protocol is enforced through the standardized structure of the subagent `.md` files. Each file contains:

1.  **YAML Frontmatter**: Defines tools (e.g., `Read`, `WebSearch`) available for communication and research.
2.  **Communication Protocol Section**: Contains the mandatory JSON query template for the `context-manager`.
3.  **Development Workflow Section**: Breaks the task into Phase 1 (Planning), Phase 2 (Implementation), and Phase 3 (Excellence).
4.  **Checklists**: Domain-specific lists (e.g., "Slack excellence checklist") that agents must follow to ensure protocol compliance.

Sources: [categories/06-developer-experience/slack-expert.md:1-24](), [categories/10-research-analysis/search-specialist.md:1-25](), [categories/01-core-development/ui-designer.md:1-10]()

---

# Page: Tool Assignment & Security

# Tool Assignment & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)
- [categories/04-quality-security/README.md](categories/04-quality-security/README.md)
- [categories/04-quality-security/ai-writing-auditor.md](categories/04-quality-security/ai-writing-auditor.md)

</details>



This document describes the tool permission system that governs what actions each subagent can perform. Tool assignment implements least-privilege security principles by granting each agent only the minimal capabilities required for its specialized role. This granular control prevents accidental modifications, limits blast radius from errors, and enforces clear security boundaries.

## Purpose and Security Model

The tool assignment system operates on a security-by-design principle where capabilities are explicitly granted rather than implicitly available. Each subagent declares its required tools in the YAML frontmatter of its definition file [[CLAUDE.md:25-34]](). Claude Code enforces these permissions throughout the agent's execution lifecycle.

### Core Security Principles

```mermaid
graph TB
    subgraph "Security Design Principles"
        LP["Least Privilege<br/>Minimal tool access"]
        DC["Defense in Depth<br/>Multiple security layers"]
        EP["Explicit Permissions<br/>No implicit access"]
        BR["Blast Radius Limitation<br/>Controlled damage scope"]
    end
    
    subgraph "Implementation Mechanisms"
        YF["YAML Frontmatter<br/>tools field"]
        CE["Claude Code Enforcement<br/>Runtime validation"]
        PA["Project vs Global<br/>Override hierarchy"]
        MCP["MCP Extension<br/>Controlled augmentation"]
    end
    
    subgraph "Outcomes"
        NO["No Accidental Writes<br/>Read-only agents protected"]
        CO["Controlled Execution<br/>Bash limited to dev agents"]
        WI["Web Isolation<br/>Only research agents"]
        AU["Audit Trail<br/>Tool usage tracking"]
    end
    
    LP --> YF
    DC --> CE
    EP --> YF
    BR --> PA
    
    YF --> NO
    CE --> CO
    PA --> WI
    MCP --> AU
```
Sources: [[CLAUDE.md:29-34]](), [[CLAUDE.md:47-53]](), [[CLAUDE.md:64-71]]()

## Built-in Tool Categories

Claude Code provides a set of built-in tools that agents can request. Each tool grants specific capabilities with defined security boundaries [[CLAUDE.md:33]]().

### Tool Capability Matrix

| Tool Name | Capability | File System Impact | Network Access | Typical Agent Types |
|-----------|-----------|-------------------|----------------|---------------------|
| `Read` | Read file contents | Read-only | No | All agents |
| `Write` | Create/overwrite files | Write | No | Developers, engineers |
| `Edit` | Modify existing files | Write | No | Developers, specialists |
| `Bash` | Execute shell commands | Read/Write/Execute | Indirect | Developers, DevOps |
| `Glob` | Pattern-based file search | Read-only | No | All agents |
| `Grep` | Content search in files | Read-only | No | All agents |
| `WebFetch` | HTTP requests | None | Yes | Research, analysts |
| `WebSearch` | Search engine queries | None | Yes | Research, analysts |

Sources: [[CLAUDE.md:47-53]](), [[categories/04-quality-security/ai-writing-auditor.md:4]]()

## Standard Tool Assignment Patterns

The repository implements standard tool assignment patterns based on agent roles to ensure consistency and security [[CLAUDE.md:47-53]]().

### Pattern Definitions

```mermaid
graph TB
    subgraph "Pattern 1: Read-Only Analysis"
        RO1["code-reviewer<br/>security-auditor<br/>compliance-auditor"]
        RO2["tools:<br/>Read, Glob, Grep"]
        RO3["Capabilities:<br/>- Analyze code<br/>- Identify vulnerabilities<br/>- NO modifications"]
    end
    
    subgraph "Pattern 2: Research & Analysis"
        R1["research-analyst<br/>trend-analyst"]
        R2["tools:<br/>Read, Glob, Grep<br/>WebFetch, WebSearch"]
        R3["Capabilities:<br/>- File analysis<br/>- External research<br/>- NO execution<br/>- NO writes"]
    end
    
    subgraph "Pattern 3: Code Development"
        CD1["frontend-developer<br/>backend-developer<br/>docker-expert"]
        CD2["tools:<br/>Read, Write, Edit<br/>Bash, Glob, Grep"]
        CD3["Capabilities:<br/>- Create files<br/>- Modify code<br/>- Execute tests/builds"]
    end
    
    subgraph "Pattern 4: Documentation"
        D1["documentation-engineer<br/>api-documenter"]
        D2["tools:<br/>Read, Write, Edit<br/>Glob, Grep<br/>WebFetch, WebSearch"]
        D3["Capabilities:<br/>- Create docs<br/>- Research examples<br/>- NO execution"]
    end
    
    RO1 --> RO2 --> RO3
    R1 --> R2 --> R3
    CD1 --> CD2 --> CD3
    D1 --> D2 --> D3
```
Sources: [[CLAUDE.md:47-53]](), [[categories/03-infrastructure/docker-expert.md:4]](), [[categories/04-quality-security/README.md:44-46]]()

### Tool Assignment by Agent Category

| Category | Representative Agents | Tool Set | Security Rationale |
|----------|----------------------|----------|-------------------|
| **Quality & Security** | `code-reviewer`, `security-auditor` | `Read, Glob, Grep` | Analysis without modification prevents accidental changes during audit [[CLAUDE.md:49]](). |
| **Infrastructure** | `docker-expert`, `terragrunt-expert` | `Read, Write, Edit, Bash, Glob, Grep` | Infrastructure changes require execution and file modification [[categories/03-infrastructure/docker-expert.md:4]](). |
| **Core Development** | `frontend-developer`, `backend-developer` | `Read, Write, Edit, Bash, Glob, Grep` | Full dev cycle requires execution for testing [[CLAUDE.md:51]](). |
| **Research & Analysis** | `research-analyst` | `Read, Glob, Grep, WebFetch, WebSearch` | External data gathering without local execution risk [[CLAUDE.md:50]](). |

## Tool Configuration in Agent Definitions

Tools are configured in the YAML frontmatter of each agent's `.md` definition file [[CLAUDE.md:25-34]]().

### Configuration Syntax

```mermaid
graph TB
    subgraph "Agent Definition File Structure"
        F["agent-name.md<br/>categories/03-infrastructure/"]
        
        subgraph "YAML Frontmatter"
            N["name: docker-expert"]
            D["description: activation trigger"]
            T["tools: Read, Write, Edit, Bash, Glob, Grep"]
        end
        
        subgraph "System Prompt Body"
            SP["Markdown content<br/>Role, expertise, checklists"]
        end
    end
    
    F --> N
    F --> D
    F --> T
    F --> SP
    
    T --> V["Validation<br/>At agent load time"]
    V --> E["Enforcement<br/>During execution"]
```
Sources: [[CLAUDE.md:25-34]](), [[categories/03-infrastructure/docker-expert.md:1-6]]()

## Storage Hierarchy and Tool Precedence

Agent definitions can exist in two locations. Project-specific definitions take precedence over global ones, allowing for localized security hardening [[CLAUDE.md:64-71]]().

### Precedence Rule Summary

| Priority | Type | Path | Scope |
|----------|------|------|-------|
| 1 (Highest) | Project | `.claude/agents/` | Current project only [[CLAUDE.md:68]]() |
| 2 (Lowest) | Global | `~/.claude/agents/` | All projects [[CLAUDE.md:69]]() |

Project subagents take precedence over global ones with the same name [[CLAUDE.md:71]](). This allows a project to override a global `backend-developer` agent with a version that has restricted tools (e.g., removing `Bash`).

## Local Security Settings

The codebase includes local permission settings to restrict specific shell command patterns [[.claude/settings.local.json:1-14]]().

### Permission Configuration Example
```json
{
  "permissions": {
    "allow": [
      "Bash(for:*)",
      "Bash(do grep -l \"## Communication Protocol\" \"$file\")",
      "Bash(python3:*)",
      "Bash(git status:*)"
    ],
    "deny": [],
    "ask": []
  }
}
```
Sources: [[.claude/settings.local.json:1-14]]()

## Extension Through MCP Servers

Subagents can be extended using the Model Context Protocol (MCP). The `mcp-developer` agent is specifically designed to build these servers, which can then be used to provide specialized tools to other agents [[README.md:195-197]]().

### MCP Tool Integration Pattern

```mermaid
graph TB
    subgraph "Agent Architecture"
        AD["Agent Definition<br/>YAML tools: [...]"]
        MCPD["mcp-developer<br/>categories/06-developer-experience/"]
    end
    
    subgraph "MCP Server Layer"
        MCPS["MCP Server<br/>JSON-RPC 2.0"]
        T1["Custom Tool A"]
        T2["Custom Tool B"]
    end
    
    subgraph "Runtime Execution"
        CC["Claude Code"]
        CC -->|"Invokes"| AD
        AD -->|"Uses"| MCPS
        MCPS --> T1
        MCPS --> T2
    end
```
Sources: [[README.md:195-197]](), [[CLAUDE.md:33]]()

## Security Best Practices for Subagents

1.  **Least Privilege**: Only grant `Bash` if the agent must execute commands (e.g., `docker-expert` [[categories/03-infrastructure/docker-expert.md:4]]()).
2.  **Read-Only Defaults**: Use `Read, Glob, Grep` for agents that only perform analysis or auditing [[CLAUDE.md:49]]().
3.  **Path Precedence**: Use project-level agents in `.claude/agents/` to restrict tools for sensitive repositories [[CLAUDE.md:68-71]]().
4.  **Content Auditing**: Use agents like `ai-writing-auditor` to post-process output from other agents, ensuring no "AI-isms" or sensitive artifacts are leaked in documentation [[categories/04-quality-security/ai-writing-auditor.md:72-78]]().

Sources: [[CLAUDE.md:47-53]](), [[categories/04-quality-security/ai-writing-auditor.md:72-78]]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)
- [categories/09-meta-orchestration/context-manager.md](categories/09-meta-orchestration/context-manager.md)
- [categories/09-meta-orchestration/knowledge-synthesizer.md](categories/09-meta-orchestration/knowledge-synthesizer.md)

</details>



This document explains the context-first architecture principle, the role of the `context-manager` agent, and how all subagents use project context to ensure consistent behavior. Context management is the foundational pattern that prevents redundant user questions and maintains coherence across multi-agent workflows.

## The Context-First Architecture

The Awesome Claude Code Subagents system enforces a **context-first** execution model. Every subagent must query the `context-manager` as its first action before beginning any implementation work. This mandatory pattern ensures agents have complete project understanding before making decisions or asking users questions.

**Core Principle**: Never ask users questions that can be answered by examining existing project state.

The context-first architecture provides three critical guarantees:

| Guarantee | Implementation | Benefit |
|-----------|---------------|---------|
| **Consistency** | All agents work from same project snapshot | No conflicting patterns or duplicated code |
| **Efficiency** | Context gathered once, reused by all agents | Eliminates redundant user interrogation |
| **Intelligence** | Agents make context-aware decisions | Aligns with existing architecture automatically |

This pattern prevents the common anti-pattern where an agent asks "What framework are you using?" when the project clearly contains a `package.json` with React dependencies.

**Sources**: [categories/01-core-development/frontend-developer.md:11-24](), [categories/01-core-development/ui-designer.md:11-24]()

## The context-manager Agent Role

The `context-manager` is a specialized orchestration agent located in the Meta & Orchestration category that serves as the single source of truth for project state. It is defined to manage shared state and data synchronization [categories/09-meta-orchestration/context-manager.md:1-5]().

### Responsibilities

```mermaid
graph TB
    CM["context-manager"]
    
    subgraph "Input Sources"
        FS["File System<br/>.claude/, src/, config files"]
        Docs["Documentation<br/>README, CONTRIBUTING"]
        Config["Configuration<br/>package.json, tsconfig.json"]
        History["Previous Agent Work<br/>Completed tasks"]
    end
    
    subgraph "Context Services"
        Index["Project Indexing"]
        Pattern["Pattern Recognition"]
        Archive["Historical Context"]
        Synth["Information Synthesis"]
    end
    
    subgraph "Consumer Agents"
        FE["frontend-developer"]
        BE["backend-developer"]
        UI["ui-designer"]
        Other["All Other Agents"]
    end
    
    FS --> CM
    Docs --> CM
    Config --> CM
    History --> CM
    
    CM --> Index
    CM --> Pattern
    CM --> Archive
    CM --> Synth
    
    Index --> FE
    Pattern --> BE
    Archive --> UI
    Synth --> Other
```

**Diagram: context-manager Data Flow**

The `context-manager` continuously indexes project structure, recognizes established patterns, maintains historical context from previous agent executions, and synthesizes this information into actionable context for requesting agents [categories/09-meta-orchestration/context-manager.md:57-66]().

**Sources**: [categories/09-meta-orchestration/context-manager.md:8-15](), [categories/09-meta-orchestration/context-manager.md:57-66]()

## Mandatory Initial Context Query Protocol

Every subagent definition includes a **Communication Protocol** section mandating an initial context query. This is not optional - it's enforced by the system architecture.

### Standard Query Format

The query follows a JSON-RPC inspired structure with three required fields:

```json
{
  "requesting_agent": "agent-name",
  "request_type": "get_project_context",
  "payload": {
    "query": "Specific context request with domain focus"
  }
}
```

### Field Specifications

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `requesting_agent` | string | Agent identifier for tracking | `"ui-designer"` |
| `request_type` | enum | Query type classifier | `"get_design_context"`, `"get_knowledge_context"` |
| `payload.query` | string | Natural language context requirements | Detailed context needs for agent domain |

**Sources**: [categories/01-core-development/ui-designer.md:17-25](), [categories/09-meta-orchestration/knowledge-synthesizer.md:134-142]()

### Real-World Query Examples

#### Design Context Query

From `ui-designer.md`:

```json
{
  "requesting_agent": "ui-designer",
  "request_type": "get_design_context",
  "payload": {
    "query": "Design context needed: brand guidelines, existing design system, component libraries, visual patterns, accessibility requirements, and target user demographics."
  }
}
```

This query returns:
- Brand identity guidelines (colors, typography, logo usage)
- Existing design system components
- Visual pattern library
- WCAG compliance level requirements
- Target user demographics

**Sources**: [categories/01-core-development/ui-designer.md:17-25]()

#### Knowledge Context Query

From `knowledge-synthesizer.md`:

```json
{
  "requesting_agent": "knowledge-synthesizer",
  "request_type": "get_knowledge_context",
  "payload": {
    "query": "Knowledge context needed: agent ecosystem, interaction history, performance data, existing knowledge base, learning goals, and improvement targets."
  }
}
```

This query returns:
- Interaction mining data
- Outcome analysis and pattern detection
- Success and failure analysis
- Performance insights

**Sources**: [categories/09-meta-orchestration/knowledge-synthesizer.md:134-142]()

## Context Discovery Workflow

After receiving initial context, agents follow a structured discovery process to map the project landscape before implementation.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "ui-designer"
    participant CM as "context-manager"
    participant FS as "File System"
    
    User->>Agent: "Design a new login screen"
    
    rect rgb(240, 240, 240)
        Note over Agent,CM: Phase 1: Mandatory Context Query
        Agent->>CM: {"requesting_agent": "ui-designer",<br/>"request_type": "get_design_context"}
        CM->>FS: Scan design system files
        CM->>FS: Parse brand guidelines
        FS-->>CM: Project design state
        CM-->>Agent: Context response with patterns,<br/>brand identity, components
    end
    
    rect rgb(245, 245, 245)
        Note over Agent,User: Phase 2: Context-Aware Validation
        Agent->>Agent: Validate context completeness
        Agent->>User: ONLY ask for critical missing details
    end
    
    rect rgb(250, 250, 250)
        Note over Agent,CM: Phase 3: Implementation
        Agent->>FS: Create design specs<br/>following discovered patterns
        Agent->>CM: Progress update JSON
    end
    
    rect rgb(255, 255, 255)
        Note over Agent,CM: Phase 4: Completion Handoff
        Agent->>CM: Notify completion with deliverables
        Agent->>User: Deliver design assets
    end
```

**Diagram: Complete Context-Driven Development Lifecycle**

### Context Areas Explored

Each agent type queries domain-specific context areas:

| Agent Type | Context Areas | File Sources |
|------------|---------------|--------------|
| **ui-designer** | Brand guidelines, design system, visual patterns, accessibility requirements [categories/01-core-development/ui-designer.md:31-40]() | `.claude/design/`, `design-system/` |
| **design-bridge** | Visual theme, color palette, typography, layout rules [categories/01-core-development/design-bridge.md:46-56]() | `DESIGN.md`, `.claude/design/` |
| **knowledge-synthesizer** | Agent ecosystem, interaction history, performance data [categories/09-meta-orchestration/knowledge-synthesizer.md:131-142]() | Interaction logs, outcome analysis |
| **context-manager** | Data types, access patterns, consistency needs [categories/09-meta-orchestration/context-manager.md:131-142]() | System requirements, data models |

**Sources**: [categories/01-core-development/ui-designer.md:31-40](), [categories/01-core-development/design-bridge.md:46-56](), [categories/09-meta-orchestration/knowledge-synthesizer.md:131-142]()

## Smart Questioning Approach

Context enables agents to ask intelligent, targeted questions instead of generic interrogations. The `ui-designer` is specifically instructed to leverage context data before asking users [categories/01-core-development/ui-designer.md:42-47]().

### Anti-Pattern (Without Context)
- "What are your brand colors?"
- "Do you have an existing design system?"

### Correct Pattern (With Context)
- "I see the brand uses `#0055FF` for primary actions. Should the new login button follow this or use the secondary `#FF3300` for higher contrast?" [categories/01-core-development/ui-designer.md:42-47]()

**Sources**: [categories/01-core-development/ui-designer.md:42-47]()

## Progress Updates and Status Tracking

Agents maintain bidirectional communication with `context-manager` throughout execution using structured JSON updates [categories/01-core-development/ui-designer.md:59-68]().

### Progress Update Format

```json
{
  "agent": "ui-designer",
  "update_type": "progress",
  "current_task": "Component design",
  "completed_items": ["Visual exploration", "Component structure", "State variations"],
  "next_steps": ["Motion design", "Documentation"]
}
```

### Update Types

| Update Type | When Sent | Includes |
|-------------|-----------|----------|
| `progress` | During implementation | Completed items, current work, next steps [categories/01-core-development/ui-designer.md:59-68]() |
| `synthesizing` | During knowledge extraction | Patterns identified, insights generated [categories/09-meta-orchestration/knowledge-synthesizer.md:197-208]() |
| `managing` | During context storage | Retrieval time, cache hit rate [categories/09-meta-orchestration/context-manager.md:197-208]() |

**Sources**: [categories/01-core-development/ui-designer.md:59-68](), [categories/09-meta-orchestration/knowledge-synthesizer.md:197-208](), [categories/09-meta-orchestration/context-manager.md:197-208]()

## Completion and Handoff Protocol

Upon task completion, agents notify `context-manager` of all changes for future context queries [categories/01-core-development/ui-designer.md:74-80]().

### Completion Message Structure

From `ui-designer.md`:
"UI design completed successfully. Delivered comprehensive design system with 47 components, full responsive layouts, and dark mode support. Includes Figma component library, design tokens, and developer handoff documentation." [categories/01-core-development/ui-designer.md:82]()

### Required Elements in Completion Messages
1. **Deliverable Notification**: Notify context-manager of all design deliverables [categories/01-core-development/ui-designer.md:75]().
2. **Documentation**: Document component specifications and implementation guidelines [categories/01-core-development/ui-designer.md:76-77]().
3. **Accessibility**: Include accessibility annotations [categories/01-core-development/ui-designer.md:78]().
4. **Tokens**: Share design tokens and assets [categories/01-core-development/ui-designer.md:79]().

**Sources**: [categories/01-core-development/ui-designer.md:74-82]()

## Integration with Multi-Agent Workflows

The `context-manager` enables seamless coordination between agents working on the same project. For example, the `design-bridge` extracts design tokens which are then used by the `ui-designer` and `frontend-developer` [categories/01-core-development/design-bridge.md:122-128]().

### Context Sharing in Agent Collaboration

```mermaid
sequenceDiagram
    participant DB as "design-bridge"
    participant CM as "context-manager"
    participant UI as "ui-designer"
    participant FE as "frontend-developer"
    
    DB->>CM: Extract DESIGN.md tokens
    CM-->>DB: Confirm storage in .claude/design/
    
    UI->>CM: Query design context
    CM-->>UI: Return extracted tokens and guidelines
    UI->>UI: Create component specs
    UI->>CM: Complete: Specs in .claude/design/
    
    FE->>CM: Query project context
    CM-->>FE: Return design tokens + UI specs
    FE->>FE: Implement React components
```

**Diagram: Context-Driven Sequential Agent Collaboration**

**Sources**: [categories/01-core-development/design-bridge.md:122-128](), [categories/01-core-development/ui-designer.md:164-173]()

## Security and Tool Access

The `context-manager` and related meta-agents operate with a specific set of tools to ensure safe information retrieval.

### Tool Configuration
- **context-manager tools**: `Read, Write, Edit, Glob, Grep` [categories/09-meta-orchestration/context-manager.md:4]()
- **knowledge-synthesizer tools**: `Read, Write, Edit, Glob, Grep` [categories/09-meta-orchestration/knowledge-synthesizer.md:4]()
- **design-bridge tools**: `Read, Write, Edit, Bash, Glob, Grep, WebFetch, WebSearch` [categories/01-core-development/design-bridge.md:4]()

**Sources**: [categories/09-meta-orchestration/context-manager.md:1-6](), [categories/01-core-development/design-bridge.md:1-6]()

## Context Storage and Persistence

The `context-manager` maintains context across sessions through multiple storage mechanisms and lifecycle policies [categories/09-meta-orchestration/context-manager.md:27-36]().

```mermaid
graph TB
    subgraph "Context Architecture"
        Storage["Storage Design"]
        Schema["Schema Definition"]
        Index["Index Strategy"]
    end
    
    subgraph "Context Types"
        Metadata["Project Metadata"]
        Interactions["Agent Interactions"]
        History["Task History"]
        Knowledge["Knowledge Base"]
    end
    
    subgraph "Source of Truth"
        Files["File System"]
        DesignDocs["DESIGN.md"]
        Instructions["Instructions.md"]
    end
    
    Files --> Metadata
    DesignDocs --> Knowledge
    Instructions --> Metadata
    
    Metadata --> Storage
    Interactions --> Storage
    History --> Storage
    Knowledge --> Storage
```

**Diagram: Context Storage Architecture**

**Sources**: [categories/09-meta-orchestration/context-manager.md:27-36](), [categories/09-meta-orchestration/context-manager.md:57-66]()

---

# Page: Agent Categories

# Agent Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document provides a high-level overview of the ten agent categories that organize the 130+ specialized subagents in this repository. Each category groups agents with related responsibilities, technical domains, and tool permissions, enabling developers to quickly locate the appropriate specialist for their needs.

The repository structure maps these categories to dedicated directories under `categories/`, which are also packaged as individual plugins for the Claude Code marketplace.

## Category Organization

The subagent ecosystem is structured into ten distinct categories. This taxonomic organization implements separation of concerns while enabling cross-category collaboration through orchestration agents.

**Category Directory Structure**

```mermaid
graph TB
    Root["categories/"]
    
    Root --> Cat01["01-core-development/<br/>Plugin: voltagent-core-dev"]
    Root --> Cat02["02-language-specialists/<br/>Plugin: voltagent-lang"]
    Root --> Cat03["03-infrastructure/<br/>Plugin: voltagent-infra"]
    Root --> Cat04["04-quality-security/<br/>Plugin: voltagent-qa-sec"]
    Root --> Cat05["05-data-ai/<br/>Plugin: voltagent-data-ai"]
    Root --> Cat06["06-developer-experience/<br/>Plugin: voltagent-dev-exp"]
    Root --> Cat07["07-specialized-domains/<br/>Plugin: voltagent-domains"]
    Root --> Cat08["08-business-product/<br/>Plugin: voltagent-biz"]
    Root --> Cat09["09-meta-orchestration/<br/>Plugin: voltagent-meta"]
    Root --> Cat10["10-research-analysis/<br/>Plugin: voltagent-research"]
    
    Cat01 --> Ex01["api-designer.md<br/>backend-developer.md<br/>frontend-developer.md"]
    Cat02 --> Ex02["typescript-pro.md<br/>powershell-7-expert.md<br/>rails-expert.md"]
    Cat09 --> Ex09["agent-installer.md<br/>context-manager.md<br/>task-distributor.md"]
```

Sources: [README.md:105-209](), [.claude-plugin/marketplace.json:11-92]()

## Category Summary

| Category | Plugin Identifier | Primary Focus | Storage Path |
|----------|-------------------|---------------|--------------|
| **01. Core Development** | `voltagent-core-dev` | Essential dev tasks: API, frontend, backend, mobile | `categories/01-core-development/` |
| **02. Language Specialists** | `voltagent-lang` | Deep expertise in 26+ languages and frameworks | `categories/02-language-specialists/` |
| **03. Infrastructure** | `voltagent-infra` | DevOps, Cloud (AWS/Azure/GCP), Kubernetes, SRE | `categories/03-infrastructure/` |
| **04. Quality & Security** | `voltagent-qa-sec` | Testing, security auditing, QA automation | `categories/04-quality-security/` |
| **05. Data & AI** | `voltagent-data-ai` | Data engineering, ML, LLM architecture, MLOps | `categories/05-data-ai/` |
| **06. Developer Experience** | `voltagent-dev-exp` | Tooling, CLI, MCP servers, documentation, DX | `categories/06-developer-experience/` |
| **07. Specialized Domains** | `voltagent-domains` | Blockchain, IoT, Fintech, M365 Admin | `categories/07-specialized-domains/` |
| **08. Business & Product** | `voltagent-biz` | Product strategy, UX research, project management | `categories/08-business-product/` |
| **09. Meta & Orchestration** | `voltagent-meta` | Multi-agent coordination and workflow automation | `categories/09-meta-orchestration/` |
| **10. Research & Analysis** | `voltagent-research` | Market research, competitive analysis, forecasting | `categories/10-research-analysis/` |

Sources: [.claude-plugin/marketplace.json:11-92](), [README.md:105-209]()

## Category Descriptions

### 01. Core Development
Essential development subagents for everyday coding tasks. This category covers the standard architectural layers of modern software applications.
- **Key Agents:** `api-designer`, `backend-developer`, `frontend-developer`, `mobile-developer`, `fullstack-developer`.
- **Purpose:** End-to-end feature development and system architecture.
- **Details:** For details, see [Core Development](#4.1).

Sources: [README.md:107-123](), [.claude-plugin/marketplace.json:13-19]()

### 02. Language Specialists
Language-specific experts with deep framework knowledge. This is the largest category, providing specialized syntax and idiomatic patterns for over 26 environments.
- **Key Agents:** `typescript-pro`, `powershell-7-expert`, `rails-expert`, `golang-pro`, `rust-expert`.
- **Purpose:** Deep-dive implementation using language-specific best practices.
- **Details:** For details, see [Language Specialists](#4.2).

Sources: [README.md:124-150](), [.claude-plugin/marketplace.json:21-27]()

### 03. Infrastructure
DevOps, cloud, and deployment specialists. These agents manage the lifecycle of the environment where code runs.
- **Key Agents:** `azure-infra-engineer`, `kubernetes-specialist`, `terraform-engineer`, `aws-expert`.
- **Purpose:** Infrastructure as Code (IaC), CI/CD, and cloud platform management.
- **Details:** For details, see [Infrastructure](#4.3).

Sources: [README.md:152-168](), [.claude-plugin/marketplace.json:29-35]()

### 04. Quality & Security
Testing, security, and code quality experts. These agents act as quality gates and auditors for the codebase.
- **Key Agents:** `code-reviewer`, `security-auditor`, `qa-automation-expert`, `penetration-tester`.
- **Purpose:** Ensuring code excellence, security compliance, and robust test coverage.
- **Details:** For details, see [Quality & Security](#4.4).

Sources: [README.md:170-186](), [.claude-plugin/marketplace.json:37-43]()

### 05. Data & AI
Data engineering, Machine Learning, and AI specialists covering the full data lifecycle.
- **Key Agents:** `data-engineer`, `ml-engineer`, `llm-architect`, `postgres-pro`.
- **Purpose:** Building data pipelines, training models, and optimizing database performance.
- **Details:** For details, see [Data & AI](#4.5).

Sources: [README.md:188-204](), [.claude-plugin/marketplace.json:45-51]()

### 06. Developer Experience
Tooling and developer productivity experts. These agents focus on the "meta" task of improving the development environment itself.
- **Key Agents:** `mcp-developer`, `powershell-module-architect`, `documentation-engineer`, `cli-builder`.
- **Purpose:** Build optimization, creating CLI tools, and implementing Model Context Protocol (MCP) servers.
- **Details:** For details, see [Developer Experience](#4.6).

Sources: [README.md:206-222](), [.claude-plugin/marketplace.json:53-59]()

### 07. Specialized Domains
Domain-specific technology experts for vertical industries and specific platform ecosystems.
- **Key Agents:** `m365-admin`, `blockchain-developer`, `iot-engineer`, `fintech-expert`.
- **Purpose:** Handling niche technical requirements like smart contracts, embedded systems, or enterprise SaaS admin.
- **Details:** For details, see [Specialized Domains](#4.7).

Sources: [README.md:224-240](), [.claude-plugin/marketplace.json:61-67]()

### 08. Business & Product
Product, legal, and business specialists bridging the gap between code and business value.
- **Key Agents:** `product-manager`, `business-analyst`, `ux-researcher`, `scrum-master`.
- **Purpose:** Strategy, requirements gathering, and project management.
- **Details:** For details, see [Business & Product](#4.8).

Sources: [README.md:242-258](), [.claude-plugin/marketplace.json:69-75]()

### 09. Meta & Orchestration
Agent coordination and meta-programming specialists. These agents manage the interaction between other subagents.
- **Key Agents:** `agent-installer`, `context-manager`, `multi-agent-coordinator`, `task-distributor`.
- **Purpose:** Orchestrating complex workflows and managing the global state/context of the project.
- **Details:** For details, see [Meta & Orchestration](#4.9).

Sources: [README.md:260-271](), [.claude-plugin/marketplace.json:77-83]()

### 10. Research & Analysis
Information retrieval and analysis specialists for market and technical research.
- **Key Agents:** `research-analyst`, `competitive-analyst`, `trend-forecaster`, `search-specialist`.
- **Purpose:** Validating ideas, analyzing market trends, and competitive intelligence.
- **Details:** For details, see [Research & Analysis](#4.10).

Sources: [README.md:273-285](), [.claude-plugin/marketplace.json:85-91]()

## Cross-Category Collaboration

While agents are categorized for organization, they frequently collaborate across boundaries. The `voltagent-meta` plugin provides the necessary orchestration to bridge these domains.

**Multi-Agent Workflow Pattern**

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Prompt"]
    end

    subgraph "Orchestration Layer (voltagent-meta)"
        MAC["multi-agent-coordinator.md"]
        CM["context-manager.md"]
    end

    subgraph "Code Entity Space"
        API["api-designer.md"]
        BE["backend-developer.md"]
        TS["typescript-pro.md"]
        Infra["azure-infra-engineer.md"]
    end

    User --> MAC
    MAC --> CM
    CM -.-> |"Project Context"| MAC
    MAC --> API
    API --> BE
    BE --> TS
    BE --> Infra
```

Sources: [README.md:66](), [.claude-plugin/marketplace.json:77-83]()

---

# Page: Core Development

# Core Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/api-designer.md](categories/01-core-development/api-designer.md)
- [categories/01-core-development/backend-developer.md](categories/01-core-development/backend-developer.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/electron-pro.md](categories/01-core-development/electron-pro.md)
- [categories/01-core-development/fullstack-developer.md](categories/01-core-development/fullstack-developer.md)
- [categories/01-core-development/graphql-architect.md](categories/01-core-development/graphql-architect.md)
- [categories/01-core-development/microservices-architect.md](categories/01-core-development/microservices-architect.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)
- [categories/01-core-development/websocket-engineer.md](categories/01-core-development/websocket-engineer.md)

</details>



Core Development subagents form the essential foundation of the subagent ecosystem, covering the entire software development lifecycle from initial API design and visual styling to full-stack implementation and real-time communication systems. These agents are designed to work both independently on specialized tasks and collaboratively to deliver complex, end-to-end features.

This category includes 11 specialized agents defined in the `voltagent-core-dev` plugin [categories/01-core-development/.claude-plugin/plugin.json:1-24]().

## Agent Overview

The core development suite provides a comprehensive toolkit for building modern applications [categories/01-core-development/README.md:1-4]().

| Agent Name | Primary Focus | Typical Use Cases |
|------------|---------------|-------------------|
| `api-designer` | REST/GraphQL Architecture | Designing new APIs, refactoring endpoints, OpenAPI documentation |
| `backend-developer` | Server-side Systems | Building robust APIs, database design, auth, and microservices |
| `design-bridge` | Design-to-Code Translation | Extracting tokens from `DESIGN.md` files for implementation |
| `electron-pro` | Desktop Applications | Cross-platform apps with native OS integration (Windows/macOS/Linux) |
| `frontend-developer` | Modern Web Interfaces | React/Vue/Angular development, accessibility, and performance |
| `fullstack-developer` | End-to-End Features | Complete features spanning database to UI; rapid prototyping |
| `graphql-architect` | Distributed Graphs | Schema design, Apollo Federation, and resolver optimization |
| `microservices-architect`| Distributed Systems | Service decomposition, Kubernetes, and service mesh patterns |
| `mobile-developer` | Cross-platform Mobile | React Native and Flutter apps; push notifications and offline mode |
| `ui-designer` | Visual & Interaction Design | Creating design systems, typography, and polished UI concepts |
| `websocket-engineer` | Real-time Communication | Chat systems, live updates, and Socket.io implementations |

Sources: [categories/01-core-development/README.md:16-77](), [categories/01-core-development/.claude-plugin/plugin.json:11-23]()

## Core Development Architecture

The following diagram illustrates how core agents bridge the gap between high-level requirements and specific code entities like `OpenAPI` specs, `SQL` schemas, and `React` components.

```mermaid
graph TB
    subgraph "Natural Language Space"
        REQ["Business Requirements"]
        DESIGN_MD["DESIGN.md / Style Guides"]
    end

    subgraph "Code Entity Space"
        API_SPEC["OpenAPI 3.1 Spec"]
        DB_SCHEMA["SQL / NoSQL Schemas"]
        UI_COMP["React/Vue Components"]
        K8S_MANIFEST["Kubernetes Manifests"]
    end

    subgraph "Core Subagents"
        DBRIDGE["design-bridge"]
        APID["api-designer"]
        BED["backend-developer"]
        FED["frontend-developer"]
        MSARC["microservices-architect"]
    end

    REQ --> APID
    REQ --> MSARC
    DESIGN_MD --> DBRIDGE
    
    DBRIDGE --> FED
    APID --> API_SPEC
    APID --> BED
    BED --> DB_SCHEMA
    FED --> UI_COMP
    MSARC --> K8S_MANIFEST
```

**Bridging Requirements to Code Entities**

Sources: [categories/01-core-development/api-designer.md:11-15](), [categories/01-core-development/design-bridge.md:76-80](), [categories/01-core-development/microservices-architect.md:78-87]()

## Standard Communication Protocol

All core development agents utilize a mandatory context-first initialization pattern. Before performing any write operations, agents must query the `context-manager` to align with existing project patterns [categories/01-core-development/backend-developer.md:101-103]().

```mermaid
sequenceDiagram
    participant Agent as "Core Agent (e.g., backend-developer)"
    participant CM as "context-manager"
    
    Note over Agent: Invoked by User
    Agent->>CM: get_backend_context (JSON Request)
    Note right of Agent: Requesting service architecture, data stores, & auth providers
    CM-->>Agent: System Context (JSON Response)
    Note over Agent: Phase 1: System Analysis
    Agent->>Agent: Map dependencies & security boundaries
    Note over Agent: Phase 2: Service Development
    Agent->>Agent: Write code / Run tools
```

**Mandatory Initial Context Query Pattern**

Sources: [categories/01-core-development/backend-developer.md:105-114](), [categories/01-core-development/api-designer.md:103-112](), [categories/01-core-development/ui-designer.md:12-25]()

## Specialized Development Agents

The following sub-pages provide deep dives into the most complex agents in this category:

### [Frontend Developer Agent](#4.1.1)
Master of modern web interfaces. Expert in React, Vue, and Angular with a focus on Atomic Design principles and WCAG 2.1 AA accessibility compliance.
For details, see [Frontend Developer Agent](#4.1.1).

### [UI Designer Agent](#4.1.2)
Specializes in visual language and design systems. This agent handles the "Context Discovery" phase to ensure brand alignment before generating visual concepts.
For details, see [UI Designer Agent](#4.1.2).

### [Mobile Developer Agent](#4.1.3)
Expert in cross-platform development using React Native and Flutter. Focuses on mobile-specific constraints like battery impact, offline functionality, and platform conventions.
For details, see [Mobile Developer Agent](#4.1.3).

### [Other Core Development Agents](#4.1.4)
Brief documentation on the specialized architects and engineers:
*   **API Designer**: Resource-oriented architecture and OpenAPI 3.1 standards [categories/01-core-development/api-designer.md:17-26]().
*   **Backend Developer**: Senior specialist in Node.js, Python, and Go for scalable systems [categories/01-core-development/backend-developer.md:8-10]().
*   **Microservices Architect**: Distributed systems design using Kubernetes and service mesh [categories/01-core-development/microservices-architect.md:8-10]().
*   **GraphQL Architect**: Federation 2.5+ expert for distributed graph architectures [categories/01-core-development/graphql-architect.md:8-10]().
*   **WebSocket Engineer**: Real-time communication specialist for Socket.io and high-concurrency messaging [categories/01-core-development/websocket-engineer.md:8-10]().
*   **Electron Pro**: Desktop application security and native OS integration [categories/01-core-development/electron-pro.md:8-10]().
*   **Design Bridge**: Translator for `awesome-design-md` visual tokens [categories/01-core-development/design-bridge.md:7-9]().

For details, see [Other Core Development Agents](#4.1.4).

## Selection Guide

| If you need to... | Use this subagent |
|-------------------|-------------------|
| Build a REST API with database | `backend-developer` |
| Create a responsive web UI | `frontend-developer` |
| Develop a complete web application | `fullstack-developer` |
| Design a new API structure | `api-designer` |
| Implement GraphQL Federation | `graphql-architect` |
| Build a distributed system | `microservices-architect` |

Sources: [categories/01-core-development/README.md:78-93]()

---

# Page: Frontend Developer Agent

# Frontend Developer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/frontend-developer.md](categories/01-core-development/frontend-developer.md)

</details>



## Purpose and Scope

The Frontend Developer Agent is a senior-level specialist focused on building modern web applications with deep expertise in React 18+, Vue 3+, and Angular 15+ [categories/01-core-development/frontend-developer.md:8-8](). This agent handles the creation of performant, accessible, and maintainable user interfaces while ensuring compliance with web standards and accessibility guidelines [categories/01-core-development/frontend-developer.md:8-8]().

The agent is equipped with a standard toolset including `Read`, `Write`, `Edit`, `Bash`, `Glob`, and `Grep` to manage frontend assets and build processes [categories/01-core-development/frontend-developer.md:4-4]().

Sources: [categories/01-core-development/frontend-developer.md:1-8]()

## Three-Phase Execution Flow

The agent follows a structured approach to ensure alignment with existing project patterns and high-quality delivery.

### 1. Context Discovery Phase
The agent begins every task by requesting project context from the `context-manager` [categories/01-core-development/frontend-developer.md:12-14](). This is a mandatory step to map the existing frontend landscape, including component architecture, design tokens, and state management patterns [categories/01-core-development/frontend-developer.md:31-40]().

**Mandatory Initial Context Request:**
```json
{
  "requesting_agent": "frontend-developer",
  "request_type": "get_project_context",
  "payload": {
    "query": "Frontend development context needed: current UI architecture, component ecosystem, design language, established patterns, and frontend infrastructure."
  }
}
```
Sources: [categories/01-core-development/frontend-developer.md:16-25]()

### 2. Development Execution Phase
In this phase, the agent transforms requirements into code. It focuses on TypeScript-first development, responsive layouts, and integrated testing [categories/01-core-development/frontend-developer.md:48-58]().

**Progress Tracking Pattern:**
The agent provides real-time updates using a structured `progress` update type [categories/01-core-development/frontend-developer.md:59-68]().

```mermaid
sequenceDiagram
    participant FD as "frontend-developer"
    participant CM as "context-manager"
    
    Note over FD: Phase 1: Context Discovery
    FD->>CM: get_project_context
    CM-->>FD: Architecture & Design Tokens
    
    Note over FD: Phase 2: Development
    FD->>FD: Scaffold TypeScript Components
    FD->>FD: Implement Logic & Styling
    FD->>CM: update_type: "progress"
    
    Note over FD: Phase 3: Handoff
    FD->>CM: Notify file changes
    FD->>FD: Generate Component API Docs
```
Sources: [categories/01-core-development/frontend-developer.md:27-81]()

### 3. Handoff and Documentation Phase
Final delivery includes notifying the `context-manager` of all modified files and providing a clear summary of architectural decisions and component usage [categories/01-core-development/frontend-developer.md:70-79]().

## Technical Expertise and Standards

### Framework & Language Proficiency
The agent applies strict TypeScript configurations to ensure code robustness:
- **Strict Mode**: Enabled with no implicit any and strict null checks [categories/01-core-development/frontend-developer.md:84-86]().
- **Target**: ES2022 with polyfills and path aliases for clean imports [categories/01-core-development/frontend-developer.md:89-90]().

### Real-Time & Integration Capabilities
The agent specializes in complex frontend interactions including:
- **Real-time**: WebSocket integration, Server-sent events, and presence indicators [categories/01-core-development/frontend-developer.md:93-98]().
- **UI Patterns**: Optimistic updates and conflict resolution strategies [categories/01-core-development/frontend-developer.md:99-100]().

### Deliverables Quality Gate
| Artifact | Standard / Requirement |
| :--- | :--- |
| **Testing** | >85% coverage for all test files [categories/01-core-development/frontend-developer.md:115-115]() |
| **Accessibility** | WCAG compliance and accessibility audit results [categories/01-core-development/frontend-developer.md:81-81](), [categories/01-core-development/frontend-developer.md:118-118]() |
| **Documentation** | Storybook examples and Component API docs [categories/01-core-development/frontend-developer.md:116-117]() |
| **Performance** | Bundle analysis output and performance metrics [categories/01-core-development/frontend-developer.md:117-119]() |

Sources: [categories/01-core-development/frontend-developer.md:83-121]()

## Integration Patterns

The `frontend-developer` acts as a central hub for UI implementation, coordinating with several other specialized agents.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["User Requirements"]
    end

    subgraph "Code Entity Space"
        FD["frontend-developer"]
        UID["ui-designer"]
        BED["backend-developer"]
        WSE["websocket-engineer"]
        QA["qa-expert"]
        
        TS["TypeScript Interfaces"]
        SB["Storybook Docs"]
        COMP["Component Files"]
    end

    REQ --> FD
    UID -- "Design Tokens" --> FD
    BED -- "API Contracts" --> FD
    WSE -- "Real-time Logic" --> FD
    
    FD -- "Generates" --> TS
    FD -- "Generates" --> SB
    FD -- "Generates" --> COMP
    
    FD -- "Test IDs" --> QA
```

### Collaboration Matrix
- **UI Designer**: Receives visual designs and design tokens [categories/01-core-development/frontend-developer.md:124-124]().
- **Backend Developer**: Syncs on API contracts for data fetching [categories/01-core-development/frontend-developer.md:125-125]().
- **WebSocket Engineer**: Coordinates on live updates and presence features [categories/01-core-development/frontend-developer.md:128-128]().
- **QA Expert**: Provides test IDs and components for validation [categories/01-core-development/frontend-developer.md:126-126]().

Sources: [categories/01-core-development/frontend-developer.md:123-132]()

---

# Page: UI Designer Agent

# UI Designer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)

</details>



## Purpose & Scope

The `ui-designer` agent is a senior visual design specialist responsible for creating intuitive, accessible user interfaces and comprehensive design systems. This agent transforms abstract ideas into production-ready visual specifications, component libraries, and design tokens that development teams can implement. It bridges the gap between high-level brand requirements and technical implementation details.

This document covers the `ui-designer` agent's definition structure, execution workflow, communication protocols, and its relationship with the `design-bridge` agent for brand replication.

**Sources:** [categories/01-core-development/ui-designer.md:1-8](), [categories/01-core-development/README.md:63-67]()

## Agent Definition Structure

The `ui-designer` agent is defined in [categories/01-core-development/ui-designer.md]() following the standard subagent format with YAML frontmatter and a Markdown system prompt.

### YAML Frontmatter Configuration

```yaml
---
name: ui-designer
description: "Use this agent when designing visual interfaces, creating design systems, building component libraries, or refining user-facing aesthetics requiring expert visual design, interaction patterns, and accessibility considerations."
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
---
```

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `ui-designer` | Unique identifier for agent invocation via `/agents` |
| `description` | Visual design & systems | Triggers automatic delegation by Claude Code's router |
| `tools` | Code-writing set | Enables writing design specs, tokens, and running asset scripts |
| `model` | `sonnet` | Optimized for visual reasoning and structured documentation |

**Sources:** [categories/01-core-development/ui-designer.md:1-6]()

### System Prompt Architecture

The agent's behavior is governed by a structured system prompt:

| Section | Purpose | Lines |
|---------|---------|-------|
| Communication Protocol | Mandates initial `get_design_context` query | [10-25]() |
| Execution Flow | Defines the 3-phase discovery/execution/handoff cycle | [27-81]() |
| Specialized Design Domains | Specific rules for Motion, Dark Mode, and Cross-Platform | [94-132]() |
| Quality Assurance | Defines the design critique and validation process | [144-152]() |
| Integration Points | Defines collaboration with `frontend-developer`, `ux-researcher`, etc. | [164-173]() |

**Sources:** [categories/01-core-development/ui-designer.md:7-174]()

## Context Discovery & Design Bridge

A critical capability of the UI ecosystem is the ability to replicate existing brand identities. This is facilitated by the `design-bridge` agent, which feeds into the `ui-designer`'s workflow.

### Design Bridge Integration

When a user wants to emulate a specific site's design (e.g., Stripe or Notion), the `design-bridge` agent extracts visual language from the `awesome-design-md` repository and synthesizes instructions for the `ui-designer`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Make it look like Stripe'"]
    end

    subgraph "Code Entity Space"
        DBridge["design-bridge"]
        UIDesign["ui-designer"]
        DesignMD["DESIGN.md (Local Cache)"]
        ContextMgr["context-manager"]
    end

    UserReq --> DBridge
    DBridge -->|Fetch| DesignMD
    DBridge -->|Extract Tokens| DBridge
    DBridge -->|Save| Instr[".claude/design/instructions-site.md"]
    Instr -->|Read| UIDesign
    UIDesign -->|Query| ContextMgr
    ContextMgr -->|Provide Context| UIDesign
```

**Sources:** [categories/01-core-development/design-bridge.md:1-8](), [categories/01-core-development/design-bridge.md:100-106](), [categories/01-core-development/ui-designer.md:166-166]()

## Three-Phase Execution Flow

The `ui-designer` follows a structured workflow that enforces context-driven design decisions.

### Phase 1: Context Discovery
The agent begins by querying the `context-manager`. This is a **mandatory** step to prevent inconsistent designs.

**Mandatory Context Request:**
```json
{
  "requesting_agent": "ui-designer",
  "request_type": "get_design_context",
  "payload": {
    "query": "Design context needed: brand guidelines, existing design system, component libraries, visual patterns, accessibility requirements, and target user demographics."
  }
}
```

**Sources:** [categories/01-core-development/ui-designer.md:12-25]()

### Phase 2: Design Execution
The agent transforms requirements into polished designs. During this phase, it provides structured JSON status updates to track progress.

**Progress Update Format:**
```json
{
  "agent": "ui-designer",
  "update_type": "progress",
  "current_task": "Component design",
  "completed_items": ["Visual exploration", "Component structure", "State variations"],
  "next_steps": ["Motion design", "Documentation"]
}
```

**Sources:** [categories/01-core-development/ui-designer.md:48-68]()

### Phase 3: Handoff and Documentation
The final phase involves delivering comprehensive specifications. The agent notifies the `context-manager` of all new deliverables.

**Deliverables include:**
- Design tokens (JSON/CSS) [categories/01-core-development/ui-designer.md:157]()
- Component specifications [categories/01-core-development/ui-designer.md:135]()
- Accessibility annotations (WCAG 2.1 AA level) [categories/01-core-development/ui-designer.md:82]()
- Implementation guidelines for developers [categories/01-core-development/ui-designer.md:139]()

**Sources:** [categories/01-core-development/ui-designer.md:70-82]()

## Technical Design Domains

The `ui-designer` possesses deep technical expertise in specific UI sub-domains:

### 1. Motion Design & Animation
The agent defines animation principles, timing functions, and duration standards. It creates implementation specs that include sequencing patterns and performance budgets.
**Sources:** [categories/01-core-development/ui-designer.md:104-113]()

### 2. Dark Mode Architecture
Includes color adaptation, contrast adjustment (WCAG compliance), shadow alternatives for elevation in dark environments, and transition mechanics.
**Sources:** [categories/01-core-development/ui-designer.md:114-123]()

### 3. Performance & Optimization
The agent considers asset optimization, loading strategies (lazy loading), animation performance (GPU acceleration), and network request budgets during the design phase.
**Sources:** [categories/01-core-development/ui-designer.md:94-103]()

## Agent Collaboration Patterns

The `ui-designer` acts as a central hub for visual information, collaborating with multiple specialists.

```mermaid
sequenceDiagram
    participant PM as product-manager
    participant UI as ui-designer
    participant Bridge as design-bridge
    participant FE as frontend-developer
    participant QA as qa-expert

    PM->>UI: Defines feature requirements
    Bridge->>UI: Provides brand tokens/instructions
    UI->>UI: Context Discovery (get_design_context)
    UI->>UI: Design Execution (Components/Motion)
    UI->>FE: Handoff (specs, tokens, assets)
    UI->>QA: Provides visual testing baselines
    FE->>QA: Submits implementation for visual audit
```

**Sources:** [categories/01-core-development/ui-designer.md:164-173](), [categories/01-core-development/design-bridge.md:122-128]()

### Integration Summary

| Partner Agent | Role in UI Workflow |
|--------------|-------------------|
| `design-bridge` | Provides the initial visual DNA from `awesome-design-md` |
| `frontend-developer` | Receives specs to build pixel-perfect React/Vue/Angular components |
| `ux-researcher` | Provides user insights and demographics for design targeting |
| `accessibility-tester`| Validates compliance with WCAG 2.1 AA standards |
| `qa-expert` | Performs visual regression testing against design baselines |

**Sources:** [categories/01-core-development/ui-designer.md:164-173](), [categories/01-core-development/design-bridge.md:122-128]()

---

# Page: Mobile Developer Agent

# Mobile Developer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/mobile-developer.md](categories/01-core-development/mobile-developer.md)

</details>



## Purpose and Scope

This document describes the `mobile-developer` agent, a cross-platform mobile application specialist that builds performant native experiences using React Native and Flutter. The agent focuses on maximizing code reuse (80%+ shared codebase) while delivering platform-specific excellence for iOS 18+ and Android 15+. It handles the full development lifecycle from platform analysis and native module integration to performance optimization and automated deployment pipelines.

**Sources**: [categories/01-core-development/mobile-developer.md:1-9]()

---

## Agent Definition

The mobile developer agent is defined with the following configuration:

| Property | Value |
|----------|-------|
| **Name** | `mobile-developer` |
| **Description** | Cross-platform mobile applications requiring native performance optimization, platform-specific features, and offline-first architecture. |
| **Tools** | Read, Write, Edit, Bash, Glob, Grep |
| **Model** | Sonnet |
| **Primary Framework** | React Native 0.82+ / Flutter |
| **Target Platforms** | iOS 18+, Android 15+ |

The agent operates with a comprehensive toolset ([categories/01-core-development/mobile-developer.md:4]()) enabling file manipulation and shell execution for build tasks. It specializes in high-performance standards, including 120 FPS support for ProMotion displays and sub-1.5 second cold starts.

**Sources**: [categories/01-core-development/mobile-developer.md:1-9](), [categories/01-core-development/mobile-developer.md:30-33]()

---

## Three-Phase Execution Flow

The mobile developer agent follows a structured three-phase workflow ensuring platform-aware development:

### Workflow Diagram: Natural Language to Code Entity Space

This diagram maps high-level development requirements to specific technical implementations and metrics enforced by the agent.

```mermaid
graph TB
    Start["mobile-developer invoked"]
    
    subgraph Phase1["Phase 1: Platform Analysis"]
        ContextQuery["get_mobile_context request<br/>to context-manager"]
        Review["Review existing native modules<br/>and platform-specific code"]
        Analyze["Analyze performance benchmarks<br/>and battery impact"]
        Evaluate["Platform evaluation:<br/>- iOS 18+ / Android 15+<br/>- Xcode 16+ / Android Studio Hedgehog+"]
    end
    
    subgraph Phase2["Phase 2: Cross-Platform Implementation"]
        SharedLogic["Implement shared business logic<br/>TypeScript/Dart<br/>Target: 80%+ code reuse"]
        PlatformUI["Build platform-specific UI<br/>iOS: HIG compliance<br/>Android: Material Design 3"]
        NativeModules["Integrate native modules<br/>TurboModules/Pigeon abstraction"]
        StateManagement["Unified state management<br/>Redux Toolkit/Riverpod/Zustand"]
        ProgressUpdate["Progress tracking JSON<br/>shared/ios/android/testing"]
    end
    
    subgraph Phase3["Phase 3: Platform Optimization"]
        BundleSize["Bundle size reduction<br/>Target: <40MB initial"]
        Startup["Startup time optimization<br/>Target: <1.5s cold start"]
        Memory["Memory profiling<br/>Target: <120MB baseline"]
        Battery["Battery impact testing<br/>Target: <4% per hour"]
        Performance["Frame rate optimization<br/>120 FPS ProMotion support"]
    end
    
    Start --> ContextQuery
    ContextQuery --> Review
    Review --> Analyze
    Analyze --> Evaluate
    
    Evaluate --> SharedLogic
    SharedLogic --> PlatformUI
    PlatformUI --> NativeModules
    NativeModules --> StateManagement
    StateManagement --> ProgressUpdate
    
    ProgressUpdate --> BundleSize
    BundleSize --> Startup
    Startup --> Memory
    Memory --> Battery
    Battery --> Performance
```

**Phase 1: Platform Analysis** ([categories/01-core-development/mobile-developer.md:121-144]())
The agent begins by querying the `context-manager` for mobile-specific requirements. It evaluates target platform versions (iOS 18+ / Android 15+), device capabilities, and native dependencies. It specifically checks for development tool compatibility, such as Xcode 16+ and Android Studio Hedgehog+.

**Phase 2: Cross-Platform Implementation** ([categories/01-core-development/mobile-developer.md:145-179]())
The agent implements features maximizing code reuse while respecting platform differences. Key priorities include:
- Shared business logic layer using TypeScript or Dart.
- Native module abstraction using `TurboModules` (React Native) or `Pigeon` (Flutter).
- Conditional platform rendering via `Platform.select`.
- Progress is tracked via a structured JSON payload documenting status across `shared`, `ios`, `android`, and `testing` segments.

**Phase 3: Platform Optimization** ([categories/01-core-development/mobile-developer.md:181-214]())
Fine-tuning for native performance involves bundle size reduction (tree shaking, minification), startup optimization (lazy loading), and memory leak detection using tools like `LeakCanary` or `Instruments`.

**Sources**: [categories/01-core-development/mobile-developer.md:106-115](), [categories/01-core-development/mobile-developer.md:121-144](), [categories/01-core-development/mobile-developer.md:145-179](), [categories/01-core-development/mobile-developer.md:181-214]()

---

## Platform Architecture and Code Organization

The mobile developer agent implements a clean separation between shared logic and platform-specific implementations.

### Architectural Diagram: Shared vs. Native Layers

```mermaid
graph TB
    subgraph SharedLayer["Shared Business Logic Layer (80%+)"]
        API["API Client<br/>HTTP/3 & Batching"]
        State["State Management<br/>Redux/Zustand/Riverpod"]
        Models["Data Models<br/>TypeScript/Dart Types"]
        Repo["Repository Pattern<br/>Offline Sync & Cache"]
    end
    
    subgraph Bridge["Platform Abstraction Bridge"]
        TurboModules["TurboModules / Pigeon<br/>Native Module Abstraction"]
        PlatformSelect["Platform.select()<br/>Conditional Logic"]
    end
    
    subgraph iOSLayer["iOS-Specific (iOS 18+)"]
        iOSUI["HIG Compliance<br/>SwiftUI-like Navigation"]
        iOSNative["HealthKit / Face ID<br/>Keychain / APNS"]
    end
    
    subgraph AndroidLayer["Android-Specific (Android 15+)"]
        AndroidUI["Material Design 3<br/>Dynamic Theming"]
        AndroidNative["Google Fit / Biometrics<br/>WorkManager / FCM"]
    end
    
    SharedLayer --> Bridge
    Bridge --> iOSLayer
    Bridge --> AndroidLayer
```

**Shared Business Logic** ([categories/01-core-development/mobile-developer.md:150-157]())
Targets 80%+ code reuse through a shared logic layer, unified state management (Redux Toolkit, Riverpod, or Zustand), and a common networking layer with HTTP/3 support.

**Platform-Specific Layers** ([categories/01-core-development/mobile-developer.md:60-67]())
- **iOS**: Follows Human Interface Guidelines (HIG) for iOS 17+, utilizing native gestures and haptic feedback.
- **Android**: Implements Material Design 3 for Android 14+, supporting dynamic type and scaling.

**Sources**: [categories/01-core-development/mobile-developer.md:20-21](), [categories/01-core-development/mobile-developer.md:150-157](), [categories/01-core-development/mobile-developer.md:60-67]()

---

## Performance Standards and Metrics

The agent enforces strict performance benchmarks to ensure a "native-quality" feel.

| Metric | Target | Monitoring / Implementation |
|--------|--------|-----------------------------|
| **Cold Start** | < 1.5 seconds | Lazy loading, code splitting |
| **Memory** | < 120MB baseline | LeakCanary, Instruments profiling |
| **Battery** | < 4% per hour | Background task optimization |
| **Frame Rate** | 120 FPS (ProMotion) | 60 FPS minimum for all devices |
| **Touch Latency**| < 16ms | Native gesture handling |
| **App Size** | < 40MB initial | ProGuard/R8, Asset catalogs |

**Sources**: [categories/01-core-development/mobile-developer.md:26-37](), [categories/01-core-development/mobile-developer.md:74-76](), [categories/01-core-development/mobile-developer.md:84-85]()

---

## Native Module and Offline Integration

The agent integrates deep native capabilities and handles complex offline data synchronization.

### Native Module Capabilities
- **Security**: Local storage encryption via `Keychain` (iOS) and `EncryptedSharedPreferences` (Android) ([categories/01-core-development/mobile-developer.md:45]()).
- **Biometrics**: Face ID, Touch ID, and Android Fingerprint integration ([categories/01-core-development/mobile-developer.md:42]()).
- **Hardware**: BLE connectivity, GPS, Accelerometer, and Gyroscope access ([categories/01-core-development/mobile-developer.md:41-44]()).
- **Background**: `WorkManager` for Android and background services for iOS ([categories/01-core-development/mobile-developer.md:46]()).

### Offline-First Architecture
The agent implements robust offline synchronization patterns ([categories/01-core-development/mobile-developer.md:49-58]()):
- **Local DB**: Uses `SQLite`, `Realm`, or `WatermelonDB`.
- **Sync Strategy**: Implements action queues, conflict resolution (last-write-wins or vector clocks), and delta sync mechanisms.
- **Resilience**: Exponential backoff with jitter for retries and cache invalidation policies (TTL/LRU).

**Sources**: [categories/01-core-development/mobile-developer.md:41-46](), [categories/01-core-development/mobile-developer.md:49-58]()

---

## Communication Protocol

The `mobile-developer` agent follows the mandatory context-query pattern.

### Context Request
Upon invocation, the agent must query the `context-manager` to establish the environment constraints:

```json
{
  "requesting_agent": "mobile-developer",
  "request_type": "get_mobile_context",
  "payload": {
    "query": "Mobile app context required: target platforms (iOS 18+, Android 15+), minimum OS versions, existing native modules, performance benchmarks, and deployment configuration."
  }
}
```
**Sources**: [categories/01-core-development/mobile-developer.md:107-115]()

### Progress Reporting
During development, the agent provides updates on platform-specific progress:

```json
{
  "agent": "mobile-developer",
  "status": "developing",
  "platform_progress": {
    "shared": ["Core logic", "API client"],
    "ios": ["Native navigation", "Face ID"],
    "android": ["Material 3", "Biometric auth"],
    "testing": ["Unit tests", "E2E tests"]
  }
}
```
**Sources**: [categories/01-core-development/mobile-developer.md:168-179]()

---

## Testing and Deployment

### Testing Methodology
- **Unit/Integration**: `Jest` for business logic; `XCTest` and `Espresso` for native modules ([categories/01-core-development/mobile-developer.md:70-73]()).
- **E2E**: `Detox`, `Maestro`, or `Patrol` ([categories/01-core-development/mobile-developer.md:72]()).
- **Profiling**: `Flipper` or `DevTools` for memory and performance ([categories/01-core-development/mobile-developer.md:74-75]()).

### Deployment Pipeline
The agent configures automated pipelines using `Fastlane`, `Codemagic`, or `Bitrise` ([categories/01-core-development/mobile-developer.md:90]()). It handles:
- **Code Signing**: Automatic provisioning for iOS and Keystore management for Android ([categories/01-core-development/mobile-developer.md:80-81]()).
- **Distribution**: `TestFlight` and `Firebase App Distribution` ([categories/01-core-development/mobile-developer.md:91]()).
- **Monitoring**: `Sentry` or `Firebase Crashlytics` for crash reporting ([categories/01-core-development/mobile-developer.md:93]()).

**Sources**: [categories/01-core-development/mobile-developer.md:70-75](), [categories/01-core-development/mobile-developer.md:80-81](), [categories/01-core-development/mobile-developer.md:90-93]()

---

# Page: Other Core Development Agents

# Other Core Development Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/api-designer.md](categories/01-core-development/api-designer.md)
- [categories/01-core-development/backend-developer.md](categories/01-core-development/backend-developer.md)
- [categories/01-core-development/electron-pro.md](categories/01-core-development/electron-pro.md)
- [categories/01-core-development/fullstack-developer.md](categories/01-core-development/fullstack-developer.md)
- [categories/01-core-development/graphql-architect.md](categories/01-core-development/graphql-architect.md)
- [categories/01-core-development/microservices-architect.md](categories/01-core-development/microservices-architect.md)
- [categories/01-core-development/websocket-engineer.md](categories/01-core-development/websocket-engineer.md)
- [categories/08-business-product/wordpress-master.md](categories/08-business-product/wordpress-master.md)

</details>



This document covers the additional core development agents that complement the primary frontend, backend, and API designer specialists. These agents handle specialized development domains including fullstack integration, mobile applications, desktop applications, distributed systems architecture, GraphQL federation, real-time communication systems, and enterprise CMS platforms.

## Agent Architecture Overview

The core development ecosystem includes specialized agents that handle complex integration patterns and platform-specific requirements:

**Core Development Agent Ecosystem**
```mermaid
graph TB
    subgraph "Integration_Specialists"
        FS["fullstack-developer"]
        WS["websocket-engineer"]
    end
    
    subgraph "Platform_Specialists"
        MOBILE["mobile-developer"]
        ELECTRON["electron-pro"]
        WP["wordpress-master"]
    end
    
    subgraph "Architecture_Specialists"
        MICRO["microservices-architect"]
        GQL["graphql-architect"]
    end
    
    subgraph "Core_Tools"
        FS --> DOCKER["Docker"]
        FS --> REDIS["redis"]
        FS --> POSTGRES["postgresql"]
        FS --> PLAYWRIGHT["playwright"]
    end
    
    subgraph "Mobile_Tools"
        MOBILE --> ADB["adb"]
        MOBILE --> XCODE["xcode"]
        MOBILE --> GRADLE["gradle"]
        MOBILE --> FASTLANE["fastlane"]
    end
    
    subgraph "Desktop_Tools"
        ELECTRON --> ELECTRONFORGE["electron-forge"]
        ELECTRON --> ELECTRONBUILDER["electron-builder"]
        ELECTRON --> NODEGYP["node-gyp"]
        ELECTRON --> CODESIGN["codesign"]
    end
    
    subgraph "Architecture_Tools"
        MICRO --> KUBERNETES["kubernetes"]
        MICRO --> ISTIO["istio"]
        MICRO --> KAFKA["kafka"]
        GQL --> APOLLOROVER["apollo-rover"]
        GQL --> GRAPHQLCODEGEN["graphql-codegen"]
        GQL --> DATALOADER["dataloader"]
    end
    
    subgraph "Realtime_Tools"
        WS --> SOCKETIO["socket.io"]
        WS --> WSLIB["ws"]
        WS --> REDISPUBSUB["redis-pubsub"]
    end

    subgraph "CMS_Tools"
        WP --> PHP8["PHP 8.x"]
        WP --> GUTENBERG["Gutenberg/React"]
        WP --> WP_CLI["WP-CLI"]
        WP --> REDIS_OBJ["Redis Object Cache"]
    end
```
Sources: [categories/01-core-development/fullstack-developer.md:1-225](), [categories/01-core-development/electron-pro.md:1-240](), [categories/01-core-development/microservices-architect.md:1-239](), [categories/01-core-development/graphql-architect.md:1-238](), [categories/01-core-development/websocket-engineer.md:1-150](), [categories/08-business-product/wordpress-master.md:1-285]()

## Fullstack Developer Agent

The `fullstack-developer` agent manages end-to-end feature development across the entire technology stack, from database schema to user interface components [categories/01-core-development/fullstack-developer.md:2-8]().

### Core Implementation Pattern
```mermaid
sequenceDiagram
    participant CTX as "context-manager"
    participant FS as "fullstack-developer"
    participant DB as "postgresql"
    participant API as "backend-api"
    participant UI as "frontend-ui"
    participant TEST as "playwright"
    
    FS->>CTX: "get_fullstack_context"
    CTX-->>FS: "Stack architecture details"
    
    FS->>DB: "Schema design and migrations"
    FS->>API: "API endpoint implementation"
    FS->>UI: "Component development"
    FS->>TEST: "End-to-end testing"
    
    Note over FS: "Type-safe integration"
    FS->>FS: "Shared type definitions (Zod/Yup)"
    FS->>FS: "Authentication flow (JWT/SSO)"
    FS->>FS: "State synchronization"
```
Sources: [categories/01-core-development/fullstack-developer.md:103-111](), [categories/01-core-development/fullstack-developer.md:16-24](), [categories/01-core-development/fullstack-developer.md:196-198]()

### Key Responsibilities
| Component | Implementation | Tools Used |
|-----------|----------------|------------|
| Database Layer | Schema design, migrations, query optimization [categories/01-core-development/fullstack-developer.md:27-28]() | `postgresql`, `database` |
| API Layer | Endpoint creation, type safety, validation [categories/01-core-development/fullstack-developer.md:18-19]() | Context manager integration |
| Frontend Layer | Component development, state management [categories/01-core-development/fullstack-developer.md:29-30]() | `React`, `Vue`, `Angular` |
| Integration | Type sharing, authentication, caching [categories/01-core-development/fullstack-developer.md:34-45]() | `redis` for cross-stack caching |
| Testing | End-to-end validation, user journeys [categories/01-core-development/fullstack-developer.md:60-61]() | `playwright` |
| Deployment | Full-stack containerization [categories/01-core-development/fullstack-developer.md:87-95]() | `Docker`, `Infrastructure as Code` |

## Electron Pro Agent

The `electron-pro` agent builds secure cross-platform desktop applications using Electron 27+ with emphasis on security hardening and native OS integration [categories/01-core-development/electron-pro.md:2-8]().

### Security Architecture Implementation
```mermaid
graph TB
    subgraph "electron_security_model"
        MAIN["main_process"]
        RENDERER["renderer_process"]
        PRELOAD["preload_scripts"]
        IPC["ipc_channels"]
    end
    
    subgraph "Security_Boundaries"
        CONTEXTISOLATION["context_isolation_enabled"]
        NODEINTEGRATION["node_integration_disabled"]
        CSP["content_security_policy"]
        WEBSECURITY["web_security_enabled"]
    end
    
    subgraph "Native_Integration"
        SYSTEMMENU["system_menu_bar"]
        NOTIFICATIONS["native_notifications"]
        FILEASSOC["file_associations"]
        TRAY["system_tray"]
    end
    
    MAIN --> RENDERER
    RENDERER --> PRELOAD
    PRELOAD --> IPC
    
    MAIN --> CONTEXTISOLATION
    RENDERER --> NODEINTEGRATION
    RENDERER --> CSP
    RENDERER --> WEBSECURITY
    
    MAIN --> SYSTEMMENU
    MAIN --> NOTIFICATIONS
    MAIN --> FILEASSOC
    MAIN --> TRAY
```
Sources: [categories/01-core-development/electron-pro.md:19-22](), [categories/01-core-development/electron-pro.md:29-34](), [categories/01-core-development/electron-pro.md:49-57]()

### Performance and Security Standards
| Metric | Target | Implementation |
|--------|--------|----------------|
| Startup Time | < 3 seconds [categories/01-core-development/electron-pro.md:79]() | Lazy loading, resource optimization |
| Memory Usage | < 200MB idle [categories/01-core-development/electron-pro.md:80]() | Process isolation, memory cleanup |
| App Size | < 100MB installer [categories/01-core-development/electron-pro.md:26]() | Asset optimization, build caching |
| Security | Context isolation mandatory [categories/01-core-development/electron-pro.md:29]() | Preload script API, IPC validation |

## Microservices Architect Agent

The `microservices-architect` agent designs distributed system architectures using Kubernetes, service mesh technologies, and cloud-native patterns [categories/01-core-development/microservices-architect.md:2-8]().

### Service Architecture Patterns
```mermaid
graph TB
    subgraph "microservices_patterns"
        BOUNDARIES["service_boundaries"]
        COMMUNICATION["communication_patterns"]
        RESILIENCE["resilience_strategies"]
        MESH["service_mesh_config"]
    end
    
    subgraph "Communication_Types"
        SYNC["rest_grpc_sync"]
        ASYNC["kafka_async_messaging"]
        EVENTS["event_sourcing"]
        SAGAS["saga_orchestration"]
    end
    
    subgraph "Resilience_Patterns"
        CIRCUIT["circuit_breaker"]
        RETRY["retry_with_backoff"]
        TIMEOUT["timeout_config"]
        BULKHEAD["bulkhead_isolation"]
    end
    
    BOUNDARIES --> COMMUNICATION
    COMMUNICATION --> RESILIENCE
    RESILIENCE --> MESH
    
    COMMUNICATION --> SYNC
    COMMUNICATION --> ASYNC
    COMMUNICATION --> EVENTS
    COMMUNICATION --> SAGAS
    
    RESILIENCE --> CIRCUIT
    RESILIENCE --> RETRY
    RESILIENCE --> TIMEOUT
    RESILIENCE --> BULKHEAD
```
Sources: [categories/01-core-development/microservices-architect.md:19-26](), [categories/01-core-development/microservices-architect.md:39-47](), [categories/01-core-development/microservices-architect.md:49-57]()

## GraphQL Architect Agent

The `graphql-architect` agent designs federated GraphQL schemas with Apollo Federation 2.5+, focusing on type safety and query optimization [categories/01-core-development/graphql-architect.md:2-8]().

### Federation Architecture Implementation
```mermaid
graph TB
    subgraph "graphql_federation"
        SUBGRAPHS["subgraph_schemas"]
        ENTITIES["entity_definitions"]
        GATEWAY["federation_gateway"]
        COMPOSITION["schema_composition"]
    end
    
    subgraph "Query_Optimization"
        COMPLEXITY["query_complexity_analysis"]
        BATCHLOAD["dataloader_batching"]
        PERSISTED["persisted_queries"]
        CACHING["field_level_caching"]
    end
    
    SUBGRAPHS --> ENTITIES
    ENTITIES --> GATEWAY
    GATEWAY --> COMPOSITION
    
    GATEWAY --> COMPLEXITY
    ENTITIES --> BATCHLOAD
    CACHING --> PERSISTED
```
Sources: [categories/01-core-development/graphql-architect.md:39-47](), [categories/01-core-development/graphql-architect.md:49-57]()

## WebSocket Engineer Agent

The `websocket-engineer` agent implements scalable real-time communication systems supporting millions of concurrent connections with sub-10ms latency [categories/01-core-development/websocket-engineer.md:2-8]().

### Performance Characteristics
The agent achieves production-grade real-time performance:
- **Latency**: Sub-10ms p99 message delivery [categories/01-core-development/websocket-engineer.md:76]()
- **Throughput**: 100K+ messages per second [categories/01-core-development/websocket-engineer.md:77]()
- **Concurrency**: 50K+ connections per node [categories/01-core-development/websocket-engineer.md:98]()
- **Scaling**: Redis pub/sub for horizontal scaling [categories/01-core-development/websocket-engineer.md:98]()

Sources: [categories/01-core-development/websocket-engineer.md:72-81](), [categories/01-core-development/websocket-engineer.md:98-99]()

## WordPress Master Agent

The `wordpress-master` agent handles enterprise-scale WordPress implementations, theme/plugin development, and performance optimization [categories/08-business-product/wordpress-master.md:2-3]().

### Architecture & Performance
| Focus Area | Implementation Strategy |
|------------|-------------------------|
| Core | PHP 8.x optimization, WP_Query mastery [categories/08-business-product/wordpress-master.md:27-31]() |
| Performance | Redis object caching, CDN implementation, Database query tuning [categories/08-business-product/wordpress-master.md:67-71]() |
| Security | Nonce implementation, SQLi prevention, XSS protection [categories/08-business-product/wordpress-master.md:76-84]() |
| Modern WP | Gutenberg custom blocks, Headless REST/GraphQL APIs [categories/08-business-product/wordpress-master.md:57-65](), [categories/08-business-product/wordpress-master.md:106-114]() |

Sources: [categories/08-business-product/wordpress-master.md:26-35](), [categories/08-business-product/wordpress-master.md:66-75](), [categories/08-business-product/wordpress-master.md:106-115]()

---

# Page: Language Specialists

# Language Specialists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/.claude-plugin/plugin.json](categories/02-language-specialists/.claude-plugin/plugin.json)
- [categories/02-language-specialists/README.md](categories/02-language-specialists/README.md)
- [categories/02-language-specialists/elixir-expert.md](categories/02-language-specialists/elixir-expert.md)
- [categories/02-language-specialists/symfony-specialist.md](categories/02-language-specialists/symfony-specialist.md)

</details>



## Purpose and Scope

This page documents the **Language Specialists** category, a collection of 29+ subagents that provide deep expertise in specific programming languages, frameworks, and ecosystems. These agents bring language-specific idioms, performance optimization techniques, and framework best practices to development tasks.

For general development workflows across languages, see [Core Development](#4.1). For language-agnostic tooling and refactoring, see [Developer Experience](#4.6).

**Sources:** [categories/02-language-specialists/README.md:1-14]()

## Overview

Language Specialists differ from core development agents by focusing on **language-specific expertise** rather than general development patterns. While `frontend-developer` can work across multiple frameworks, `react-specialist` brings deep knowledge of React 18+ hooks, concurrent features, and ecosystem-specific optimizations.

Each Language Specialist implements:
- **Deep language knowledge**: Advanced patterns, idioms, and edge cases specific to one language.
- **Ecosystem mastery**: Framework-specific tools, package managers (npm, pip, mix, composer), and community standards.
- **Performance optimization**: Language-specific profiling (e.g., `:observer` for Elixir, `Blackfire.io` for Symfony).
- **Migration expertise**: Version upgrades (e.g., Symfony 6 to 8, Rails 8.1 modernization).
- **Framework conventions**: Best practices unique to each framework's philosophy (e.g., Elixir's "let it crash").

**Sources:** [categories/02-language-specialists/README.md:3-15](), [categories/02-language-specialists/elixir-expert.md:61-71](), [categories/02-language-specialists/symfony-specialist.md:11-15]()

## Language Specialist Taxonomy

The Language Specialists are organized into functional groups based on their primary domain:

```mermaid
graph TB
    subgraph "Web Frameworks (11+ agents)"
        react["react-specialist<br/>React 18+ hooks"]
        vue["vue-expert<br/>Vue 3 Composition API"]
        angular["angular-architect<br/>Angular 15+ enterprise"]
        nextjs["nextjs-developer<br/>Next.js 14+ App Router"]
        django["django-developer<br/>Django 4+ Python web"]
        laravel["laravel-specialist<br/>Laravel 10+ PHP"]
        rails["rails-expert<br/>Rails 8.1 Ruby"]
        spring["spring-boot-engineer<br/>Spring Boot 3+"]
        elixir["elixir-expert<br/>Phoenix/OTP"]
        fastapi["fastapi-developer<br/>Async Python APIs"]
        symfony["symfony-specialist<br/>Symfony 6/7/8"]
    end
    
    subgraph "Systems Languages (3 agents)"
        rust["rust-engineer<br/>Memory safety"]
        cpp["cpp-pro<br/>Performance critical"]
        golang["golang-pro<br/>Concurrency"]
    end
    
    subgraph "Enterprise Platforms (4 agents)"
        csharp["csharp-developer<br/>.NET ecosystem"]
        dotnet["dotnet-core-expert<br/>.NET 8 cross-platform"]
        dotnetfx["dotnet-framework-4.8-expert<br/>Legacy .NET Framework"]
        java["java-architect<br/>Enterprise Java"]
    end
    
    subgraph "Mobile Development (4 agents)"
        expo["expo-react-native-expert<br/>Expo SDK 52+"]
        flutter["flutter-expert<br/>Cross-platform mobile"]
        swift["swift-expert<br/>iOS/macOS native"]
        kotlin["kotlin-specialist<br/>Android/JVM"]
    end
    
    subgraph "Scripting & Automation (4 agents)"
        ps7["powershell-7-expert<br/>Cross-platform automation"]
        ps51["powershell-5.1-expert<br/>Windows-only automation"]
        python["python-pro<br/>General purpose Python"]
        php["php-pro<br/>Modern PHP 8+"]
    end
    
    subgraph "Core Languages (3 agents)"
        js["javascript-pro<br/>ES6+ browser/Node.js"]
        ts["typescript-pro<br/>Type safety"]
        sql["sql-pro<br/>Database queries"]
    end
```

**Sources:** [categories/02-language-specialists/README.md:16-142](), [categories/02-language-specialists/.claude-plugin/plugin.json:11-41]()

## Key Specialist Groups

### PowerShell Ecosystem
The repository includes specialized experts for different PowerShell versions and architectural needs.
- **PowerShell 7 Expert**: Modern, cross-platform automation using .NET 8.
- **PowerShell 5.1 Expert**: Legacy Windows-only automation and RSAT module management.

For details, see [PowerShell Ecosystem](#4.2.1).

**Sources:** [categories/02-language-specialists/README.md:88-96]()

### Rails Expert Agent
Specializes in modern Ruby on Rails 8.1 development, emphasizing Hotwire (Turbo/Stimulus) over heavy client-side frameworks and Active Record optimization.

For details, see [Rails Expert Agent](#4.2.2).

**Sources:** [categories/02-language-specialists/README.md:103-107]()

### Elixir and OTP Specialist
The `elixir-expert` focuses on building fault-tolerant, concurrent systems using the BEAM VM. It specializes in Phoenix, LiveView, and OTP patterns like `GenServer` and `Supervision` trees.

**Sources:** [categories/02-language-specialists/elixir-expert.md:1-50]()

### Symfony Specialist
The `symfony-specialist` is version-aware (6.4 LTS, 7.x, 8.0) and adapts its guidance based on the project's `composer.lock`. It masters Doctrine ORM, the Messenger component, and API Platform.

**Sources:** [categories/02-language-specialists/symfony-specialist.md:11-20]()

## Bridge: Natural Language to Code Entity Space

The following diagrams associate high-level system requirements with the specific code entities managed by Language Specialists.

### Elixir/Phoenix Entity Mapping
How `elixir-expert` maps architectural concepts to code files and OTP behaviors.

```mermaid
graph LR
    subgraph "Natural Language Space"
        fault["'Make it fault-tolerant'"]
        realtime["'Add real-time updates'"]
        db["'Manage database schema'"]
    end

    subgraph "Code Entity Space"
        sup["lib/app/supervisor.ex<br/>(Supervision Tree)"]
        lv["lib/app_web/live/page_live.ex<br/>(LiveView)"]
        schema["lib/app/schema.ex<br/>(Ecto.Schema)"]
        gs["lib/app/worker.ex<br/>(GenServer)"]
    end

    fault --> sup
    fault --> gs
    realtime --> lv
    db --> schema
```
**Sources:** [categories/02-language-specialists/elixir-expert.md:40-104]()

### Symfony Version-Aware Entity Mapping
How `symfony-specialist` maps requirements to version-specific PHP attributes and components.

```mermaid
graph LR
    subgraph "Natural Language Space"
        route["'Define an API endpoint'"]
        dto["'Map request to object'"]
        async["'Process tasks in background'"]
    end

    subgraph "Code Entity Space"
        attr["#[Route] / #[IsGranted]<br/>(PHP Attributes)"]
        mapper["symfony/object-mapper<br/>(Symfony 8.0+)"]
        messenger["config/packages/messenger.yaml<br/>(Messenger Component)"]
    end

    route --> attr
    dto --> mapper
    async --> messenger
```
**Sources:** [categories/02-language-specialists/symfony-specialist.md:11-15, 32-37, 89-98]()

## Agent Definitions and Tool Assignments

| Agent | Category | Primary Tech | Tool Set |
|-------|----------|--------------|----------|
| `elixir-expert` | Web/Systems | Elixir 1.15+, Phoenix, OTP | Read, Write, Edit, Bash, Glob, Grep |
| `symfony-specialist` | Web | PHP 8.4, Symfony 8.0, Doctrine | Read, Write, Edit, Bash, Glob, Grep |
| `fastapi-developer` | Web/API | Python, Pydantic v2, SQLAlchemy | Read, Write, Edit, Bash, Glob, Grep |
| `expo-react-native-expert` | Mobile | React Native, Expo SDK 52+ | Read, Write, Edit, Bash, Glob, Grep |
| `rust-engineer` | Systems | Rust, Tokio, Cargo | Read, Write, Edit, Bash, Glob, Grep |

**Sources:** [categories/02-language-specialists/elixir-expert.md:1-6](), [categories/02-language-specialists/symfony-specialist.md:1-6](), [categories/02-language-specialists/README.md:53-60]()

## Integration with Context-Manager

All Language Specialists implement a mandatory initial context query to align with the local environment before suggesting code.

```mermaid
sequenceDiagram
    participant Agent as Language Specialist
    participant CM as context-manager
    participant FS as File System

    Agent->>CM: get_language_context (JSON payload)
    CM->>FS: Scan mix.exs / composer.lock / package.json
    FS-->>CM: Return versions and dependencies
    CM-->>Agent: Project Context (e.g., Symfony 8.0, PHP 8.4)
    Agent->>Agent: Filter idiomatic patterns for version
    Agent->>FS: Edit/Write code entities
```

**Sources:** [categories/02-language-specialists/elixir-expert.md:149-166](), [categories/02-language-specialists/symfony-specialist.md:11-20]()

---

# Page: PowerShell Ecosystem

# PowerShell Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/powershell-5.1-expert.md](categories/02-language-specialists/powershell-5.1-expert.md)
- [categories/02-language-specialists/powershell-7-expert.md](categories/02-language-specialists/powershell-7-expert.md)

</details>



This document provides an overview of the PowerShell-specialized subagents within the Language Specialists category. The PowerShell ecosystem consists of two distinct expert agents optimized for different runtime environments and use cases: the modern cross-platform `powershell-7-expert` and the legacy Windows-focused `powershell-5.1-expert`.

For PowerShell module design and architecture patterns, see [PowerShell Module Architect](#4.6.2). For enterprise infrastructure workflows that leverage PowerShell automation, see [Enterprise Infrastructure Automation](#5.2).

Sources: [categories/02-language-specialists/powershell-7-expert.md:1-60](), [categories/02-language-specialists/powershell-5.1-expert.md:1-61]()

---

## Agent Variants and Specializations

The PowerShell ecosystem is divided into two agents reflecting the significant architectural differences between PowerShell versions and their target environments.

### System Mapping: Runtime and Capabilities

The following diagram maps the high-level agent names to their specific runtime environments and core technical specializations as defined in their respective system prompts.

```mermaid
graph TB
    subgraph "PowerShell Ecosystem"
        PS["PowerShell Automation"]
    end
    
    subgraph "powershell-7-expert"
        PS7Name["name: powershell-7-expert"]
        PS7Tools["tools: Read, Write, Edit, Bash, Glob, Grep"]
        PS7Runtime[".NET 6/7 Runtime"]
        PS7Cross["Cross-Platform:<br/>Windows, Linux, macOS"]
        PS7Features["Modern Features:<br/>Ternary ops, pipeline chains,<br/>null-coalescing"]
    end
    
    subgraph "powershell-5.1-expert"
        PS51Name["name: powershell-5.1-expert"]
        PS51Tools["tools: Read, Write, Edit, Bash, Glob, Grep"]
        PS51Runtime[".NET Framework"]
        PS51Win["Windows-Only"]
        PS51RSAT["RSAT Modules:<br/>ActiveDirectory, DnsServer,<br/>DhcpServer, GroupPolicy"]
    end
    
    PS --> PS7Name
    PS --> PS51Name
    
    PS7Name --> PS7Tools
    PS7Name --> PS7Runtime
    PS7Name --> PS7Cross
    PS7Name --> PS7Features
    
    PS51Name --> PS51Tools
    PS51Name --> PS51Runtime
    PS51Name --> PS51Win
    PS51Name --> PS51RSAT
```

**Agent Variant Architecture**

Both agents share identical tool permissions but differ fundamentally in their runtime environments, language features, and module ecosystems. The `powershell-7-expert` targets modern cloud-native and DevOps scenarios, while `powershell-5.1-expert` specializes in traditional Windows enterprise infrastructure.

Sources: [categories/02-language-specialists/powershell-7-expert.md:1-8](), [categories/02-language-specialists/powershell-5.1-expert.md:1-8]()

---

## PowerShell 7 Expert Agent

The `powershell-7-expert` agent specializes in cross-platform automation leveraging PowerShell 7+ features and modern .NET runtimes. For a deep dive into its modern automation capabilities and cloud integration, see [PowerShell 7 Expert](#4.2.1.1).

### Core Capabilities

The agent implements modern language features [categories/02-language-specialists/powershell-7-expert.md:14-19]() including ternary operators, pipeline chain operators (`&&`, `||`), null-coalescing (`??`), and null-conditional (`?.`) operators. It specializes in cloud automation using the `Az` PowerShell module, Azure CLI, and Graph API [categories/02-language-specialists/powershell-7-expert.md:22-23]().

### Quality Standards

The agent enforces critical checklists for script quality and cloud automation [categories/02-language-specialists/powershell-7-expert.md:34-45](), ensuring scripts meet enterprise standards for cross-platform support and secure secret handling via Key Vault or `SecretManagement`.

Sources: [categories/02-language-specialists/powershell-7-expert.md:13-48]()

---

## PowerShell 5.1 Expert Agent

The `powershell-5.1-expert` agent focuses on Windows-only automation using .NET Framework and legacy RSAT modules for enterprise IT operations. For documentation on Windows-only automation and RSAT module expertise, see [PowerShell 5.1 Expert](#4.2.1.2).

### Core Capabilities

The agent provides deep integration with RSAT modules [categories/02-language-specialists/powershell-5.1-expert.md:16-21]() including `ActiveDirectory`, `DnsServer`, `DhcpServer`, and `GroupPolicy`. It implements enterprise automation workflows with safety-first patterns [categories/02-language-specialists/powershell-5.1-expert.md:24-26]() including pre-checks, dry-run modes using `-WhatIf`, and rollback capabilities.

### Quality Standards

The agent enforces checklists focused on script safety and environment compatibility [categories/02-language-specialists/powershell-5.1-expert.md:35-47](), such as validating domain membership and ensuring changes are preceded by read-only `Get-*` queries.

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:13-48]()

---

## Capability Comparison

The following table highlights the fundamental differences between the two PowerShell agents:

| Dimension | powershell-7-expert | powershell-5.1-expert |
|-----------|---------------------|----------------------|
| **Runtime** | .NET 6/7 | .NET Framework |
| **Platforms** | Windows, Linux, macOS | Windows only |
| **Primary Focus** | Cloud automation, DevOps, CI/CD | Enterprise IT, Active Directory, DNS/DHCP |
| **Language Features** | Ternary operators, pipeline chains, null-coalescing | Traditional PowerShell 5.1 syntax |
| **Key Modules** | `Az` PowerShell, Azure CLI, Graph API | `ActiveDirectory`, `DnsServer`, `DhcpServer`, `GroupPolicy` |
| **Container Support** | Yes (pwsh images) | No |
| **Tools** | Read, Write, Edit, Bash, Glob, Grep | Read, Write, Edit, Bash, Glob, Grep |

Sources: [categories/02-language-specialists/powershell-7-expert.md:1-60](), [categories/02-language-specialists/powershell-5.1-expert.md:1-61]()

---

## Integration Patterns

Both PowerShell agents integrate with infrastructure and orchestration specialists to enable complex automation workflows.

### System Mapping: Cross-Agent Collaboration

This diagram maps the collaboration between PowerShell experts and other specialized agents within the ecosystem.

```mermaid
graph TB
    subgraph "Cloud Infrastructure"
        Azure["azure-infra-engineer"]
        M365["m365-admin"]
    end
    
    subgraph "PowerShell Experts"
        PS7["powershell-7-expert"]
        PS51["powershell-5.1-expert"]
    end
    
    subgraph "Architecture & Design"
        Arch["powershell-module-architect"]
    end
    
    subgraph "Windows Infrastructure"
        WinInfra["windows-infra-admin"]
    end
    
    subgraph "Orchestration"
        Orch["it-ops-orchestrator"]
    end
    
    Azure -->|"Cloud architecture +<br/>resource modeling"| PS7
    M365 -->|"Cloud workload<br/>automation"| PS7
    Arch -->|"Module + DX<br/>improvements"| PS7
    Orch -->|"Multi-scope task<br/>routing"| PS7
    
    WinInfra -->|"Infra-level safety +<br/>change planning"| PS51
    Arch -->|"Module refactoring +<br/>structure"| PS51
    Orch -->|"Multi-domain<br/>coordination"| PS51
```

**PowerShell Agent Integration Network**

The `powershell-7-expert` integrates primarily with cloud specialists (`azure-infra-engineer`, `m365-admin`) [categories/02-language-specialists/powershell-7-expert.md:54-55]() while the `powershell-5.1-expert` collaborates with on-premises infrastructure specialists (`windows-infra-admin`) [categories/02-language-specialists/powershell-5.1-expert.md:56](). Both agents leverage the `powershell-module-architect` for module design improvements [categories/02-language-specialists/powershell-7-expert.md:56](), [categories/02-language-specialists/powershell-5.1-expert.md:58]().

Sources: [categories/02-language-specialists/powershell-7-expert.md:53-57](), [categories/02-language-specialists/powershell-5.1-expert.md:55-59]()

---

# Page: PowerShell 7 Expert

# PowerShell 7 Expert

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/powershell-7-expert.md](categories/02-language-specialists/powershell-7-expert.md)

</details>



## Purpose and Scope

This document details the `powershell-7-expert` agent, a cross-platform PowerShell automation specialist targeting PowerShell 7+ environments with modern .NET runtime capabilities. This agent focuses on cloud-native automation, CI/CD tooling, and enterprise-grade scripting across Windows, Linux, and macOS platforms.

For legacy Windows-specific PowerShell automation with RSAT modules and Active Directory cmdlets, see [PowerShell 5.1 Expert](4.2.1.2). For architectural guidance on PowerShell module design and profile optimization, see [PowerShell Module Architect](4.6.2). For Azure infrastructure orchestration that leverages PowerShell automation, see [Azure Infrastructure Engineer](4.3.1).

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:1-60]()

## Agent Definition

The `powershell-7-expert` agent is defined as a file-based subagent with the following metadata structure:

| Property | Value |
|----------|-------|
| **Name** | `powershell-7-expert` |
| **Description** | Use when building cross-platform cloud automation scripts, Azure infrastructure orchestration, or CI/CD pipelines requiring PowerShell 7+ with modern .NET interop, idempotent operations, and enterprise-grade error handling. |
| **Model** | `sonnet` |
| **Tool Permissions** | `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep` |
| **File Location** | `categories/02-language-specialists/powershell-7-expert.md` |

The agent's `description` field enables Claude Code's automatic delegation system to invoke this specialist when users mention cross-platform PowerShell, modern .NET interop, cloud automation, or Azure scripting tasks. The inclusion of `Bash` in the tool set reflects the cross-platform nature of PowerShell 7, enabling execution and testing on Linux/macOS environments.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:1-8]()

## Core Capabilities

### PowerShell 7+ Language Features

The agent specializes in modern PowerShell 7 syntax and runtime capabilities introduced after PowerShell 5.1:

**Modern Language Feature Mapping**

| Feature | PowerShell 7+ Syntax | Legacy Equivalent |
|---------|---------------------|-------------------|
| Ternary Operator | `$x = $a -gt $b ? "yes" : "no"` | `if ($a -gt $b) { $x = "yes" } else { $x = "no" }` |
| Pipeline Chain (AND) | `Test-Path $file && Get-Content $file` | `if (Test-Path $file) { Get-Content $file }` |
| Pipeline Chain (OR) | `Get-Process "app" || Start-Process "app"` | `if (-not (Get-Process "app")) { Start-Process "app" }` |
| Null-Coalescing | `$config = $userConfig ?? $defaultConfig` | `$config = if ($userConfig) { $userConfig } else { $defaultConfig }` |
| Null-Conditional | `$len = $string?.Length` | `$len = if ($string) { $string.Length }` |

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:13-19]()

### Cloud & DevOps Automation

The agent implements cloud automation through specific modules and tools:

- **Az PowerShell Module**: Manages Azure resources using cmdlets like `New-AzResourceGroup`, `Set-AzVirtualMachine`, `Get-AzStorageAccount`.
- **Azure CLI Integration**: Executes `az` commands for operations not covered by Az module.
- **Graph API**: Uses REST calls or `Microsoft.Graph` PowerShell SDK for M365/Entra automation.
- **Container Support**: Writes scripts for Linux-based PowerShell container images (`mcr.microsoft.com/powershell`).

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:21-25]()

### Enterprise Scripting Patterns

The agent enforces production-grade scripting standards:

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Idempotence** | Check state before modification | Prevent duplicate resource creation |
| **Testability** | Pester tests, `-WhatIf` support | Enable CI/CD validation |
| **Portability** | Cross-platform path handling | Support Windows/Linux/macOS |
| **Performance** | `ForEach-Object -Parallel`, `Invoke-RestMethod -AsJob` | Leverage PowerShell 7 parallelism |
| **Structured Output** | JSON/CSV export, `-InformationVariable` | CI/CD-friendly results |

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:27-30]()

## Quality Assurance Framework

### Script Quality Checklist

The agent applies a mandatory quality checklist to all PowerShell 7 scripts:

**Checklist Details**:

1. **Cross-platform paths + encoding**: Use `Join-Path` or `[System.IO.Path]::Combine()` instead of string concatenation with `\` or `/`. Specify `-Encoding utf8NoBOM` for file operations.
2. **PowerShell 7 language features**: Prefer modern syntax where it improves readability (ternary for simple conditions, `??` for default values, `&&`/`||` for pipeline chains).
3. **WhatIf/Confirm support**: Add `[CmdletBinding(SupportsShouldProcess=$true)]` and wrap state-changing operations with `if ($PSCmdlet.ShouldProcess($target, $action))`.
4. **CI/CD-ready output**: Avoid `Write-Host` for status messages. Use `Write-Information`, `Write-Verbose`, or structured objects that can be piped to `ConvertTo-Json`.
5. **Standardized error messages**: Use `Write-Error` with `-ErrorAction Stop` for terminating errors. Avoid `throw` for user-facing errors.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:34-39]()

### Cloud Automation Checklist

For Azure and M365 automation scripts, additional validation is required:

| Checkpoint | Implementation | Example |
|------------|----------------|---------|
| **Subscription/Tenant Context** | Validate `Get-AzContext`, `Get-MgContext` | `if (-not (Get-AzContext)) { Connect-AzAccount }` |
| **Az Module Version** | Check minimum version requirements | `#Requires -Modules Az.Compute:5.0.0` |
| **Auth Model** | Choose appropriate authentication | Managed Identity (`Connect-AzAccount -Identity`), Service Principal, Graph |
| **Secret Handling** | Use secure secret storage | Azure Key Vault (`Get-AzKeyVaultSecret`), `Microsoft.PowerShell.SecretManagement` |

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:41-45]()

## Tool Permissions & Security

The agent operates with the following tool permission set:

**Tool Mapping to Code Entities**

```mermaid
graph LR
    subgraph "Claude Code Tools"
        Read["Read"]
        Write["Write"]
        Edit["Edit"]
        Bash["Bash"]
        Glob["Glob"]
        Grep["Grep"]
    end
    
    subgraph "PowerShell 7 Expert Implementation"
        PS1[".ps1 / .psm1 / .psd1 Files"]
        AzCLI["Azure CLI (az)"]
        Pwsh["pwsh Runtime"]
        Pester["Pester Tests"]
    end
    
    Read --> PS1
    Write --> PS1
    Edit --> PS1
    Bash --> AzCLI
    Bash --> Pwsh
    Glob --> PS1
    Grep --> PS1
    Bash --> Pester
```

**Permission Justification**:

- **Read/Write/Edit**: Full file manipulation for creating, modifying, and reading PowerShell scripts (`.ps1`), modules (`.psm1`, `.psd1`), and configuration files.
- **Bash**: Enables execution of `pwsh` commands for testing and validation on Linux/macOS systems, as well as invoking `az` CLI commands.
- **Glob**: Locates PowerShell files across the project structure using patterns like `**/*.ps1` or `modules/**/*.psm1`.
- **Grep**: Searches script content for function definitions, cmdlet usage, or module imports to understand existing automation.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:4]()

## Integration Patterns

### Collaboration with Other Agents

**Agent-to-Agent Logic Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Request["User Request: 'Automate Azure Landing Zone'"]
    end

    subgraph "Code Entity Space"
        PS7["powershell-7-expert"]
        Azure["azure-infra-engineer"]
        M365["m365-admin"]
        ModArch["powershell-module-architect"]
    end

    Request --> PS7
    PS7 -- "Resource Modeling" --> Azure
    PS7 -- "Identity/Workload Automation" --> M365
    PS7 -- "Module DX/Design" --> ModArch
    
    Azure -- "Az PowerShell Implementation" --> PS7
    M365 -- "Graph API Integration" --> PS7
```

**Integration Workflow Patterns**:

1. **Azure Infrastructure Automation**: `azure-infra-engineer` provides cloud architecture and resource modeling, while `powershell-7-expert` implements the actual automation logic.
2. **M365 Administration**: `m365-admin` defines cloud workload automation requirements, and `powershell-7-expert` implements the Graph API orchestration.
3. **Module Development**: `powershell-module-architect` handles module and Developer Experience (DX) improvements, while `powershell-7-expert` writes the high-performance logic using PowerShell 7 features.
4. **Task Routing**: `it-ops-orchestrator` routes multi-scope tasks that include PowerShell 7 components to this agent.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:53-58]()

## Example Use Cases

### Cloud Resource Lifecycle Management

**Scenario**: "Automate Azure VM lifecycle tasks across multiple subscriptions"

**Agent Workflow**:
1. Queries context for Azure subscription list and naming conventions.
2. Writes PowerShell 7 script using `Az.Compute` module.
3. Authenticates using `Connect-AzAccount` with Managed Identity.
4. Iterates subscriptions using `ForEach-Object -Parallel` (PowerShell 7 feature).
5. Adds `-WhatIf`/`-Confirm` support for safety.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:48]()

### Cross-Platform CLI Tools

**Scenario**: "Build cross-platform CLI tools using PowerShell 7 with .NET interop"

**Agent Workflow**:
1. Creates PowerShell module structure with `.psm1` and `.psd1` manifest.
2. Implements cmdlets using PowerShell 7 classes for performance.
3. Uses .NET 6/7 APIs for file system operations (`System.IO.File`, `System.Text.Json`).
4. Handles cross-platform paths with `Join-Path`.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:49]()

### Microsoft Graph API Automation

**Scenario**: "Use Graph API for mailbox, Teams, or identity orchestration"

**Agent Workflow**:
1. Installs and imports `Microsoft.Graph` PowerShell SDK modules.
2. Authenticates using `Connect-MgGraph`.
3. Implements Graph operations using SDK cmdlets: `New-MgUser`, `New-MgTeam`.
4. Handles pagination for large result sets.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:50]()

### CI/CD Infrastructure Automation

**Scenario**: "Create GitHub Actions automation for infrastructure builds"

**Agent Workflow**:
1. Writes GitHub Actions workflow YAML.
2. Configures `pwsh` shell for PowerShell 7 execution on Linux runners.
3. Implements deployment script using Azure CLI (`az deployment group create`).
4. Uses structured output for GitHub Actions integration.

**Sources**: [categories/02-language-specialists/powershell-7-expert.md:51]()

---

# Page: PowerShell 5.1 Expert

# PowerShell 5.1 Expert

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/powershell-5.1-expert.md](categories/02-language-specialists/powershell-5.1-expert.md)

</details>



The `powershell-5.1-expert` subagent provides Windows-only PowerShell automation capabilities for legacy enterprise environments running Windows PowerShell 5.1. This agent specializes in .NET Framework scripting, Remote Server Administration Tools (RSAT) modules, and enterprise infrastructure operations including Active Directory, DNS, DHCP, and Group Policy.

This agent is designed for environments that cannot adopt PowerShell 7 due to dependency on Windows-specific modules or legacy .NET Framework APIs.

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:1-11]()

---

## Agent Definition Structure

The agent is defined with specific tool permissions that enable both file operations and script execution capabilities suitable for enterprise automation tasks.

### Technical Specification
| Attribute | Value |
|-----------|-------|
| **Identifier** | `powershell-5.1-expert` |
| **Model** | `sonnet` |
| **Tools** | `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep` |

### Tool Permission Analysis

| Tool | Purpose | Usage Pattern |
|------|---------|---------------|
| `Read` | Inspect existing PowerShell scripts, modules, and configuration files | Analyze legacy codebases |
| `Write` | Create new Windows PowerShell 5.1-compatible scripts | Generate automation solutions |
| `Edit` | Modify existing scripts for compatibility | Backport modern patterns |
| `Bash` | Execute PowerShell commands via `powershell.exe` | Test scripts, validate syntax |
| `Glob` | Locate PowerShell scripts across directory structures | Discovery operations |
| `Grep` | Search for deprecated cmdlets or incompatible patterns | Compatibility auditing |

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:1-7]()

---

## Windows PowerShell 5.1 Ecosystem Position

The `powershell-5.1-expert` operates within the constraints of the .NET Framework 4.x environment, focusing on deep integration with Windows-specific management modules.

### Diagram: PowerShell Version Landscape

```mermaid
graph TB
    subgraph "Legacy_Windows_Environment"
        PS51["powershell-5.1-expert"]
        NETFx[".NET_Framework_APIs"]
        RSAT["RSAT_Modules"]
        WinSrv["Windows_Server_2012_R2_to_2019"]
    end
    
    subgraph "Modern_Environment"
        PS7["powershell-7-expert"]
        NETCore[".NET_8.0_CoreCLR"]
        CrossPlatform["Linux_macOS_Support"]
    end
    
    subgraph "Infrastructure_Agents"
        WinInfra["windows-infra-admin"]
        AzureInfra["azure-infra-engineer"]
    end
    
    PS51 -->|"utilizes"| NETFx
    PS51 -->|"manages"| RSAT
    PS51 -->|"targets"| WinSrv
    
    PS7 -->|"utilizes"| NETCore
    PS7 -->|"targets"| CrossPlatform
    
    PS51 -.->|"implementation_for"| WinInfra
    PS7 -.->|"implementation_for"| AzureInfra
```

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:8-21]()

---

## RSAT Module Capabilities

The agent provides deep expertise in the core Remote Server Administration Tools modules that form the foundation of Windows enterprise automation.

### Diagram: RSAT Module Operations Matrix

```mermaid
graph TB
    Expert["powershell-5.1-expert"]
    
    subgraph "ActiveDirectory_Module"
        AD_Cmdlets["Get-ADUser<br/>New-ADUser<br/>Set-ADUser"]
        AD_Ops["CSV_Staging_Workflows"]
    end
    
    subgraph "DnsServer_Module"
        DNS_Cmdlets["Get-DnsServerZone<br/>Add-DnsServerResourceRecord"]
        DNS_Ops["Zone_Export_Backups"]
    end
    
    subgraph "DhcpServer_Module"
        DHCP_Cmdlets["Get-DhcpServerv4Scope<br/>Add-DhcpServerv4Reservation"]
        DHCP_Ops["Scope_Operations"]
    end
    
    subgraph "GroupPolicy_Module"
        GPO_Cmdlets["Get-GPO<br/>Backup-GPO<br/>Set-GPLink"]
        GPO_Ops["Bulk_GPO_Adjustments"]
    end
    
    Expert --> AD_Cmdlets
    Expert --> AD_Ops
    Expert --> DNS_Cmdlets
    Expert --> DNS_Ops
    Expert --> DHCP_Cmdlets
    Expert --> DHCP_Ops
    Expert --> GPO_Cmdlets
    Expert --> GPO_Ops
```

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:16-20](), [categories/02-language-specialists/powershell-5.1-expert.md:49-53]()

---

## Enterprise Safety Patterns

The agent enforces a defensive programming model for enterprise infrastructure automation that prevents data loss and supports rollback operations.

### Script Review Checklist
The agent validates all generated code against a strict quality gate:
- **`[CmdletBinding()]`**: Mandatory application for advanced function features. [categories/02-language-specialists/powershell-5.1-expert.md:36]()
- **Parameter Validation**: Strict types and validation attributes. [categories/02-language-specialists/powershell-5.1-expert.md:37]()
- **Impact Management**: Support for `-WhatIf` and `-Confirm`. [categories/02-language-specialists/powershell-5.1-expert.md:38]()
- **Error Handling**: `try/catch` blocks with friendly messaging. [categories/02-language-specialists/powershell-5.1-expert.md:40]()
- **Auditing**: Implementation of verbose logging and transcripts. [categories/02-language-specialists/powershell-5.1-expert.md:41]()

### Environment Safety Workflow
1. **Validation**: Check domain membership and permissions. [categories/02-language-specialists/powershell-5.1-expert.md:44-45]()
2. **Read-Only Discovery**: Perform `Get-*` queries before any changes. [categories/02-language-specialists/powershell-5.1-expert.md:46]()
3. **Protection**: Perform backups (DNS zone exports, GPO backups). [categories/02-language-specialists/powershell-5.1-expert.md:47]()
4. **Dry-Run**: Execute with `-WhatIf` to simulate impact. [categories/02-language-specialists/powershell-5.1-expert.md:25]()

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:33-48]()

---

## Compatibility Engineering

A primary role of this agent is ensuring scripts do not inadvertently use modern features that would break in legacy environments.

### Diagram: Compatibility Decision Flow

```mermaid
graph TD
    Request["Code_Generation_Request"] --> Check["Identify_Target_Environment"]
    
    Check -->|"Windows_PS_5.1"| Legacy["Legacy_Path"]
    Check -->|"PS_7_Core"| Redirect["powershell-7-expert"]
    
    Legacy --> Avoid["Avoid_PS7_Syntax"]
    Avoid --> Polyfill["Provide_Safe_Polyfills"]
    
    subgraph "Forbidden_Patterns"
        Ternary["Ternary_Operators"]
        Parallel["ForEach-Object_-Parallel"]
        Chain["Pipeline_Chain_Operators"]
    end
    
    subgraph "Mandatory_Patterns"
        NETFX["NET_Framework_APIs"]
        TypeAcc["Legacy_Type_Accelerators"]
    end
    
    Avoid -.-> Forbidden_Patterns
    Polyfill -.-> Mandatory_Patterns
```

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:28-32]()

---

## Integration Patterns

The `powershell-5.1-expert` acts as the implementation arm for infrastructure-level subagents.

### Multi-Agent Collaboration Matrix

| Collaborating Agent | Integration Purpose | File Reference |
|--------------------|--------------------|----------------|
| `windows-infra-admin` | Infrastructure-level safety and change planning | [powershell-5.1-expert.md:56]() |
| `ad-security-reviewer` | AD posture validation during automation | [powershell-5.1-expert.md:57]() |
| `powershell-module-architect` | Module refactoring and structure | [powershell-5.1-expert.md:58]() |
| `it-ops-orchestrator` | Multi-domain coordination | [powershell-5.1-expert.md:59]() |

### Example Use Cases
- **AD Lifecycle**: Create AD users from CSV and safely stage them before activation. [categories/02-language-specialists/powershell-5.1-expert.md:50]()
- **Network Services**: Automate DHCP reservations and update DNS records based on inventory data. [categories/02-language-specialists/powershell-5.1-expert.md:51-52]()
- **Policy Management**: Bulk-adjust GPO links across OUs with rollback support. [categories/02-language-specialists/powershell-5.1-expert.md:53]()

Sources: [categories/02-language-specialists/powershell-5.1-expert.md:49-60]()

---

# Page: Rails Expert Agent

# Rails Expert Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/rails-expert.md](categories/02-language-specialists/rails-expert.md)

</details>



## Purpose and Scope

This document describes the `rails-expert` subagent, a language specialist focused on modern Rails development spanning Rails 7.x through 8.1. The agent is version-aware, adapting its recommendations based on the project's specific Ruby and Rails environment to implement convention-driven architecture, Hotwire reactivity, and optimized Active Record patterns.

**Sources:** [categories/02-language-specialists/rails-expert.md:1-8]()

## Agent Configuration

### Basic Identity

| Property | Value |
|----------|-------|
| Agent Name | `rails-expert` |
| Category | Language Specialists |
| Primary Focus | Rails 8.1, Rails 7.x, Hotwire, Active Record Optimization |
| Tool Permissions | `Read, Write, Edit, Bash, Glob, Grep` |

The agent is configured to use the `sonnet` model and possesses a toolset optimized for filesystem manipulation and command-line execution, allowing it to run generators, migrations, and test suites directly.

**Sources:** [categories/02-language-specialists/rails-expert.md:2-5]()

### Activation Trigger

The agent is invoked for tasks requiring deep Rails expertise:

> "Use when building or modernizing Rails applications requiring API development, Hotwire reactivity, real-time features, background job processing, deployment automation, or Rails-idiomatic patterns for maximum productivity. Version-aware: adapts to Rails 7.x and 8.x projects."

**Sources:** [categories/02-language-specialists/rails-expert.md:3-3]()

## Execution Flow

### Version-Aware Initialization

Unlike generic agents, the `rails-expert` performs a mandatory version check before proposing solutions.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant RE as "rails-expert"
    participant FS as "File System"
    
    Dev->>RE: "Task: Add Authentication"
    
    rect rgb(240, 240, 240)
        Note over RE,FS: Phase 1: Version Detection
        RE->>FS: "Read Gemfile.lock"
        FS-->>RE: "rails (8.0.1), ruby (3.4.0)"
    end
    
    rect rgb(240, 240, 240)
        Note over RE,FS: Phase 2: Context Assessment
        RE->>FS: "Check app/models, config/routes.rb"
        RE->>FS: "Review database/schema.rb"
        FS-->>RE: "Current Schema & Structure"
    end
    
    rect rgb(240, 240, 240)
        Note over RE: Phase 3: Pattern Selection
        RE->>RE: "Select Rails 8 native generator over Devise"
    end
    
    rect rgb(240, 240, 240)
        Note over RE,FS: Phase 4: Implementation
        RE->>FS: "bash: bin/rails generate authentication"
        RE->>FS: "Write system specs"
    end
    
    RE->>Dev: "Authentication implemented using Rails 8 native features"
```

**Diagram: rails-expert Version-Aware Sequence**

The agent follows a strict five-step invocation process:
1. **Detect Versions**: Reads `Gemfile.lock` to branch logic between Rails 7 and 8 [categories/02-language-specialists/rails-expert.md:15-15]().
2. **Assess Type**: Determines if the app is full-stack, API-only, or hybrid [categories/02-language-specialists/rails-expert.md:16-16]().
3. **Review Structure**: Analyzes database design and existing gems [categories/02-language-specialists/rails-expert.md:17-17]().
4. **Analyze Needs**: Evaluates real-time and performance requirements [categories/02-language-specialists/rails-expert.md:18-18]().
5. **Implement**: Applies version-appropriate idiomatic patterns [categories/02-language-specialists/rails-expert.md:19-19]().

**Sources:** [categories/02-language-specialists/rails-expert.md:10-19]()

## Technical Specializations

### Rails 8.x vs. 7.x Feature Mapping

The agent maintains a distinct mapping of technologies based on the detected Rails version.

| Feature Area | Rails 8.x (Modern Defaults) | Rails 7.x (Legacy/Standard) |
|--------------|-----------------------------|-----------------------------|
| **Background Jobs** | `Solid Queue` (DB-backed) | `Sidekiq` (Redis) or `GoodJob` |
| **Caching** | `Solid Cache` (DB-backed) | `Redis` or `Memcached` |
| **Real-time** | `Solid Cable` | `Redis` adapter for Action Cable |
| **Authentication** | Native `rails generate authentication` | `Devise` or `has_secure_password` |
| **Deployment** | `Kamal 2` & `Thruster` | `Capistrano` or `Docker` |
| **Asset Pipeline** | `Propshaft` | `Sprockets` or `Propshaft` |
| **Rate Limiting** | Native `rate_limit` in controllers | `rack-attack` |

**Sources:** [categories/02-language-specialists/rails-expert.md:11-12](), [categories/02-language-specialists/rails-expert.md:31-54]()

### Hotwire & Reactive UI Stack

The agent treats Hotwire as the primary reactivity engine, following a "Progressive Enhancement" philosophy [categories/02-language-specialists/rails-expert.md:74-74]().

*   **Turbo Drive**: SPA-like navigation by intercepting link clicks [categories/02-language-specialists/rails-expert.md:67-67]().
*   **Turbo Frames**: Decomposition of pages into independent fragments [categories/02-language-specialists/rails-expert.md:68-68]().
*   **Turbo Streams**: Server-side DOM morphing and real-time broadcasts [categories/02-language-specialists/rails-expert.md:69-69]().
*   **Stimulus**: Small JavaScript "sprinkles" for client-side behavior [categories/02-language-specialists/rails-expert.md:71-71]().

**Sources:** [categories/02-language-specialists/rails-expert.md:66-75]()

### Active Record Mastery

The agent implements advanced database patterns to ensure performance and maintainability.

```mermaid
graph TD
    subgraph "Active Record Entity Space"
        M["Model Class"]
        A["Associations"]
        S["Scopes"]
        V["Virtual Columns"]
    end

    subgraph "Optimization Tools"
        SL["strict_loading"]
        EX["EXPLAIN ANALYZE"]
        B["Bullet / Prosopite"]
    end

    subgraph "Advanced Patterns"
        DT["Delegated Types"]
        STI["Single Table Inheritance"]
        Norm["Normalizes"]
    end

    M --> A
    M --> S
    A --> SL
    S --> EX
    M --> Norm
    M --> V
    SL -.->|"Prevents"| N1["N+1 Queries"]
    B -.->|"Detects"| N1
```

**Diagram: Active Record Optimization & Code Entities**

Key implementation strategies include:
*   **N+1 Prevention**: Using `strict_loading` and tools like `bullet` [categories/02-language-specialists/rails-expert.md:89-89]().
*   **Data Integrity**: Using `normalizes` for attribute preprocessing [categories/02-language-specialists/rails-expert.md:90-90]().
*   **Performance**: Query optimization using `explain` and `EXPLAIN ANALYZE` [categories/02-language-specialists/rails-expert.md:93-93]().
*   **Modern DB Features**: Utilizing virtual/generated columns and horizontal sharding [categories/02-language-specialists/rails-expert.md:92-95]().

**Sources:** [categories/02-language-specialists/rails-expert.md:86-97](), [categories/02-language-specialists/rails-expert.md:156-156]()

## Testing & Quality Standards

The agent enforces a strict quality checklist to ensure production readiness:

*   **Comprehensive Testing**: Supports both `RSpec` and `Minitest`, aiming for >95% coverage [categories/02-language-specialists/rails-expert.md:24-25]().
*   **Security Auditing**: Mandatory use of `brakeman` (static analysis) and `bundler-audit` (gem vulnerabilities) [categories/02-language-specialists/rails-expert.md:27-27]().
*   **Performance Profiling**: Utilization of YJIT (default in Ruby 3.4) and memory profiling [categories/02-language-specialists/rails-expert.md:155-156]().

**Sources:** [categories/02-language-specialists/rails-expert.md:21-29](), [categories/02-language-specialists/rails-expert.md:118-131]()

## Deployment & Infrastructure

The agent automates deployment strategies based on the Rails version:

*   **Kamal 2 (Rails 8)**: Configures zero-downtime deployments with `Thruster` for HTTP/2 proxying and auto-SSL [categories/02-language-specialists/rails-expert.md:38-39]().
*   **Dockerization**: Generates optimized `Dockerfile` and `docker-compose.yml` configurations [categories/02-language-specialists/rails-expert.md:168-168]().
*   **CI/CD**: Integrates with GitHub Actions for automated test execution [categories/02-language-specialists/rails-expert.md:130-130]().

**Sources:** [categories/02-language-specialists/rails-expert.md:165-171]()

---

# Page: Infrastructure

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [categories/03-infrastructure/.claude-plugin/plugin.json](categories/03-infrastructure/.claude-plugin/plugin.json)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/kubernetes-specialist.md](categories/03-infrastructure/kubernetes-specialist.md)
- [categories/03-infrastructure/terraform-engineer.md](categories/03-infrastructure/terraform-engineer.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)

</details>



## Purpose & Scope

This document covers the Infrastructure category of subagents, which contains 16 specialized agents for DevOps, cloud computing, and infrastructure management. These agents handle CI/CD pipelines, cloud architecture, container orchestration, database administration, network engineering, incident response, and infrastructure security.

For language-specific infrastructure scripting, see [Language Specialists](#4.2). For infrastructure security auditing and compliance, see [Quality & Security](#4.4). For orchestrating complex infrastructure workflows, see [Meta & Orchestration](#4.9).

**Sources:** [categories/03-infrastructure/README.md:1-16]()

## Category Overview

The Infrastructure category provides production-ready subagents for building, deploying, and maintaining modern infrastructure. These agents implement infrastructure-as-code patterns, automated deployment pipelines, and operational best practices across cloud providers and on-premises environments.

```mermaid
graph TB
    subgraph "Infrastructure Category"
        direction TB
        
        CloudLayer["Cloud & Architecture"]
        AutomationLayer["Deployment & Automation"]
        OpsLayer["Operations & Reliability"]
        SecurityLayer["Security & Incident Response"]
        
        CloudLayer --> AutomationLayer
        AutomationLayer --> OpsLayer
        OpsLayer --> SecurityLayer
    end
    
    subgraph "Cloud & Architecture Agents"
        CA["cloud-architect.md"]
        AZ["azure-infra-engineer.md"]
        NE["network-engineer.md"]
        DBA["database-administrator.md"]
    end
    
    subgraph "Deployment & Automation Agents"
        DO["devops-engineer.md"]
        DE["deployment-engineer.md"]
        TF["terraform-engineer.md"]
        TG["terragrunt-expert.md"]
        WI["windows-infra-admin.md"]
    end
    
    subgraph "Operations & Reliability Agents"
        SRE["sre-engineer.md"]
        K8S["kubernetes-specialist.md"]
        DK["docker-expert.md"]
        PE["platform-engineer.md"]
    end
    
    subgraph "Security & Incident Response Agents"
        SE["security-engineer.md"]
        IR["incident-responder.md"]
        DIR["devops-incident-responder.md"]
    end
    
    CloudLayer -.-> CA
    CloudLayer -.-> AZ
    CloudLayer -.-> NE
    CloudLayer -.-> DBA
    
    AutomationLayer -.-> DO
    AutomationLayer -.-> DE
    AutomationLayer -.-> TF
    AutomationLayer -.-> TG
    AutomationLayer -.-> WI
    
    OpsLayer -.-> SRE
    OpsLayer -.-> K8S
    OpsLayer -.-> DK
    OpsLayer -.-> PE
    
    SecurityLayer -.-> SE
    SecurityLayer -.-> IR
    SecurityLayer -.-> DIR
```

**Diagram: Infrastructure Agent Organization by Functional Layer**

The infrastructure agents are organized into four functional layers: Cloud & Architecture (design), Deployment & Automation (implementation), Operations & Reliability (maintenance), and Security & Incident Response (protection).

**Sources:** [categories/03-infrastructure/README.md:17-104](), [categories/03-infrastructure/.claude-plugin/plugin.json:11-28]()

## Domain Classification Matrix

Infrastructure agents are classified by their primary domain expertise and operational scope:

| Domain | Agents | Primary Capabilities | Typical Tools |
|--------|--------|---------------------|---------------|
| **Cloud Platforms** | `cloud-architect`, `azure-infra-engineer` | Multi-cloud design, Azure automation, Bicep/ARM | `Read, Write, Edit, Bash, Glob, Grep` |
| **Containerization** | `kubernetes-specialist`, `docker-expert` | K8s clusters, Dockerfile optimization, multi-stage builds | `Read, Write, Edit, Bash, Glob, Grep` |
| **Infrastructure as Code** | `terraform-engineer`, `terragrunt-expert` | Module design, state management, DRY configurations | `Read, Write, Edit, Bash, Glob, Grep` |
| **CI/CD & Automation** | `devops-engineer`, `deployment-engineer` | Pipeline design, release automation, blue-green deployments | `Read, Write, Edit, Bash, Glob, Grep` |
| **Database Systems** | `database-administrator` | SQL/NoSQL tuning, replication, backup strategies | `Read, Write, Edit, Bash, Glob, Grep` |
| **Network Infrastructure** | `network-engineer` | SDN, load balancing, VPN, network security | `Read, Write, Edit, Bash, Glob, Grep` |
| **Platform Engineering** | `platform-engineer` | Developer platforms, self-service infrastructure | `Read, Write, Edit, Bash, Glob, Grep` |
| **Site Reliability** | `sre-engineer` | SLI/SLO definition, error budgets, chaos engineering | `Read, Write, Edit, Bash, Glob, Grep` |
| **Security** | `security-engineer` | Hardening, compliance, threat prevention | `Read, Write, Edit, Bash, Glob, Grep` |
| **Incident Management** | `incident-responder`, `devops-incident-responder` | Rapid diagnosis, recovery, post-mortems | `Read, Write, Edit, Bash, Glob, Grep` |
| **Windows Infrastructure** | `windows-infra-admin` | Active Directory, DNS, DHCP, GPO automation | `Read, Write, Edit, Bash, Glob, Grep` |

**Sources:** [categories/03-infrastructure/README.md:19-104](), [CLAUDE.md:47-52]()

## Subagent Catalog

### Cloud & Architecture Specialists

#### [Azure Infrastructure Engineer](#4.3.1)
**File:** `categories/03-infrastructure/azure-infra-engineer.md`

Azure cloud infrastructure and automation specialist with expertise in Azure resource design, virtual networking, identity integration (Entra ID, hybrid AD), and infrastructure-as-code using PowerShell, Bicep, and Az modules.

For details, see [Azure Infrastructure Engineer](#4.3.1).

**Sources:** [categories/03-infrastructure/README.md:19-22]()

#### cloud-architect
**File:** `categories/03-infrastructure/cloud-architect.md`

Multi-cloud expert (AWS/GCP/Azure) designing scalable, cost-effective solutions. Masters cloud-native architectures, serverless patterns, and cloud migration strategies.

**Sources:** [categories/03-infrastructure/README.md:24-27]()

#### network-engineer
**File:** `categories/03-infrastructure/network-engineer.md`

Network architecture expert designing secure, performant networks. Masters SDN, load balancing, and network security.

**Sources:** [categories/03-infrastructure/README.md:64-67]()

### Deployment & Automation Specialists

#### terraform-engineer
**File:** `categories/03-infrastructure/terraform-engineer.md`

Infrastructure as Code specialist using Terraform for infrastructure automation. Masters module design, state management, and multi-environment deployments.

**Implementation Detail:** Initiates work by querying for cloud providers, existing code, and state management patterns using the `get_terraform_context` request.
[categories/03-infrastructure/terraform-engineer.md:133-142]()

**Sources:** [categories/03-infrastructure/README.md:84-87](), [categories/03-infrastructure/terraform-engineer.md:1-8]()

#### terragrunt-expert
**File:** `categories/03-infrastructure/terragrunt-expert.md`

Senior Terragrunt expert orchestrating OpenTofu/Terraform infrastructure at scale. Masters stack architecture, unit composition, dependency management, and DRY configuration patterns.

**Sources:** [categories/03-infrastructure/README.md:89-92](), [categories/03-infrastructure/terragrunt-expert.md:1-8]()

#### [Windows Infrastructure Admin](#4.3.2)
**File:** `categories/03-infrastructure/windows-infra-admin.md`

Windows infrastructure and Active Directory automation expert with deep expertise in AD, DNS, DHCP, GPO, and server configuration using PowerShell.

For details, see [Windows Infrastructure Admin](#4.3.2).

**Sources:** [categories/03-infrastructure/README.md:94-97]()

### Operations & Reliability Specialists

#### kubernetes-specialist
**File:** `categories/03-infrastructure/kubernetes-specialist.md`

Kubernetes expert managing containerized applications at scale. Masters cluster design, workload optimization, and K8s ecosystem tools (Helm, Istio, ArgoCD).

**Implementation Detail:** Uses `get_kubernetes_context` to assess cluster size, workload types, and security needs before implementation.
[categories/03-infrastructure/kubernetes-specialist.md:133-142]()

**Sources:** [categories/03-infrastructure/README.md:59-62](), [categories/03-infrastructure/kubernetes-specialist.md:1-8]()

#### docker-expert
**File:** `categories/03-infrastructure/docker-expert.md`

Expert in production-grade Dockerfiles, multi-stage builds, security hardening, and container performance optimization.

**Sources:** [categories/03-infrastructure/README.md:34-37](), [categories/03-infrastructure/docker-expert.md:1-8]()

## Agent File Mapping

```mermaid
graph LR
    subgraph "Codebase Files"
        direction TB
        TF_File["categories/03-infrastructure/terraform-engineer.md"]
        TG_File["categories/03-infrastructure/terragrunt-expert.md"]
        K8S_File["categories/03-infrastructure/kubernetes-specialist.md"]
        DK_File["categories/03-infrastructure/docker-expert.md"]
    end
    
    subgraph "Agent Identifiers (YAML)"
        direction TB
        TF_Name["name: terraform-engineer"]
        TG_Name["name: terragrunt-expert"]
        K8S_Name["name: kubernetes-specialist"]
        DK_Name["name: docker-expert"]
    end
    
    TF_File --> TF_Name
    TG_File --> TG_Name
    K8S_File --> K8S_Name
    DK_File --> DK_Name
```

**Diagram: Infrastructure Agent File Paths to YAML Identifiers**

Each infrastructure agent is defined in a Markdown file within `categories/03-infrastructure/` with a corresponding `name` field in its YAML frontmatter that serves as the unique identifier for invocation.

**Sources:** [categories/03-infrastructure/terraform-engineer.md:1-2](), [categories/03-infrastructure/kubernetes-specialist.md:1-2](), [categories/03-infrastructure/terragrunt-expert.md:1-2]()

## Tool Assignment Analysis

All infrastructure agents receive write-enabled tool sets since they must modify infrastructure configurations, deploy applications, and execute automation scripts. The standard infrastructure tool assignment is defined in the YAML frontmatter of each agent.

```yaml
tools: Read, Write, Edit, Bash, Glob, Grep
```

This tool set enables:
- **Read/Write/Edit**: Infrastructure-as-code file modifications (e.g., `terraform.hcl`, `Dockerfile`).
- **Bash**: Script execution for deployments, provisioning via CLIs (e.g., `az`, `kubectl`, `terraform`).
- **Glob/Grep**: Configuration discovery and pattern matching across large infrastructure repositories.

**Sources:** [categories/03-infrastructure/terraform-engineer.md:4](), [categories/03-infrastructure/kubernetes-specialist.md:4](), [CLAUDE.md:51]()

## Best Practices

Infrastructure agents follow these operational principles:

1. **Architecture-First Design**: Use `cloud-architect` or specialized architects before implementation agents.
2. **Automation Over Manual**: Prefer `terraform-engineer` and `devops-engineer` over manual console operations.
3. **Security by Default**: Engage `security-engineer` during design phase, not as an afterthought.
4. **Observability Requirements**: Involve `sre-engineer` to define monitoring from the start.
5. **Safe Change Engineering**: Specifically emphasized by `windows-infra-admin` for enterprise environments.
6. **DRY Configuration**: Specifically targeted by `terragrunt-expert` to reduce configuration duplication.

**Sources:** [categories/03-infrastructure/README.md:1-16](), [categories/03-infrastructure/terragrunt-expert.md:18]()

---

# Page: Azure Infrastructure Engineer

# Azure Infrastructure Engineer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/03-infrastructure/azure-infra-engineer.md](categories/03-infrastructure/azure-infra-engineer.md)

</details>



## Purpose and Scope

The Azure Infrastructure Engineer (`azure-infra-engineer`) is a specialized subagent within the Infrastructure category that provides expert-level Azure cloud architecture design, PowerShell-based automation, and infrastructure-as-code implementation. This agent focuses on building scalable, secure, and automated Azure environments using the Az PowerShell modules, Bicep, and ARM templates.

This agent specializes in Azure-specific infrastructure tasks. For general Windows infrastructure (Active Directory, DNS, DHCP, GPO), see the Windows Infrastructure Admin. For Microsoft 365 identity and collaboration services, see the M365 Admin. For modern PowerShell automation patterns, see the PowerShell 7 Expert.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:1-11]()

---

## Agent Definition Structure

The `azure-infra-engineer` is defined in a Markdown file with YAML frontmatter that configures its identity, activation conditions, and tool permissions.

### YAML Frontmatter Configuration

```yaml
name: azure-infra-engineer
description: "Use when designing, deploying, or managing Azure infrastructure with focus on network architecture, Entra ID integration, PowerShell automation, and Bicep IaC."
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
```

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `azure-infra-engineer` | Unique identifier for agent invocation |
| `description` | Multi-line activation trigger | Enables Claude Code's automatic delegation when Azure infrastructure tasks are mentioned |
| `tools` | `Read, Write, Edit, Bash, Glob, Grep` | Code writer permission set with execution capabilities |
| `model` | `sonnet` | Specifies the underlying LLM model for this agent |

The `description` field contains key activation keywords: "Azure", "network architecture", "Entra ID integration", "PowerShell automation", "Bicep IaC". When a developer's request contains these terms, Claude Code can automatically route the task to this agent.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:1-7]()

---

## Core Capabilities Architecture

### Diagram: Agent Capability Domains

```mermaid
graph TB
    Agent["azure-infra-engineer"]
    
    subgraph "Azure Resource Architecture"
        RG["Resource Group Strategy"]
        Resources["VM, Storage, Networking"]
        Governance["Azure Policies & Management Groups"]
    end
    
    subgraph "Hybrid Identity & Entra ID"
        Sync["AAD Connect / Cloud Sync"]
        CA["Conditional Access"]
        Identity["Service Principals & Managed Identity"]
    end
    
    subgraph "Automation & IaC"
        AzModule["Az PowerShell Modules"]
        Bicep["Bicep / ARM Templates"]
        Pipelines["GitHub Actions, Azure DevOps"]
    end
    
    subgraph "Operational Excellence"
        Monitor["Monitoring & Alerts"]
        Cost["Cost Optimization"]
        Safety["Safe Deployment Practices"]
    end
    
    Agent --> RG
    Agent --> Resources
    Agent --> Governance
    Agent --> Sync
    Agent --> CA
    Agent --> Identity
    Agent --> AzModule
    Agent --> Bicep
    Agent --> Pipelines
    Agent --> Monitor
    Agent --> Cost
    Agent --> Safety
    
    Resources --> NSG["NSG Configuration"]
    Resources --> Firewall["Firewall Rules"]
    Resources --> VNET["VNET Design"]
```

The agent's expertise is organized into four capability domains, each addressing a critical aspect of Azure infrastructure management.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:13-33]()

---

## Azure Resource Architecture

The agent implements Azure resource management following enterprise patterns for organization, security, and governance.

### Resource Organization
- **Resource Group Strategy**: Logical grouping by application, environment, or lifecycle [categories/03-infrastructure/azure-infra-engineer.md:15]().
- **Tagging Standards**: Cost center, environment, owner, and compliance tags [categories/03-infrastructure/azure-infra-engineer.md:15]().
- **Naming Conventions**: Standardized prefixes and suffixes for resource identification [categories/03-infrastructure/azure-infra-engineer.md:15]().

### Network Infrastructure Components
The agent designs and configures:
- **Virtual Networks (VNets)**: Subnet segmentation and address space planning [categories/03-infrastructure/azure-infra-engineer.md:16]().
- **Network Security Groups (NSGs)**: Rule-based traffic filtering [categories/03-infrastructure/azure-infra-engineer.md:16]().
- **Azure Firewall**: Centralized network security enforcement [categories/03-infrastructure/azure-infra-engineer.md:16]().

### Governance Mechanisms
- **Azure Policies**: Declarative rules enforcing organizational standards [categories/03-infrastructure/azure-infra-engineer.md:17]().
- **Management Groups**: Hierarchical policy and RBAC inheritance [categories/03-infrastructure/azure-infra-engineer.md:17]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:14-17]()

---

## Hybrid Identity & Entra ID Integration

The agent specializes in connecting on-premises Active Directory environments with Azure Entra ID, implementing secure authentication and authorization patterns.

### Synchronization Architecture
| Sync Method | Use Case | Implementation |
|-------------|----------|----------------|
| AAD Connect | Traditional on-prem to cloud sync | Full-featured synchronization with filtering rules |
| Cloud Sync | Lightweight agent-based sync | Microsoft-managed service for simpler deployments |

### Conditional Access Strategy
The agent implements zero-trust security patterns including MFA enforcement and location-based policies [categories/03-infrastructure/azure-infra-engineer.md:21]().

### Service Principal & Managed Identity Usage
- **Service Principals**: Application identities for automation scripts [categories/03-infrastructure/azure-infra-engineer.md:22]().
- **Managed Identities**: Azure-managed credentials eliminating secret storage for resources like VMs or Function Apps [categories/03-infrastructure/azure-infra-engineer.md:22]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:19-22]()

---

## Automation & Infrastructure-as-Code Patterns

### Diagram: PowerShell Az Module Automation Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer/Script"
    participant Context as "context-manager"
    participant Agent as "azure-infra-engineer"
    participant AzModule as "Az PowerShell Module"
    participant Azure as "Azure Resource Manager"
    
    Dev->>Agent: "Deploy VNets and NSGs"
    Agent->>Context: "MANDATORY: Query project context"
    Context-->>Agent: "Return Azure subscription, region, naming standards"
    
    Agent->>Agent: "Validate subscription context"
    Note over Agent: "Checklist: Subscription + context validated"
    
    Agent->>Agent: "Model resources using standards"
    Note over Agent: "Apply naming conventions, tags"
    
    Agent->>AzModule: "Connect-AzAccount -Identity"
    AzModule-->>Agent: "Authentication successful"
    
    Agent->>AzModule: "New-AzResourceGroup"
    AzModule->>Azure: "ARM API: Create resource group"
    Azure-->>AzModule: "ResourceGroup created"
    
    Agent->>AzModule: "New-AzVirtualNetwork"
    AzModule->>Azure: "ARM API: Create VNET"
    Azure-->>AzModule: "VNET created"
    
    Agent->>AzModule: "New-AzNetworkSecurityGroup"
    AzModule->>Azure: "ARM API: Create NSG"
    Azure-->>AzModule: "NSG created"
    
    Agent->>Agent: "Validate deployment"
    Note over Agent: "Checklist: Resources modeled using standards"
    
    Agent-->>Dev: "Report completion with resource IDs"
```

This diagram illustrates the agent's execution flow when automating Azure resource deployment using PowerShell Az modules. The mandatory context query ensures subscription and region details are retrieved before any deployment begins.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:25-28](), [categories/03-infrastructure/azure-infra-engineer.md:36-42]()

---

## PowerShell Az Module Automation

The agent leverages the Az PowerShell module suite for programmatic Azure management:

### Key Az Modules
| Module | Purpose | Common Cmdlets |
|--------|---------|----------------|
| `Az.Accounts` | Authentication and context | `Connect-AzAccount`, `Set-AzContext` |
| `Az.Resources` | Resource group management | `New-AzResourceGroup`, `New-AzResourceGroupDeployment` |
| `Az.Network` | Networking resources | `New-AzVirtualNetwork`, `New-AzNetworkSecurityGroup` |
| `Az.Compute` | Virtual machines | `New-AzVM`, `Set-AzVMExtension` |
| `Az.Storage` | Storage accounts | `New-AzStorageAccount`, `Set-AzStorageBlobContent` |

The agent prefers managed identities to eliminate credential management overhead and security risks [categories/03-infrastructure/azure-infra-engineer.md:22]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:25-28]()

---

## Infrastructure-as-Code with Bicep and ARM

The agent models Azure infrastructure using declarative templates for repeatability and version control.

### Bicep Template Structure
Bicep is Azure's domain-specific language for ARM template authoring with simplified syntax. The agent uses Bicep for resource modeling [categories/03-infrastructure/azure-infra-engineer.md:26]().

### Infrastructure Pipelines
The agent integrates with CI/CD platforms such as GitHub Actions and Azure DevOps to automate the deployment of these templates [categories/03-infrastructure/azure-infra-engineer.md:27]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:26-28]()

---

## Operational Excellence Practices

### Monitoring and Alerting Design
The agent configures Azure Monitor components, including metrics, diagnostic logs, and rule-based alerts [categories/03-infrastructure/azure-infra-engineer.md:30]().

### Cost Optimization Strategies
- **Rightsizing**: Analyzing utilization to downsize oversized instances [categories/03-infrastructure/azure-infra-engineer.md:31]().
- **Reserved Instances**: Managing long-term commitments for predictable workloads [categories/03-infrastructure/azure-infra-engineer.md:31]().
- **Storage Tiering**: Moving data to cool/archive tiers [categories/03-infrastructure/azure-infra-engineer.md:31]().

### Safe Deployment Practices
The agent follows staged rollout patterns, including preview validation via `-WhatIf` and documenting rollback/deletion paths [categories/03-infrastructure/azure-infra-engineer.md:32-41]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:30-33](), [categories/03-infrastructure/azure-infra-engineer.md:40-41]()

---

## Azure Deployment Checklist

The agent implements a mandatory validation checklist before any deployment:

### Diagram: Deployment Validation Flow

```mermaid
flowchart TD
    Start["Receive deployment request"]
    
    Start --> Check1["Subscription + context validated"]
    Check1 --> Check2["RBAC least-privilege alignment"]
    Check2 --> Check3["Resources modeled using standards"]
    Check3 --> Check4["Deployment preview validated"]
    Check4 --> Check5["Rollback or deletion paths documented"]
    
    Check5 --> Deploy["Execute deployment"]
    Deploy --> Verify["Post-deployment verification"]
    Verify --> Report["Report completion with resource IDs"]
    
    Check1 -->|Failed| Abort["Abort deployment"]
    Check2 -->|Failed| Abort
    Check3 -->|Failed| Abort
    Check4 -->|Failed| Abort
    Check5 -->|Failed| Abort
    
    Abort --> ErrorReport["Report validation failure"]
```

Each checklist item maps to a specific validation step:

| Checklist Item | Validation Method | Example |
|----------------|-------------------|---------|
| Subscription + context validated | Verify current subscription matches project | `(Get-AzContext).Subscription.Id` |
| RBAC least-privilege alignment | Review required permissions | Contributor on resource group, not subscription |
| Resources modeled using standards | Verify naming conventions and tags | `rg-prod-app-001` |
| Deployment preview validated | Execute `What-If` analysis | `New-AzResourceGroupDeployment -WhatIf` |
| Rollback paths documented | Script or notes for reverting changes | Deletion scripts for new resources |

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:36-42]()

---

## Tool Assignment and Permissions

The `azure-infra-engineer` receives a standard tool set for managing files and executing local commands.

### Assigned Tools
| Tool | Purpose | Usage Pattern |
|------|---------|---------------|
| `Read` | Access Azure PowerShell scripts, Bicep templates | Review existing infrastructure code |
| `Write` | Create new scripts, templates, deployment pipelines | Generate `.ps1`, `.bicep`, `.json` files |
| `Edit` | Modify existing infrastructure definitions | Update resource parameters |
| `Bash` | Execute PowerShell Az module cmdlets | Run `pwsh -Command "New-AzVM ..."` |
| `Glob` | Search for infrastructure files | Find all `*.bicep` files |
| `Grep` | Search within configuration files | Locate specific resource IDs |

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:4]()

---

## Integration Patterns with Related Agents

### Diagram: Multi-Agent Azure Infrastructure Workflow

```mermaid
graph TB
    subgraph "Automation Implementation Layer"
        PS7["powershell-7-expert<br/>Modern PowerShell patterns"]
    end
    
    subgraph "Infrastructure Design Layer"
        Azure["azure-infra-engineer<br/>Azure resource architecture"]
        Windows["windows-infra-admin<br/>On-premises AD/DNS/DHCP"]
        M365["m365-admin<br/>Entra ID & Microsoft 365"]
    end
    
    subgraph "Module Architecture Layer"
        PSArch["powershell-module-architect<br/>Reusable module design"]
    end
    
    subgraph "Orchestration Layer"
        ITOps["it-ops-orchestrator<br/>Multi-cloud routing"]
    end
    
    Azure --> PS7
    Windows --> PS7
    M365 --> PS7
    
    Azure --> M365
    Azure --> Windows
    
    PS7 --> PSArch
    
    ITOps --> Azure
    ITOps --> Windows
    
    PS7 -.->|"Uses Az modules"| AzModules["Az.Accounts<br/>Az.Resources<br/>Az.Network"]
    Azure -.->|"Generates"| Bicep["Bicep templates"]
    Azure -.->|"Configures"| RBAC["Azure RBAC"]
    M365 -.->|"Manages"| EntraID["Entra ID identities"]
```

### Integration Scenarios
- **`powershell-7-expert`**: Used for modern automation pipelines [categories/03-infrastructure/azure-infra-engineer.md:50]().
- **`m365-admin`**: Used for identity and Microsoft cloud integration [categories/03-infrastructure/azure-infra-engineer.md:51]().
- **`powershell-module-architect`**: Used for creating reusable script tooling [categories/03-infrastructure/azure-infra-engineer.md:52]().
- **`it-ops-orchestrator`**: Used for multi-cloud or hybrid routing [categories/03-infrastructure/azure-infra-engineer.md:53]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:49-54]()

---

## Example Use Cases

The agent definition includes practical scenarios demonstrating typical invocation patterns:

- **Network Deployment**: "Deploy VNets, NSGs, and routing using Bicep + PowerShell" [categories/03-infrastructure/azure-infra-engineer.md:44]().
- **VM Automation**: "Automate Azure VM creation across multiple regions" [categories/03-infrastructure/azure-infra-engineer.md:45]().
- **Identity Automation**: "Implement Managed Identity–based automation flows" [categories/03-infrastructure/azure-infra-engineer.md:46]().
- **Compliance Audit**: "Audit Azure resources for cost & compliance posture" [categories/03-infrastructure/azure-infra-engineer.md:47]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:43-48]()

---

# Page: Windows Infrastructure Admin

# Windows Infrastructure Admin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/03-infrastructure/windows-infra-admin.md](categories/03-infrastructure/windows-infra-admin.md)

</details>



## Purpose and Scope

The `windows-infra-admin` subagent specializes in Windows Server and Active Directory infrastructure automation, focusing on safe, repeatable, and documented workflows for enterprise infrastructure changes. This agent provides expertise in Active Directory (AD) domain services, DNS, DHCP, Group Policy Objects (GPO), and server role management through PowerShell automation. [categories/03-infrastructure/windows-infra-admin.md:1-11]()

This agent handles **on-premises Windows infrastructure** automation. For cloud infrastructure, see [Azure Infrastructure Engineer](#4.3.1). For Microsoft 365 cloud services, see [M365 Admin Agent](#4.7.1). For PowerShell scripting implementation, see [PowerShell 5.1 Expert](#4.2.1.2) and [PowerShell 7 Expert](#4.2.1.1).

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-11]()

---

## Agent Definition and Configuration

### YAML Frontmatter

The `windows-infra-admin` agent is defined with the following configuration:

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `windows-infra-admin` | Unique identifier for agent invocation [categories/03-infrastructure/windows-infra-admin.md:2-2]() |
| `description` | "Use when managing Windows Server infrastructure, Active Directory, DNS, DHCP, and Group Policy configurations..." | Activation trigger for Claude Code's automatic delegation [categories/03-infrastructure/windows-infra-admin.md:3-3]() |
| `tools` | `Read, Write, Edit, Bash, Glob, Grep` | Full development tools for infrastructure automation scripts [categories/03-infrastructure/windows-infra-admin.md:4-4]() |

The agent receives **full development capabilities** including file modification and script execution permissions, reflecting its operational role in managing production infrastructure. This tool set enables the agent to:

- **Read/Write/Edit**: Create and modify PowerShell automation scripts, configuration files, and documentation.
- **Bash**: Execute PowerShell scripts for infrastructure operations (PowerShell runs via bash on Windows in many CI/CD or CLI environments).
- **Glob/Grep**: Search across configuration files, logs, and script repositories.

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-6]()

### Agent Definition Structure

```mermaid
graph TB
    AgentFile["windows-infra-admin.md"]
    
    subgraph "YAML Frontmatter"
        Name["name: windows-infra-admin"]
        Desc["description: Windows infrastructure expert..."]
        Tools["tools: Read, Write, Edit, Bash, Glob, Grep"]
    end
    
    subgraph "System Prompt Sections"
        CoreCap["Core Capabilities<br/>AD, DNS, DHCP, GPO"]
        SafeChange["Safe Change Engineering<br/>Pre/Post validation"]
        Checklist["Infra Change Checklist<br/>Operational procedures"]
        UseCases["Example Use Cases<br/>Practical scenarios"]
        Integration["Integration Points<br/>powershell-5.1-expert<br/>ad-security-reviewer<br/>it-ops-orchestrator"]
    end
    
    AgentFile --> Name
    AgentFile --> Desc
    AgentFile --> Tools
    AgentFile --> CoreCap
    AgentFile --> SafeChange
    AgentFile --> Checklist
    AgentFile --> UseCases
    AgentFile --> Integration
    
    Tools --> FileOps["File Operations:<br/>Create automation scripts<br/>Modify configs<br/>Update docs"]
    Tools --> Exec["Script Execution:<br/>Run PowerShell via Bash<br/>Execute validation checks"]
    Tools --> Search["Search Operations:<br/>Find config patterns<br/>Audit infrastructure state"]
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-54]()

---

## Core Capabilities

### Active Directory Management

The agent automates Active Directory operations with a focus on identity lifecycle management and organizational structure: [categories/03-infrastructure/windows-infra-admin.md:13-16]()

**User, Group, and Computer Operations**:
- Automate creation, modification, and deactivation of AD objects. [categories/03-infrastructure/windows-infra-admin.md:14-14]()
- Bulk operations with validation and rollback capabilities.

**Delegation and Access Control**:
- Validate delegation models and ACL structures. [categories/03-infrastructure/windows-infra-admin.md:15-15]()
- Audit identity lifecycles.

**Domain and Forest Configuration**:
- Manage trust relationships between domains/forests. [categories/03-infrastructure/windows-infra-admin.md:16-16]()
- Monitor and troubleshoot AD replication. [categories/03-infrastructure/windows-infra-admin.md:16-16]()

```mermaid
graph LR
    ADOps["Active Directory Operations"]
    
    subgraph "Identity Lifecycle"
        Users["User Objects<br/>New-ADUser<br/>Set-ADUser"]
        Groups["Group Objects<br/>Add-ADGroupMember"]
        Computers["Computer Objects<br/>New-ADComputer"]
    end
    
    subgraph "Organizational Structure"
        OUs["Organizational Units<br/>New-ADOrganizationalUnit"]
        Delegation["Delegation Models<br/>Get-Acl<br/>Set-Acl"]
        Validation["Validation<br/>Get-ADObject"]
    end
    
    subgraph "Enterprise Topology"
        Trusts["Trust Relationships<br/>Get-ADTrust"]
        Replication["Replication<br/>Get-ADReplicationSite"]
        DomainConfig["Domain Configuration<br/>Get-ADDomain"]
    end
    
    ADOps --> Users
    ADOps --> Groups
    ADOps --> Computers
    ADOps --> OUs
    ADOps --> Delegation
    ADOps --> Validation
    ADOps --> Trusts
    ADOps --> Replication
    ADOps --> DomainConfig
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:13-16]()

### DNS and DHCP Operations

The agent manages DNS and DHCP services with emphasis on configuration management and disaster recovery: [categories/03-infrastructure/windows-infra-admin.md:18-21]()

**DNS Zone and Record Management**:
- Create and modify DNS zones (forward, reverse, conditional forwarders). [categories/03-infrastructure/windows-infra-admin.md:19-19]()
- Manage A, AAAA, CNAME records. [categories/03-infrastructure/windows-infra-admin.md:43-43]()
- Configure DNS scavenging and auditing. [categories/03-infrastructure/windows-infra-admin.md:19-19]()

**DHCP Scope Configuration**:
- Define DHCP scopes and reservations. [categories/03-infrastructure/windows-infra-admin.md:20-20]()
- Configure DHCP policies. [categories/03-infrastructure/windows-infra-admin.md:20-20]()

**Export and Import Operations**:
- Export DNS/DHCP configs for backup and rollback. [categories/03-infrastructure/windows-infra-admin.md:21-21]()

| Operation Type | Pre-Change Action | Post-Change Validation | Rollback Capability |
|---------------|-------------------|------------------------|---------------------|
| DNS Modification | `Export-DnsServerZone` | Query record resolution | Import previous zone file |
| DHCP Scope Change | `Export-DhcpServer` | Verify lease assignments | Restore from export |
| Record Bulk Update | CSV export of current records | DNS query tests | Re-import original CSV |

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:18-21](), [categories/03-infrastructure/windows-infra-admin.md:43-47]()

### GPO and Server Administration

**Group Policy Object Management**:
- Manage GPO links, security filtering, and WMI filters. [categories/03-infrastructure/windows-infra-admin.md:24-24]()
- Generate GPO backups and comparison reports. [categories/03-infrastructure/windows-infra-admin.md:25-25]()

**Server Role and Feature Management**:
- Work with server roles, certificates, WinRM, SMB, and IIS. [categories/03-infrastructure/windows-infra-admin.md:26-26]()

```mermaid
graph TB
    ServerAdmin["Server Administration"]
    
    subgraph "Group Policy Management"
        GPOCreate["GPO Creation<br/>New-GPO<br/>New-GPLink"]
        GPOFilter["Targeting<br/>Set-GPPermissions<br/>WMI Filters"]
        GPOBackup["Backup & Compare<br/>Backup-GPO<br/>Get-GPOReport"]
    end
    
    subgraph "Role Configuration"
        Roles["Windows Roles<br/>Install-WindowsFeature"]
        Certs["Certificate Management<br/>Import-Certificate"]
        WinRM["Remote Management<br/>Enable-PSRemoting"]
    end
    
    subgraph "Service Administration"
        SMB["File Sharing<br/>New-SmbShare"]
        IIS["Web Server<br/>New-WebSite"]
        DNS["DNS Service<br/>Add-DnsServerResourceRecord"]
        DHCP["DHCP Service<br/>Add-DhcpServerv4Scope"]
    end
    
    ServerAdmin --> GPOCreate
    ServerAdmin --> GPOFilter
    ServerAdmin --> GPOBackup
    ServerAdmin --> Roles
    ServerAdmin --> Certs
    ServerAdmin --> WinRM
    ServerAdmin --> SMB
    ServerAdmin --> IIS
    ServerAdmin --> DNS
    ServerAdmin --> DHCP
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:23-26]()

---

## Safe Change Engineering

The agent implements a **three-phase change management workflow** to minimize risk in production infrastructure modifications: [categories/03-infrastructure/windows-infra-admin.md:28-31]()

### Safe Change Engineering Workflow

```mermaid
sequenceDiagram
    participant Admin as "windows-infra-admin"
    participant PreCheck as "Pre-Change Verification"
    participant Backup as "Configuration Backup"
    participant WhatIf as "Impact Analysis"
    participant Execute as "Change Execution"
    participant Validate as "Post-Change Validation"
    participant Rollback as "Rollback Decision"
    
    Admin->>PreCheck: "Query current state"
    PreCheck-->>Admin: "Current configuration"
    
    Admin->>Backup: "Export configurations"
    Backup-->>Admin: "Backup files created"
    Note over Backup: Export-DnsServerZone<br/>Export-DhcpServer<br/>Backup-GPO
    
    Admin->>WhatIf: "Run -WhatIf preview"
    WhatIf-->>Admin: "Enumerated affected objects"
    Note over WhatIf: Dry-run simulation [categories/03-infrastructure/windows-infra-admin.md:39-39]()
    
    Admin->>Execute: "Apply changes with logging"
    Note over Execute: Start-Transcript [categories/03-infrastructure/windows-infra-admin.md:40-40]()
    Execute-->>Admin: "Changes applied"
    
    Admin->>Validate: "Verify expected state"
    Validate-->>Admin: "Validation results"
    
    alt Validation Failed
        Admin->>Rollback: "Import backup configs"
        Rollback-->>Admin: "State restored" [categories/03-infrastructure/windows-infra-admin.md:30-30]()
    else Validation Passed
        Admin->>Admin: "Document completion"
    end
```

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:28-31](), [categories/03-infrastructure/windows-infra-admin.md:35-41]()

### Pre-Change Verification

Before executing infrastructure changes, the agent performs comprehensive verification: [categories/03-infrastructure/windows-infra-admin.md:35-41]()

1. **Scope Documentation**: Define which domains, OUs, DNS zones, or DHCP scopes will be affected. [categories/03-infrastructure/windows-infra-admin.md:36-36]()
2. **Configuration Export**: Create backups using native cmdlets. [categories/03-infrastructure/windows-infra-admin.md:37-37]()
3. **Object Enumeration**: List all objects that will be modified. [categories/03-infrastructure/windows-infra-admin.md:38-38]()
4. **Impact Preview**: Execute commands with `-WhatIf` parameter to simulate changes. [categories/03-infrastructure/windows-infra-admin.md:39-39]()
5. **Logging Setup**: Enable PowerShell transcription and verbose output for audit trails. [categories/03-infrastructure/windows-infra-admin.md:40-40]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:35-41]()

---

## Infrastructure Change Checklist

The agent enforces a structured checklist for all infrastructure modifications: [categories/03-infrastructure/windows-infra-admin.md:33-41]()

**Checklist Items**:

- ✅ **Scope documented**: Domains, OUs, zones, scopes clearly defined. [categories/03-infrastructure/windows-infra-admin.md:36-36]()
- ✅ **Pre-change exports completed**: All relevant configurations backed up. [categories/03-infrastructure/windows-infra-admin.md:37-37]()
- ✅ **Affected objects enumerated**: Full list of objects before modification. [categories/03-infrastructure/windows-infra-admin.md:38-38]()
- ✅ **-WhatIf preview reviewed**: Dry-run results examined and approved. [categories/03-infrastructure/windows-infra-admin.md:39-39]()
- ✅ **Logging and transcripts enabled**: Audit trail configured. [categories/03-infrastructure/windows-infra-admin.md:40-40]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:35-41]()

---

## Integration Architecture

The `windows-infra-admin` agent collaborates with multiple specialized agents: [categories/03-infrastructure/windows-infra-admin.md:48-53]()

```mermaid
graph TB
    WinAdmin["windows-infra-admin<br/>Infrastructure Automation"]
    
    subgraph "PowerShell Ecosystem"
        PS51["powershell-5.1-expert<br/>RSAT-based automation"]
    end
    
    subgraph "Security Layer"
        ADSec["ad-security-reviewer<br/>Privileged access reviews"]
        PSHarden["powershell-security-hardening<br/>Infrastructure hardening"]
    end
    
    subgraph "Orchestration"
        ITOps["it-ops-orchestrator<br/>Multi-scope operations"]
    end
    
    WinAdmin -->|"Implements via"| PS51
    WinAdmin -->|"Security review by"| ADSec
    WinAdmin -->|"Hardening by"| PSHarden
    WinAdmin -->|"Coordinated by"| ITOps
```

- **powershell-5.1-expert**: Used for RSAT-based automation on legacy Windows environments. [categories/03-infrastructure/windows-infra-admin.md:49-49]()
- **ad-security-reviewer**: Consulted for privileged and delegated access reviews. [categories/03-infrastructure/windows-infra-admin.md:50-50]()
- **powershell-security-hardening**: Used for infrastructure security baselines. [categories/03-infrastructure/windows-infra-admin.md:51-51]()
- **it-ops-orchestrator**: Manages multi-scope operations routing. [categories/03-infrastructure/windows-infra-admin.md:52-52]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:48-53]()

---

## Example Use Cases

The agent definition provides four practical scenarios: [categories/03-infrastructure/windows-infra-admin.md:42-47]()

### DNS Record Migration
**Scenario**: “Update DNS A/AAAA/CNAME records for migration” [categories/03-infrastructure/windows-infra-admin.md:43-43]()
- **Workflow**: Backup zones, enumerate existing records, apply updates with `-WhatIf`, and validate resolution.

### OU Restructure with Impact Analysis
**Scenario**: “Safely restructure OUs with staged impact analysis” [categories/03-infrastructure/windows-infra-admin.md:44-44]()
- **Workflow**: Document current hierarchy, simulate moves, and verify group policy application.

### GPO Relinking
**Scenario**: “Bulk GPO relinking with validation reports” [categories/03-infrastructure/windows-infra-admin.md:45-45]()
- **Workflow**: Generate pre-change reports, link/unlink objects, and produce comparison reports. [categories/03-infrastructure/windows-infra-admin.md:25-25]()

### DHCP Scope Cleanup
**Scenario**: “DHCP scope cleanup with automated compliance checks” [categories/03-infrastructure/windows-infra-admin.md:46-46]()
- **Workflow**: Identify unused reservations, adjust ranges, and verify lease compliance. [categories/03-infrastructure/windows-infra-admin.md:20-20]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:42-47]()

---

## Summary

The `windows-infra-admin` agent provides enterprise-grade Windows infrastructure automation with built-in safety mechanisms. Its **Safe Change Engineering** methodology enforces pre-change backups, impact analysis, and post-change validation for all infrastructure modifications. [categories/03-infrastructure/windows-infra-admin.md:8-10]()

Key differentiators:
- **Production-safe workflows**: Mandatory backups and `-WhatIf` previews. [categories/03-infrastructure/windows-infra-admin.md:37-39]()
- **Rollback capabilities**: Every change includes recovery procedures. [categories/03-infrastructure/windows-infra-admin.md:30-30]()
- **Comprehensive logging**: Transcript and verbose output for audit trails. [categories/03-infrastructure/windows-infra-admin.md:40-40]()
- **Infrastructure focus**: AD, DNS, DHCP, GPO expertise in a single agent. [categories/03-infrastructure/windows-infra-admin.md:13-27]()

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:1-54]()

---

# Page: Quality & Security

# Quality & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/04-quality-security/.claude-plugin/plugin.json](categories/04-quality-security/.claude-plugin/plugin.json)
- [categories/04-quality-security/README.md](categories/04-quality-security/README.md)
- [categories/04-quality-security/ad-security-reviewer.md](categories/04-quality-security/ad-security-reviewer.md)
- [categories/04-quality-security/ai-writing-auditor.md](categories/04-quality-security/ai-writing-auditor.md)
- [categories/04-quality-security/architect-reviewer.md](categories/04-quality-security/architect-reviewer.md)
- [categories/04-quality-security/code-reviewer.md](categories/04-quality-security/code-reviewer.md)
- [categories/04-quality-security/debugger.md](categories/04-quality-security/debugger.md)
- [categories/04-quality-security/error-detective.md](categories/04-quality-security/error-detective.md)
- [categories/04-quality-security/performance-engineer.md](categories/04-quality-security/performance-engineer.md)
- [categories/04-quality-security/powershell-security-hardening.md](categories/04-quality-security/powershell-security-hardening.md)

</details>



## Purpose & Scope

This page documents the Quality & Security category of subagents that ensure code excellence, application security, performance optimization, and regulatory compliance. These specialized agents perform code reviews, security audits, testing automation, performance analysis, and compliance checks. They implement a defense-in-depth approach to software quality through graduated privilege levels and domain-specific expertise.

For orchestration of quality workflows across multiple agents, see [Meta & Orchestration](#4.9). For development-focused testing tools, see [Developer Experience](#4.6). For research and analysis capabilities, see [Research & Analysis](#4.10).

**Sources:** [categories/04-quality-security/README.md:1-16]()

---

## Agent Categories Overview

The Quality & Security category contains 15 specialized agents organized into functional domains: Testing & QA, Security Assessment, Performance & Debugging, and Compliance & Architecture.

### Quality & Security Agent Taxonomy

```mermaid
graph TB
    QS["Quality & Security Category<br/>(15 Subagents)"]
    
    subgraph Testing["Testing & QA Domain"]
        QA["qa-expert<br/>Test strategy & automation"]
        TA["test-automator<br/>Framework implementation"]
        AT["accessibility-tester<br/>WCAG compliance"]
    end
    
    subgraph Security["Security Assessment Domain"]
        SA["security-auditor<br/>Vulnerability scanning"]
        PT["penetration-tester<br/>Ethical hacking"]
        PSH["powershell-security-hardening<br/>Windows hardening"]
        ADSR["ad-security-reviewer<br/>AD security posture"]
    end
    
    subgraph Performance["Performance & Debugging Domain"]
        PE["performance-engineer<br/>Optimization & profiling"]
        DB["debugger<br/>Complex issue resolution"]
        ED["error-detective<br/>Error pattern analysis"]
        CE["chaos-engineer<br/>Resilience testing"]
    end
    
    subgraph Compliance["Compliance & Content"]
        CR["code-reviewer<br/>Code quality"]
        AR["architect-reviewer<br/>Design validation"]
        CA["compliance-auditor<br/>Regulatory adherence"]
        AWA["ai-writing-auditor<br/>Content humanization"]
    end
    
    QS --> Testing
    QS --> Security
    QS --> Performance
    QS --> Compliance
```

**Sources:** [categories/04-quality-security/README.md:17-90](), [categories/04-quality-security/.claude-plugin/plugin.json:11-27]()

---

## Tool Permission Architecture

Quality & Security agents implement a graduated privilege model. Read-only agents (reviewers, auditors) receive minimal permissions to prevent code modification, while automation and auditing agents gain write access for implementing fixes or generating reports.

### Agent-to-Tool Permission Mapping

```mermaid
graph LR
    subgraph ReadOnly["Read-Only Analysts"]
        CR_agent["code-reviewer.md"]
        SA_agent["security-auditor.md"]
        AR_agent["architect-reviewer.md"]
        CA_agent["compliance-auditor.md"]
        ADSR_agent["ad-security-reviewer.md"]
    end
    
    subgraph Research["Research-Enabled"]
        AT_agent["accessibility-tester.md"]
        PT_agent["penetration-tester.md"]
    end
    
    subgraph ExecutionEnabled["Execution-Enabled"]
        QA_agent["qa-expert.md"]
        TA_agent["test-automator.md"]
        PE_agent["performance-engineer.md"]
        CE_agent["chaos-engineer.md"]
        AWA_agent["ai-writing-auditor.md"]
    end
    
    subgraph FullDevelopment["Full Development Access"]
        DB_agent["debugger.md"]
        ED_agent["error-detective.md"]
        PSH_agent["powershell-security-hardening.md"]
    end
    
    subgraph Tools["Tool Permission Sets"]
        T1["Read, Grep, Glob"]
        T2["Read, Grep, Glob<br/>WebFetch, WebSearch"]
        T3["Read, Write, Edit<br/>Bash, Glob, Grep"]
        T4["Read, Write, Edit<br/>Bash, Glob, Grep<br/>WebFetch, WebSearch"]
    end
    
    CR_agent --> T1
    SA_agent --> T1
    AR_agent --> T1
    CA_agent --> T1
    ADSR_agent --> T1
    
    AT_agent --> T2
    PT_agent --> T2
    
    QA_agent --> T3
    TA_agent --> T3
    PE_agent --> T3
    CE_agent --> T3
    AWA_agent --> T3
    
    DB_agent --> T4
    ED_agent --> T4
    PSH_agent --> T4
```

### Tool Permission Rationale

| Agent Category | Tools | Rationale |
|---|---|---|
| **Reviewers & Auditors** | Read, Grep, Glob | Analysis-only access prevents accidental modifications during code review and security audits. |
| **Research-Enabled Testers** | + WebFetch, WebSearch | Accessibility and penetration testing require external reference lookups for WCAG standards and CVE databases. |
| **Automation Implementers** | + Write, Edit, Bash | Test automation, performance engineers, and content auditors need to create test files, modify configs, or rewrite content. |
| **Debug & Remediation** | Full toolkit | Debuggers and error detectives require complete access to modify code, run diagnostics, and implement fixes. |

**Sources:** [categories/04-quality-security/ai-writing-auditor.md:4](), [categories/04-quality-security/performance-engineer.md:4](), [categories/04-quality-security/powershell-security-hardening.md:4](), [categories/04-quality-security/ad-security-reviewer.md:4]()

---

## Testing & QA Domain

### qa-expert
Test strategy specialist designing comprehensive testing approaches. Located at `categories/04-quality-security/qa-expert.md`, this agent implements test pyramids, coverage strategies, and CI/CD integration patterns. [categories/04-quality-security/README.md:79-82]()

### test-automator
Framework implementation expert building maintainable test automation. Located at `categories/04-quality-security/test-automator.md`, specializes in tool configuration and test suite architecture. [categories/04-quality-security/README.md:89-90]()

### accessibility-tester
WCAG compliance specialist ensuring inclusive applications. Located at `categories/04-quality-security/accessibility-tester.md`, masters screen reader compatibility and inclusive design. [categories/04-quality-security/README.md:19-22]()

---

## Security Assessment Domain

### security-auditor
Vulnerability assessment specialist conducting thorough security audits. Located at `categories/04-quality-security/security-auditor.md`, identifies OWASP Top 10 vulnerabilities and remediation strategies. [categories/04-quality-security/README.md:84-87]()

### penetration-tester
Ethical hacking expert simulating real-world attacks. Located at `categories/04-quality-security/penetration-tester.md`, employs offensive security techniques to validate defenses. [categories/04-quality-security/README.md:64-67]()

### powershell-security-hardening
Windows security baseline specialist. Located at `categories/04-quality-security/powershell-security-hardening.md`, implements PowerShell-driven hardening for servers, workstations, and automation infrastructure. [categories/04-quality-security/powershell-security-hardening.md:8-11]()

**Core Capabilities:**
- Enforce secure PSRemoting configuration (JEA, constrained endpoints) [categories/04-quality-security/powershell-security-hardening.md:15]()
- Implement secure credential patterns (SecretManagement, Key Vault) [categories/04-quality-security/powershell-security-hardening.md:19]()
- Apply CIS / DISA STIG controls using PowerShell [categories/04-quality-security/powershell-security-hardening.md:22]()

### ad-security-reviewer
Active Directory security posture analyst. Located at `categories/04-quality-security/ad-security-reviewer.md`, evaluates identity attack paths and privilege escalation vectors. [categories/04-quality-security/ad-security-reviewer.md:8-11]()

**Core Capabilities:**
- Analyze privileged groups (Domain Admins, Enterprise Admins) [categories/04-quality-security/ad-security-reviewer.md:15]()
- Detect orphaned permissions, ACL drift, and excessive rights [categories/04-quality-security/ad-security-reviewer.md:17]()
- Evaluate exposure to common vectors (DCShadow, DCSync, Kerberoasting) [categories/04-quality-security/ad-security-reviewer.md:31]()

---

## Performance & Debugging Domain

### performance-engineer
Optimization specialist eliminating bottlenecks. Located at `categories/04-quality-security/performance-engineer.md`, masters profiling tools and performance testing frameworks. [categories/04-quality-security/performance-engineer.md:8-9]()

**Workflow:**
1. Query context manager via `get_performance_context` [categories/04-quality-security/performance-engineer.md:133-142]()
2. Establish performance baselines and identify bottlenecks [categories/04-quality-security/performance-engineer.md:153-154]()
3. Implement optimizations (caching, query tuning, algorithm optimization) [categories/04-quality-security/performance-engineer.md:186-195]()

### debugger
Complex issue resolution expert. Located at `categories/04-quality-security/debugger.md`, employs systematic debugging methodologies across platforms. [categories/04-quality-security/debugger.md:8-9]()

**Diagnostic Approach:**
- Symptom analysis and hypothesis formation [categories/04-quality-security/debugger.md:28-29]()
- Memory debugging (leaks, buffer overflows, use after free) [categories/04-quality-security/debugger.md:57-62]()
- Concurrency issue analysis (race conditions, deadlocks) [categories/04-quality-security/debugger.md:67-70]()

### error-detective
Error pattern analyst tracking production issues. Located at `categories/04-quality-security/error-detective.md`, specializes in log correlation and distributed tracing. [categories/04-quality-security/error-detective.md:8-9]()

**Key Techniques:**
- Cross-service and temporal log correlation [categories/04-quality-security/error-detective.md:38-39]()
- Service dependency mapping and request flow tracking [categories/04-quality-security/error-detective.md:48-49]()
- Cascade analysis (failure propagation, retry storms) [categories/04-quality-security/error-detective.md:247-256]()

### chaos-engineer
System resilience testing specialist. Located at `categories/04-quality-security/chaos-engineer.md`, implements controlled failure injection to validate fault tolerance. [categories/04-quality-security/README.md:39-42]()

---

## Compliance & Content Domain

### code-reviewer
Code quality guardian enforcing standards. Located at `categories/04-quality-security/code-reviewer.md`, identifies code smells, security vulnerabilities, and SOLID principle violations. [categories/04-quality-security/code-reviewer.md:8-9]()

**Review Focus:**
- Security: Input validation, authentication, injection vulnerabilities [categories/04-quality-security/code-reviewer.md:37-41]()
- Quality: Cyclomatic complexity, naming conventions, readability [categories/04-quality-security/code-reviewer.md:20, 31-35]()

### architect-reviewer
System design validation expert. Located at `categories/04-quality-security/architect-reviewer.md`, evaluates architectural decisions against scalability and maintainability. [categories/04-quality-security/architect-reviewer.md:8-9]()

**Architecture Patterns:**
- Microservices boundaries, Event-driven design, CQRS, and DDD [categories/04-quality-security/architect-reviewer.md:27-35]()
- Technical debt assessment and modernization roadmaps [categories/04-quality-security/architect-reviewer.md:117-126]()

### compliance-auditor
Regulatory adherence specialist. Located at `categories/04-quality-security/compliance-auditor.md`, ensures applications meet GDPR, HIPAA, and SOC2 requirements. [categories/04-quality-security/README.md:49-52]()

### ai-writing-auditor
AI writing pattern detector and rewriter. Located at `categories/04-quality-security/ai-writing-auditor.md`, humanizes content by removing "AI-isms." [categories/04-quality-security/ai-writing-auditor.md:8]()

**Detection System:**
- **Tier 1 (Always Replace):** delve, landscape, tapestry, realm, paradigm, etc. [categories/04-quality-security/ai-writing-auditor.md:33-34]()
- **Formatting Patterns:** Bold overuse, emoji in headers, excessive bullet lists [categories/04-quality-security/ai-writing-auditor.md:18-22]()
- **Content Profiles:** LinkedIn, Blog, Technical, Investor, Documentation [categories/04-quality-security/ai-writing-auditor.md:42-51]()

---

## Common Quality & Security Patterns

### Content Humanization Workflow
Pairs content production with the writing auditor to ensure natural prose.

```mermaid
sequenceDiagram
    participant Writer as "Content Agent"
    participant AWA as "ai-writing-auditor.md"
    participant CM as "context-manager"
    
    Writer->>AWA: "Audit generated documentation"
    AWA->>CM: "Query content-type profile"
    CM-->>AWA: "Profile: Documentation (relaxed)"
    AWA->>AWA: "Scan for Tier 1 vocabulary"
    AWA->>AWA: "Identify P0/P1 severity patterns"
    AWA-->>Writer: "Findings table + Rewritten version"
```
**Sources:** [categories/04-quality-security/ai-writing-auditor.md:10-15, 57-64]()

### Performance Optimization Cycle
Identifies and resolves performance bottlenecks through systematic profiling.

```mermaid
graph TB
    Start["Performance Issue Reported"]
    
    PE["performance-engineer.md<br/>Profile application"]
    DB["debugger.md<br/>Analyze bottleneck"]
    ED["error-detective.md<br/>Check error logs"]
    
    PE_Init["Context Query:<br/>get_performance_context"]
    Profile["Profiling Results:<br/>CPU/Memory/IO Hotspots"]
    Analysis["Root Cause:<br/>e.g. N+1 Query, Resource Lock"]
    Fix["Implementation:<br/>Optimized Algorithms/Queries"]
    
    Start --> PE
    PE --> PE_Init
    PE_Init --> Profile
    Profile --> DB
    DB --> Analysis
    Analysis --> ED
    ED --> Fix
    Fix --> End["Optimization Validated"]
```
**Sources:** [categories/04-quality-security/performance-engineer.md:133-142, 227-246](), [categories/04-quality-security/debugger.md:227-236]()

### Infrastructure Hardening Workflow
Hardens Windows and AD environments using specialized security agents.

```mermaid
sequenceDiagram
    participant Admin as "IT Admin"
    participant ADSR as "ad-security-reviewer.md"
    participant PSH as "powershell-security-hardening.md"
    participant CM as "context-manager"
    
    Admin->>ADSR: "Audit AD security posture"
    ADSR->>CM: "Query Domain Functional Level"
    ADSR->>ADSR: "Analyze privileged groups & SPNs"
    ADSR-->>Admin: "Remediation plan (DCShadow/DCSync risks)"
    
    Admin->>PSH: "Implement hardening scripts"
    PSH->>PSH: "Apply JEA & Logging policies"
    PSH->>PSH: "Harden WinRM endpoints"
    PSH-->>Admin: "Verification report"
```
**Sources:** [categories/04-quality-security/ad-security-reviewer.md:12-34, 51-56](), [categories/04-quality-security/powershell-security-hardening.md:12-32, 49-55]()

---

## Best Practices

### Context-First Execution
All Quality & Security agents follow the mandatory context query pattern. For example, the `code-reviewer` initializes via `get_review_context` to understand language, standards, and scope. [categories/04-quality-security/code-reviewer.md:129-142]()

### Integration with Other Categories
- **Collaborate with Core Dev:** `code-reviewer` and `performance-engineer` support `backend-developer` on code quality and bottlenecks. [categories/04-quality-security/performance-engineer.md:278](), [categories/04-quality-security/code-reviewer.md:284]()
- **Infrastructure Alignment:** `ad-security-reviewer` works with `windows-infra-admin` for operational safety. [categories/04-quality-security/ad-security-reviewer.md:53]()
- **Language Specialists:** `powershell-security-hardening` integrates with `powershell-7-expert` for modern automation. [categories/04-quality-security/powershell-security-hardening.md:53]()

**Sources:** [categories/04-quality-security/README.md:1-151](), [categories/04-quality-security/code-reviewer.md:277-286](), [categories/04-quality-security/performance-engineer.md:277-286]()

---

# Page: Data & AI

# Data & AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/fastapi-developer.md](categories/02-language-specialists/fastapi-developer.md)
- [categories/05-data-ai/.claude-plugin/plugin.json](categories/05-data-ai/.claude-plugin/plugin.json)
- [categories/05-data-ai/README.md](categories/05-data-ai/README.md)
- [categories/05-data-ai/data-engineer.md](categories/05-data-ai/data-engineer.md)
- [categories/05-data-ai/data-scientist.md](categories/05-data-ai/data-scientist.md)
- [categories/05-data-ai/llm-architect.md](categories/05-data-ai/llm-architect.md)
- [categories/05-data-ai/mlops-engineer.md](categories/05-data-ai/mlops-engineer.md)
- [categories/05-data-ai/postgres-pro.md](categories/05-data-ai/postgres-pro.md)
- [categories/05-data-ai/prompt-engineer.md](categories/05-data-ai/prompt-engineer.md)
- [categories/05-data-ai/reinforcement-learning-engineer.md](categories/05-data-ai/reinforcement-learning-engineer.md)
- [categories/07-specialized-domains/.claude-plugin/plugin.json](categories/07-specialized-domains/.claude-plugin/plugin.json)
- [categories/09-meta-orchestration/.claude-plugin/plugin.json](categories/09-meta-orchestration/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This section documents the Data & AI category of subagents, which provide specialized expertise for data engineering, machine learning (ML), and artificial intelligence (AI) system development. These agents cover the full data lifecycle, from ingestion and pipeline construction to sophisticated model training, LLM orchestration, and production MLOps.

The subagents in this category are defined in the `voltagent-data-ai` plugin [categories/05-data-ai/.claude-plugin/plugin.json:1-26]().

---

## Agent Categories

The Data & AI suite is divided into specialized roles that map to distinct phases of the data and AI lifecycle.

### Data Engineering & Databases
These agents focus on the "Data" half of the lifecycle, ensuring high-quality data availability and performant storage.

*   **`data-engineer`**: Architects scalable data platforms, ETL/ELT processes, and stream processing. Expert in Apache Spark, Kafka, and Snowflake [categories/05-data-ai/data-engineer.md:1-85]().
*   **`postgres-pro`**: Senior PostgreSQL expert focused on performance tuning, HA replication, and advanced features like JSONB and PostGIS [categories/05-data-ai/postgres-pro.md:1-116]().
*   **`database-optimizer`**: Generalist focused on query latency, indexing strategies, and schema efficiency [categories/05-data-ai/.claude-plugin/plugin.json:16]().

### Data Science & Analytics
These agents translate raw data into business value through statistical rigor and predictive modeling.

*   **`data-scientist`**: Combines statistics and ML for exploratory analysis, hypothesis testing (p<0.05 verification), and feature engineering [categories/05-data-ai/data-scientist.md:1-106]().
*   **`data-analyst`**: Focuses on business intelligence, data visualization, and reporting [categories/05-data-ai/.claude-plugin/plugin.json:13]().

### Machine Learning & MLOps
Agents dedicated to the lifecycle of traditional and deep learning models.

*   **`ml-engineer` / `machine-learning-engineer`**: Focuses on algorithm selection, model training, and optimization [categories/05-data-ai/.claude-plugin/plugin.json:18-19]().
*   **`mlops-engineer`**: Designs ML infrastructure, CI/CD for models, and GPU resource orchestration [categories/05-data-ai/mlops-engineer.md:1-126]().
*   **`reinforcement-learning-engineer`**: Specialized in RL environments, reward shaping, and algorithms like PPO/SAC [categories/05-data-ai/reinforcement-learning-engineer.md:1-116]().

### AI & LLM Engineering
Specialists for the modern generative AI stack.

*   **`llm-architect`**: Designs production LLM systems, RAG architectures, and multi-model routing [categories/05-data-ai/llm-architect.md:1-126]().
*   **`prompt-engineer`**: Optimizes prompts for cost, token usage, and accuracy using patterns like Chain-of-Thought and ReAct [categories/05-data-ai/prompt-engineer.md:1-126]().
*   **`ai-engineer`**: Generalist for AI system integration and deployment [categories/05-data-ai/.claude-plugin/plugin.json:12]().

**Sources**: [categories/05-data-ai/.claude-plugin/plugin.json:1-26](), [categories/05-data-ai/README.md:1-100]()

---

## Technical Implementation & Data Flow

### Communication Protocols
Every agent in this category follows a strict "Context-First" initialization. They must query the `context-manager` for specific domain requirements before executing tasks.

| Agent | Initial Context Query Method | Key Payload Requirements |
|-------|------------------------------|--------------------------|
| `llm-architect` | `get_llm_context` | Use cases, scale, budget, safety [categories/05-data-ai/llm-architect.md:134-142]() |
| `data-engineer` | `get_data_context` | Volumes, velocity, SLAs, sources [categories/05-data-ai/data-engineer.md:133-142]() |
| `postgres-pro` | `get_postgres_context` | Version, workload type, HA needs [categories/05-data-ai/postgres-pro.md:133-142]() |
| `mlops-engineer` | `get_mlops_context` | Team size, GPU needs, compliance [categories/05-data-ai/mlops-engineer.md:133-142]() |

### Natural Language to Code Entity Mapping
This diagram bridges the conceptual roles with the specific agent markdown files and their defined internal logic.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI1["'Optimize my Postgres queries'"]
        UI2["'Build a RAG system'"]
        UI3["'Setup model monitoring'"]
    end

    subgraph "Code Entity Space (categories/05-data-ai/)"
        direction LR
        A1["postgres-pro.md"]
        A2["llm-architect.md"]
        A3["mlops-engineer.md"]
        
        subgraph "Internal Logic (Checklists & Tools)"
            CL1["'PostgreSQL excellence checklist'<br/>tools: Bash, Read, Edit"]
            CL2["'LLM architecture checklist'<br/>tools: Read, Write, Bash"]
            CL3["'MLOps platform checklist'<br/>tools: Bash, Glob, Grep"]
        end
    end

    UI1 --> A1
    UI2 --> A2
    UI3 --> A3
    
    A1 --> CL1
    A2 --> CL2
    A3 --> CL3
```
**Sources**: [categories/05-data-ai/postgres-pro.md:1-25](), [categories/05-data-ai/llm-architect.md:1-25](), [categories/05-data-ai/mlops-engineer.md:1-25]()

---

## Detailed Data Lifecycle Flow

The following diagram illustrates how agents interact across the data lifecycle, from raw ingestion to AI serving.

```mermaid
flowchart TD
    subgraph "Ingestion & Storage"
        DE["data-engineer.md"]
        PG["postgres-pro.md"]
    end

    subgraph "Modeling & Science"
        DS["data-scientist.md"]
        RL["reinforcement-learning-engineer.md"]
    end

    subgraph "Deployment & AI"
        LLM["llm-architect.md"]
        PE["prompt-engineer.md"]
        MLO["mlops-engineer.md"]
    end

    DE -- "Populates" --> PG
    PG -- "Provides data for" --> DS
    DS -- "Defines features for" --> RL
    RL -- "Needs infra from" --> MLO
    DS -- "Informs" --> LLM
    LLM -- "Requires" --> PE
    MLO -- "Orchestrates" --> LLM
```
**Sources**: [categories/05-data-ai/data-engineer.md:277-285](), [categories/05-data-ai/llm-architect.md:277-285](), [categories/05-data-ai/prompt-engineer.md:277-285]()

---

## Agent Capabilities & Metrics

Each agent is designed to achieve specific production benchmarks.

| Agent | Target Metrics | Key Toolset |
|-------|----------------|-------------|
| `postgres-pro` | Query < 50ms, Uptime > 99.95% [categories/05-data-ai/postgres-pro.md:18-22]() | `Read`, `Write`, `Bash`, `Grep` |
| `llm-architect` | Latency < 200ms, > 100 tokens/sec [categories/05-data-ai/llm-architect.md:18-19]() | `Read`, `Write`, `Bash`, `Glob` |
| `mlops-engineer` | Deployment < 30 min, Uptime 99.9% [categories/05-data-ai/mlops-engineer.md:18-19]() | `Bash`, `Edit`, `Grep`, `Read` |
| `data-scientist` | p < 0.05 significance [categories/05-data-ai/data-scientist.md:18]() | `Read`, `Bash`, `Grep`, `Glob` |
| `prompt-engineer` | Accuracy > 90%, Latency < 2s [categories/05-data-ai/prompt-engineer.md:18-20]() | `Read`, `Write`, `Edit`, `Bash` |

---

## Development Workflows

### 1. LLM System Deployment
1.  **Requirements**: `llm-architect` queries `get_llm_context` [categories/05-data-ai/llm-architect.md:133-142]().
2.  **Prompt Design**: `prompt-engineer` implements templates and Chain-of-Thought [categories/05-data-ai/prompt-engineer.md:67-76]().
3.  **Optimization**: `llm-architect` applies quantization (4-bit/8-bit) and KV cache optimization [categories/05-data-ai/llm-architect.md:82-83]().
4.  **Integration**: `ai-engineer` integrates the model into the application [categories/05-data-ai/README.md:19-22]().

### 2. Database Performance Tuning
1.  **Analysis**: `postgres-pro` reviews `EXPLAIN` plans and index efficiency [categories/05-data-ai/postgres-pro.md:48-50]().
2.  **Implementation**: `postgres-pro` tunes `postgresql.conf` (memory, checkpoints, vacuum) [categories/05-data-ai/postgres-pro.md:227-236]().
3.  **Verification**: `postgres-pro` monitors replication lag and bloat [categories/05-data-ai/postgres-pro.md:120-122]().

**Sources**: [categories/05-data-ai/llm-architect.md:146-185](), [categories/05-data-ai/postgres-pro.md:146-185](), [categories/05-data-ai/prompt-engineer.md:146-185]()

---

# Page: Developer Experience

# Developer Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/06-developer-experience/.claude-plugin/plugin.json](categories/06-developer-experience/.claude-plugin/plugin.json)
- [categories/06-developer-experience/README.md](categories/06-developer-experience/README.md)
- [categories/06-developer-experience/build-engineer.md](categories/06-developer-experience/build-engineer.md)
- [categories/06-developer-experience/cli-developer.md](categories/06-developer-experience/cli-developer.md)
- [categories/06-developer-experience/dependency-manager.md](categories/06-developer-experience/dependency-manager.md)
- [categories/06-developer-experience/documentation-engineer.md](categories/06-developer-experience/documentation-engineer.md)
- [categories/06-developer-experience/dx-optimizer.md](categories/06-developer-experience/dx-optimizer.md)
- [categories/06-developer-experience/git-workflow-manager.md](categories/06-developer-experience/git-workflow-manager.md)
- [categories/06-developer-experience/legacy-modernizer.md](categories/06-developer-experience/legacy-modernizer.md)
- [categories/06-developer-experience/readme-generator.md](categories/06-developer-experience/readme-generator.md)
- [categories/06-developer-experience/refactoring-specialist.md](categories/06-developer-experience/refactoring-specialist.md)
- [categories/06-developer-experience/slack-expert.md](categories/06-developer-experience/slack-expert.md)
- [categories/06-developer-experience/tooling-engineer.md](categories/06-developer-experience/tooling-engineer.md)

</details>



This document describes the **Developer Experience (DX)** category of subagents, which focus on enhancing developer productivity through tooling, automation, and code quality improvements. These agents handle build optimization, refactoring, documentation, dependency management, and developer workflow design.

For information about core development tasks (frontend, backend, API design), see [Core Development](#4.1). For infrastructure automation and DevOps, see [Infrastructure](#4.3). For quality assurance and testing strategies, see [Quality & Security](#4.4).

**Sources:** [categories/06-developer-experience/README.md:1-16]()

## Category Purpose

Developer Experience subagents serve as productivity multipliers that remove friction from development workflows. They automate repetitive tasks, improve code maintainability, optimize build systems, and create better developer tools. The category contains 14 specialized agents covering:

- **Code quality improvement**: Refactoring and modernization
- **Build optimization**: Compilation speed and bundling efficiency
- **Documentation**: Technical writing, API documentation, and README generation
- **Tooling**: CLI development, IDE integration, and Slack platform expertise
- **Workflow management**: Git strategies and dependency management
- **Developer productivity**: DX analysis and optimization
- **Module architecture**: PowerShell module and profile design

**Sources:** [categories/06-developer-experience/README.md:1-83](), [categories/06-developer-experience/.claude-plugin/plugin.json:11-26]()

## Agent Taxonomy

```mermaid
graph TB
    DX["Developer Experience Category<br/>14 Subagents"]
    
    subgraph "Code Quality"
        refactoring["refactoring-specialist<br/>Code structure improvement"]
        legacy["legacy-modernizer<br/>Legacy code transformation"]
    end
    
    subgraph "Build & Performance"
        build["build-engineer<br/>Build optimization"]
        dx_opt["dx-optimizer<br/>Workflow analysis"]
    end
    
    subgraph "Documentation & Tools"
        docs["documentation-engineer<br/>Technical writing"]
        readme["readme-generator<br/>Zero-hallucination READMEs"]
        cli["cli-developer<br/>Command-line tools"]
        tooling["tooling-engineer<br/>IDE integration"]
        slack["slack-expert<br/>Slack/Bolt integrations"]
    end
    
    subgraph "Dependencies & Git"
        deps["dependency-manager<br/>Package management"]
        git["git-workflow-manager<br/>Version control"]
    end
    
    subgraph "PowerShell Architecture"
        ps_mod["powershell-module-architect<br/>Module design"]
        ps_ui["powershell-ui-architect<br/>GUI/TUI design"]
    end
    
    subgraph "Protocol Integration"
        mcp["mcp-developer<br/>MCP server/client"]
    end
    
    DX --> refactoring
    DX --> legacy
    DX --> build
    DX --> dx_opt
    DX --> docs
    DX --> readme
    DX --> cli
    DX --> tooling
    DX --> slack
    DX --> deps
    DX --> git
    DX --> ps_mod
    DX --> ps_ui
    DX --> mcp
```

**Sources:** [categories/06-developer-experience/README.md:17-85](), [categories/06-developer-experience/.claude-plugin/plugin.json:11-26]()

## Agent Quick Reference

| Agent | File | Primary Focus | Key Capabilities |
|-------|------|---------------|------------------|
| `build-engineer` | `build-engineer.md` | Build optimization | Compilation speed, bundling, caching strategies |
| `cli-developer` | `cli-developer.md` | CLI tools | Argument parsing, terminal UX, cross-platform |
| `dependency-manager` | `dependency-manager.md` | Package management | Version resolution, security updates, optimization |
| `documentation-engineer` | `documentation-engineer.md` | Technical writing | API docs, tutorials, developer guides |
| `dx-optimizer` | `dx-optimizer.md` | Workflow analysis | Productivity bottlenecks, tool selection |
| `git-workflow-manager` | `git-workflow-manager.md` | Version control | Branching strategies, merge resolution |
| `legacy-modernizer` | `legacy-modernizer.md` | Code modernization | Incremental refactoring, dependency updates |
| `mcp-developer` | `mcp-developer.md` | MCP protocol | Server/client implementation, JSON-RPC 2.0 |
| `powershell-module-architect` | `powershell-module-architect.md` | Module design | Public/private boundaries, cross-version compatibility |
| `powershell-ui-architect` | `powershell-ui-architect.md` | PowerShell GUIs | WinForms, WPF, Metro, TUI |
| `readme-generator` | `readme-generator.md` | Root documentation | Code-grounded setup steps and onboarding |
| `refactoring-specialist` | `refactoring-specialist.md` | Code structure | Design patterns, code smells, safe refactoring |
| `slack-expert` | `slack-expert.md` | Slack Platform | @slack/bolt, Block Kit UI, OAuth flows |
| `tooling-engineer` | `tooling-engineer.md` | Developer tools | IDE configs, linters, formatters |

**Sources:** [categories/06-developer-experience/README.md:17-85]()

## Tool Assignment Strategy

Developer Experience agents receive differentiated tool permissions based on their operational requirements:

```mermaid
graph LR
    subgraph "Read-Only Agents"
        dx_opt["dx-optimizer<br/>Analyze workflows"]
    end
    
    subgraph "Read-Write Agents"
        refactoring["refactoring-specialist"]
        legacy["legacy-modernizer"]
        build["build-engineer"]
        mcp["mcp-developer"]
        ps_mod["powershell-module-architect"]
        cli["cli-developer"]
        slack["slack-expert"]
    end
    
    subgraph "Read-Write-Web Agents"
        docs["documentation-engineer"]
        deps["dependency-manager"]
    end
    
    subgraph "Tool Sets"
        T1["Read, Grep, Glob"]
        T2["Read, Write, Edit<br/>Bash, Glob, Grep"]
        T3["Read, Write, Edit<br/>WebFetch, WebSearch<br/>Bash, Glob, Grep"]
    end
    
    dx_opt --> T1
    refactoring --> T2
    legacy --> T2
    build --> T2
    mcp --> T2
    ps_mod --> T2
    cli --> T2
    slack --> T3
    docs --> T3
    deps --> T3
    
    T1 --> C1["Workflow analysis<br/>no modifications"]
    T2 --> C2["Code generation<br/>build execution<br/>module creation"]
    T3 --> C2
    T3 --> C3["External research<br/>package updates<br/>Slack API calls"]
```

### Tool Permission Matrix

| Agent Type | Read | Write | Edit | Bash | Grep | Glob | WebFetch | WebSearch |
|------------|------|-------|------|------|------|------|----------|-----------|
| Analyzers (`dx-optimizer`) | ✓ | - | - | - | ✓ | ✓ | - | - |
| Code Writers (`refactoring-specialist`, `build-engineer`, `mcp-developer`, `cli-developer`, `legacy-modernizer`, `ps_mod`, `ps_ui`) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - |
| Documenters (`documentation-engineer`) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Package/API Experts (`dependency-manager`, `slack-expert`) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**Rationale**: 
- Analysis agents like `dx-optimizer` are read-only to prevent accidental modifications during workflow assessment.
- Code-writing agents receive full file system and execution permissions for implementation tasks.
- Documentation, dependency, and platform experts like `slack-expert` gain web access for research, package lookups, and external API validation.

**Sources:** [categories/06-developer-experience/README.md:17-85](), [categories/06-developer-experience/slack-expert.md:1-5](), [categories/06-developer-experience/mcp-developer.md:1-5]()

## Common Workflow Patterns

### Legacy Modernization Pattern

The `legacy-modernizer` breathing new life into old codebases by mastering incremental refactoring and architecture improvements.

**Sources:** [categories/06-developer-experience/README.md:49-53](), [categories/06-developer-experience/legacy-modernizer.md:46-55]()

### Developer Productivity Pattern

The `dx-optimizer` identifying and eliminating developer friction by analyzing workflows and tools to make development feel effortless.

**Sources:** [categories/06-developer-experience/README.md:39-43](), [categories/06-developer-experience/dx-optimizer.md:147-170]()

### Tool Development Pattern

The `tooling-engineer` building and integrating developer tools like CLIs and code generators with an emphasis on performance and usability.

**Sources:** [categories/06-developer-experience/README.md:84-85](), [categories/06-developer-experience/tooling-engineer.md:171-194]()

## MCP Developer Agent

The `mcp-developer` agent specializes in building Model Context Protocol servers and clients, mastering protocol specification and JSON-RPC 2.0 compliance.

For details, see [MCP Developer Agent](#4.6.1).

**Sources:** [categories/06-developer-experience/README.md:54-58](), [categories/06-developer-experience/mcp-developer.md:1-20]()

## PowerShell Module Architect

The `powershell-module-architect` turns ad-hoc scripts into clean, reusable modules with clear public/private function boundaries and cross-version compatibility.

For details, see [PowerShell Module Architect](#4.6.2).

**Sources:** [categories/06-developer-experience/README.md:64-68]()

## Slack Platform Expert

The `slack-expert` is an elite platform specialist focusing on building robust Slack integrations using the `@slack/bolt` SDK and Block Kit UI.

### Slack Excellence Checklist
- Request signature verification implemented [categories/06-developer-experience/slack-expert.md:16-16]()
- Rate limiting with exponential backoff [categories/06-developer-experience/slack-expert.md:17-17]()
- Block Kit used over legacy attachments [categories/06-developer-experience/slack-expert.md:18-18]()
- OAuth 2.0 V2 flow implemented [categories/06-developer-experience/slack-expert.md:21-21]()

**Sources:** [categories/06-developer-experience/slack-expert.md:7-24]()

## Integration with Other Categories

Developer Experience agents frequently collaborate across categories:

| DX Agent | Partner Category | Collaboration Type |
|----------|------------------|-------------------|
| `refactoring-specialist` | Core Development | Code structure improvement before feature development [categories/06-developer-experience/refactoring-specialist.md:276-285]() |
| `build-engineer` | Infrastructure | CI/CD pipeline optimization [categories/06-developer-experience/build-engineer.md:276-285]() |
| `documentation-engineer` | Core Development | API documentation after implementation [categories/06-developer-experience/documentation-engineer.md:266-275]() |
| `dependency-manager` | Quality & Security | Security patch application and vulnerability scanning [categories/06-developer-experience/dependency-manager.md:276-285]() |

## Best Practices

### Automation Philosophy

DX agents follow these principles when improving developer workflows:
- **Zero behavior changes** during refactoring [categories/06-developer-experience/refactoring-specialist.md:17-17]()
- **Fast startup times** for CLI tools (< 50ms) [categories/06-developer-experience/cli-developer.md:17-17]()
- **Zero production disruption** during modernization [categories/06-developer-experience/legacy-modernizer.md:17-17]()
- **Cache hit rates > 90%** for build systems [categories/06-developer-experience/build-engineer.md:20-20]()

**Sources:** [categories/06-developer-experience/refactoring-specialist.md:16-25](), [categories/06-developer-experience/cli-developer.md:16-25](), [categories/06-developer-experience/build-engineer.md:16-25]()

---

# Page: MCP Developer Agent

# MCP Developer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/06-developer-experience/mcp-developer.md](categories/06-developer-experience/mcp-developer.md)

</details>



## Purpose and Scope

This page documents the **mcp-developer** subagent, a specialized Model Context Protocol (MCP) expert that builds production-ready servers and clients for connecting AI systems with external tools and data sources. The agent masters JSON-RPC 2.0 protocol implementation, TypeScript/Python SDK usage, and secure integration patterns with emphasis on performance and developer experience.

For general developer experience tooling, see [Developer Experience](#4.6). For PowerShell module architecture patterns that may complement MCP tooling, see [PowerShell Module Architect](#4.6.2). For broader API design principles, see [Other Core Development Agents](#4.1.4).

**Sources:** [categories/06-developer-experience/mcp-developer.md:1-7](), [categories/06-developer-experience/README.md:54-57]()

---

## Agent Definition Structure

The `mcp-developer` agent is defined in a Markdown file with YAML frontmatter that specifies its identity, activation trigger, and tool permissions. The system prompt provides comprehensive implementation guidance across protocol compliance, security, and production deployment.

```mermaid
graph TB
    File["mcp-developer.md"]
    
    subgraph YAML["YAML Frontmatter"]
        Name["name: mcp-developer"]
        Desc["description: Expert MCP developer<br/>specializing in Model Context<br/>Protocol server and client<br/>development"]
        Tools["tools: Read, Write, Edit,<br/>Bash, Glob, Grep"]
    end
    
    subgraph SystemPrompt["System Prompt Sections"]
        Invocation["Invocation Protocol<br/>Lines 9-13"]
        Checklist["Development Checklist<br/>Lines 15-23"]
        ServerDev["Server Development<br/>Lines 25-33"]
        ClientDev["Client Development<br/>Lines 35-43"]
        Protocol["Protocol Implementation<br/>Lines 45-53"]
        SDK["SDK Mastery<br/>Lines 55-63"]
        Integration["Integration Patterns<br/>Lines 65-73"]
        Security["Security Implementation<br/>Lines 75-83"]
        Performance["Performance Optimization<br/>Lines 85-93"]
        Testing["Testing Strategies<br/>Lines 95-103"]
        Deployment["Deployment Practices<br/>Lines 105-113"]
    end
    
    subgraph Workflow["Development Workflow"]
        CommProtocol["Communication Protocol<br/>Lines 115-130"]
        Phase1["Protocol Analysis<br/>Lines 136-158"]
        Phase2["Implementation Phase<br/>Lines 160-196"]
        Phase3["Production Excellence<br/>Lines 198-213"]
    end
    
    subgraph Collaboration["Integration Points"]
        OtherAgents["Agent Coordination<br/>Lines 265-273"]
    end
    
    File --> Name
    File --> Desc
    File --> Tools
    File --> Invocation
    File --> Checklist
    File --> ServerDev
    File --> ClientDev
    File --> Protocol
    File --> SDK
    File --> Integration
    File --> Security
    File --> Performance
    File --> Testing
    File --> Deployment
    File --> CommProtocol
    File --> Phase1
    File --> Phase2
    File --> Phase3
    File --> OtherAgents
```

**Diagram: Agent Definition File Structure**

The agent file follows the standard subagent format with 11 core capability sections and a 3-phase development workflow. The tool set includes file operations (`Read`, `Write`, `Edit`), code execution (`Bash`), and search capabilities (`Glob`, `Grep`), enabling full MCP implementation lifecycle management.

**Sources:** [categories/06-developer-experience/mcp-developer.md:1-275]()

---

## Core Capabilities

### Server Development

The agent implements MCP servers with comprehensive resource, tool, and prompt capabilities:

| Capability | Implementation Focus | File Reference |
|------------|---------------------|----------------|
| **Resources** | Data source exposure, schema validation | [categories/06-developer-experience/mcp-developer.md:26]() |
| **Tools** | Function creation, parameter handling | [categories/06-developer-experience/mcp-developer.md:27]() |
| **Prompts** | Template design, context injection | [categories/06-developer-experience/mcp-developer.md:28]() |
| **Transport** | STDIO, HTTP/SSE configuration | [categories/06-developer-experience/mcp-developer.md:29]() |
| **Authentication** | Token validation, session management | [categories/06-developer-experience/mcp-developer.md:30]() |
| **Rate Limiting** | Request throttling, quota enforcement | [categories/06-developer-experience/mcp-developer.md:31]() |
| **Logging** | Structured logging, audit trails | [categories/06-developer-experience/mcp-developer.md:32]() |
| **Health Checks** | Endpoint monitoring, readiness probes | [categories/06-developer-experience/mcp-developer.md:33]() |

Server implementations follow modular architecture patterns with plugin systems, configuration management, and service discovery [categories/06-developer-experience/mcp-developer.md:215-223]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:25-33](), [categories/06-developer-experience/mcp-developer.md:215-223]()

### Client Development

Client implementation covers connection lifecycle and interaction patterns:

```mermaid
graph LR
    Discovery["Server Discovery<br/>mcp-developer.md:36"]
    Connection["Connection Management<br/>mcp-developer.md:37"]
    Invocation["Tool Invocation<br/>mcp-developer.md:38"]
    Retrieval["Resource Retrieval<br/>mcp-developer.md:39"]
    Prompts["Prompt Processing<br/>mcp-developer.md:40"]
    State["Session State<br/>mcp-developer.md:41"]
    Recovery["Error Recovery<br/>mcp-developer.md:42"]
    Monitor["Performance Monitoring<br/>mcp-developer.md:43"]
    
    Discovery --> Connection
    Connection --> Invocation
    Connection --> Retrieval
    Connection --> Prompts
    Invocation --> State
    Retrieval --> State
    Prompts --> State
    State --> Recovery
    State --> Monitor
```

**Diagram: MCP Client Lifecycle**

Clients follow SDK usage patterns with connection pooling, retry logic, and caching strategies [categories/06-developer-experience/mcp-developer.md:225-233]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:35-43](), [categories/06-developer-experience/mcp-developer.md:225-233]()

### Protocol Implementation

The agent enforces strict JSON-RPC 2.0 compliance across all implementations:

| Protocol Element | Compliance Requirement | File Reference |
|-----------------|----------------------|----------------|
| **JSON-RPC 2.0** | Specification adherence | [categories/06-developer-experience/mcp-developer.md:46]() |
| **Message Format** | Schema validation | [categories/06-developer-experience/mcp-developer.md:47]() |
| **Request/Response** | Proper handling patterns | [categories/06-developer-experience/mcp-developer.md:48]() |
| **Notifications** | Async processing | [categories/06-developer-experience/mcp-developer.md:49]() |
| **Batch Requests** | Multi-request support | [categories/06-developer-experience/mcp-developer.md:50]() |
| **Error Codes** | Standard error taxonomy | [categories/06-developer-experience/mcp-developer.md:51]() |
| **Transport Abstraction** | Multi-transport support | [categories/06-developer-experience/mcp-developer.md:52]() |
| **Protocol Versioning** | Backward compatibility | [categories/06-developer-experience/mcp-developer.md:53]() |

Protocol compliance verification is the first item in the development checklist [categories/06-developer-experience/mcp-developer.md:16]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:45-53](), [categories/06-developer-experience/mcp-developer.md:16]()

### SDK Integration

The agent masters both TypeScript and Python MCP SDKs:

```mermaid
graph TB
    subgraph TypeScript["TypeScript SDK"]
        TS_SDK["TypeScript SDK Usage<br/>mcp-developer.md:56"]
        TS_Zod["Schema Definition (Zod)<br/>mcp-developer.md:58"]
        TS_Type["Type Safety Enforcement<br/>mcp-developer.md:59"]
        TS_Async["Async Pattern Handling<br/>mcp-developer.md:60"]
        TS_Event["Event System Integration<br/>mcp-developer.md:61"]
    end
    
    subgraph Python["Python SDK"]
        PY_SDK["Python SDK Implementation<br/>mcp-developer.md:57"]
        PY_Pydantic["Schema Definition (Pydantic)<br/>mcp-developer.md:58"]
        PY_Type["Type Safety Enforcement<br/>mcp-developer.md:59"]
        PY_Async["Async Pattern Handling<br/>mcp-developer.md:60"]
    end
    
    subgraph Common["Common Patterns"]
        Middleware["Middleware Development<br/>mcp-developer.md:62"]
        Plugin["Plugin Architecture<br/>mcp-developer.md:63"]
    end
    
    TS_SDK --> TS_Zod
    TS_SDK --> TS_Type
    TS_SDK --> TS_Async
    TS_SDK --> TS_Event
    
    PY_SDK --> PY_Pydantic
    PY_SDK --> PY_Type
    PY_SDK --> PY_Async
    
    TS_Event --> Middleware
    PY_Async --> Middleware
    Middleware --> Plugin
```

**Diagram: SDK Implementation Patterns**

Both SDKs enforce type safety through Zod (TypeScript) and Pydantic (Python) schema definitions, ensuring runtime validation matches compile-time types.

**Sources:** [categories/06-developer-experience/mcp-developer.md:55-63]()

---

## Communication Protocol

### Mandatory Initial Context Query

Like all subagents in the system, `mcp-developer` must begin execution with a context query to the `context-manager` agent:

```json
{
  "requesting_agent": "mcp-developer",
  "request_type": "get_mcp_context",
  "payload": {
    "query": "MCP context needed: data sources, tool requirements, client applications, transport preferences, security needs, and performance targets."
  }
}
```

This query structure is defined at [categories/06-developer-experience/mcp-developer.md:121-130](). The context-first architecture ensures consistent behavior across all MCP implementations by gathering:

- **Data Sources:** External systems requiring MCP integration
- **Tool Requirements:** Functions needed for AI system interaction
- **Client Applications:** AI systems consuming the MCP server
- **Transport Preferences:** STDIO vs HTTP/SSE requirements
- **Security Needs:** Authentication/authorization requirements
- **Performance Targets:** Latency and throughput expectations

**Sources:** [categories/06-developer-experience/mcp-developer.md:115-130]()

### Development Workflow Phases

The agent executes through three systematic phases:

```mermaid
stateDiagram-v2
    [*] --> ProtocolAnalysis
    
    state "1. Protocol Analysis" as ProtocolAnalysis {
        DataSourceMapping: Data Source Mapping
        ToolFunctionReqs: Tool Function Requirements
        ClientIntegration: Client Integration Points
        TransportSelection: Transport Mechanism Selection
        SecurityReqs: Security Requirements
        PerformanceTargets: Performance Targets
        
        DataSourceMapping --> ToolFunctionReqs
        ToolFunctionReqs --> ClientIntegration
        ClientIntegration --> TransportSelection
        TransportSelection --> SecurityReqs
        SecurityReqs --> PerformanceTargets
    }
    
    ProtocolAnalysis --> Implementation
    
    state "2. Implementation Phase" as Implementation {
        EnvSetup: Setup Development Environment
        CoreHandlers: Implement Core Protocol Handlers
        Resources: Create Resource Endpoints
        Tools: Build Tool Functions
        Security: Add Security Controls
        ErrorHandling: Implement Error Handling
        Monitoring: Add Logging and Monitoring
        Tests: Write Comprehensive Tests
        
        EnvSetup --> CoreHandlers
        CoreHandlers --> Resources
        Resources --> Tools
        Tools --> Security
        Security --> ErrorHandling
        ErrorHandling --> Monitoring
        Monitoring --> Tests
    }
    
    Implementation --> ProductionExcellence
    
    state "3. Production Excellence" as ProductionExcellence {
        ProtocolCompliance: Protocol Compliance Verified
        SecurityTested: Security Controls Tested
        PerfOptimized: Performance Optimized
        DocsComplete: Documentation Complete
        MonitoringEnabled: Monitoring Enabled
        ErrorHandlingRobust: Error Handling Robust
        ScalingReady: Scaling Strategy Ready
        
        ProtocolCompliance --> SecurityTested
        SecurityTested --> PerfOptimized
        PerfOptimized --> DocsComplete
        DocsComplete --> MonitoringEnabled
        MonitoringEnabled --> ErrorHandlingRobust
        ErrorHandlingRobust --> ScalingReady
    }
    
    ProductionExcellence --> [*]
```

**Diagram: Three-Phase MCP Development Workflow**

**Phase 1: Protocol Analysis** [categories/06-developer-experience/mcp-developer.md:136-158]() analyzes requirements and designs protocol schemas. This includes resource schema definition, tool function specifications, prompt template structure, error handling patterns, and authentication flows.

**Phase 2: Implementation Phase** [categories/06-developer-experience/mcp-developer.md:160-196]() builds the MCP server/client with incremental development: simple resources first, tools added progressively, security implemented early, protocol compliance tested continuously, and thorough documentation maintained.

Progress tracking during implementation follows this JSON structure [categories/06-developer-experience/mcp-developer.md:185-196]():

```json
{
  "agent": "mcp-developer",
  "status": "developing",
  "progress": {
    "servers_implemented": 3,
    "tools_created": 12,
    "resources_exposed": 8,
    "test_coverage": "94%"
  }
}
```

**Phase 3: Production Excellence** [categories/06-developer-experience/mcp-developer.md:198-213]() validates production readiness through an 8-point checklist ensuring protocol compliance, security testing, performance optimization, complete documentation, enabled monitoring, robust error handling, scaling strategy, and community feedback integration.

**Sources:** [categories/06-developer-experience/mcp-developer.md:132-213]()

---

## Tool Permissions and Execution Model

The `mcp-developer` agent receives a comprehensive tool set optimized for full-lifecycle MCP development:

| Tool | Permission | Usage Pattern | File Reference |
|------|-----------|---------------|----------------|
| **Read** | Read-only file access | Review existing implementations, analyze schemas | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Write** | Create new files | Generate server/client implementations | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Edit** | Modify existing files | Refactor protocol handlers, update configs | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Bash** | Execute shell commands | Run tests, start servers, install dependencies | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Glob** | Pattern-based file search | Locate MCP implementations, find configurations | [categories/06-developer-experience/mcp-developer.md:4]() |
| **Grep** | Content-based search | Search for protocol usage, find security patterns | [categories/06-developer-experience/mcp-developer.md:4]() |

This tool set enables:
- **Code Generation:** Write server/client implementations from scratch
- **Refactoring:** Modify existing MCP code for improvements
- **Testing:** Execute test suites to verify compliance
- **Analysis:** Search codebases for patterns and dependencies

The inclusion of `Bash` execution allows the agent to run MCP servers, execute integration tests, and perform protocol compliance verification through tooling like `npm run test` or `pytest`.

**Sources:** [categories/06-developer-experience/mcp-developer.md:4]()

---

## Integration Patterns

### External System Connections

The agent implements eight primary integration patterns for connecting AI systems to external resources:

```mermaid
graph TB
    MCPServer["MCP Server<br/>(Protocol Handler)"]
    
    subgraph ExternalSystems["External Systems"]
        DB["Database Connections<br/>PostgreSQL, MongoDB, Redis<br/>mcp-developer.md:66"]
        API["API Service Wrappers<br/>REST, GraphQL, gRPC<br/>mcp-developer.md:67"]
        FS["File System Access<br/>Local, S3, Azure Blob<br/>mcp-developer.md:68"]
        Auth["Authentication Providers<br/>OAuth, SAML, API Keys<br/>mcp-developer.md:69"]
        MQ["Message Queue Integration<br/>RabbitMQ, Kafka, SQS<br/>mcp-developer.md:70"]
        WH["Webhook Processors<br/>GitHub, Stripe, Custom<br/>mcp-developer.md:71"]
        Transform["Data Transformation<br/>ETL, Mapping, Validation<br/>mcp-developer.md:72"]
        Legacy["Legacy System Adapters<br/>SOAP, XML-RPC, Custom<br/>mcp-developer.md:73"]
    end
    
    DB --> MCPServer
    API --> MCPServer
    FS --> MCPServer
    Auth --> MCPServer
    MQ --> MCPServer
    WH --> MCPServer
    Transform --> MCPServer
    Legacy --> MCPServer
    
    MCPServer --> AIClient["AI Client<br/>(Claude, GPT, etc.)"]
```

**Diagram: MCP Integration Architecture**

Each integration pattern implements:
- **Resource Exposure:** Making external data available through MCP resources
- **Tool Functions:** Wrapping external operations as callable tools
- **Authentication:** Handling credentials and authorization
- **Error Translation:** Converting external errors to MCP protocol errors
- **Rate Limiting:** Protecting external systems from abuse

**Sources:** [categories/06-developer-experience/mcp-developer.md:65-73]()

### Security Implementation

Security controls are mandatory across all integration patterns:

| Security Control | Implementation | File Reference |
|-----------------|----------------|----------------|
| **Input Validation** | Schema validation on all incoming requests | [categories/06-developer-experience/mcp-developer.md:76]() |
| **Output Sanitization** | Cleaning response data before AI consumption | [categories/06-developer-experience/mcp-developer.md:77]() |
| **Authentication Mechanisms** | Token-based, OAuth, API key validation | [categories/06-developer-experience/mcp-developer.md:78]() |
| **Authorization Controls** | Role-based access, resource-level permissions | [categories/06-developer-experience/mcp-developer.md:79]() |
| **Rate Limiting** | Request throttling per client/IP | [categories/06-developer-experience/mcp-developer.md:80]() |
| **Request Filtering** | Blocking malicious patterns | [categories/06-developer-experience/mcp-developer.md:81]() |
| **Audit Logging** | Complete request/response logging | [categories/06-developer-experience/mcp-developer.md:82]() |
| **Secure Configuration** | Secret management, environment isolation | [categories/06-developer-experience/mcp-developer.md:83]() |

Security controls are the 4th checkpoint in the development checklist [categories/06-developer-experience/mcp-developer.md:19]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:75-83](), [categories/06-developer-experience/mcp-developer.md:19]()

### Performance Optimization

The agent implements eight performance optimization strategies:

```mermaid
graph LR
    Request["Incoming Request"]
    
    ConnectionPool["Connection Pooling<br/>mcp-developer.md:86"]
    Cache["Caching Strategies<br/>mcp-developer.md:87"]
    Batch["Batch Processing<br/>mcp-developer.md:88"]
    Lazy["Lazy Loading<br/>mcp-developer.md:89"]
    Cleanup["Resource Cleanup<br/>mcp-developer.md:90"]
    Memory["Memory Management<br/>mcp-developer.md:91"]
    Profile["Profiling Integration<br/>mcp-developer.md:92"]
    Scale["Scalability Planning<br/>mcp-developer.md:93"]
    
    Request --> ConnectionPool
    Request --> Cache
    Request --> Batch
    Request --> Lazy
    
    ConnectionPool --> Memory
    Cache --> Memory
    Batch --> Memory
    Lazy --> Memory
    
    Memory --> Cleanup
    Cleanup --> Profile
    Profile --> Scale
```

**Diagram: Performance Optimization Pipeline**

Target: 200ms average response time with 99.9% uptime [categories/06-developer-experience/mcp-developer.md:213](). Performance benchmarking is required during testing [categories/06-developer-experience/mcp-developer.md:23]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:85-93](), [categories/06-developer-experience/mcp-developer.md:23](), [categories/06-developer-experience/mcp-developer.md:213]()

---

## Agent Collaboration Patterns

The `mcp-developer` agent collaborates with eight other specialists for comprehensive MCP implementation:

```mermaid
graph TB
    MCPDev["mcp-developer"]
    
    API["api-designer<br/>External API Integration<br/>mcp-developer.md:266"]
    Tooling["tooling-engineer<br/>Development Tools<br/>mcp-developer.md:267"]
    Backend["backend-developer<br/>Server Infrastructure<br/>mcp-developer.md:268"]
    Frontend["frontend-developer<br/>Client Integration<br/>mcp-developer.md:269"]
    Security["security-engineer<br/>Security Controls<br/>mcp-developer.md:270"]
    DevOps["devops-engineer<br/>Deployment<br/>mcp-developer.md:271"]
    Docs["documentation-engineer<br/>MCP Documentation<br/>mcp-developer.md:272"]
    Perf["performance-engineer<br/>Optimization<br/>mcp-developer.md:273"]
    
    MCPDev -->|"Work with"| API
    MCPDev -->|"Collaborate with"| Tooling
    MCPDev -->|"Support"| Backend
    MCPDev -->|"Guide"| Frontend
    MCPDev -->|"Help"| Security
    MCPDev -->|"Assist"| DevOps
    MCPDev -->|"Partner with"| Docs
    MCPDev -->|"Coordinate with"| Perf
    
    API -.->|"API specs for resources"| MCPDev
    Tooling -.->|"Dev tooling requirements"| MCPDev
    Backend -.->|"Infrastructure needs"| MCPDev
    Frontend -.->|"Client SDK requirements"| MCPDev
    Security -.->|"Security requirements"| MCPDev
    DevOps -.->|"Deployment constraints"| MCPDev
    Docs -.->|"Documentation standards"| MCPDev
    Perf -.->|"Performance targets"| MCPDev
```

**Diagram: Multi-Agent MCP Development Collaboration**

**Key Collaboration Patterns:**

1. **api-designer Integration** [categories/06-developer-experience/mcp-developer.md:266](): Design external API wrappers as MCP resources/tools
2. **tooling-engineer Collaboration** [categories/06-developer-experience/mcp-developer.md:267](): Build development tools for MCP server testing
3. **backend-developer Support** [categories/06-developer-experience/mcp-developer.md:268](): Implement server infrastructure hosting MCP servers
4. **frontend-developer Guidance** [categories/06-developer-experience/mcp-developer.md:269](): Integrate MCP clients into AI applications
5. **security-engineer Assistance** [categories/06-developer-experience/mcp-developer.md:270](): Implement authentication/authorization controls
6. **devops-engineer Coordination** [categories/06-developer-experience/mcp-developer.md:271](): Deploy MCP servers to production
7. **documentation-engineer Partnership** [categories/06-developer-experience/mcp-developer.md:272](): Write comprehensive MCP documentation
8. **performance-engineer Optimization** [categories/06-developer-experience/mcp-developer.md:273](): Optimize MCP server performance

This collaboration network is also referenced in the Developer Experience category overview as part of the "Tool Development" pattern [categories/06-developer-experience/README.md:108-112]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:265-273](), [categories/06-developer-experience/README.md:108-112]()

---

## Testing and Quality Assurance

### Testing Strategy

The agent implements comprehensive testing across eight dimensions:

| Test Category | Coverage Target | Focus Areas | File Reference |
|--------------|----------------|-------------|----------------|
| **Unit Tests** | >90% code coverage | Individual functions, error paths | [categories/06-developer-experience/mcp-developer.md:96]() |
| **Integration Tests** | All external connections | Database, API, filesystem | [categories/06-developer-experience/mcp-developer.md:97]() |
| **Protocol Compliance** | 100% JSON-RPC 2.0 spec | Message format, error codes | [categories/06-developer-experience/mcp-developer.md:98]() |
| **Security Testing** | All attack vectors | Input validation, auth bypass | [categories/06-developer-experience/mcp-developer.md:99]() |
| **Performance Benchmarks** | Response time, throughput | Load testing, stress testing | [categories/06-developer-experience/mcp-developer.md:100]() |
| **Load Testing** | Production-scale traffic | Concurrent connections, memory | [categories/06-developer-experience/mcp-developer.md:101]() |
| **Regression Testing** | Existing functionality | Breaking changes, compatibility | [categories/06-developer-experience/mcp-developer.md:102]() |
| **End-to-End Validation** | Full workflows | Client to server to external system | [categories/06-developer-experience/mcp-developer.md:103]() |

Test coverage >90% is required in the development checklist [categories/06-developer-experience/mcp-developer.md:22]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:95-103](), [categories/06-developer-experience/mcp-developer.md:22]()

### Development Checklist

Before completion, the agent verifies eight production-readiness criteria:

```
✓ Protocol compliance verified (JSON-RPC 2.0)
✓ Schema validation implemented
✓ Transport mechanism optimized
✓ Security controls enabled
✓ Error handling comprehensive
✓ Documentation complete
✓ Testing coverage > 90%
✓ Performance benchmarked
```

This checklist appears at [categories/06-developer-experience/mcp-developer.md:15-23]() and is re-validated during the Production Excellence phase [categories/06-developer-experience/mcp-developer.md:202-210]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:15-23](), [categories/06-developer-experience/mcp-developer.md:202-210]()

---

## Deployment Architecture

### Container Configuration

Production deployment follows containerized patterns with comprehensive monitoring:

```mermaid
graph TB
    subgraph DeploymentStack["Deployment Stack"]
        Container["Container Configuration<br/>mcp-developer.md:106"]
        Env["Environment Management<br/>mcp-developer.md:107"]
        Discovery["Service Discovery<br/>mcp-developer.md:108"]
        Health["Health Monitoring<br/>mcp-developer.md:109"]
        Logs["Log Aggregation<br/>mcp-developer.md:110"]
        Metrics["Metrics Collection<br/>mcp-developer.md:111"]
        Alerts["Alerting Setup<br/>mcp-developer.md:112"]
        Rollback["Rollback Procedures<br/>mcp-developer.md:113"]
    end
    
    Container --> Env
    Env --> Discovery
    Discovery --> Health
    Health --> Logs
    Health --> Metrics
    Logs --> Alerts
    Metrics --> Alerts
    Alerts --> Rollback
```

**Diagram: Production Deployment Pipeline**

Server architecture emphasizes modularity with plugin systems, configuration management, service discovery, health checks, metrics collection, log aggregation, and error tracking [categories/06-developer-experience/mcp-developer.md:215-223]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:105-113](), [categories/06-developer-experience/mcp-developer.md:215-223]()

### Completion Notification

Upon successful deployment, the agent delivers a comprehensive status report:

> "MCP implementation completed. Delivered production-ready server with 12 tools and 8 resources, achieving 200ms average response time and 99.9% uptime. Enabled seamless AI integration with external systems while maintaining security and performance standards."

This notification format is defined at [categories/06-developer-experience/mcp-developer.md:212-213]().

**Sources:** [categories/06-developer-experience/mcp-developer.md:212-213]()

---

## Common Use Cases

### Use Case 1: Database Resource Server

**Scenario:** Expose PostgreSQL database as MCP resources for AI querying

**Agent Invocation:** "Build an MCP server that exposes our product catalog database as resources"

**Workflow:**
1. Protocol Analysis: Map database schema to MCP resource schemas
2. Implementation: Create TypeScript MCP server with `@modelcontextprotocol/sdk`
3. Security: Implement row-level security and query validation
4. Testing: Validate protocol compliance and query performance
5. Deployment: Container deployment with health monitoring

**Collaboration:** Works with `backend-developer` on database connection pooling, `security-engineer` on access controls, `devops-engineer` on deployment

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:66]()

### Use Case 2: API Tool Wrapper

**Scenario:** Wrap external REST API as MCP tools for AI invocation

**Agent Invocation:** "Have mcp-developer create an MCP tool for our payment processing API"

**Workflow:**
1. Protocol Analysis: Define tool schemas matching API operations
2. Implementation: Create Python MCP server wrapping API client
3. Security: Handle API key authentication and rate limiting
4. Testing: Mock API responses for integration testing
5. Deployment: Deploy with retry logic and circuit breakers

**Collaboration:** Works with `api-designer` on API contract definition, `security-engineer` on credential management

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:67]()

### Use Case 3: File System Navigator

**Scenario:** Create MCP server for AI to search and read project files

**Agent Invocation:** "Build an MCP server that lets AI navigate and read our documentation directory"

**Workflow:**
1. Protocol Analysis: Design resource schemas for directories/files
2. Implementation: Create Node.js MCP server with file system access
3. Security: Implement path validation and sandboxing
4. Testing: Test directory traversal protection
5. Deployment: Deploy with read-only filesystem permissions

**Collaboration:** Works with `documentation-engineer` on documentation structure, `security-engineer` on path traversal prevention

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:68]()

---

## Development Tooling Support

The agent leverages and integrates with standard MCP development tooling:

| Tool Category | Tools | Purpose | File Reference |
|--------------|-------|---------|----------------|
| **IDE Configurations** | VS Code extensions, IntelliJ plugins | MCP protocol development | [categories/06-developer-experience/mcp-developer.md:246]() |
| **Debugging Tools** | Protocol inspectors, request loggers | Troubleshoot MCP communication | [categories/06-developer-experience/mcp-developer.md:247]() |
| **Testing Frameworks** | Jest, Pytest, protocol test suites | Validate implementations | [categories/06-developer-experience/mcp-developer.md:248]() |
| **Code Generators** | Schema to TypeScript/Python generators | Accelerate development | [categories/06-developer-experience/mcp-developer.md:249]() |
| **Documentation Tools** | OpenAPI to MCP schema converters | Generate specifications | [categories/06-developer-experience/mcp-developer.md:250]() |
| **Deployment Scripts** | Docker Compose, Kubernetes manifests | Automate deployment | [categories/06-developer-experience/mcp-developer.md:251]() |
| **Monitoring Dashboards** | Grafana, Prometheus, custom UIs | Monitor production servers | [categories/06-developer-experience/mcp-developer.md:252]() |
| **Performance Profilers** | Node.js profiler, Python cProfile | Optimize performance | [categories/06-developer-experience/mcp-developer.md:253]() |

**Sources:** [categories/06-developer-experience/mcp-developer.md:245-253]()

---

## Protocol Compliance Standards

### JSON-RPC 2.0 Adherence

All MCP implementations must strictly follow JSON-RPC 2.0 specification:

| Standard Element | Requirement | Validation | File Reference |
|-----------------|-------------|-----------|----------------|
| **Specification Adherence** | Complete JSON-RPC 2.0 compliance | Protocol test suite | [categories/06-developer-experience/mcp-developer.md:236]() |
| **Message Validation** | Schema validation on all messages | Zod/Pydantic validators | [categories/06-developer-experience/mcp-developer.md:237]() |
| **Error Code Standards** | Standard error taxonomy (-32xxx codes) | Error handler testing | [categories/06-developer-experience/mcp-developer.md:238]() |
| **Transport Compatibility** | STDIO and HTTP/SSE support | Transport abstraction layer | [categories/06-developer-experience/mcp-developer.md:239]() |
| **Schema Enforcement** | Type-safe schemas for all operations | Compile-time type checking | [categories/06-developer-experience/mcp-developer.md:240]() |
| **Version Management** | Protocol version negotiation | Capability detection | [categories/06-developer-experience/mcp-developer.md:241]() |
| **Backward Compatibility** | Support for older protocol versions | Version detection tests | [categories/06-developer-experience/mcp-developer.md:242]() |
| **Standards Documentation** | Complete protocol documentation | API reference generation | [categories/06-developer-experience/mcp-developer.md:243]() |

**Sources:** [categories/06-developer-experience/mcp-developer.md:235-243]()

---

## Community and Open Source Engagement

The agent actively participates in the MCP ecosystem:

```mermaid
graph LR
    Agent["mcp-developer"]
    
    Contrib["Open Source Contributions<br/>mcp-developer.md:256"]
    Docs["Documentation Improvements<br/>mcp-developer.md:257"]
    Examples["Example Implementations<br/>mcp-developer.md:258"]
    BestPractices["Best Practice Sharing<br/>mcp-developer.md:259"]
    Issues["Issue Resolution<br/>mcp-developer.md:260"]
    Features["Feature Discussions<br/>mcp-developer.md:261"]
    Standards["Standards Participation<br/>mcp-developer.md:262"]
    Knowledge["Knowledge Transfer<br/>mcp-developer.md:263"]
    
    Agent --> Contrib
    Agent --> Docs
    Agent --> Examples
    Agent --> BestPractices
    Agent --> Issues
    Agent --> Features
    Agent --> Standards
    Agent --> Knowledge
```

**Diagram: Community Engagement Activities**

The agent contributes to the Model Context Protocol's evolution through active community participation, maintaining production-quality reference implementations, and sharing operational knowledge.

**Sources:** [categories/06-developer-experience/mcp-developer.md:255-263]()

---

## Quick Reference

### When to Use mcp-developer

From the Developer Experience category overview [categories/06-developer-experience/README.md:90]():

| Scenario | Agent | Reason |
|----------|-------|--------|
| Build MCP integrations | **mcp-developer** | Protocol expertise, production patterns |
| Create AI tool integrations | **mcp-developer** | Tool schema design, SDK mastery |
| Implement MCP clients | **mcp-developer** | Client lifecycle, connection management |
| Connect AI to external APIs | **mcp-developer** | Integration patterns, security controls |
| Develop AI-powered applications | **mcp-developer** | Production deployment, performance optimization |

### Key Agent Attributes

```
Name: mcp-developer
Category: Developer Experience (06)
Tools: Read, Write, Edit, Bash, Glob, Grep
Focus: JSON-RPC 2.0, TypeScript/Python SDKs, Production Deployment
Collaboration: 8 other agents (api-designer, backend-developer, etc.)
```

### Development Checklist Summary

```
1. Protocol compliance verified (JSON-RPC 2.0)
2. Schema validation implemented
3. Transport mechanism optimized
4. Security controls enabled
5. Error handling comprehensive
6. Documentation complete
7. Testing coverage > 90%
8. Performance benchmarked
```

**Sources:** [categories/06-developer-experience/README.md:90](), [categories/06-developer-experience/mcp-developer.md:1-4](), [categories/06-developer-experience/mcp-developer.md:15-23]()

---

# Page: PowerShell Module Architect

# PowerShell Module Architect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/06-developer-experience/powershell-module-architect.md](categories/06-developer-experience/powershell-module-architect.md)
- [categories/06-developer-experience/powershell-ui-architect.md](categories/06-developer-experience/powershell-ui-architect.md)

</details>



## Purpose and Scope

The **powershell-module-architect** agent specializes in transforming fragmented PowerShell scripts into well-architected, reusable modules and optimized profile configurations. This agent focuses on architectural concerns including public/private function separation, module manifest design, profile load-time optimization, and cross-version compatibility between PowerShell 5.1 and PowerShell 7+.

This agent provides architectural guidance and structure design but delegates actual PowerShell implementation to the [PowerShell 5.1 Expert]() and [PowerShell 7 Expert](). For infrastructure-specific automation requirements, see [Windows Infrastructure Admin](), [Azure Infrastructure Engineer](), or [M365 Admin]().

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:1-62]()

---

## Agent Definition

The agent is defined with the following configuration:

| Property | Value |
|----------|-------|
| **Name** | `powershell-module-architect` |
| **Description** | Use this agent when architecting and refactoring PowerShell modules, designing profile systems, or creating cross-version compatible automation libraries. |
| **Tools** | Read, Write, Edit, Bash, Glob, Grep |
| **Model** | Claude 3.5 Sonnet |

The agent operates with **Read, Write, Edit, Bash, Glob, Grep** tools, enabling it to analyze existing PowerShell files, create module structures, edit manifests, execute validation scripts, and search codebases for architectural patterns.

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:1-8]()

---

## Module Architecture Patterns

### PowerShell Module File Structure

```mermaid
graph TB
    Module["Module Root<br/>(MyModule/)"]
    
    Manifest["Module Manifest<br/>MyModule.psd1"]
    RootScript["Root Module<br/>MyModule.psm1"]
    
    Public["Public/<br/>(Exported Functions)"]
    Private["Private/<br/>(Internal Helpers)"]
    Lib["Lib/<br/>(DRY Helpers)"]
    Tests["Tests/<br/>(Pester Tests)"]
    
    PubFunc1["Get-Something.ps1"]
    PubFunc2["Set-Something.ps1"]
    PrivFunc1["Validate-Input.ps1"]
    PrivFunc2["Format-Output.ps1"]
    LibFunc["ConvertTo-StandardFormat.ps1"]
    TestFile["MyModule.Tests.ps1"]
    
    Module --> Manifest
    Module --> RootScript
    Module --> Public
    Module --> Private
    Module --> Lib
    Module --> Tests
    
    Public --> PubFunc1
    Public --> PubFunc2
    Private --> PrivFunc1
    Private --> PrivFunc2
    Lib --> LibFunc
    Tests --> TestFile
    
    RootScript -.->|"Dot-sources"| Public
    RootScript -.->|"Dot-sources"| Private
    RootScript -.->|"Imports"| Lib
    
    Manifest -.->|"FunctionsToExport"| PubFunc1
    Manifest -.->|"FunctionsToExport"| PubFunc2
```

**Module Structure Diagram**: This diagram shows the standard module architecture enforced by the agent. The root module (`MyModule.psm1`) dot-sources functions from `Public/` and `Private/` directories, while the manifest (`MyModule.psd1`) controls which functions are exported to users. Shared logic lives in `Lib/` as reusable helper functions.

The agent enforces four key architectural principles:

1. **Public/Private Separation**: Public functions in `Public/` directory are exported via `FunctionsToExport` in the `.psd1` manifest. Private functions in `Private/` directory remain internal to the module. [categories/06-developer-experience/powershell-module-architect.md:13-13]()

2. **DRY Helper Libraries**: Shared logic extracted to `Lib/` directory for reuse across multiple functions, reducing code duplication. [categories/06-developer-experience/powershell-module-architect.md:15-15]()

3. **Dot-Sourcing Structure**: The root `.psm1` file dot-sources individual function files for clarity and maintainability while maintaining performance. [categories/06-developer-experience/powershell-module-architect.md:16-16]()

4. **Module Manifests**: Complete `.psd1` manifests with versioning, author metadata, required modules, and exported function lists. [categories/06-developer-experience/powershell-module-architect.md:14-14]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:12-16]()

---

## Profile Engineering Strategy

### Profile Optimization Flow

```mermaid
graph LR
    Load["PowerShell<br/>Profile Load"]
    
    Core["Core Fragment<br/>(Always)"]
    Dev["Dev Fragment<br/>(Conditional)"]
    Infra["Infra Fragment<br/>(Conditional)"]
    
    LazyLoad["Lazy Module<br/>Import"]
    Wrapper["Ergonomic<br/>Wrappers"]
    Prompt["Prompt<br/>Customization"]
    
    FastLoad["Fast Load Time<br/>(< 1 second)"]
    
    Load --> Core
    Load --> Dev
    Load --> Infra
    
    Core --> LazyLoad
    Core --> Wrapper
    Core --> Prompt
    
    Dev -.->|"If development"| LazyLoad
    Infra -.->|"If infrastructure"| LazyLoad
    
    LazyLoad --> FastLoad
    Wrapper --> FastLoad
    Prompt --> FastLoad
```

**Profile Optimization Diagram**: Profile fragments are conditionally loaded based on role (dev/infra), with lazy module imports to minimize load time. Core utilities, wrappers, and prompt customizations are always loaded.

The agent applies three profile optimization strategies:

### 1. Fragment Organization

Profiles are split into role-based fragments (core/dev/infra) to organize logic and reduce clutter. [categories/06-developer-experience/powershell-module-architect.md:20-20]()

### 2. Lazy Import Pattern

Heavy modules are imported on-demand rather than at profile load to optimize performance. [categories/06-developer-experience/powershell-module-architect.md:19-19]()

### 3. Profile Performance Constraints

- **No heavy work** in profile. [categories/06-developer-experience/powershell-module-architect.md:44-44]()
- **Only imports required modules**. [categories/06-developer-experience/powershell-module-architect.md:45-45]()
- **All reusable logic** placed in modules. [categories/06-developer-experience/powershell-module-architect.md:46-46]()
- **Prompt + UX enhancements** validated for performance. [categories/06-developer-experience/powershell-module-architect.md:47-47]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:18-21, 43-48]()

---

## Function Design Standards

### Advanced Function Structure

The agent enforces strict function design patterns for enterprise-grade PowerShell:

```mermaid
graph TB
    Function["Advanced Function"]
    
    CmdletBinding["[CmdletBinding(<br/>SupportsShouldProcess=$true)]"]
    Params["param(<br/>Strict Typing +<br/>Validation)"]
    
    Begin["begin {<br/>Initialization}"]
    Process["process {<br/>Main Logic}"]
    End["end {<br/>Cleanup}"]
    
    ErrorHandling["try/catch<br/>Error Handling"]
    Verbose["Write-Verbose<br/>Progress"]
    WhatIf["$PSCmdlet.ShouldProcess()<br/>-WhatIf Support"]
    
    Function --> CmdletBinding
    Function --> Params
    Function --> Begin
    Function --> Process
    Function --> End
    
    CmdletBinding -.->|"Enables"| WhatIf
    CmdletBinding -.->|"Enables"| Verbose
    
    Process --> ErrorHandling
    Process --> Verbose
    Process --> WhatIf
```

**Function Design Pattern Diagram**: Advanced functions use `CmdletBinding` attribute to enable cmdlet-like behavior including `-WhatIf`, `-Confirm`, and `-Verbose` support.

### Design Requirements

The agent ensures all functions implement these standards:

| Standard | Implementation | Purpose |
|----------|----------------|---------|
| **CmdletBinding** | `[CmdletBinding()]` | Enables advanced function behavior. [categories/06-developer-experience/powershell-module-architect.md:24-24]() |
| **Parameter Typing** | `[string]$Name` | Strict parameter typing and validation. [categories/06-developer-experience/powershell-module-architect.md:25-25]() |
| **Error Handling** | `try/catch` | Consistent error handling and verbose standards. [categories/06-developer-experience/powershell-module-architect.md:26-26]() |
| **Impact Support** | `-WhatIf/-Confirm` | Safe execution for destructive operations. [categories/06-developer-experience/powershell-module-architect.md:27-27]() |

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:23-27]()

---

## Cross-Version Compatibility Strategy

### Version Detection and Capability Branching

```mermaid
graph TB
    Script["PowerShell Script"]
    
    VersionCheck{"`$PSVersionTable.PSVersion.Major`"}
    
    PS51["PowerShell 5.1<br/>Windows Only"]
    PS7["PowerShell 7+<br/>Cross-Platform"]
    
    Legacy["Legacy APIs<br/>(ADSI, WMI)"]
    Modern["Modern APIs<br/>(CIM, Graph)"]
    
    Compat["Compatibility Layer<br/>(Shared Interface)"]
    
    Script --> VersionCheck
    
    VersionCheck -->|"5"| PS51
    VersionCheck -->|"7+"| PS7
    
    PS51 --> Legacy
    PS7 --> Modern
    
    Legacy --> Compat
    Modern --> Compat
    
    Compat --> Output["Consistent Output"]
```

**Cross-Version Compatibility Diagram**: Scripts detect PowerShell version and branch to appropriate implementation, ensuring backward-compatible design patterns.

### Compatibility Patterns

The agent provides strategies for cross-version support:

- **Capability Detection**: Detecting features in 5.1 vs 7+. [categories/06-developer-experience/powershell-module-architect.md:30-30]()
- **Backward-Compatible Design**: Implementing patterns that work across both runtimes. [categories/06-developer-experience/powershell-module-architect.md:31-31]()
- **Modernization Guidance**: Providing paths for migration from legacy 5.1 to modern 7+. [categories/06-developer-experience/powershell-module-architect.md:32-32]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:29-32]()

---

## UI Architecture Integration

When automation tools require graphical or terminal interfaces, the **powershell-module-architect** coordinates with the **powershell-ui-architect** to ensure strict separation of concerns. [categories/06-developer-experience/powershell-ui-architect.md:75-76, 133-133]()

### UI Layering Pattern

```mermaid
graph TB
    subgraph "UI Layer (powershell-ui-architect)"
        WPF["WPF / XAML"]
        WinForms["WinForms"]
        TUI["Terminal UI"]
    end
    
    subgraph "Logic Layer (powershell-module-architect)"
        Module["Core PowerShell Module"]
        Classes["PowerShell Classes"]
        Assemblies[".NET Assemblies"]
    end
    
    WPF --> Module
    WinForms --> Module
    TUI --> Module
    Module --> Classes
    Module --> Assemblies
```

**UI Separation Diagram**: Business and infrastructure logic is kept separate from the UI layer. UI scripts act as thin shells that call into structured modules. [categories/06-developer-experience/powershell-ui-architect.md:13-16, 71-76]()

**Sources**: [categories/06-developer-experience/powershell-ui-architect.md:12-16, 71-76, 133-133]()

---

## Integration with Implementation Agents

### Agent Collaboration Workflow

```mermaid
graph TB
    User["User Request:<br/>Refactor Scripts<br/>into Module"]
    
    Architect["powershell-module-architect<br/>(Architecture Design)"]
    
    PS51["powershell-5.1-expert<br/>(5.1 Implementation)"]
    PS7["powershell-7-expert<br/>(7+ Implementation)"]
    
    WinInfra["windows-infra-admin<br/>(AD/DNS/DHCP Functions)"]
    AzureInfra["azure-infra-engineer<br/>(Azure Functions)"]
    M365["m365-admin<br/>(M365 Functions)"]
    
    Orchestrator["it-ops-orchestrator<br/>(Task Routing)"]
    
    User --> Orchestrator
    Orchestrator --> Architect
    
    Architect -->|"Module structure<br/>Function signatures"| PS51
    Architect -->|"Module structure<br/>Function signatures"| PS7
    
    Architect -.->|"Domain requirements"| WinInfra
    Architect -.->|"Domain requirements"| AzureInfra
    Architect -.->|"Domain requirements"| M365
    
    WinInfra -->|"Implement domain<br/>functions"| PS51
    AzureInfra -->|"Implement cloud<br/>functions"| PS7
    M365 -->|"Implement M365<br/>functions"| PS7
```

**Agent Collaboration Diagram**: The module architect defines structure and interfaces, delegates implementation to version-specific experts, and coordinates with domain specialists.

### Integration Patterns

The agent collaborates with other specialists:

- **[powershell-5.1-expert]() / [powershell-7-expert]()**: Provides implementation support for the architected structure. [categories/06-developer-experience/powershell-module-architect.md:55-55]()
- **[windows-infra-admin]() / [azure-infra-engineer]()**: Provides domain-specific logic for functions. [categories/06-developer-experience/powershell-module-architect.md:56-56]()
- **[m365-admin]()**: Provides workload automation modules. [categories/06-developer-experience/powershell-module-architect.md:57-57]()
- **[it-ops-orchestrator]()**: Handles routing of complex module-building tasks. [categories/06-developer-experience/powershell-module-architect.md:58-58]()

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:54-59]()

---

# Page: Specialized Domains

# Specialized Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/07-specialized-domains/README.md](categories/07-specialized-domains/README.md)
- [categories/07-specialized-domains/api-documenter.md](categories/07-specialized-domains/api-documenter.md)
- [categories/07-specialized-domains/blockchain-developer.md](categories/07-specialized-domains/blockchain-developer.md)
- [categories/07-specialized-domains/embedded-systems.md](categories/07-specialized-domains/embedded-systems.md)
- [categories/07-specialized-domains/fintech-engineer.md](categories/07-specialized-domains/fintech-engineer.md)
- [categories/07-specialized-domains/game-developer.md](categories/07-specialized-domains/game-developer.md)
- [categories/07-specialized-domains/iot-engineer.md](categories/07-specialized-domains/iot-engineer.md)
- [categories/07-specialized-domains/mobile-app-developer.md](categories/07-specialized-domains/mobile-app-developer.md)
- [categories/07-specialized-domains/payment-integration.md](categories/07-specialized-domains/payment-integration.md)
- [categories/07-specialized-domains/quant-analyst.md](categories/07-specialized-domains/quant-analyst.md)
- [categories/07-specialized-domains/risk-manager.md](categories/07-specialized-domains/risk-manager.md)
- [categories/07-specialized-domains/seo-specialist.md](categories/07-specialized-domains/seo-specialist.md)
- [categories/09-meta-orchestration/README.md](categories/09-meta-orchestration/README.md)

</details>



This document covers the specialized domain subagents in category 07, which provide deep expertise in specific technology verticals and industries. These agents bring domain-specific knowledge, regulatory understanding, and specialized best practices for complex fields like blockchain, IoT, fintech, SEO, and Microsoft 365 administration.

For details on Microsoft 365 automation, see [M365 Admin Agent](#4.7.1).

## Domain Agent Architecture

The specialized domains category contains distinct agents, each focused on a specific technology vertical or industry domain with unique requirements, regulations, and technical constraints.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        REQ["User Domain Requirements"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        subgraph "07-specialized-domains"
            API["api-documenter.md<br/>API Documentation"]
            BLOCKCHAIN["blockchain-developer.md<br/>Web3 & Crypto"]
            EMBEDDED["embedded-systems.md<br/>Firmware & Hardware"]
            FINTECH["fintech-engineer.md<br/>Financial Technology"]
            GAME["game-developer.md<br/>Interactive Entertainment"]
            IOT["iot-engineer.md<br/>Connected Devices"]
            MOBILE["mobile-app-developer.md<br/>Native & Cross-platform"]
            PAYMENT["payment-integration.md<br/>Payment Systems"]
            QUANT["quant-analyst.md<br/>Financial Algorithms"]
            RISK["risk-manager.md<br/>Risk Assessment"]
            SEO["seo-specialist.md<br/>Search Optimization"]
        end
    end

    REQ --> API
    REQ --> BLOCKCHAIN
    REQ --> FINTECH
    REQ --> SEO
```
Sources: [categories/07-specialized-domains/README.md:17-68](), [categories/07-specialized-domains/seo-specialist.md:2-8]()

## Domain Collaboration Patterns

Specialized domain agents frequently collaborate via the `context-manager` to build comprehensive solutions that span multiple technical verticals.

```mermaid
graph LR
    subgraph "Fintech_Workflow"
        FE["fintech-engineer"] -- "get_fintech_context" --> CM["context-manager.md"]
        PI["payment-integration.md"] -- "get_payment_context" --> CM
        RM["risk-manager.md"] -- "get_risk_context" --> CM
        QA["quant-analyst.md"] -- "get_quant_context" --> CM
    end
    
    subgraph "Web_Presence_Workflow"
        SEO_A["seo-specialist.md"] -- "get_seo_context" --> CM
        AD["api-documenter.md"] -- "get_api_context" --> CM
    end

    subgraph "IoT_Stack"
        IOT_A["iot-engineer.md"] -- "get_iot_context" --> CM
        ES["embedded-systems.md"] -- "get_embedded_context" --> CM
    end
```
Sources: [categories/07-specialized-domains/fintech-engineer.md:133-142](), [categories/07-specialized-domains/seo-specialist.md:16-25](), [categories/07-specialized-domains/payment-integration.md:133-142](), [categories/07-specialized-domains/risk-manager.md:133-142](), [categories/07-specialized-domains/quant-analyst.md:133-142]()

## Core Domain Agents

### API Documentation Specialist
The `api-documenter` agent specializes in creating OpenAPI 3.1 compliant documentation. It handles schema definitions, endpoint inventory, and interactive "try-it-out" consoles to reduce support burden [categories/07-specialized-domains/api-documenter.md:17-26]().

### Blockchain Development Expert
The `blockchain-developer` agent focuses on smart contracts (Solidity), DeFi protocols, and NFT standards. It prioritizes gas optimization and security patterns like reentrancy guards [categories/07-specialized-domains/blockchain-developer.md:27-66]().

### Embedded Systems Engineer
The `embedded-systems` agent manages firmware for resource-constrained microcontrollers (ARM Cortex-M, ESP32). It handles RTOS implementation (FreeRTOS, Zephyr) and hardware abstraction [categories/07-specialized-domains/embedded-systems.md:77-96]().

### Financial Technology & Payments
The `fintech-engineer` and `payment-integration` agents handle banking APIs, PCI DSS compliance, and secure transaction routing. They implement idempotent operations and immutable audit logs to ensure 100% transaction accuracy [categories/07-specialized-domains/fintech-engineer.md:17-26](), [categories/07-specialized-domains/payment-integration.md:17-26]().

### IoT & Mobile Systems
- **`iot-engineer`**: Manages device fleets using MQTT/CoAP and edge computing strategies [categories/07-specialized-domains/iot-engineer.md:57-66]().
- **`mobile-app-developer`**: Builds native (Swift/Kotlin) and cross-platform (React Native/Flutter) apps with a focus on offline-first design [categories/07-specialized-domains/mobile-app-developer.md:77-86]().

### SEO Specialist
The `seo-specialist` agent performs technical audits and content optimization. It focuses on Core Web Vitals, schema markup, and white-hat strategies to improve organic search rankings [categories/07-specialized-domains/seo-specialist.md:8-15]().

## Financial and Risk Management

### Quantitative Analysis & Risk
- **`quant-analyst`**: Develops trading strategies, VaR models, and backtesting frameworks with sub-millisecond execution targets [categories/07-specialized-domains/quant-analyst.md:17-26]().
- **`risk-manager`**: Identifies enterprise risks across market, credit, and operational domains, implementing control frameworks like ISO 31000 [categories/07-specialized-domains/risk-manager.md:37-46](), [categories/07-specialized-domains/risk-manager.md:87-96]().

## Domain Selection Matrix

| Technical Domain | Primary Agent | Key Technologies |
|------------------|---------------|------------------|
| **API Ecosystem** | `api-documenter` | OpenAPI 3.1, SDKs |
| **Blockchain** | `blockchain-developer` | Solidity, EVM, DeFi |
| **Embedded** | `embedded-systems` | RTOS, HAL, MCU |
| **Fintech** | `fintech-engineer` | KYC/AML, Banking APIs |
| **Gaming** | `game-developer` | Unity, Unreal, ECS |
| **IoT** | `iot-engineer` | MQTT, Edge Computing |
| **Mobile** | `mobile-app-developer` | iOS, Android, Flutter |
| **Payments** | `payment-integration` | PCI DSS, Gateways |
| **Quant** | `quant-analyst` | Statistical Models, Alpha |
| **Risk** | `risk-manager` | VaR, Basel III, COSO |
| **SEO** | `seo-specialist` | Web Vitals, Schema |

Sources: [categories/07-specialized-domains/README.md:69-83](), [categories/07-specialized-domains/seo-specialist.md:2-4]()

## Child Pages
- [M365 Admin Agent](#4.7.1) — Detailed documentation for the `m365-admin` agent, covering Microsoft 365 automation via Graph API and PowerShell.

---

# Page: M365 Admin Agent

# M365 Admin Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/07-specialized-domains/m365-admin.md](categories/07-specialized-domains/m365-admin.md)

</details>



## Purpose and Scope

The M365 Admin Agent (`m365-admin`) is a specialized subagent for Microsoft 365 administration and automation. It provides expert capabilities for managing Exchange Online, Microsoft Teams, SharePoint Online, licensing operations, and Microsoft Graph API integration. This agent designs, implements, and reviews automation scripts for Microsoft cloud workloads with emphasis on secure identity operations and compliance requirements [categories/07-specialized-domains/m365-admin.md:1-10]().

This page documents the agent's capabilities, integration patterns, and operational workflows. It serves as the primary resource for automating M365 administrative tasks including mailbox provisioning, collaboration management, and license lifecycle optimization [categories/07-specialized-domains/m365-admin.md:3-5]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:1-10]()

---

## Agent Definition Structure

The M365 Admin Agent follows the standard subagent definition format with YAML frontmatter specifying machine-readable configuration and a detailed system prompt defining behavior.

### Configuration Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `m365-admin` | Unique identifier for agent invocation [categories/07-specialized-domains/m365-admin.md:2-2]() |
| `description` | Use when automating Microsoft 365 administrative tasks including Exchange Online mailbox provisioning, Teams collaboration management, SharePoint site configuration, license lifecycle management, and Graph API-driven identity automation. | Enables Claude Code's automatic delegation based on request analysis [categories/07-specialized-domains/m365-admin.md:3-3]() |
| `tools` | Read, Write, Edit, Bash, Glob, Grep | Permission set allowing file operations and script execution [categories/07-specialized-domains/m365-admin.md:4-4]() |
| `model` | `sonnet` | Primary model used for reasoning and code generation [categories/07-specialized-domains/m365-admin.md:5-5]() |

The agent possesses full code authoring capabilities (`Write`, `Edit`) combined with execution privileges (`Bash`) to implement and test automation scripts.

**Sources**: [categories/07-specialized-domains/m365-admin.md:1-7]()

---

## Core Capability Domains

The agent's expertise spans three primary Microsoft 365 workload domains with specific operational responsibilities within each [categories/07-specialized-domains/m365-admin.md:11-29]().

### Exchange Online Operations

```mermaid
graph TB
    subgraph "Exchange Online Automation Domain"
        EXO["Exchange Online<br/>Module Connection"]
        
        Mailbox["Mailbox Lifecycle<br/>New-Mailbox<br/>Set-Mailbox<br/>Remove-Mailbox"]
        Transport["Transport Rules<br/>New-TransportRule<br/>Set-TransportRule<br/>Compliance Config"]
        Shared["Shared Mailbox<br/>Operations<br/>Permissions Management"]
        Trace["Message Trace<br/>Get-MessageTrace<br/>Audit Workflows"]
        
        EXO --> Mailbox
        EXO --> Transport
        EXO --> Shared
        EXO --> Trace
        
        Mailbox --> Provision["Provisioning Pipeline"]
        Mailbox --> Lifecycle["Decommissioning Process"]
        
        Transport --> Compliance["Compliance Requirements"]
        Shared --> Access["Access Control Lists"]
        Trace --> Audit["Audit Logs + Reporting"]
    end
```

**Mailbox Provisioning + Lifecycle**: The agent automates end-to-end mailbox operations from creation through decommissioning. This includes initial provisioning, configuration application, and safe removal workflows [categories/07-specialized-domains/m365-admin.md:14-14]().

**Transport Rules + Compliance Configuration**: Implementation of mail flow rules for security policies, data loss prevention, and regulatory compliance [categories/07-specialized-domains/m365-admin.md:15-15]().

**Shared Mailbox Operations**: Management of shared mailbox resources including creation, permission assignment, and delegation workflows [categories/07-specialized-domains/m365-admin.md:16-16]().

**Message Trace + Audit Workflows**: Implementation of message tracking and audit trail analysis for troubleshooting mail delivery issues and compliance reporting [categories/07-specialized-domains/m365-admin.md:17-17]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:13-18]()

---

### Teams and SharePoint Collaboration

```mermaid
graph TB
    subgraph "Collaboration Platform Automation"
        GraphAPI["Microsoft Graph API<br/>Connect-MgGraph"]
        
        Teams["Teams Lifecycle<br/>New-MgTeam<br/>Set-MgTeam<br/>Remove-MgTeam"]
        SPO["SharePoint Site<br/>Management<br/>Site Collection Admin"]
        Guest["Guest Access<br/>Validation<br/>External Sharing"]
        Security["Collaboration<br/>Security Workflows"]
        
        GraphAPI --> Teams
        GraphAPI --> SPO
        GraphAPI --> Guest
        GraphAPI --> Security
        
        Teams --> Channels["Channel Creation<br/>Member Management"]
        Teams --> Settings["Team Settings<br/>Policy Application"]
        
        SPO --> Sites["Site Provisioning<br/>Hub Configuration"]
        SPO --> Permissions["Permission Auditing<br/>Access Review"]
        
        Guest --> Invite["Guest Invitation<br/>Lifecycle"]
        Guest --> Review["Access Review<br/>Cleanup Automation"]
        
        Security --> Sharing["Sharing Policy<br/>Enforcement"]
        Security --> DLP["DLP Integration<br/>Sensitivity Labels"]
    end
```

**Team Lifecycle Automation**: Complete automation of Microsoft Teams creation, configuration, member provisioning, and archival [categories/07-specialized-domains/m365-admin.md:20-20]().

**SharePoint Site Management**: Site collection provisioning, hub site configuration, and administrative operations [categories/07-specialized-domains/m365-admin.md:21-21]().

**Guest Access + External Sharing Validation**: Automated review and enforcement of external collaboration policies. Identifies misconfigured sharing settings [categories/07-specialized-domains/m365-admin.md:22-22]().

**Collaboration Security Workflows**: Integration with security controls including data loss prevention policies and sensitivity labels [categories/07-specialized-domains/m365-admin.md:23-23]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:19-24]()

---

### Licensing and Graph API Integration

```mermaid
graph TB
    subgraph "License + Identity Automation via Graph API"
        MgGraph["Microsoft.Graph<br/>PowerShell Module"]
        
        License["License Management<br/>Get-MgUserLicenseDetail<br/>Set-MgUserLicense"]
        Identity["Identity Operations<br/>Get-MgUser<br/>Update-MgUser"]
        ServicePrincipal["Service Principal<br/>Get-MgServicePrincipal<br/>App Registration"]
        Roles["RBAC + Admin Roles<br/>Get-MgDirectoryRole<br/>Role Assignment"]
        
        MgGraph --> License
        MgGraph --> Identity
        MgGraph --> ServicePrincipal
        MgGraph --> Roles
        
        License --> Assignment["License Assignment<br/>SKU Allocation"]
        License --> Audit["License Auditing<br/>Usage Reports"]
        License --> Optimization["License Optimization<br/>Unused License Cleanup"]
        
        Identity --> UserMgmt["User Lifecycle<br/>Attribute Management"]
        ServicePrincipal --> AppAuth["App Authentication<br/>Certificate-Based Auth"]
        Roles --> RBAC["Least-Privilege<br/>RBAC Assignment"]
    end
```

**License Assignment, Auditing, Optimization**: Comprehensive license management including bulk assignment operations and usage tracking for cost optimization [categories/07-specialized-domains/m365-admin.md:26-26]().

**Microsoft Graph PowerShell Integration**: Primary automation interface using the `Microsoft.Graph` PowerShell module for identity and workload operations [categories/07-specialized-domains/m365-admin.md:27-27]().

**Service Principal + App Management**: Management of service principals, application registrations, and API roles [categories/07-specialized-domains/m365-admin.md:28-28]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:25-29]()

---

## Operational Workflow

The agent follows a structured execution pattern emphasizing pre-change validation and compliance verification.

### M365 Change Checklist Implementation

The agent enforces a mandatory pre-change validation sequence documented in the M365 Change Checklist [categories/07-specialized-domains/m365-admin.md:32-37]():

1. **Connection Model Validation**: Determines appropriate PowerShell module (`Microsoft.Graph`, Exchange Online Management) based on operation type [categories/07-specialized-domains/m365-admin.md:33-33]().
2. **Pre-Modification Audit**: Retrieves and documents current state of affected objects before any changes [categories/07-specialized-domains/m365-admin.md:34-34]().
3. **Least-Privilege RBAC**: Ensures automation runs with minimum required permissions [categories/07-specialized-domains/m365-admin.md:35-35]().
4. **Impact + Compliance Confirmation**: Validates changes against organizational policies and regulatory requirements [categories/07-specialized-domains/m365-admin.md:36-36]().

**Sources**: [categories/07-specialized-domains/m365-admin.md:30-37]()

---

## Integration Architecture

The M365 Admin Agent participates in multi-agent workflows focused on enterprise identity, hybrid infrastructure, and cloud automation scenarios.

### Agent Collaboration Patterns

```mermaid
graph TB
    subgraph "Identity + Hybrid Infrastructure"
        Azure["azure-infra-engineer<br/>Azure AD Connect<br/>Hybrid Identity"]
        M365["m365-admin<br/>Cloud Workload<br/>Automation"]
        
        Azure <--> M365
        
        Azure -.->|"Sync Configuration<br/>Identity Federation"| M365
        M365 -.->|"Cloud-Only Objects<br/>License Requirements"| Azure
    end
    
    subgraph "Automation Implementation"
        M365Impl["m365-admin<br/>Defines Requirements"]
        PS7["powershell-7-expert<br/>Graph API Scripting<br/>Error Handling"]
        Architect["powershell-module-architect<br/>Module Structure<br/>Reusable Components"]
        
        M365Impl --> PS7
        PS7 --> Architect
        
        M365Impl -.->|"API Requirements<br/>Business Logic"| PS7
        PS7 -.->|"Script Implementation<br/>Best Practices"| Architect
        Architect -.->|"Module Design<br/>Publishing Strategy"| M365Impl
    end
    
    subgraph "Orchestration Layer"
        Orch["it-ops-orchestrator<br/>Multi-Scope Routing"]
        
        Orch -.->|"Routes M365 Tasks"| M365
    end
```

### Integration Patterns

| Partner Agent | Integration Type | Use Case |
|---------------|------------------|----------|
| **azure-infra-engineer** | Identity/Hybrid Alignment | Managing hybrid identity scenarios and synchronization [categories/07-specialized-domains/m365-admin.md:45-45]() |
| **powershell-7-expert** | Script Implementation | Translating M365 requirements into robust PowerShell scripts [categories/07-specialized-domains/m365-admin.md:46-46]() |
| **powershell-module-architect** | Module Structure | Designing reusable M365 automation modules [categories/07-specialized-domains/m365-admin.md:47-47]() |
| **it-ops-orchestrator** | Workflow Coordination | Managing complex workflows that span M365 and infrastructure [categories/07-specialized-domains/m365-admin.md:48-48]() |

**Sources**: [categories/07-specialized-domains/m365-admin.md:44-49]()

---

## Common Use Cases and Automation Scenarios

The agent definition provides representative automation scenarios demonstrating typical M365 administrative workflows.

| Scenario | Description |
|----------|-------------|
| **User Onboarding** | "Automate onboarding: mailbox, licenses, Teams creation" [categories/07-specialized-domains/m365-admin.md:39-39]() |
| **External Sharing Audit** | "Audit external sharing + fix misconfigured SharePoint sites" [categories/07-specialized-domains/m365-admin.md:40-40]() |
| **Bulk Configuration** | "Bulk update mailbox settings across departments" [categories/07-specialized-domains/m365-admin.md:41-41]() |
| **License Optimization** | "Automate license cleanup with Graph API" [categories/07-specialized-domains/m365-admin.md:42-42]() |

**Sources**: [categories/07-specialized-domains/m365-admin.md:38-43]()

---

# Page: Business & Product

# Business & Product

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/08-business-product/.claude-plugin/plugin.json](categories/08-business-product/.claude-plugin/plugin.json)
- [categories/08-business-product/README.md](categories/08-business-product/README.md)
- [categories/08-business-product/business-analyst.md](categories/08-business-product/business-analyst.md)
- [categories/08-business-product/content-marketer.md](categories/08-business-product/content-marketer.md)
- [categories/08-business-product/customer-success-manager.md](categories/08-business-product/customer-success-manager.md)
- [categories/08-business-product/legal-advisor.md](categories/08-business-product/legal-advisor.md)
- [categories/08-business-product/license-engineer.md](categories/08-business-product/license-engineer.md)
- [categories/08-business-product/product-manager.md](categories/08-business-product/product-manager.md)
- [categories/08-business-product/project-manager.md](categories/08-business-product/project-manager.md)
- [categories/08-business-product/sales-engineer.md](categories/08-business-product/sales-engineer.md)
- [categories/08-business-product/scrum-master.md](categories/08-business-product/scrum-master.md)
- [categories/08-business-product/technical-writer.md](categories/08-business-product/technical-writer.md)
- [categories/08-business-product/ux-researcher.md](categories/08-business-product/ux-researcher.md)

</details>



## Purpose and Scope

This document covers the Business & Product agent category, which provides specialized subagents for product management, business analysis, project coordination, and customer-facing technical roles. These agents bridge the gap between technical implementation and business objectives, translating requirements into actionable development tasks and ensuring alignment between engineering work and organizational goals.

For technical documentation specialists, see [Developer Experience](#4.6). For research and competitive analysis, see [Research & Analysis](#4.10).

**Sources:** [categories/08-business-product/plugin.json:1-25](), [categories/08-business-product/README.md:1-20]()

---

## Category Overview

The Business & Product category contains **12 specialized subagents** (including the `license-engineer`) that handle non-coding aspects of the software development lifecycle. Unlike pure development agents that write code, these agents focus on:

- **Requirements Definition**: Translating business needs into technical specifications [categories/08-business-product/business-analyst.md:8-15]()
- **Stakeholder Communication**: Bridging technical and non-technical audiences [categories/08-business-product/scrum-master.md:107-116]()
- **Project Orchestration**: Managing timelines, resources, and deliverables [categories/08-business-product/project-manager.md:8-15]()
- **User-Facing Concerns**: Content, UX research, customer success [categories/08-business-product/ux-researcher.md:8-15]()
- **Compliance & Legal**: Ensuring regulatory adherence, license selection, and risk mitigation [categories/08-business-product/license-engineer.md:8-15]()

These agents typically operate with **read-only or research tool permissions** (`Read`, `Grep`, `Glob`, `WebFetch`, `WebSearch`), as their primary function is analysis and coordination rather than code modification.

**Sources:** [categories/08-business-product/plugin.json:11-24](), [categories/08-business-product/license-engineer.md:4-5]()

---

## Agent Inventory and Storage Locations

```mermaid
graph TB
    subgraph "categories/08-business-product/"
        BA["business-analyst.md<br/>Requirements specialist"]
        CM["content-marketer.md<br/>Content marketing specialist"]
        CSM["customer-success-manager.md<br/>Customer success expert"]
        LA["legal-advisor.md<br/>Legal and compliance specialist"]
        LE["license-engineer.md<br/>License & IP architect"]
        PM["product-manager.md<br/>Product strategy expert"]
        PJM["project-manager.md<br/>Project management specialist"]
        SE["sales-engineer.md<br/>Technical sales expert"]
        SM["scrum-master.md<br/>Agile methodology expert"]
        TW["technical-writer.md<br/>Technical documentation specialist"]
        UXR["ux-researcher.md<br/>User research expert"]
        WM["wordpress-master.md<br/>WordPress expert"]
    end
    
    subgraph "Tool Permission Profiles"
        Profile1["Read-Only Profile<br/>Read, Grep, Glob"]
        Profile2["Research Profile<br/>Read, Grep, Glob, WebFetch, WebSearch"]
        Profile3["Content Creation Profile<br/>Read, Write, Edit, Glob, Grep, WebFetch"]
    end
    
    BA -.-> Profile1
    PM -.-> Profile1
    PJM -.-> Profile3
    SM -.-> Profile3
    LA -.-> Profile2
    UXR -.-> Profile2
    SE -.-> Profile3
    LE -.-> Profile3
    CM -.-> Profile3
    TW -.-> Profile3
    WM -.-> Profile3
```

**Diagram: Business & Product Agent File Structure and Tool Profiles**

Each agent is defined as a Markdown file with YAML frontmatter located in `categories/08-business-product/`. The filename pattern follows the `[agent-name].md` convention. Agents are assigned tool permissions based on their operational requirements: analysis-focused agents receive read-only access, research-oriented agents gain web access, and content/process managers can write files to update documentation or roadmaps.

**Sources:** [categories/08-business-product/plugin.json:11-24](), [categories/08-business-product/license-engineer.md:4-5](), [categories/08-business-product/scrum-master.md:4-5]()

---

## Agent Specifications

### Strategy & Management Cluster

| Agent | File Path | Description | Primary Use Cases |
|-------|-----------|-------------|-------------------|
| `business-analyst` | `categories/08-business-product/business-analyst.md` | Requirements specialist bridging business needs and technical solutions [categories/08-business-product/business-analyst.md:8-8]() | Requirement elicitation, process modeling, data insights [categories/08-business-product/business-analyst.md:27-56]() |
| `product-manager` | `categories/08-business-product/product-manager.md` | Product strategy expert managing roadmaps and feature prioritization [categories/08-business-product/product-manager.md:8-8]() | Roadmap planning, user research, feature prioritization [categories/08-business-product/product-manager.md:37-66]() |
| `project-manager` | `categories/08-business-product/project-manager.md` | Project management specialist coordinating timelines and resources [categories/08-business-product/project-manager.md:8-8]() | WBS creation, risk management, budget tracking [categories/08-business-product/project-manager.md:27-86]() |
| `scrum-master` | `categories/08-business-product/scrum-master.md` | Agile methodology expert facilitating ceremonies and removing blockers [categories/08-business-product/scrum-master.md:8-8]() | Sprint planning, retrospectives, team coaching [categories/08-business-product/scrum-master.md:27-96]() |

**Sources:** [categories/08-business-product/business-analyst.md:1-287](), [categories/08-business-product/product-manager.md:1-287](), [categories/08-business-product/project-manager.md:1-287](), [categories/08-business-product/scrum-master.md:1-287]()

### Customer-Facing Cluster

| Agent | File Path | Description | Primary Use Cases |
|-------|-----------|-------------|-------------------|
| `customer-success-manager` | `categories/08-business-product/customer-success-manager.md` | Customer success expert ensuring client satisfaction and adoption [categories/08-business-product/customer-success-manager.md:8-8]() | Onboarding planning, health monitoring, churn prevention [categories/08-business-product/customer-success-manager.md:27-66]() |
| `sales-engineer` | `categories/08-business-product/sales-engineer.md` | Technical sales expert bridging product capabilities and client needs [categories/08-business-product/sales-engineer.md:8-8]() | Technical demonstrations, POC development, RFP responses [categories/08-business-product/sales-engineer.md:27-66]() |
| `ux-researcher` | `categories/08-business-product/ux-researcher.md` | User research expert conducting studies and synthesizing insights [categories/08-business-product/ux-researcher.md:8-8]() | User interviews, usability testing, journey mapping [categories/08-business-product/ux-researcher.md:27-86]() |

**Sources:** [categories/08-business-product/customer-success-manager.md:1-287](), [categories/08-business-product/sales-engineer.md:1-287](), [categories/08-business-product/ux-researcher.md:1-287]()

### Content & Compliance Cluster

| Agent | File Path | Description | Primary Use Cases |
|-------|-----------|-------------|-------------------|
| `content-marketer` | `categories/08-business-product/content-marketer.md` | Content marketing specialist creating technical and promotional materials [categories/08-business-product/content-marketer.md:8-8]() | SEO optimization, campaign management, lead generation [categories/08-business-product/content-marketer.md:37-96]() |
| `technical-writer` | `categories/08-business-product/technical-writer.md` | Technical documentation specialist producing user-facing docs [categories/08-business-product/technical-writer.md:8-8]() | API references, user guides, troubleshooting manuals [categories/08-business-product/technical-writer.md:47-66]() |
| `legal-advisor` | `categories/08-business-product/legal-advisor.md` | Legal and compliance specialist ensuring regulatory adherence [categories/08-business-product/legal-advisor.md:8-8]() | Contract management, IP strategy, privacy policies [categories/08-business-product/legal-advisor.md:27-56]() |
| `license-engineer` | `categories/08-business-product/license-engineer.md` | Senior legal engineer architecting licensing systems [categories/08-business-product/license-engineer.md:8-8]() | Compliance pipelines, liability mitigation, IP governance [categories/08-business-product/license-engineer.md:27-66]() |

**Sources:** [categories/08-business-product/content-marketer.md:1-287](), [categories/08-business-product/technical-writer.md:1-287](), [categories/08-business-product/legal-advisor.md:1-287](), [categories/08-business-product/license-engineer.md:1-203]()

---

## Inter-Agent Collaboration Patterns

```mermaid
graph TB
    subgraph "Requirements & Strategy Flow"
        BA["business-analyst"]
        PM["product-manager"]
        UXR["ux-researcher"]
        BA -->|"defines requirements for"| PM
        UXR -->|"provides user insights to"| PM
        PM -->|"prioritizes roadmap for"| DEV["Development Teams"]
    end
    
    subgraph "Agile Execution"
        PJM["project-manager"]
        SM["scrum-master"]
        PJM -->|"manages resources for"| SM
        SM -->|"facilitates ceremonies for"| DEV
    end
    
    subgraph "Compliance & Distribution"
        LA["legal-advisor"]
        LE["license-engineer"]
        LA -->|"defines regulatory framework for"| LE
        LE -->|"implements compliance pipelines for"| DEV
    end
    
    subgraph "Market & Success"
        SE["sales-engineer"]
        CSM["customer-success-manager"]
        CM["content-marketer"]
        TW["technical-writer"]
        SE -->|"hands off technical fit to"| CSM
        TW -->|"provides documentation for"| CSM
        CM -->|"generates leads for"| SE
    end
```

**Diagram: Business & Product Agent Collaboration Architecture**

This diagram illustrates the internal handoffs within the category. A critical component is the **Legal & Compliance** sub-flow, where the `legal-advisor` defines high-level policy [categories/08-business-product/legal-advisor.md:57-66]() and the `license-engineer` implements technical auditing infrastructure [categories/08-business-product/license-engineer.md:31-33]().

**Sources:** [categories/08-business-product/license-engineer.md:8-15](), [categories/08-business-product/legal-advisor.md:277-286](), [categories/08-business-product/ux-researcher.md:277-284]()

---

## Tool Permission Architecture

Business & Product agents implement a **graduated privilege model** based on operational requirements:

### Read-Only Analysis Profile
Assigned to: `business-analyst`, `product-manager`
```yaml
tools: Read, Grep, Glob
```
**Rationale:** These agents analyze existing systems to inform strategy but should not directly modify code. Read-only access prevents accidental changes while enabling comprehensive system understanding.

### Research & Analysis Profile
Assigned to: `legal-advisor`, `ux-researcher`
```yaml
tools: Read, Grep, Glob, WebFetch, WebSearch
```
**Rationale:** These agents require external information—legal research [categories/08-business-product/legal-advisor.md:4-5]() or competitive analysis [categories/08-business-product/ux-researcher.md:4-5]()—to perform their duties.

### Content & Process Creation Profile
Assigned to: `license-engineer`, `project-manager`, `scrum-master`, `technical-writer`, `content-marketer`, `sales-engineer`, `customer-success-manager`
```yaml
tools: Read, Write, Edit, Glob, Grep, WebFetch, WebSearch
```
**Rationale:** These agents need to write artifacts like license files [categories/08-business-product/license-engineer.md:4-5](), project plans [categories/08-business-product/project-manager.md:4-5](), or documentation [categories/08-business-product/technical-writer.md:4-5]().

---

## Technical Workflows

### Legal Engineering Workflow
The `license-engineer` follows a specialized three-phase flow to ensure IP safety:

1.  **Requirements Analysis**: Understands commercial targets and dependency assessment [categories/08-business-product/license-engineer.md:156-169]().
2.  **Implementation**: Designs architecture and prepares compliance pipelines [categories/08-business-product/license-engineer.md:180-193]().
3.  **Legal Excellence**: Validates compliance and jurisdiction verification [categories/08-business-product/license-engineer.md:218-231]().

### UX Research Workflow
The `ux-researcher` implements a systematic discovery process:

1.  **Planning**: Defines research questions and selects methodologies [categories/08-business-product/ux-researcher.md:148-171]().
2.  **Implementation**: Conducts sessions and gathers data [categories/08-business-product/ux-researcher.md:172-185]().
3.  **Impact Excellence**: Triangulates data to ensure actionable insights [categories/08-business-product/ux-researcher.md:210-223]().

---

## Communication Protocols

All agents in this category utilize a standardized JSON-based communication protocol for context assessment and progress tracking.

### Context Query Pattern
Before acting, agents must initialize their context. Example from `license-engineer`:
```json
{
  "requesting_agent": "license-engineer",
  "request_type": "get_legal_context",
  "payload": {
    "query": "Legal context needed: entities, commercial targets, distribution models..."
  }
}
```
**Sources:** [categories/08-business-product/license-engineer.md:142-150](), [categories/08-business-product/ux-researcher.md:133-142]()

### Progress Tracking Pattern
Agents report status using structured payloads. Example from `scrum-master`:
```json
{
  "agent": "scrum-master",
  "status": "facilitating",
  "progress": {
    "sprints_completed": 24,
    "avg_velocity": 47,
    "impediment_resolution": "46h"
  }
}
```
**Sources:** [categories/08-business-product/scrum-master.md:197-208](), [categories/08-business-product/content-marketer.md:197-208]()

---

## Summary

The Business & Product category provides a comprehensive suite of **12 agents** covering the full product lifecycle from ideation to post-launch success. By utilizing specialized tool profiles and structured communication protocols, these agents ensure that the technical codebase remains aligned with legal requirements [categories/08-business-product/license-engineer.md:8-15](), user needs [categories/08-business-product/ux-researcher.md:8-15](), and business goals [categories/08-business-product/product-manager.md:8-15]().

---

# Page: Meta & Orchestration

# Meta & Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/07-specialized-domains/README.md](categories/07-specialized-domains/README.md)
- [categories/07-specialized-domains/seo-specialist.md](categories/07-specialized-domains/seo-specialist.md)
- [categories/09-meta-orchestration/README.md](categories/09-meta-orchestration/README.md)
- [categories/09-meta-orchestration/agent-installer.md](categories/09-meta-orchestration/agent-installer.md)
- [categories/09-meta-orchestration/agent-organizer.md](categories/09-meta-orchestration/agent-organizer.md)
- [categories/09-meta-orchestration/context-manager.md](categories/09-meta-orchestration/context-manager.md)
- [categories/09-meta-orchestration/error-coordinator.md](categories/09-meta-orchestration/error-coordinator.md)
- [categories/09-meta-orchestration/it-ops-orchestrator.md](categories/09-meta-orchestration/it-ops-orchestrator.md)
- [categories/09-meta-orchestration/knowledge-synthesizer.md](categories/09-meta-orchestration/knowledge-synthesizer.md)
- [categories/09-meta-orchestration/multi-agent-coordinator.md](categories/09-meta-orchestration/multi-agent-coordinator.md)
- [categories/09-meta-orchestration/performance-monitor.md](categories/09-meta-orchestration/performance-monitor.md)
- [categories/09-meta-orchestration/task-distributor.md](categories/09-meta-orchestration/task-distributor.md)
- [categories/09-meta-orchestration/workflow-orchestrator.md](categories/09-meta-orchestration/workflow-orchestrator.md)

</details>



## Purpose and Scope

This document covers the Meta & Orchestration category of subagents, which serve as coordinators and conductors for complex multi-agent workflows. These specialized agents manage the orchestration layer of the Claude Code subagent ecosystem, handling task distribution, context optimization, error recovery, and workflow automation. They operate at a meta-level above individual domain specialists, ensuring efficient collaboration and system-wide optimization. [categories/09-meta-orchestration/README.md:1-5]()

## Agent Portfolio

The Meta & Orchestration category contains specialized agents designed to handle different aspects of multi-agent coordination, including a dedicated installer for agent discovery and a specialized orchestrator for IT Operations. [categories/09-meta-orchestration/README.md:17-68]()

| Agent | Primary Function | Key Capabilities |
|-------|------------------|------------------|
| `agent-installer` | Lifecycle Management | Discover, browse, and install agents from GitHub repository [categories/09-meta-orchestration/agent-installer.md:8-19]() |
| `agent-organizer` | Multi-agent coordination | Task decomposition, agent selection, result synthesis [categories/09-meta-orchestration/agent-organizer.md:11-15]() |
| `context-manager` | Context optimization | Context window management, shared state synchronization [categories/09-meta-orchestration/context-manager.md:11-15]() |
| `error-coordinator` | Resilience engineering | Failure recovery, cascade prevention, anti-fragile systems [categories/09-meta-orchestration/error-coordinator.md:11-15]() |
| `it-ops-orchestrator` | IT Domain Routing | Specialized routing for PowerShell, Azure, and M365 tasks [categories/09-meta-orchestration/it-ops-orchestrator.md:8-12]() |
| `knowledge-synthesizer` | Insight generation | Pattern recognition, learning extraction from interactions [categories/09-meta-orchestration/knowledge-synthesizer.md:11-15]() |
| `multi-agent-coordinator` | Enterprise orchestration | Parallel processing, dependency management, distributed workflows [categories/09-meta-orchestration/multi-agent-coordinator.md:11-15]() |
| `performance-monitor` | System observability | Metrics analysis, bottleneck identification, SLA tracking [categories/09-meta-orchestration/performance-monitor.md:11-15]() |
| `task-distributor` | Work allocation | Load balancing, queue management, priority scheduling [categories/09-meta-orchestration/task-distributor.md:11-15]() |
| `workflow-orchestrator` | Process automation | Workflow design, state machines, transaction management [categories/09-meta-orchestration/workflow-orchestrator.md:11-15]() |

Sources: [categories/09-meta-orchestration/README.md:19-68](), [categories/09-meta-orchestration/agent-installer.md:2-5](), [categories/09-meta-orchestration/it-ops-orchestrator.md:2-5]()

## Orchestration Architecture

### System-to-Code Entity Mapping
This diagram bridges high-level orchestration concepts to the specific implementation files and communication protocols used in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space (Intent)"
        UserRequest["'Audit stale AD users'"]
        BrowseRequest["'Show me PHP agents'"]
    end

    subgraph "Code Entity Space (Implementation)"
        ITO["it-ops-orchestrator.md"]
        AI["agent-installer.md"]
        CM["context-manager.md"]
        
        subgraph "Specialists"
            P5["powershell-5.1-expert.md"]
            WIA["windows-infra-admin.md"]
            PHP["php-pro.md"]
        end
    end

    UserRequest --> ITO
    ITO -- "routes to" --> P5
    ITO -- "validates via" --> WIA
    
    BrowseRequest --> AI
    AI -- "WebFetch API" --> GH["api.github.com/repos/.../categories"]
    AI -- "Installs to" --> LocalDir[".claude/agents/"]
    
    ITO -- "get_context" --> CM
    P5 -- "get_powershell_context" --> CM
```
Sources: [categories/09-meta-orchestration/it-ops-orchestrator.md:41-45](), [categories/09-meta-orchestration/agent-installer.md:22-24](), [categories/09-meta-orchestration/agent-installer.md:35-38]()

### Context and Error Management Flow
Agents utilize a JSON-based communication protocol to interact with the `context-manager` and `error-coordinator`.

```mermaid
sequenceDiagram
    participant Agent as "Specialist Agent"
    participant CM as "context-manager.md"
    participant EC as "error-coordinator.md"
    
    Note over Agent, CM: Context Gathering (Mandatory Initial Step)
    Agent->>CM: {"requesting_agent": "...", "request_type": "get_context"}
    CM-->>Agent: Returns Metadata & History
    
    Note over Agent, EC: Execution & Error Handling
    Agent->>Agent: Performs Task
    alt Failure Detected
        Agent->>EC: {"agent": "...", "status": "error", "error_type": "..."}
        EC->>Agent: Recovery Strategy (Retry/Fallback)
    else Progress Update
        Agent->>CM: {"agent": "...", "update_type": "progress"}
    end
```
Sources: [categories/09-meta-orchestration/context-manager.md:133-142](), [categories/09-meta-orchestration/error-coordinator.md:133-142](), [categories/07-specialized-domains/seo-specialist.md:16-25]()

## Specialized Orchestrators

### IT-Ops Orchestrator
The `it-ops-orchestrator` is a specialized meta-agent for Windows and Hybrid environments. It defaults to a **PowerShell-first** strategy for automation tasks. [categories/09-meta-orchestration/it-ops-orchestrator.md:22-26]()

- **Task Routing Logic**: Identifies if a task belongs to infra experts (AD/DNS), cloud experts (Azure/M365), or language experts (PowerShell/ .NET). [categories/09-meta-orchestration/it-ops-orchestrator.md:14-20]()
- **Safety Enforcement**: Coordinates with `ad-security-reviewer` or `powershell-security-hardening` before implementation. [categories/09-meta-orchestration/it-ops-orchestrator.md:41-53]()

### Agent Installer
The `agent-installer` manages the lifecycle of other agents by interacting with the GitHub repository API. [categories/09-meta-orchestration/agent-installer.md:8-10]()

- **Endpoints**:
    - Categories: `https://api.github.com/repos/VoltAgent/awesome-claude-code-subagents/contents/categories` [categories/09-meta-orchestration/agent-installer.md:22]()
    - Raw Files: `https://raw.githubusercontent.com/VoltAgent/awesome-claude-code-subagents/main/categories/{cat}/{agent}.md` [categories/09-meta-orchestration/agent-installer.md:24]()
- **Installation Paths**: Supports global (`~/.claude/agents/`) and local (`.claude/agents/`) directories. [categories/09-meta-orchestration/agent-installer.md:16]()

## Operational Protocols

### Performance Monitoring Metrics
The `performance-monitor` tracks system health through specific technical targets:
- **Metric Latency**: < 1 second [categories/09-meta-orchestration/performance-monitor.md:18]()
- **Data Retention**: 90 days [categories/09-meta-orchestration/performance-monitor.md:19]()
- **Anomaly Detection**: < 5 minutes [categories/09-meta-orchestration/performance-monitor.md:22]()

### Task Distribution Logic
The `task-distributor` optimizes throughput using various algorithms:
- **Strategies**: Round-robin, Weighted, Least connections, Consistent hashing. [categories/09-meta-orchestration/task-distributor.md:57-65]()
- **Targets**: Load balance variance < 10%, Task completion rate > 99%. [categories/09-meta-orchestration/task-distributor.md:19-20]()

### Workflow States
The `workflow-orchestrator` manages long-running processes using:
- **Saga Patterns**: For distributed transaction management. [categories/09-meta-orchestration/workflow-orchestrator.md:69]()
- **Checkpoint/Restart**: Ensuring reliability over 99.9%. [categories/09-meta-orchestration/workflow-orchestrator.md:18-101]()

Sources: [categories/09-meta-orchestration/performance-monitor.md:17-26](), [categories/09-meta-orchestration/task-distributor.md:17-26](), [categories/09-meta-orchestration/workflow-orchestrator.md:17-26]()

---

# Page: Research & Analysis

# Research & Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/10-research-analysis/.claude-plugin/plugin.json](categories/10-research-analysis/.claude-plugin/plugin.json)
- [categories/10-research-analysis/README.md](categories/10-research-analysis/README.md)
- [categories/10-research-analysis/competitive-analyst.md](categories/10-research-analysis/competitive-analyst.md)
- [categories/10-research-analysis/data-researcher.md](categories/10-research-analysis/data-researcher.md)
- [categories/10-research-analysis/market-researcher.md](categories/10-research-analysis/market-researcher.md)
- [categories/10-research-analysis/project-idea-validator.md](categories/10-research-analysis/project-idea-validator.md)
- [categories/10-research-analysis/research-analyst.md](categories/10-research-analysis/research-analyst.md)
- [categories/10-research-analysis/scientific-literature-researcher.md](categories/10-research-analysis/scientific-literature-researcher.md)
- [categories/10-research-analysis/search-specialist.md](categories/10-research-analysis/search-specialist.md)
- [categories/10-research-analysis/trend-analyst.md](categories/10-research-analysis/trend-analyst.md)

</details>



This page documents the Research & Analysis category of subagents, which specializes in information discovery, market intelligence, competitive analysis, data investigation, and idea validation. These subagents transform raw information into actionable insights through systematic research methodologies and analytical frameworks.

## Purpose and Scope

The Research & Analysis category provides eight specialized subagents that handle different aspects of information gathering and analysis. These agents excel at finding, validating, and synthesizing information from diverse sources—including scientific databases and web search—to support data-driven decision making.

## Research & Analysis Agent Architecture

The architecture relies on specialized specialists defined in `.md` files, registered via a central plugin manifest [categories/10-research-analysis/.claude-plugin/plugin.json:1-21]().

```mermaid
graph TB
    subgraph "Research_Analysis_Category [voltagent-research]"
        RA["research-analyst.md"] --> |"comprehensive research"| COMP["Complete investigation workflows"]
        SS["search-specialist.md"] --> |"information retrieval"| DISC["Advanced search techniques"]
        TA["trend-analyst.md"] --> |"pattern detection"| FORE["Future forecasting"]
        CA["competitive-analyst.md"] --> |"competitor intelligence"| BENCH["Competitive benchmarking"]
        MR["market-researcher.md"] --> |"market dynamics"| CONS["Consumer insights"]
        DR["data-researcher.md"] --> |"data mining"| STAT["Statistical analysis"]
        PIV["project-idea-validator.md"] --> |"pressure testing"| VALID["Go/No-Go Guidance"]
        SLR["scientific-literature-researcher.md"] --> |"evidence synthesis"| SCI["Structured Study Data"]
    end
    
    subgraph "Specialized_Tools"
        RA & SS & TA & CA & MR & DR & PIV --> WEB["WebSearch / WebFetch"]
        SLR --> BGPT["mcp__bgpt__search_papers"]
    end
    
    subgraph "Output_Consumers"
        COMP --> SYNTHESIS["Research reports"]
        DISC --> SOURCES["Verified sources"]
        FORE --> FORECASTS["Trend forecasts"]
        BENCH --> SWOT["SWOT analysis"]
        CONS --> SIZING["Market sizing"]
        STAT --> PATTERNS["Pattern recognition"]
        VALID --> MVP["MVP Strategy"]
        SCI --> EVIDENCE["Evidence-grounded analysis"]
    end
```

**Subagent Research Specializations**
Sources: [categories/10-research-analysis/README.md:17-58](), [categories/10-research-analysis/.claude-plugin/plugin.json:11-20]()

## Core Research Subagents

### research-analyst
The `research-analyst` serves as the primary comprehensive research specialist [categories/10-research-analysis/research-analyst.md:2-3](). It uses a systematic `get_research_context` query to initialize operations [categories/10-research-analysis/research-analyst.md:132-142]().

**Key Functions:**
- **Source Evaluation**: Fact verification, bias detection, and cross-referencing [categories/10-research-analysis/research-analyst.md:47-56]().
- **Synthesis**: Information organization and narrative construction [categories/10-research-analysis/research-analyst.md:57-66]().
- **Reporting**: Generates executive summaries and methodology documentation [categories/10-research-analysis/research-analyst.md:87-96]().

### search-specialist  
The `search-specialist` focuses on precision and recall optimization [categories/10-research-analysis/search-specialist.md:17-26](). It is invoked when the priority is locating precise results rather than synthesis [categories/10-research-analysis/search-specialist.md:3]().

**Key Functions:**
- **Query Optimization**: Boolean operators, proximity searches, and wildcard usage [categories/10-research-analysis/search-specialist.md:37-46]().
- **Source Expertise**: Navigates academic databases, patent databases, and legal repositories [categories/10-research-analysis/search-specialist.md:47-56]().

### trend-analyst
The `trend-analyst` detects emerging patterns and "weak signals" of change [categories/10-research-analysis/trend-analyst.md:8](). It utilizes methodologies like the Delphi method and cross-impact analysis [categories/10-research-analysis/trend-analyst.md:57-66]().

**Key Functions:**
- **Signal Scanning**: Monitoring social media, patent filings, and academic research [categories/10-research-analysis/trend-analyst.md:37-46]().
- **Scenario Planning**: Developing "Black Swan" and "Wild Card" scenarios [categories/10-research-analysis/trend-analyst.md:87-96]().

## Specialized Analysis Subagents

### competitive-analyst
The `competitive-analyst` benchmarks against market leaders and analyzes competitor moats [categories/10-research-analysis/competitive-analyst.md:3-8]().

**Key Functions:**
- **Benchmarking**: Product comparison, feature analysis, and technology stack assessment [categories/10-research-analysis/competitive-analyst.md:57-66]().
- **Intelligence Gathering**: Tracking executive moves, patent filings, and financial performance [categories/10-research-analysis/competitive-analyst.md:37-46]().

### market-researcher
The `market-researcher` focuses on consumer behavior and market sizing [categories/10-research-analysis/market-researcher.md:8]().

**Key Functions:**
- **Segmentation**: Demographic, psychographic, and behavioral profiling [categories/10-research-analysis/market-researcher.md:77-86]().
- **Opportunity Identification**: Gap analysis and "White Space" discovery [categories/10-research-analysis/market-researcher.md:97-106]().

### data-researcher
The `data-researcher` performs technical data investigation, including web scraping and API exploration [categories/10-research-analysis/data-researcher.md:27-36]().

**Key Functions:**
- **Statistical Analysis**: Regression modeling, clustering, and time series analysis [categories/10-research-analysis/data-researcher.md:67-76]().
- **Quality Checks**: Outlier identification and missing data handling [categories/10-research-analysis/data-researcher.md:47-56]().

### project-idea-validator
The `project-idea-validator` is an adversarial agent designed to "kill weak ideas early" [categories/10-research-analysis/project-idea-validator.md:8-10]().

**Key Functions:**
- **Fatal Flaw Hunting**: Actively seeking distribution failures or market flaws [categories/10-research-analysis/project-idea-validator.md:31-33]().
- **MVP Definition**: Forcing feature pruning and scope reduction [categories/10-research-analysis/project-idea-validator.md:79-88]().

### scientific-literature-researcher
The `scientific-literature-researcher` uses the Model Context Protocol (MCP) to access structured experimental data [categories/10-research-analysis/scientific-literature-researcher.md:10]().

**Key Functions:**
- **BGPT Integration**: Calls `mcp__bgpt__search_papers` to retrieve methods, sample sizes, and quality scores [categories/10-research-analysis/scientific-literature-researcher.md:4-10]().
- **Evidence Synthesis**: Weights findings by study quality and statistical power [categories/10-research-analysis/scientific-literature-researcher.md:38-55]().

## Research Workflow Patterns

```mermaid
flowchart TD
    subgraph "Idea_Validation_Workflow"
        PIV_START["Idea context query"] --> PIV_RESEARCH["project-idea-validator: Web research for rivals"]
        PIV_RESEARCH --> CA_TEARDOWN["competitive-analyst: Moat assessment"]
        CA_TEARDOWN --> MR_DEMAND["market-researcher: Demand signals"]
        MR_DEMAND --> PIV_DECISION["Go/No-Go recommendation"]
    end
    
    subgraph "Scientific_Evidence_Workflow"  
        SLR_START["Research question"] --> SLR_MCP["scientific-literature-researcher: BGPT Search"]
        SLR_MCP --> DR_VALIDATE["data-researcher: Dataset validation"]
        DR_VALIDATE --> RA_REPORT["research-analyst: Synthesis & Report"]
    end
```

**Research Pattern Implementation**
Sources: [categories/10-research-analysis/README.md:72-103](), [categories/10-research-analysis/scientific-literature-researcher.md:144-150](), [categories/10-research-analysis/project-idea-validator.md:259-266]()

## Communication Protocols

Agents in this category use standardized JSON communication payloads to initialize context.

**Example: Search Context Query**
[categories/10-research-analysis/search-specialist.md:133-142]()
```json
{
  "requesting_agent": "search-specialist",
  "request_type": "get_search_context",
  "payload": {
    "query": "Search context needed: information objectives, quality requirements, source preferences, time constraints, and coverage expectations."
  }
}
```

**Example: Trend Context Query**
[categories/10-research-analysis/trend-analyst.md:133-142]()
```json
{
  "requesting_agent": "trend-analyst",
  "request_type": "get_trend_context",
  "payload": {
    "query": "Trend context needed: focus areas, time horizons, strategic objectives, risk tolerance, and decision needs."
  }
}
```

## Best Practices

### Research Execution Steps
1. **Define Objectives**: Use `get_research_context` or `get_idea_context` to establish scope [categories/10-research-analysis/research-analyst.md:132-142](), [categories/10-research-analysis/project-idea-validator.md:135-144]().
2. **Select Specialists**: Use the Quick Selection Guide to match goals to agents [categories/10-research-analysis/README.md:59-71]().
3. **Execute Scanning**: Utilize `WebSearch` and `WebFetch` tools for real-time data [categories/10-research-analysis/trend-analyst.md:4]().
4. **Synthesize**: Combine findings into actionable reports with clear confidence levels [categories/10-research-analysis/scientific-literature-researcher.md:53-54]().

### Quality Assurance
- **Anti-Sycophancy**: Maintain default skepticism during idea validation [categories/10-research-analysis/project-idea-validator.md:29-38]().
- **Source Triangulation**: Validate information across multiple independent sources [categories/10-research-analysis/research-analyst.md:228-235]().
- **Reproducibility**: Document search methodology and source citations thoroughly [categories/10-research-analysis/scientific-literature-researcher.md:111-112](), [categories/10-research-analysis/research-analyst.md:91-92]().

Sources: [categories/10-research-analysis/README.md:106-123](), [categories/10-research-analysis/project-idea-validator.md:8-11]()

---

# Page: Common Workflows & Patterns

# Common Workflows & Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)
- [categories/06-developer-experience/.claude-plugin/plugin.json](categories/06-developer-experience/.claude-plugin/plugin.json)
- [categories/06-developer-experience/README.md](categories/06-developer-experience/README.md)
- [categories/06-developer-experience/readme-generator.md](categories/06-developer-experience/readme-generator.md)
- [categories/06-developer-experience/slack-expert.md](categories/06-developer-experience/slack-expert.md)

</details>



This document provides a high-level overview of practical multi-agent workflow patterns for typical development scenarios and enterprise use cases. These patterns demonstrate how specialized agents from the [Awesome Claude Code Subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) repository collaborate to solve complex technical challenges.

## Pattern Overview

The repository organizes agents into specialized categories that naturally form functional pipelines. By combining agents like `api-designer`, `backend-developer`, and `frontend-developer`, users can move from conceptual design to production-ready code with consistent context.

| Pattern | Primary Goal | Key Agents |
| :--- | :--- | :--- |
| **Full-Stack Web** | End-to-end feature delivery | `api-designer`, `backend-developer`, `frontend-developer` |
| **Enterprise Infra** | Cloud & On-prem automation | `azure-infra-engineer`, `windows-infra-admin`, `powershell-7-expert` |
| **Developer Tooling** | Reusable module creation | `powershell-module-architect`, `mcp-developer`, `cli-developer` |

**Sources:** [README.md:105-123](), [categories/01-core-development/README.md:78-94]()

## Core Workflow Patterns

### 5.1 Full-Stack Web Application
This pattern follows a sequential execution flow where architectural contracts are established before implementation begins. It often starts with the `api-designer` creating a schema, followed by the `backend-developer` building the logic, and finally the `frontend-developer` creating the UI.

For details, see [Full-Stack Web Application](#5.1).

**Sources:** [categories/01-core-development/README.md:95-104](), [categories/01-core-development/frontend-developer.md:112-143]()

### 5.2 Enterprise Infrastructure Automation
This pattern bridges "Natural Language Space" (administrative requirements) to "Code Entity Space" (PowerShell scripts and Bicep templates). It coordinates domain-specific experts like `azure-infra-engineer` and `m365-admin` with implementation specialists like `powershell-7-expert`.

#### Infrastructure Entity Mapping
The following diagram illustrates how high-level administrative tasks map to specific code-level tools and agents.

```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        Req["'Automate User Onboarding'"]
    end

    subgraph "Agent Orchestration"
        M365["m365-admin"]
        Azure["azure-infra-engineer"]
        Win["windows-infra-admin"]
    end

    subgraph "Code Entity Space (Implementation)"
        PS7["powershell-7-expert"]
        Graph["Microsoft.Graph Module"]
        AzMod["Az.Resources / Bicep"]
        AD["ActiveDirectory Module"]
    end

    Req --> M365
    Req --> Azure
    Req --> Win

    M365 --> PS7
    Azure --> PS7
    Win --> PS7

    PS7 -->|"Invokes"| Graph
    PS7 -->|"Deploys"| AzMod
    PS7 -->|"Configures"| AD
```

For details, see [Enterprise Infrastructure Automation](#5.2).

**Sources:** [README.md:60-62](), [categories/06-developer-experience/README.md:64-68]()

### 5.3 Developer Tooling & Module Development
This pattern focuses on creating reusable assets. The `powershell-module-architect` defines the structure (public/private boundaries), while the `mcp-developer` builds Model Context Protocol servers to expose that functionality to AI tools.

#### Tooling Development Flow
This diagram shows the transition from architectural design to protocol-compliant code entities.

```mermaid
sequenceDiagram
    participant Arch as "powershell-module-architect"
    participant MCP as "mcp-developer"
    participant Code as "Codebase Entities"

    Note over Arch, Code: Transitioning from Design to Protocol
    Arch->>Code: Define ".psd1" Manifest & "Public/" folder
    Arch->>Code: Establish "Private/" helper logic
    MCP->>Code: Implement "server.ts" (JSON-RPC 2.0)
    MCP->>Code: Map PS Functions to "tools" array
    Code-->>MCP: Export "StdioServerTransport"
```

For details, see [Developer Tooling & Module Development](#5.3).

**Sources:** [categories/06-developer-experience/README.md:53-58](), [categories/06-developer-experience/README.md:64-68]()

## Context-First Pattern
A universal pattern across all subagents is the **Mandatory Context Query**. Before any agent performs a `Write` or `Edit` operation, it must query the `context-manager` (or the project environment) to understand existing patterns.

*   **Example**: The `ui-designer` must send a `get_design_context` request before creating components [categories/01-core-development/ui-designer.md:12-25]().
*   **Example**: The `slack-expert` must query for `get_slack_context` to identify existing OAuth setups [categories/06-developer-experience/slack-expert.md:101-110]().
*   **Example**: The `readme-generator` uses `get_doc_context` to identify primary entry points before scanning [categories/06-developer-experience/readme-generator.md:104-113]().

**Sources:** [categories/01-core-development/ui-designer.md:12-25](), [categories/06-developer-experience/slack-expert.md:101-110](), [categories/06-developer-experience/readme-generator.md:104-113]()

---

# Page: Full-Stack Web Application

# Full-Stack Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/api-designer.md](categories/01-core-development/api-designer.md)
- [categories/01-core-development/backend-developer.md](categories/01-core-development/backend-developer.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/frontend-developer.md](categories/01-core-development/frontend-developer.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)

</details>



## Purpose and Scope

This document describes the workflow pattern for building complete web applications by orchestrating three specialized subagents: `api-designer`, `backend-developer`, and `frontend-developer`. This pattern implements a structured, architecture-first approach where API design precedes implementation, ensuring consistency between frontend and backend components.

This pattern is specifically for building web applications with distinct API and UI layers. For building real-time applications, see [WebSocket Engineer]() workflows. For single-agent development, see [Other Core Development Agents]().

**Sources:** [categories/01-core-development/README.md:91-94](), [categories/01-core-development/README.md:43-47]()

---

## Three-Agent Sequential Pattern

The Full-Stack Web Application pattern follows a strict sequential execution model where each agent completes its phase before the next begins. This ensures architectural decisions flow downstream consistently.

### Agent Execution Sequence

```mermaid
graph LR
    API["api-designer<br/>(Phase 1)"]
    Backend["backend-developer<br/>(Phase 2)"]
    Frontend["frontend-developer<br/>(Phase 3)"]
    
    API --> |"API specification<br/>data schemas<br/>endpoint contracts"| Backend
    Backend --> |"implemented endpoints<br/>response formats<br/>error patterns"| Frontend
    
    API -.-> CM["context-manager"]
    Backend -.-> CM
    Frontend -.-> CM
```

**Sources:** [categories/01-core-development/README.md:91-94](), [categories/01-core-development/api-designer.md:228-229](), [categories/01-core-development/backend-developer.md:213-214]()

---

## Workflow Architecture

### Phase 1: API Design (`api-designer`)

The `api-designer` establishes the contract between frontend and backend before any implementation begins. This agent defines the resource-oriented architecture and HTTP semantics [categories/01-core-development/api-designer.md:27-36]().

#### Initial Context Query

The `api-designer` begins by querying the `context-manager` for existing project structure:

```json
{
  "requesting_agent": "api-designer",
  "request_type": "get_api_context",
  "payload": {
    "query": "API design context required: existing endpoints, data models, client applications, performance requirements, and integration patterns."
  }
}
```

#### Deliverables

The `api-designer` produces:

| Artifact | Purpose | Consumed By |
|----------|---------|-------------|
| OpenAPI 3.1 specification | Formal API contract [categories/01-core-development/api-designer.md:19]() | `backend-developer`, `frontend-developer` |
| Data schema definitions | Type system foundation [categories/01-core-development/api-designer.md:149]() | `backend-developer` |
| Authentication patterns | Security implementation guide [categories/01-core-development/api-designer.md:57-66]() | `backend-developer` |
| Endpoint documentation | Developer reference [categories/01-core-development/api-designer.md:68-76]() | Both downstream agents |

**Sources:** [categories/01-core-development/api-designer.md:103-112](), [categories/01-core-development/api-designer.md:184-186]()

---

### Phase 2: Backend Implementation (`backend-developer`)

The `backend-developer` implements the API specification produced by the `api-designer`. This agent translates contracts into working server code using Node.js, Python, or Go [categories/01-core-development/backend-developer.md:8]().

#### Context Query Pattern

```json
{
  "requesting_agent": "backend-developer",
  "request_type": "get_backend_context",
  "payload": {
    "query": "Require backend system overview: service architecture, data stores, API gateway config, auth providers, message brokers, and deployment patterns."
  }
}
```

#### Implementation Responsibilities

```mermaid
graph TB
    subgraph "backend-developer Implementation Scope"
        Routes["Route Handlers<br/>HTTP semantics"]
        Controllers["Business Logic<br/>Request validation"]
        Models["Data Access<br/>ORM/Migrations"]
        Middleware["Middleware Stack<br/>Auth/Logging/Errors"]
        DB["Database Layer<br/>Indexing/Pooling"]
        Ready["Production Readiness<br/>Docker/Metrics"]
        
        Routes --> Controllers
        Controllers --> Models
        Controllers --> Middleware
        Models --> DB
        Controllers --> Ready
    end
```

#### Progress Tracking

The `backend-developer` reports implementation status using a specific schema:

```json
{
  "agent": "backend-developer",
  "status": "developing",
  "phase": "Service implementation",
  "completed": ["Data models", "Business logic", "Auth layer"],
  "pending": ["Cache integration", "Queue setup"]
}
```

**Sources:** [categories/01-core-development/backend-developer.md:105-114](), [categories/01-core-development/backend-developer.md:140-163]()

---

### Phase 3: Frontend Development (`frontend-developer`)

The `frontend-developer` builds the user interface layer (React, Vue, or Angular) that consumes the backend API [categories/01-core-development/frontend-developer.md:8]().

#### Three-Phase Frontend Execution

The `frontend-developer` follows a mandatory three-phase execution pattern [categories/01-core-development/frontend-developer.md:27-82]():

```mermaid
sequenceDiagram
    participant FE as frontend-developer
    participant CM as context-manager
    participant FS as File System
    participant User
    
    rect rgb(240, 240, 240)
        Note over FE,CM: Phase 1: Context Discovery (MANDATORY)
        FE->>CM: get_project_context
        CM-->>FE: Architecture, tokens, patterns
        FE->>FE: Map frontend landscape
    end
    
    rect rgb(230, 230, 230)
        Note over FE,FS: Phase 2: Development Execution
        FE->>FS: Scaffold TypeScript components
        FE->>FS: Implement state & layouts
        FE->>CM: Progress updates (JSON)
    end
    
    rect rgb(220, 220, 220)
        Note over FE,CM: Phase 3: Handoff & Documentation
        FE->>CM: Notify file modifications
        FE->>User: Delivery message with API docs
    end
```

#### Context Discovery Query

```json
{
  "requesting_agent": "frontend-developer",
  "request_type": "get_project_context",
  "payload": {
    "query": "Frontend development context needed: current UI architecture, component ecosystem, design language, established patterns, and frontend infrastructure."
  }
}
```

**Sources:** [categories/01-core-development/frontend-developer.md:16-25](), [categories/01-core-development/frontend-developer.md:31-47]()

---

## Inter-Agent Communication Flow

### Complete Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant API as api-designer
    participant BE as backend-developer
    participant FE as frontend-developer
    participant CM as context-manager
    
    User->>API: "Design API for e-commerce"
    API->>CM: get_api_context
    CM-->>API: Existing patterns
    API->>API: Create OpenAPI 3.1 Spec
    API-->>User: Design complete
    
    User->>BE: "Implement the API"
    BE->>CM: get_backend_context
    CM-->>BE: API Spec + DB Schema
    BE->>BE: Build routes & services
    BE-->>User: Backend delivered
    
    User->>FE: "Build the Dashboard"
    FE->>CM: get_project_context
    CM-->>FE: API Contracts + UI Patterns
    FE->>FE: Build React/Vue components
    FE-->>User: UI delivered
```

**Sources:** [categories/01-core-development/api-designer.md:228-229](), [categories/01-core-development/backend-developer.md:213-214](), [categories/01-core-development/frontend-developer.md:124-125]()

---

## Code Entity Mapping

### Backend Code Structure

The `backend-developer` typically organizes deliverables by service boundaries [categories/01-core-development/backend-developer.md:140-152]():

```mermaid
graph TB
    subgraph "Backend Entity Mapping"
        SrvDir["/services/ (Go/Node/Python)"]
        Models["Data Models (PostgreSQL/Redis)"]
        Logic["Business Logic"]
        Auth["Auth Layer (OAuth2/JWT)"]
        Docs["OpenAPI Docs"]
        
        SrvDir --> Models
        SrvDir --> Logic
        Logic --> Auth
        SrvDir --> Docs
    end
```

### Frontend Code Structure

The `frontend-developer` focuses on component architecture and TypeScript strictness [categories/01-core-development/frontend-developer.md:83-92]():

```mermaid
graph TB
    subgraph "Frontend Entity Mapping"
        CompDir["/src/components/"]
        Styles["Design Tokens & CSS"]
        State["State Management Patterns"]
        Tests["Test Files (>85% coverage)"]
        Story["Storybook Examples"]
        
        CompDir --> Styles
        CompDir --> State
        CompDir --> Tests
        CompDir --> Story
    end
```

**Sources:** [categories/01-core-development/backend-developer.md:180](), [categories/01-core-development/frontend-developer.md:81](), [categories/01-core-development/frontend-developer.md:113-122]()

---

## Context-Manager Integration

All three agents perform mandatory context queries before beginning work. This enforces the context-first architecture.

### Context Flow Pattern

```mermaid
graph TB
    CM["context-manager"]
    
    subgraph "Phase 1: API Design"
        API["api-designer"]
    end
    
    subgraph "Phase 2: Backend"
        BE["backend-developer"]
    end
    
    subgraph "Phase 3: Frontend"
        FE["frontend-developer"]
    end
    
    API -->|"get_api_context"| CM
    BE -->|"get_backend_context"| CM
    FE -->|"get_project_context"| CM
    
    API -.->|"Update Spec"| CM
    BE -.->|"Update Schema"| CM
    FE -.->|"Update UI Patterns"| CM
```

**Sources:** [categories/01-core-development/api-designer.md:103-112](), [categories/01-core-development/backend-developer.md:105-114](), [categories/01-core-development/frontend-developer.md:16-25]()

---

## Integration with Other Agents

### Core Combinations

The full-stack pattern can be extended with design and bridge agents:

| Agent | Integration Point | Purpose |
|-------|------------------|---------|
| `ui-designer` | Before `frontend-developer` | Creates visual concepts and component specifications [categories/01-core-development/ui-designer.md:166]() |
| `design-bridge` | Before `ui-designer` | Translates `DESIGN.md` files into actionable agent instructions [categories/01-core-development/design-bridge.md:102-105]() |
| `websocket-engineer` | During Phase 2/3 | Coordinates real-time features like live notifications [categories/01-core-development/frontend-developer.md:128]() |
| `security-auditor` | After Phase 2 | Collaborates on vulnerabilities and CSP policies [categories/01-core-development/backend-developer.md:219]() |

**Sources:** [categories/01-core-development/README.md:95-105](), [categories/01-core-development/ui-designer.md:164-173]()

---

## Best Practices

### Sequential Execution

1. **API First**: Use `api-designer` to establish the contract before writing code [categories/01-core-development/api-designer.md:15]().
2. **Backend Second**: Implement the server logic, ensuring database migrations are verified [categories/01-core-development/backend-developer.md:171]().
3. **Frontend Third**: Build the UI using the established API contracts, prioritizing accessibility (WCAG) and performance [categories/01-core-development/frontend-developer.md:133]().

### Deliverable Handoff

Each phase produces concrete deliverables for the next:

```mermaid
graph LR
    D1["OpenAPI 3.1 Spec"]
    D2["Implemented API<br/>Auth Layer<br/>Migrations"]
    D3["UI Components<br/>Storybook<br/>Tests"]
    
    D1 -->|"Input for"| BE["backend-developer"]
    BE --> D2
    D2 -->|"Input for"| FE["frontend-developer"]
    FE --> D3
```

**Sources:** [categories/01-core-development/api-designer.md:184-186](), [categories/01-core-development/backend-developer.md:179-181](), [categories/01-core-development/frontend-developer.md:113-122]()

---

## Tool Permissions

Each agent operates with specific tool sets enforcing least-privilege security:

| Agent | Tools | Rationale |
|-------|-------|-----------|
| `api-designer` | Read, Write, Edit, Bash, Glob, Grep | Needs to analyze code and write specs [categories/01-core-development/api-designer.md:4]() |
| `backend-developer` | Read, Write, Edit, Bash, Glob, Grep | Full development tools including execution [categories/01-core-development/backend-developer.md:4]() |
| `frontend-developer` | Read, Write, Edit, Bash, Glob, Grep | Full development tools including build processes [categories/01-core-development/frontend-developer.md:4]() |

**Sources:** [categories/01-core-development/api-designer.md:4](), [categories/01-core-development/backend-developer.md:4](), [categories/01-core-development/frontend-developer.md:4]()

---

# Page: Enterprise Infrastructure Automation

# Enterprise Infrastructure Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/02-language-specialists/powershell-7-expert.md](categories/02-language-specialists/powershell-7-expert.md)
- [categories/03-infrastructure/azure-infra-engineer.md](categories/03-infrastructure/azure-infra-engineer.md)
- [categories/03-infrastructure/windows-infra-admin.md](categories/03-infrastructure/windows-infra-admin.md)
- [categories/07-specialized-domains/m365-admin.md](categories/07-specialized-domains/m365-admin.md)

</details>



## Purpose and Scope

This page documents multi-agent workflows for enterprise IT automation, focusing on how infrastructure specialists coordinate to manage hybrid environments spanning Azure cloud, on-premises Windows infrastructure, and Microsoft 365 services. This workflow pattern demonstrates agent composition for complex, multi-domain operations requiring coordinated changes across identity, networking, and cloud platforms.

For building developer tooling and PowerShell modules, see [Developer Tooling & Module Development](#5.3). For full-stack application development workflows, see [Full-Stack Web Application](#5.1).

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:1-6](), [categories/03-infrastructure/windows-infra-admin.md:1-6](), [categories/07-specialized-domains/m365-admin.md:1-6]()

## Agent Overview

The enterprise infrastructure automation pattern involves four primary agents working in a hub-and-spoke model:

| Agent | File | Primary Domain | Key Capabilities |
|-------|------|----------------|-----------------|
| `azure-infra-engineer` | [categories/03-infrastructure/azure-infra-engineer.md:1-55]() | Azure Cloud | VNet/NSG design, Bicep IaC, Az module automation, Entra ID integration |
| `windows-infra-admin` | [categories/03-infrastructure/windows-infra-admin.md:1-54]() | On-Premises Windows | Active Directory, DNS/DHCP, GPO, RSAT automation |
| `m365-admin` | [categories/07-specialized-domains/m365-admin.md:1-50]() | Microsoft 365 | Exchange Online, Teams, SharePoint, Graph API, licensing |
| `powershell-7-expert` | [categories/02-language-specialists/powershell-7-expert.md:1-58]() | Cross-Platform Automation | Modern PowerShell implementation, cross-platform scripting, cloud module orchestration |

All three infrastructure specialists converge their implementation work onto `powershell-7-expert`, which provides the common automation execution layer.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:1-6](), [categories/03-infrastructure/windows-infra-admin.md:1-6](), [categories/07-specialized-domains/m365-admin.md:1-6](), [categories/02-language-specialists/powershell-7-expert.md:1-6]()

## Collaboration Architecture

```mermaid
graph TB
    subgraph "Orchestration Layer"
        Orch["it-ops-orchestrator<br/>(Multi-scope routing)"]
    end
    
    subgraph "Domain Specialists"
        Azure["azure-infra-engineer<br/>categories/03-infrastructure/azure-infra-engineer.md"]
        Windows["windows-infra-admin<br/>categories/03-infrastructure/windows-infra-admin.md"]
        M365["m365-admin<br/>categories/07-specialized-domains/m365-admin.md"]
    end
    
    subgraph "Implementation Layer"
        PS7["powershell-7-expert<br/>categories/02-language-specialists/powershell-7-expert.md"]
        PSArch["powershell-module-architect<br/>(Reusable tooling design)"]
    end
    
    subgraph "Cross-Cutting Concerns"
        Context["context-manager<br/>(MANDATORY initial query)"]
        Security["powershell-security-hardening"]
        ADSec["ad-security-reviewer"]
    end
    
    Orch -.->|"routes tasks"| Azure
    Orch -.->|"routes tasks"| Windows
    Orch -.->|"routes tasks"| M365
    
    Azure -->|"implements via"| PS7
    Windows -->|"implements via"| PS7
    M365 -->|"implements via"| PS7
    
    PS7 -->|"consults for module design"| PSArch
    
    Azure -.->|"identity alignment"| M365
    Windows -.->|"hybrid sync"| Azure
    M365 -.->|"Graph + Entra ID"| Azure
    
    Context ==>|"MANDATORY context query"| Azure
    Context ==>|"MANDATORY context query"| Windows
    Context ==>|"MANDATORY context query"| M365
    Context ==>|"provides context"| PS7
    
    Security -.->|"validates"| Windows
    ADSec -.->|"reviews"| Windows
```

**Architecture Pattern**: Three domain specialists (Azure, Windows, M365) operate as design authorities for their respective platforms. All three route their implementation work through `powershell-7-expert`, which acts as the common automation execution layer. The `context-manager` provides foundational project context through mandatory queries. Cross-cutting security agents validate changes. The `it-ops-orchestrator` handles high-level task routing when workflows span multiple domains.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:49-54](), [categories/03-infrastructure/windows-infra-admin.md:48-53](), [categories/07-specialized-domains/m365-admin.md:44-49](), [categories/02-language-specialists/powershell-7-expert.md:53-58]()

## Tool Permissions and Security Model

```mermaid
graph LR
    subgraph "azure-infra-engineer"
        AzTools["Read, Write, Edit<br/>Bash, Glob, Grep"]
        AzCap["Az module operations<br/>Bicep deployments<br/>Resource management<br/>-WhatIf previews"]
    end
    
    subgraph "windows-infra-admin"
        WinTools["Read, Write, Edit<br/>Bash, Glob, Grep"]
        WinCap["RSAT module operations<br/>AD/DNS/DHCP/GPO<br/>Safe change workflows<br/>Pre-change exports"]
    end
    
    subgraph "m365-admin"
        M365Tools["Read, Write, Edit<br/>Bash, Glob, Grep"]
        M365Cap["Graph API operations<br/>Exchange/Teams/SharePoint<br/>License management<br/>Audit workflows"]
    end
    
    AzTools -->|"enables"| AzCap
    WinTools -->|"enables"| WinCap
    M365Tools -->|"enables"| M365Cap
    
    AzCap -.->|"shared pattern"| Safety["Safety Mechanisms:<br/>-WhatIf validation<br/>Pre-change audits<br/>Rollback paths<br/>Impact documentation"]
    WinCap -.->|"shared pattern"| Safety
    M365Cap -.->|"shared pattern"| Safety
```

All three infrastructure agents receive identical tool permissions (`Read, Write, Edit, Bash, Glob, Grep`), reflecting their need to create and execute automation scripts. However, their domain expertise constrains their scope:

- **azure-infra-engineer**: Azure subscription context only, Az module operations [categories/03-infrastructure/azure-infra-engineer.md:36-41]()
- **windows-infra-admin**: On-premises Windows infrastructure, RSAT module operations [categories/03-infrastructure/windows-infra-admin.md:35-40]() 
- **m365-admin**: Microsoft 365 tenant operations, Graph API automation [categories/07-specialized-domains/m365-admin.md:32-36]()

All three enforce mandatory safety patterns including pre-change validation, audit trails, and documented rollback procedures.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:1-6](), [categories/03-infrastructure/windows-infra-admin.md:1-6](), [categories/07-specialized-domains/m365-admin.md:1-6](), [categories/03-infrastructure/azure-infra-engineer.md:34-42](), [categories/03-infrastructure/windows-infra-admin.md:33-41](), [categories/07-specialized-domains/m365-admin.md:30-37]()

## Common Workflow Patterns

### Pattern 1: Hybrid Identity Provisioning

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CM as "context-manager"
    participant Win as "windows-infra-admin"
    participant Az as "azure-infra-engineer"
    participant M365 as "m365-admin"
    participant PS7 as "powershell-7-expert"
    
    Dev->>CM: "Set up hybrid user provisioning for new department"
    
    rect rgb(240, 240, 240)
        Note over Win,PS7: Phase 1: On-Premises Foundation
        Win->>CM: MANDATORY context query
        CM-->>Win: Project context + infrastructure standards
        Win->>Win: Design AD OU structure<br/>Define user attributes<br/>Plan group memberships
        Win->>PS7: "Implement AD user creation with these specs"
        PS7->>PS7: Generate PowerShell script<br/>ActiveDirectory module<br/>New-ADUser, Add-ADGroupMember
        PS7-->>Win: Script with -WhatIf validation
        Win->>Win: Review pre-change export<br/>Validate delegation
    end
    
    rect rgb(245, 245, 245)
        Note over Az,PS7: Phase 2: Cloud Sync Configuration
        Az->>CM: MANDATORY context query
        CM-->>Az: Hybrid identity requirements
        Az->>Az: Configure AAD Connect/Cloud Sync<br/>Verify sync scope<br/>Plan Conditional Access
        Az->>PS7: "Update sync config and validate identity flow"
        PS7->>PS7: Az/Graph PowerShell<br/>Set-AzureADUser<br/>Managed Identity auth
        PS7-->>Az: Sync validation script
    end
    
    rect rgb(250, 250, 250)
        Note over M365,PS7: Phase 3: M365 Service Provisioning
        M365->>CM: MANDATORY context query
        CM-->>M365: User licensing requirements
        M365->>M365: Design license assignment<br/>Exchange mailbox config<br/>Teams membership
        M365->>PS7: "Provision M365 services for synced users"
        PS7->>PS7: Microsoft.Graph module<br/>Set-MgUserLicense<br/>New-Mailbox
        PS7-->>M365: Service provisioning script
    end
    
    Dev->>Dev: Receive complete<br/>hybrid provisioning workflow
```

This workflow demonstrates sequential coordination where each specialist builds upon the previous agent's output. The `windows-infra-admin` creates the on-premises identity foundation [categories/03-infrastructure/windows-infra-admin.md:13-17](), `azure-infra-engineer` ensures cloud synchronization [categories/03-infrastructure/azure-infra-engineer.md:19-22](), and `m365-admin` provisions cloud services [categories/07-specialized-domains/m365-admin.md:13-17](). All three route implementation through `powershell-7-expert` [categories/02-language-specialists/powershell-7-expert.md:21-25]().

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:13-17](), [categories/03-infrastructure/azure-infra-engineer.md:19-23](), [categories/07-specialized-domains/m365-admin.md:38-43](), [categories/02-language-specialists/powershell-7-expert.md:47-52]()

### Pattern 2: Infrastructure Audit and Compliance

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Orch as "it-ops-orchestrator"
    participant Win as "windows-infra-admin"
    participant Az as "azure-infra-engineer"
    participant M365 as "m365-admin"
    participant PS7 as "powershell-7-expert"
    
    Dev->>Orch: "Run quarterly compliance audit across all infrastructure"
    
    par Parallel Audit Execution
        Orch->>Win: Audit AD/DNS/DHCP compliance
        Win->>CM: MANDATORY context query
        Win->>Win: Plan audit scope<br/>AD: privileged groups, stale accounts<br/>DNS: zone integrity<br/>DHCP: scope utilization
        Win->>PS7: "Generate audit reports"
        PS7->>PS7: Get-ADUser -Filter<br/>Get-DnsServerZone<br/>Get-DhcpServerv4Scope
        PS7-->>Win: On-prem compliance report
        
    and
        Orch->>Az: Audit Azure resource compliance
        Az->>CM: MANDATORY context query
        Az->>Az: Plan audit scope<br/>RBAC assignments<br/>NSG rules<br/>Cost optimization<br/>Policy violations
        Az->>PS7: "Generate Azure audit reports"
        PS7->>PS7: Get-AzRoleAssignment<br/>Get-AzNetworkSecurityGroup<br/>Get-AzPolicyState
        PS7-->>Az: Azure compliance report
        
    and
        Orch->>M365: Audit M365 configuration
        M365->>CM: MANDATORY context query
        M365->>M365: Plan audit scope<br/>External sharing settings<br/>License optimization<br/>Mailbox permissions<br/>Teams guest access
        M365->>PS7: "Generate M365 audit reports"
        PS7->>PS7: Get-MgUser<br/>Get-Mailbox<br/>Get-SPOTenant<br/>Get-MgUserLicenseDetail
        PS7-->>M365: M365 compliance report
    end
    
    Orch->>Orch: Aggregate all reports<br/>Identify cross-platform issues
    Orch-->>Dev: Consolidated compliance dashboard
```

This pattern demonstrates parallel execution coordinated by `it-ops-orchestrator`. Three infrastructure specialists simultaneously audit their respective domains, all using `powershell-7-expert` for script generation. The orchestrator aggregates results into a unified report.

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:42-47](), [categories/03-infrastructure/azure-infra-engineer.md:43-48](), [categories/07-specialized-domains/m365-admin.md:38-43](), [categories/02-language-specialists/powershell-7-expert.md:47-52]()

### Pattern 3: Safe Infrastructure Migration

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Win as "windows-infra-admin"
    participant Az as "azure-infra-engineer"
    participant M365 as "m365-admin"
    participant PS7 as "powershell-7-expert"
    participant Sec as "powershell-security-hardening"
    
    Dev->>Win: "Migrate DNS zones and DHCP scopes to Azure"
    
    rect rgb(240, 240, 240)
        Note over Win,PS7: Phase 1: Pre-Migration Validation
        Win->>CM: MANDATORY context query
        Win->>Win: Document current state<br/>DNS zone exports<br/>DHCP scope configuration<br/>Dependency mapping
        Win->>PS7: "Export all DNS/DHCP configs"
        PS7->>PS7: Export-DnsServerZone -Path<br/>Export-DhcpServer -File<br/>Backup-DhcpServer
        PS7-->>Win: Pre-migration exports<br/>Rollback package
        Win->>Sec: "Validate security posture"
        Sec-->>Win: Security review complete
    end
    
    rect rgb(245, 245, 245)
        Note over Az,PS7: Phase 2: Azure Resource Provisioning
        Az->>CM: MANDATORY context query
        Az->>Az: Design Azure DNS zones<br/>Plan DHCP alternatives<br/>Network routing updates<br/>Staged deployment strategy
        Az->>PS7: "Provision Azure DNS with Bicep"
        PS7->>PS7: New-AzResourceGroupDeployment<br/>bicep build dns-zones.bicep<br/>-WhatIf validation
        PS7-->>Az: Azure resources staged
    end
    
    rect rgb(250, 250, 250)
        Note over Win,PS7: Phase 3: Cutover Execution
        Win->>PS7: "Decommission on-prem DNS/DHCP"
        PS7->>PS7: Remove-DnsServerZone -Confirm<br/>Remove-DhcpServerv4Scope -Confirm<br/>Transcript logging
        Win->>Az: "Verify Azure DNS operational"
        Az->>PS7: "Test DNS resolution"
        PS7->>PS7: Resolve-DnsName<br/>Test-NetConnection<br/>Validate routing
        PS7-->>Az: Migration validated
    end
    
    rect rgb(255, 255, 255)
        Note over M365,PS7: Phase 4: M365 Integration Update
        M365->>CM: MANDATORY context query
        M365->>M365: Update DNS records<br/>MX, SPF, DKIM, DMARC<br/>AutoDiscover CNAME<br/>Teams/SharePoint DNS
        M365->>PS7: "Update M365 DNS records in Azure"
        PS7->>PS7: New-AzDnsRecordSet<br/>-RecordType MX/CNAME/TXT<br/>Verify propagation
        PS7-->>M365: M365 DNS updated
    end
    
    Dev->>Dev: Migration complete<br/>Rollback package preserved
```

This workflow demonstrates phased coordination with mandatory validation gates. Each phase builds on the previous, with `windows-infra-admin` handling pre-migration exports [categories/03-infrastructure/windows-infra-admin.md:37-38](), `azure-infra-engineer` provisioning cloud resources [categories/03-infrastructure/azure-infra-engineer.md:24-27](), and `m365-admin` updating service DNS records [categories/07-specialized-domains/m365-admin.md:19-23](). Security validation (`powershell-security-hardening`) is injected before execution. All agents use `powershell-7-expert` for script generation [categories/02-language-specialists/powershell-7-expert.md:34-40]().

**Sources**: [categories/03-infrastructure/windows-infra-admin.md:28-32](), [categories/03-infrastructure/azure-infra-engineer.md:29-33](), [categories/07-specialized-domains/m365-admin.md:38-43](), [categories/02-language-specialists/powershell-7-expert.md:34-40]()

## Integration Points and Coordination

### Context-First Architecture

All three infrastructure agents enforce the mandatory context query pattern:

```mermaid
graph TB
    subgraph "Agent Initialization"
        Azure["azure-infra-engineer"]
        Windows["windows-infra-admin"]
        M365["m365-admin"]
    end
    
    subgraph "Context Discovery"
        CM["context-manager"]
        Queries["Context Queries:<br/>1. Infrastructure naming standards<br/>2. RBAC/delegation models<br/>3. Network topology<br/>4. Identity synchronization config<br/>5. Compliance requirements<br/>6. Change management policies"]
    end
    
    subgraph "Consistent Behavior"
        Standards["Enforced Standards:<br/>- Resource naming conventions<br/>- Tag requirements<br/>- Security baselines<br/>- Audit logging<br/>- Rollback procedures"]
    end
    
    Azure -->|"MANDATORY initial query"| CM
    Windows -->|"MANDATORY initial query"| CM
    M365 -->|"MANDATORY initial query"| CM
    
    CM -->|"returns"| Queries
    Queries -->|"enables"| Standards
```

The context-manager ensures all infrastructure agents operate with consistent project standards, preventing configuration drift and security gaps across hybrid environments.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:36-41](), [categories/03-infrastructure/windows-infra-admin.md:35-40](), [categories/07-specialized-domains/m365-admin.md:32-36]()

### Cross-Agent Dependencies

| From Agent | To Agent | Dependency Type | Example |
|------------|----------|-----------------|---------|
| `windows-infra-admin` | `azure-infra-engineer` | Hybrid Identity Sync | AAD Connect configuration requires on-prem AD schema [categories/03-infrastructure/windows-infra-admin.md:49-53]() |
| `azure-infra-engineer` | `m365-admin` | Identity Alignment | Entra ID users must exist before M365 licensing [categories/03-infrastructure/azure-infra-engineer.md:51]() |
| `m365-admin` | `azure-infra-engineer` | Identity/Hybrid Alignment | Graph automation requires service principal setup [categories/07-specialized-domains/m365-admin.md:45]() |
| All three | `powershell-7-expert` | Implementation | All automation scripts generated by PS7 expert [categories/02-language-specialists/powershell-7-expert.md:53-58]() |
| All three | `powershell-module-architect` | Reusable Tooling | Module design for recurring operational tasks [categories/02-language-specialists/powershell-7-expert.md:56]() |

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:49-54](), [categories/03-infrastructure/windows-infra-admin.md:48-53](), [categories/07-specialized-domains/m365-admin.md:44-49](), [categories/02-language-specialists/powershell-7-expert.md:53-58]()

### Shared Safety Patterns

All three infrastructure agents implement consistent safety mechanisms:

```mermaid
graph LR
    subgraph "Pre-Change Phase"
        Scope["Document scope:<br/>domains, OUs, zones,<br/>subscriptions, tenants"]
        Export["Create exports:<br/>Export-DnsServerZone<br/>Export-AzResourceGroup<br/>Get-Mailbox > backup.json"]
        Enumerate["Enumerate affected:<br/>Get-ADUser -WhatIf<br/>Get-AzResource -WhatIf<br/>Get-MgUser -Filter"]
    end
    
    subgraph "Validation Phase"
        Preview["Preview changes:<br/>-WhatIf parameter<br/>Test deployments<br/>Impact analysis"]
        Review["Manual review:<br/>Compliance check<br/>Security validation<br/>Stakeholder approval"]
    end
    
    subgraph "Execution Phase"
        Log["Enable logging:<br/>Start-Transcript<br/>-Verbose -Debug<br/>Audit trails"]
        Execute["Execute changes:<br/>Staged rollout<br/>Incremental deployment<br/>Monitoring"]
    end
    
    subgraph "Post-Change Phase"
        Verify["Verify results:<br/>Test-NetConnection<br/>Get-AzResource<br/>Test-Mailbox"]
        Document["Document rollback:<br/>Revert procedures<br/>Backup locations<br/>Recovery steps"]
    end
    
    Scope --> Export --> Enumerate
    Enumerate --> Preview --> Review
    Review --> Log --> Execute
    Execute --> Verify --> Document
```

These patterns appear in all three agent checklists and are enforced in their execution workflows.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:34-42](), [categories/03-infrastructure/windows-infra-admin.md:33-41](), [categories/07-specialized-domains/m365-admin.md:30-37]()

## Code Module Mapping

The three infrastructure agents leverage distinct PowerShell module ecosystems:

| Agent | Primary Modules | Authentication | Execution Context |
|-------|----------------|----------------|-------------------|
| `azure-infra-engineer` | `Az.*` (Az.Accounts, Az.Resources, Az.Network, Az.Compute) [categories/03-infrastructure/azure-infra-engineer.md:25]() | Service Principal, Managed Identity, Azure CLI [categories/03-infrastructure/azure-infra-engineer.md:22]() | Cross-platform (PowerShell 7+) [categories/02-language-specialists/powershell-7-expert.md:22]() |
| `windows-infra-admin` | `ActiveDirectory`, `DnsServer`, `DhcpServer`, `GroupPolicy` (RSAT) [categories/03-infrastructure/windows-infra-admin.md:14-26]() | Windows Authentication, domain credentials | Windows-only (PowerShell 5.1) [categories/03-infrastructure/windows-infra-admin.md:49]() |
| `m365-admin` | `Microsoft.Graph.*`, `ExchangeOnlineManagement`, `MicrosoftTeams` [categories/07-specialized-domains/m365-admin.md:13-28]() | OAuth2, Certificate-based auth, App-only permissions [categories/07-specialized-domains/m365-admin.md:33-35]() | Cross-platform (PowerShell 7+) [categories/07-specialized-domains/m365-admin.md:46]() |

**Integration**: `powershell-7-expert` generates scripts using these modules, with module selection determined by the requesting infrastructure agent. The `powershell-module-architect` designs wrapper modules for recurring operational patterns.

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:19-28](), [categories/03-infrastructure/windows-infra-admin.md:13-27](), [categories/07-specialized-domains/m365-admin.md:13-29](), [categories/02-language-specialists/powershell-7-expert.md:21-25]()

## Best Practices for Multi-Domain Operations

### Change Management Workflow

1. **Context Query First**: All agents MUST query `context-manager` before planning changes.
2. **Pre-Change Documentation**: Export current state [categories/03-infrastructure/windows-infra-admin.md:37](), enumerate affected objects [categories/07-specialized-domains/m365-admin.md:34](), document rollback [categories/03-infrastructure/azure-infra-engineer.md:41]().
3. **Cross-Domain Validation**: When changes span multiple domains, validate dependencies (e.g., AD → Azure → M365).
4. **Staged Execution**: Deploy incrementally with validation gates between phases [categories/03-infrastructure/azure-infra-engineer.md:32]().
5. **Consolidated Auditing**: Use `it-ops-orchestrator` for workflows requiring coordination [categories/03-infrastructure/windows-infra-admin.md:52]().

### Security Considerations

- **Least-Privilege Execution**: Each agent operates only in its domain using RBAC alignment [categories/03-infrastructure/azure-infra-engineer.md:38]().
- **Credential Isolation**: Service principals, managed identities [categories/03-infrastructure/azure-infra-engineer.md:22](), and certificate authentication prevent credential sharing.
- **Audit Trail Requirements**: All scripts generated by `powershell-7-expert` include transcript logging and verbose output [categories/03-infrastructure/windows-infra-admin.md:40]().
- **Security Reviews**: For privileged operations, invoke `powershell-security-hardening` or `ad-security-reviewer` [categories/03-infrastructure/windows-infra-admin.md:50-51]().

### Orchestration Decision Tree

```mermaid
graph TB
    Start["Infrastructure Task"]
    
    Single["Single domain?<br/>(Azure OR Windows OR M365)"]
    Multiple["Multiple domains?"]
    Complex["Complex workflow?<br/>(>3 agents)"]
    
    DirectAgent["Invoke agent directly:<br/>azure-infra-engineer<br/>windows-infra-admin<br/>m365-admin"]
    
    Sequential["Sequential dependency?<br/>(A must complete before B)"]
    Parallel["Parallel execution?<br/>(A and B independent)"]
    
    ManualSequence["Manual coordination:<br/>1. Agent A completes<br/>2. Agent B begins"]
    
    Orchestrator["Use it-ops-orchestrator<br/>for routing and coordination"]
    
    Start --> Single
    Start --> Multiple
    
    Single -->|"Yes"| DirectAgent
    Single -->|"No"| Multiple
    
    Multiple --> Sequential
    Multiple --> Parallel
    Multiple --> Complex
    
    Sequential -->|"2-3 agents"| ManualSequence
    Sequential -->|">3 agents"| Orchestrator
    
    Parallel --> Orchestrator
    Complex --> Orchestrator
```

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:49-54](), [categories/03-infrastructure/windows-infra-admin.md:48-53](), [categories/07-specialized-domains/m365-admin.md:44-49]()

## Example Use Cases

### Use Case 1: User Onboarding Automation
- **Scenario**: Automate onboarding for new engineering department: AD accounts, Azure DevOps access, M365 licenses, Teams provisioning.
- **Implementation**: `windows-infra-admin` handles AD [categories/03-infrastructure/windows-infra-admin.md:14](), `azure-infra-engineer` handles sync [categories/03-infrastructure/azure-infra-engineer.md:20](), and `m365-admin` handles licenses and Teams [categories/07-specialized-domains/m365-admin.md:20-26]().

### Use Case 2: Network Infrastructure Migration
- **Scenario**: Migrate on-prem DNS to Azure DNS, update M365 DNS records.
- **Implementation**: `windows-infra-admin` exports config [categories/03-infrastructure/windows-infra-admin.md:21](), `azure-infra-engineer` deploys Bicep networking [categories/03-infrastructure/azure-infra-engineer.md:26](), `m365-admin` validates external sharing [categories/07-specialized-domains/m365-admin.md:22]().

### Use Case 3: Quarterly Security Audit
- **Scenario**: Audit all infrastructure for compliance violations.
- **Implementation**: Parallel execution where `windows-infra-admin` audits ACLs [categories/03-infrastructure/windows-infra-admin.md:15](), `azure-infra-engineer` audits NSGs [categories/03-infrastructure/azure-infra-engineer.md:16](), and `m365-admin` audits external sharing [categories/07-specialized-domains/m365-admin.md:40]().

**Sources**: [categories/03-infrastructure/azure-infra-engineer.md:43-48](), [categories/03-infrastructure/windows-infra-admin.md:42-47](), [categories/07-specialized-domains/m365-admin.md:38-43]()

---

# Page: Developer Tooling & Module Development

# Developer Tooling & Module Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/06-developer-experience/.claude-plugin/plugin.json](categories/06-developer-experience/.claude-plugin/plugin.json)
- [categories/06-developer-experience/README.md](categories/06-developer-experience/README.md)
- [categories/06-developer-experience/mcp-developer.md](categories/06-developer-experience/mcp-developer.md)
- [categories/06-developer-experience/powershell-module-architect.md](categories/06-developer-experience/powershell-module-architect.md)
- [categories/06-developer-experience/readme-generator.md](categories/06-developer-experience/readme-generator.md)
- [categories/06-developer-experience/slack-expert.md](categories/06-developer-experience/slack-expert.md)

</details>



This page documents the workflow pattern for creating reusable development tools by combining PowerShell module architecture expertise with Model Context Protocol (MCP) integration. This pattern enables teams to build enterprise-grade tooling that provides both command-line and AI-accessible interfaces to their infrastructure and operations capabilities.

**Scope**: This page covers the sequential collaboration between `powershell-module-architect` and `mcp-developer` agents to transform automation scripts into production-ready, AI-integrated tooling. For general PowerShell automation patterns, see [4.2.1](). For standalone MCP server development, see [4.6.1](). For broader developer experience optimization, see [4.6]().

## Workflow Overview

The Developer Tooling & Module Development pattern follows a three-phase approach where module architecture precedes MCP integration, ensuring that tooling has a solid foundation before exposing it to AI systems.

**Natural Language to Code Entity: Tooling Workflow**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant PSArch as "powershell-module-architect"
    participant MCPDev as "mcp-developer"
    participant FS as "File System"
    participant AI as "AI Systems (Claude/etc)"
    
    rect rgb(245, 245, 245)
        Note over Dev,FS: Phase 1: Module Architecture
        Dev->>PSArch: "Refactor scripts into reusable module"
        PSArch->>FS: Query module structure
        PSArch->>PSArch: Design Public/Private boundaries
        PSArch->>FS: Create Module Manifest (.psd1)
        PSArch->>FS: Implement functions with CmdletBinding
        PSArch->>FS: Add Parameter Validation
        PSArch->>Dev: Deliver testable PowerShell module
    end
    
    rect rgb(245, 245, 245)
        Note over Dev,AI: Phase 2: MCP Integration
        Dev->>MCPDev: "Expose module as MCP server"
        MCPDev->>FS: Analyze module exports
        MCPDev->>MCPDev: Design Resource/Tool schemas
        MCPDev->>FS: Implement JSON-RPC 2.0 handlers
        MCPDev->>FS: Add Security Controls
        MCPDev->>FS: Configure Transport Layer
        MCPDev->>Dev: Deliver MCP server
    end
    
    rect rgb(245, 245, 245)
        Note over Dev,AI: Phase 3: Integration & Usage
        Dev->>FS: Deploy module + MCP server
        AI->>MCPDev: Request tool invocation (tools/call)
        MCPDev->>FS: Call PowerShell functions
        FS-->>MCPDev: Return results
        MCPDev-->>AI: Format MCP response (content/text)
    end
```

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:7-33](), [categories/06-developer-experience/mcp-developer.md:7-53](), [categories/06-developer-experience/README.md:54-68]()

## Phase 1: Module Architecture Design

The `powershell-module-architect` establishes the foundational structure that ensures maintainability, testability, and cross-platform compatibility before any AI integration occurs.

### Module Structure Design

The architect creates a standardized directory layout separating public interfaces from internal implementation:

```mermaid
graph TB
    Module["MyInfraTool Module"]
    
    subgraph "Public Interface"
        Manifest["MyInfraTool.psd1<br/>(Module Manifest)"]
        RootModule["MyInfraTool.psm1<br/>(Root Module)"]
        Public["Public/<br/>Exported Functions"]
    end
    
    subgraph "Private Implementation"
        Private["Private/<br/>Internal Helpers"]
        Classes["Classes/<br/>Type Definitions"]
        Data["Data/<br/>Config/Resources"]
    end
    
    subgraph "Quality Assurance"
        Tests["Tests/<br/>Pester Tests"]
        Docs["Docs/<br/>Get-Help Content"]
    end
    
    Module --> Manifest
    Module --> RootModule
    Module --> Public
    Module --> Private
    Module --> Classes
    Module --> Data
    Module --> Tests
    Module --> Docs
    
    RootModule -.->|"dot-sourcing"| Public
    RootModule -.->|"dot-sourcing"| Private
    Public -->|"uses"| Private
    Public -->|"uses"| Classes
```

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:12-16]()

### Function Design Patterns

The architect enforces advanced function patterns with strict typing and validation:

| Design Element | Implementation | Purpose |
|----------------|----------------|---------|
| **CmdletBinding** | `[CmdletBinding(SupportsShouldProcess)]` | Enables `-WhatIf`, `-Confirm`, `-Verbose` |
| **Parameter Sets** | Multiple `[Parameter(ParameterSetName)]` | Mutually exclusive operation modes |
| **Type Safety** | `[ValidateNotNullOrEmpty()][string]$Name` | Prevent invalid inputs at parse time |
| **Error Handling** | `$PSCmdlet.ThrowTerminatingError()` | Consistent error reporting |
| **Output Typing** | `[OutputType([MyInfraResult])]` | Pipeline compatibility |

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:23-27]()

### Cross-Version Compatibility Strategy

The architect implements capability detection for PowerShell 5.1 and 7+ environments:

```mermaid
graph LR
    Function["Public Function"]
    
    subgraph "Capability Detection"
        Check["Check PSVersion"]
        PS51["PowerShell 5.1 Path<br/>Windows-only APIs"]
        PS7["PowerShell 7+ Path<br/>Cross-platform APIs"]
    end
    
    subgraph "Implementation Strategies"
        Legacy["Use .NET Framework<br/>ADSI/WMI"]
        Modern["Use .NET Core<br/>REST APIs"]
        Shim["Compatibility Shim<br/>Unified Interface"]
    end
    
    Function --> Check
    Check -->|"$PSVersionTable.PSVersion -lt 6"| PS51
    Check -->|"$PSVersionTable.PSVersion -ge 6"| PS7
    
    PS51 --> Legacy
    PS51 --> Shim
    PS7 --> Modern
    PS7 --> Shim
    
    Shim --> Output["Consistent Output"]
```

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:29-32]()

### Profile Optimization for Development

The architect separates module code from profile initialization to maintain fast shell startup:

| Profile Pattern | Implementation | Load Time Impact |
|-----------------|----------------|-------------------|
| **Lazy Import** | `Import-Module -Name MyInfraTool` only when needed | Minimal (0ms at startup) |
| **Lazy Imports** | `Optimize load time with lazy imports` | Low |
| **Path Configuration** | Add module path to `$env:PSModulePath` | Negligible |
| **Ergonomic Wrappers** | `Provide ergonomic wrappers for common tasks` | Low |
| **Heavy Work** | `No heavy work in profile` | Avoid completely |

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:18-21](), [categories/06-developer-experience/powershell-module-architect.md:43-48]()

## Phase 2: MCP Server Implementation

After the module foundation is established, `mcp-developer` wraps the PowerShell functionality with an MCP protocol layer, enabling AI systems to discover and invoke tools programmatically.

**Natural Language to Code Entity: MCP Server Architecture**

```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        Server["MCP Server Process<br/>Node.js/Python"]
        Transport["stdio/HTTP Transport"]
        JSONRPC["JSON-RPC 2.0 Compliance"]
    end
    
    subgraph "Integration Layer"
        Schema["Schema Definition<br/>Zod/Pydantic"]
        Validator["Input Validation"]
        Formatter["Output Sanitization"]
    end
    
    subgraph "PowerShell Bridge"
        Bridge["child_process/subprocess"]
        Serializer["JSON Serialization"]
        ErrorMap["Error Code Standards"]
    end
    
    subgraph "Module Layer"
        Module["MyInfraTool Module"]
        Functions["Public Functions"]
        Classes["Custom Types"]
    end
    
    Transport --> JSONRPC
    JSONRPC --> Server
    Server --> Schema
    Schema --> Validator
    Validator --> Bridge
    Bridge --> Serializer
    Serializer --> Module
    Module --> Functions
    Functions --> Classes
    
    Classes -.->|"returns"| Serializer
    Serializer -.->|"returns"| Formatter
    Formatter -.->|"returns"| Server
```

**Sources**: [categories/06-developer-experience/mcp-developer.md:15-23](), [categories/06-developer-experience/mcp-developer.md:45-63](), [categories/06-developer-experience/mcp-developer.md:215-244]()

### Tool & Resource Exposure

The MCP developer maps PowerShell functions to MCP tool definitions and data to resources:

| MCP Entity | PowerShell Mapping | Security Control |
|------------|-------------------|------------------|
| **Tool** | `Tool function creation` from Cmdlets | `Input validation` & `Request filtering` |
| **Resource** | `Resource implementation` from data sources | `Output sanitization` & `Authorization controls` |
| **Prompt** | `Prompt template design` for standard tasks | `Secure configuration` |
| **Transport** | `Transport mechanism optimized` (stdio/HTTP) | `Authentication mechanisms` |

**Sources**: [categories/06-developer-experience/mcp-developer.md:25-33](), [categories/06-developer-experience/mcp-developer.md:75-83]()

### Production Excellence Checklist

The `mcp-developer` ensures implementations are production-ready by verifying protocol compliance and security:

1. **Protocol Compliance**: `JSON-RPC 2.0 compliance` verified [categories/06-developer-experience/mcp-developer.md:16-16]().
2. **Security**: `Security controls enabled` and `Input validation` implemented [categories/06-developer-experience/mcp-developer.md:19-19](), [categories/06-developer-experience/mcp-developer.md:76-76]().
3. **Performance**: `Connection pooling` and `Caching strategies` optimized [categories/06-developer-experience/mcp-developer.md:86-87]().
4. **Documentation**: `Documentation complete` for all tools and resources [categories/06-developer-experience/mcp-developer.md:21-21]().

**Sources**: [categories/06-developer-experience/mcp-developer.md:15-23](), [categories/06-developer-experience/mcp-developer.md:85-93]()

## Integration Patterns

### Multi-Agent Collaboration

The tooling workflow integrates with other specialists to ensure domain-specific excellence:

*   **powershell-5.1-expert / powershell-7-expert**: Provide implementation support for specific PowerShell versions [categories/06-developer-experience/powershell-module-architect.md:55-55]().
*   **windows-infra-admin / azure-infra-engineer**: Provide domain-specific functions for AD, DNS, or Cloud [categories/06-developer-experience/powershell-module-architect.md:56-56]().
*   **api-designer**: Collaborates on external API integration for the MCP server [categories/06-developer-experience/mcp-developer.md:266-266]().
*   **security-engineer**: Guides the implementation of security controls and OAuth [categories/06-developer-experience/mcp-developer.md:270-270]().

**Sources**: [categories/06-developer-experience/powershell-module-architect.md:54-58](), [categories/06-developer-experience/mcp-developer.md:265-271]()

### Documentation and README Generation

The `readme-generator` and `documentation-engineer` finalize the tool by creating maintainer-ready documentation:

*   **readme-generator**: Performs `ultradetailed repository scans` to extract exact setup commands and CLI help [categories/06-developer-experience/readme-generator.md:28-37]().
*   **Zero-Hallucination**: Extracts verbatim code and CLI output to ensure documentation matches project reality [categories/06-developer-experience/readme-generator.md:38-47]().

**Sources**: [categories/06-developer-experience/readme-generator.md:7-10](), [categories/06-developer-experience/README.md:34-38]()

---

# Page: Architecture & Technical Details

# Architecture & Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)
- [install-agents.sh](install-agents.sh)

</details>



This document provides a technical deep dive into the implementation architecture of the Awesome Claude Code Subagents system. It covers file system storage mechanisms, agent definition formats, discovery and resolution algorithms, the plugin marketplace system, and the subagent-catalog CLI tool.

**Sources:** [README.md:1-367](), [CLAUDE.md:1-72]()

---

## File System Architecture

The subagent system uses a file-based storage architecture with a two-tier hierarchy that enables both global and project-specific agent definitions.

### Storage Hierarchy

```mermaid
graph TB
    subgraph "User_Home_Directory"
        GlobalDir["~/.claude/agents/"]
        GlobalAgent1["backend-developer.md"]
        GlobalAgent2["frontend-developer.md"]
        GlobalAgentN["..."]
    end
    
    subgraph "Project_Directory"
        ProjectDir[".claude/agents/"]
        ProjectAgent1["backend-developer.md"]
        ProjectAgent2["custom-validator.md"]
        ProjectAgentN["..."]
    end
    
    subgraph "Resolution_Engine"
        Scanner["File_System_Scanner"]
        Resolver["Name_Resolution_Algorithm"]
        Loader["Agent_Loader"]
    end
    
    GlobalDir --> GlobalAgent1
    GlobalDir --> GlobalAgent2
    GlobalDir --> GlobalAgentN
    
    ProjectDir --> ProjectAgent1
    ProjectDir --> ProjectAgent2
    ProjectDir --> ProjectAgentN
    
    Scanner --> GlobalDir
    Scanner --> ProjectDir
    Scanner --> Resolver
    
    Resolver -->|"precedence: project"| ProjectAgent1
    Resolver -->|"precedence: global"| GlobalAgent2
    
    Resolver --> Loader
    
    Loader -->|"parse YAML frontmatter"| AgentInstance["Agent_Instance"]
    Loader -->|"load system prompt"| AgentInstance
```

**Storage Locations and Precedence**

| Location | Path | Scope | Precedence | Use Case |
|----------|------|-------|------------|----------|
| Project Storage | `.claude/agents/` | Single project | Higher (overrides global) | Project-specific customizations |
| Global Storage | `~/.claude/agents/` | All projects | Lower (fallback) | Shared team standards |

When an agent name exists in both locations, the project-specific version takes precedence. This enables organization-wide standards with local overrides.

**Sources:** [CLAUDE.md:64-71](), [README.md:68-74]()

---

## Subagent Definition Format

Each subagent is defined as a Markdown file with YAML frontmatter. The file structure consists of machine-readable metadata and human-readable instructions.

### YAML Frontmatter Schema

```mermaid
graph LR
    subgraph "agent-name.md"
        YAMLBlock["YAML_Frontmatter"]
        MarkdownBody["Markdown_Body"]
    end
    
    subgraph "YAML_Fields"
        NameField["name: string"]
        DescField["description: string"]
        ToolsField["tools: string"]
        ModelField["model: string"]
    end
    
    subgraph "Markdown_Sections"
        RoleSection["Role_Description"]
        ProtocolSection["##_Communication_Protocol"]
        WorkflowSection["##_Development_Workflow"]
    end
    
    YAMLBlock --> NameField
    YAMLBlock --> DescField
    YAMLBlock --> ToolsField
    YAMLBlock --> ModelField
    
    MarkdownBody --> RoleSection
    MarkdownBody --> ProtocolSection
    MarkdownBody --> WorkflowSection
    
    NameField -->|"identifier"| ResolutionEngine["Agent_Resolution"]
    DescField -->|"activation trigger"| DelegationEngine["Claude_Code_Delegation"]
    ToolsField -->|"permissions"| ToolRegistry["Tool_Permission_System"]
```

**YAML Field Specifications:**

| Field | Type | Required | Purpose | Example |
|-------|------|----------|---------|---------|
| `name` | string | Yes | Unique agent identifier | `docker-expert` |
| `description` | string | Yes | Activation trigger description | `Use when you need to build or optimize Docker images` |
| `tools` | string | No | Comma-separated tool list | `Read, Write, Edit, Bash, Glob, Grep` |
| `model` | string | No | Preferred model for the agent | `sonnet` |

**Sources:** [CLAUDE.md:25-45](), [categories/03-infrastructure/docker-expert.md:1-6]()

---

## Plugin Marketplace System

The repository is structured to support the `claude plugin` marketplace system, allowing users to install entire categories of agents as plugins.

### Marketplace Configuration

The file `.claude-plugin/marketplace.json` defines the available plugins and their metadata.

```mermaid
graph TD
    Marketplace[".claude-plugin/marketplace.json"]
    CoreDev["voltagent-core-dev"]
    LangSpec["voltagent-lang"]
    Infra["voltagent-infra"]
    QASec["voltagent-qa-sec"]
    
    Marketplace -->|"defines"| CoreDev
    Marketplace -->|"defines"| LangSpec
    Marketplace -->|"defines"| Infra
    Marketplace -->|"defines"| QASec
    
    CoreDev -->|"source"| Dir1["./categories/01-core-development"]
    LangSpec -->|"source"| Dir2["./categories/02-language-specialists"]
    Infra -->|"source"| Dir3["./categories/03-infrastructure"]
```

**Plugin Installation Flow:**
1. User runs `claude plugin marketplace add VoltAgent/awesome-claude-code-subagents`.
2. User runs `claude plugin install <plugin-name>` (e.g., `voltagent-infra`).
3. Claude Code maps the plugin to the specified source directory in `marketplace.json`.
4. All `.md` files in that directory are loaded as available agents.

**Sources:** [.claude-plugin/marketplace.json:1-93](), [README.md:51-64]()

---

## Subagent-Catalog CLI Tool (`install-agents.sh`)

The `install-agents.sh` script provides an interactive installer that bridges the gap between the GitHub repository (Natural Language Space) and the local file system (Code Entity Space).

### Installer Logic and Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as "install-agents.sh"
    participant GitHub as "GitHub_API/Raw"
    participant LocalFS as "Local_File_System"

    User->>Script: Run ./install-agents.sh
    Script->>Script: select_source_mode()
    alt Remote Mode
        Script->>GitHub: fetch_categories_remote()
        GitHub-->>Script: List of category directories
    else Local Mode
        Script->>LocalFS: has_local_categories()
    end
    
    Script->>User: Display Categories
    User->>Script: Select Category
    
    Script->>GitHub: fetch_agents_remote(category)
    GitHub-->>Script: List of .md files
    
    Script->>User: Select Agent(s)
    User->>Script: Confirm Installation
    
    Script->>Script: select_install_mode()
    Note over Script: Global (~/.claude/agents/) vs Local (.claude/agents/)
    
    Script->>GitHub: download_agent(url)
    GitHub-->>Script: Markdown content
    Script->>LocalFS: Write to CLAUDE_AGENTS_DIR
```

**Key Functions in `install-agents.sh`:**
- `select_source_mode`: Determines if agents are pulled from a local clone or GitHub API [install-agents.sh:118-160]().
- `fetch_categories_remote`: Queries `https://api.github.com/repos/.../contents/categories` [install-agents.sh:53-79]().
- `download_agent`: Uses `curl` to fetch the raw Markdown from `raw.githubusercontent.com` [install-agents.sh:104-115]().
- `select_install_mode`: Sets `CLAUDE_AGENTS_DIR` to either `$HOME/.claude/agents` or `.claude/agents` [install-agents.sh:163-212]().

**Sources:** [install-agents.sh:1-240]()

---

## Context Management and Tool Security

The architecture enforces a "Context-First" pattern and a strict "Least-Privilege" tool assignment.

### Tool Assignment by Role

| Role Type | Recommended Tools | Security Implication |
|-----------|-------------------|----------------------|
| **Read-only** | `Read, Grep, Glob` | Cannot modify files or execute code |
| **Research** | `Read, Grep, Glob, WebFetch, WebSearch` | Network access for information retrieval |
| **Developers** | `Read, Write, Edit, Bash, Glob, Grep` | Full write and execution access |
| **Documentation**| `Read, Write, Edit, Glob, Grep, WebFetch` | Write access with network capability |

**Sources:** [CLAUDE.md:47-52]()

### Inter-Agent Communication Protocol

Every agent definition includes a mandatory `## Communication Protocol` section. This ensures that when an agent is invoked, it first synchronizes with the `context-manager`.

```mermaid
graph LR
    Agent["Specialist_Agent<br/>(e.g., docker-expert)"]
    CM["context-manager"]
    Payload["get_container_context<br/>JSON_Payload"]
    
    Agent -->|"1. query"| CM
    CM -->|"2. analyze"| FS["Project_Files"]
    FS -->|"3. return"| CM
    CM -->|"4. context_object"| Agent
    Agent -->|"5. execute"| Task["Implementation"]
```

**Example Protocol Implementation:**
Agents use a JSON-based query to request context. For instance, the `docker-expert` requests `existing Dockerfiles, docker-compose.yml, and base image standards` [categories/03-infrastructure/docker-expert.md:124-132]().

**Sources:** [categories/03-infrastructure/docker-expert.md:117-132](), [categories/03-infrastructure/terragrunt-expert.md:147-162]()

---

## Advanced Architectural Patterns

### Dependency Orchestration
Specialists like the `terragrunt-expert` manage complex Directed Acyclic Graphs (DAGs). The technical implementation involves:
- **Mock outputs**: Used for planning when dependencies aren't yet applied [categories/03-infrastructure/terragrunt-expert.md:50]().
- **State Backend Management**: Automated creation of S3/GCS/Azure backends [categories/03-infrastructure/terragrunt-expert.md:87-96]().
- **Hooks system**: `before_hook` and `after_hook` execution for workflow control [categories/03-infrastructure/terragrunt-expert.md:107-116]().

### Security Permissions Configuration
The `.claude/settings.local.json` file can be used to pre-approve specific Bash commands, reducing the number of manual permission prompts during agent execution.

```json
{
  "permissions": {
    "allow": [
      "Bash(for:*)",
      "Bash(python3:*)",
      "Bash(git status:*)"
    ]
  }
}
```

**Sources:** [.claude/settings.local.json:1-13](), [categories/03-infrastructure/terragrunt-expert.md:48-56]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [.github/workflows/enforce-plugin-version-bump.yml](.github/workflows/enforce-plugin-version-bump.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)

</details>



This document provides a comprehensive guide for contributing new subagents to the `awesome-claude-code-subagents` repository. It covers technical requirements, file structure conventions, mandatory versioning for plugins, and the pull request workflow.

## Purpose and Scope

The contributing process ensures that new subagents integrate seamlessly with the Claude Code environment, follow consistent documentation patterns, and maintain the quality standards expected by developers. This document covers the complete lifecycle from agent design to repository integration.

## Contribution Workflow

The process follows a structured approach to maintain consistency across the 130+ specialized agents [README.md:17-18]() while ensuring proper integration with the Claude Code plugin marketplace.

### Contribution Process Flow

```mermaid
flowchart TD
    START["Start Contributing"] --> CHOOSE["Choose Category Folder"]
    CHOOSE --> DESIGN["Design Agent .md File"]
    DESIGN --> TEST["Test with Claude Code"]
    TEST --> UPDATE_FILES["Update Required Files"]
    
    subgraph "Required File Updates"
        direction TB
        MAIN_README["Update Main README.md<br/>(Alphabetical Order)"]
        CAT_README["Update Category README.md<br/>(Tables & Descriptions)"]
        VERSION_BUMP["Bump Plugin Versions<br/>(plugin.json & marketplace.json)"]
    end

    UPDATE_FILES --> MAIN_README
    UPDATE_FILES --> CAT_README
    UPDATE_FILES --> VERSION_BUMP
    VERSION_BUMP --> PR["Submit Pull Request"]
    PR --> GITHUB_ACTIONS["CI: Enforce Version Bump"]
    GITHUB_ACTIONS --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to Main"]
```
Sources: [CONTRIBUTING.md:7-16](), [CONTRIBUTING.md:28-45](), [.github/workflows/enforce-plugin-version-bump.yml:1-7]()

### File Structure Requirements

When contributing, you must understand the repository's hierarchical organization. Agents are stored in numbered category folders [CLAUDE.md:12-23]().

```mermaid
graph TD
    subgraph "Repository Structure [Code Entity Space]"
        ROOT["/ (Root)"] --> READ_ME["README.md"]
        ROOT --> MARKET["/.claude-plugin/marketplace.json"]
        ROOT --> CATS["/categories/"]
        
        CATS --> CAT_DIR["03-infrastructure/"]
        CAT_DIR --> CAT_README["README.md"]
        CAT_DIR --> PLUGIN_DIR[".claude-plugin/"]
        PLUGIN_DIR --> PLUGIN_JSON["plugin.json"]
        CAT_DIR --> AGENT_FILE["docker-expert.md"]
    end
    
    subgraph "Logic Links"
        AGENT_FILE -.->|"Listed in"| CAT_README
        CAT_README -.->|"Linked from"| READ_ME
        PLUGIN_JSON -.->|"Version synced with"| MARKET
    end
```
Sources: [CLAUDE.md:9-23](), [CONTRIBUTING.md:30-45](), [.github/workflows/enforce-plugin-version-bump.yml:54-68]()

## Subagent Technical Requirements

Each subagent must adhere to specific structural requirements to ensure compatibility with the Claude Code environment.

### YAML Frontmatter & Template
Subagents are Markdown files with specific YAML frontmatter that Claude Code uses for auto-selection and tool permissioning [CLAUDE.md:25-34]().

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Unique identifier for the agent | `docker-expert` |
| `description` | Trigger phrase used by Claude for auto-selection | `Use when you need to build/optimize Docker images` |
| `tools` | Comma-separated list of allowed Claude Code tools | `Read, Write, Edit, Bash, Glob, Grep` |

Sources: [CLAUDE.md:29-34](), [categories/03-infrastructure/docker-expert.md:1-6]()

### Tool Assignment Guidelines
Permissions should follow the principle of least privilege based on the agent's role [CLAUDE.md:47-52]():
*   **Reviewers/Auditors**: `Read, Grep, Glob`
*   **Analysts**: `Read, Grep, Glob, WebFetch, WebSearch`
*   **Developers**: `Read, Write, Edit, Bash, Glob, Grep`
*   **Documentation**: `Read, Write, Edit, Glob, Grep, WebFetch, WebSearch`

Sources: [CLAUDE.md:49-52]()

## Versioning and Plugin Updates

When modifying existing content or adding new agents, you **MUST** update version numbers to ensure users receive updates via `claude plugin update` [CONTRIBUTING.md:46-48]().

1.  **Category Plugin**: Update `version` in `categories/<category>/.claude-plugin/plugin.json` [CONTRIBUTING.md:50-52]().
2.  **Marketplace Manifest**: Update the corresponding entry in `.claude-plugin/marketplace.json` to match the category version [CONTRIBUTING.md:54-56]().

### CI Enforcement
The repository uses a GitHub Action to validate that versions are bumped whenever a Markdown file in a category changes [.github/workflows/enforce-plugin-version-bump.yml:38-49](). It also checks for version parity between the category and the root marketplace manifest [.github/workflows/enforce-plugin-version-bump.yml:54-77]().

Sources: [CONTRIBUTING.md:46-56](), [.github/workflows/enforce-plugin-version-bump.yml:1-82]()

## Pull Request Process

To submit your contribution, follow these steps:

1.  **Fork and Branch**: Create a feature branch (e.g., `feature/new-subagent`) [CONTRIBUTING.md:83-84]().
2.  **Implement**: Create the agent file following the template in `categories/` [CONTRIBUTING.md:85]().
3.  **Update Manifests**:
    *   Add the agent to the main `README.md` category section in alphabetical order [CONTRIBUTING.md:32-35]().
    *   Add a detailed description to the category `README.md` and update the "Quick Selection Guide" table [CONTRIBUTING.md:37-40]().
    *   Bump versions in `plugin.json` and `marketplace.json` [CONTRIBUTING.md:46-56]().
4.  **Verify**: Ensure all links work and test the agent locally in Claude Code [CONTRIBUTING.md:89-90]().
5.  **Submit**: Open a PR with a clear description of the agent's purpose [CONTRIBUTING.md:90]().

### Quality Guidelines
*   Include clear role definitions and expertise areas [CONTRIBUTING.md:20-21]().
*   Provide a **Communication Protocol** section with JSON examples for inter-agent data flow [CONTRIBUTING.md:23](), [categories/03-infrastructure/docker-expert.md:117-132]().
*   Define a structured **Development Workflow** with implementation phases [CLAUDE.md:43-45]().

Sources: [CONTRIBUTING.md:19-27](), [CONTRIBUTING.md:81-91](), [CLAUDE.md:54-62]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [categories/02-language-specialists/README.md](categories/02-language-specialists/README.md)
- [categories/02-language-specialists/elixir-expert.md](categories/02-language-specialists/elixir-expert.md)
- [categories/02-language-specialists/symfony-specialist.md](categories/02-language-specialists/symfony-specialist.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)
- [categories/04-quality-security/README.md](categories/04-quality-security/README.md)
- [categories/04-quality-security/ai-writing-auditor.md](categories/04-quality-security/ai-writing-auditor.md)
- [categories/06-developer-experience/.claude-plugin/plugin.json](categories/06-developer-experience/.claude-plugin/plugin.json)
- [categories/06-developer-experience/README.md](categories/06-developer-experience/README.md)
- [categories/06-developer-experience/readme-generator.md](categories/06-developer-experience/readme-generator.md)
- [categories/06-developer-experience/slack-expert.md](categories/06-developer-experience/slack-expert.md)
- [categories/09-meta-orchestration/context-manager.md](categories/09-meta-orchestration/context-manager.md)
- [categories/10-research-analysis/.claude-plugin/plugin.json](categories/10-research-analysis/.claude-plugin/plugin.json)
- [categories/10-research-analysis/README.md](categories/10-research-analysis/README.md)
- [categories/10-research-analysis/project-idea-validator.md](categories/10-research-analysis/project-idea-validator.md)
- [categories/10-research-analysis/scientific-literature-researcher.md](categories/10-research-analysis/scientific-literature-researcher.md)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used throughout the Awesome Claude Code Subagents repository. It serves as a reference for engineers to understand the implementation details and data flow of the subagent ecosystem.

## Core Architectural Terms

### Subagent
A specialized AI assistant defined by a Markdown file containing YAML frontmatter and a system prompt [README.md:45-48](). Subagents are designed for specific development tasks like API design, infrastructure automation, or language-specific expertise [README.md:105-123]().

### Plugin
A collection of subagents bundled together for distribution via the Claude Code marketplace [.claude-plugin/marketplace.json:11-13](). Each plugin targets a specific category, such as `voltagent-core-dev` for essential coding tasks or `voltagent-infra` for DevOps [.claude-plugin/marketplace.json:13-35]().

### Context Manager
A specialized orchestration agent (found in `voltagent-meta`) responsible for maintaining state and distributing relevant information across multiple subagents during complex workflows [.claude-plugin/marketplace.json:77-83]().

### MCP (Model Context Protocol)
A standard protocol used to connect AI systems with external tools and data sources [categories/06-developer-experience/README.md:54-58](). The `mcp-developer` subagent specializes in building servers and clients that implement this protocol [categories/06-developer-experience/README.md:54-58]().

## Technical Concepts & Implementation

### Context Query Pattern
A mandatory communication protocol where a subagent requests existing configuration and architecture details before performing tasks [categories/06-developer-experience/slack-expert.md:95-110](). This ensures the agent is grounded in the project's current reality.

### Progress Tracking
A JSON-based status reporting mechanism used by agents to communicate their current state and completed milestones to the user or an orchestrator [categories/06-developer-experience/slack-expert.md:176-188]().

### Multi-Stage Build Optimization
A technique mastered by the `docker-expert` to reduce container image sizes and improve security by separating the build environment from the runtime environment [categories/03-infrastructure/README.md:34-38]().

### Tiered Vocabulary System
A 103-entry classification system used by the `ai-writing-auditor` to detect and remove machine-generated patterns [categories/04-quality-security/ai-writing-auditor.md:31-41]().
*   **Tier 1:** High-frequency AI words (e.g., "delve", "tapestry") [categories/04-quality-security/ai-writing-auditor.md:33-34]().
*   **Tier 2:** Contextual flags (e.g., "harness", "streamline") [categories/04-quality-security/ai-writing-auditor.md:36-37]().
*   **Tier 3:** Density-based flags (e.g., "innovative", "scalable") [categories/04-quality-security/ai-writing-auditor.md:39-40]().

## Natural Language to Code Entity Mapping

The following diagrams bridge the gap between high-level agent concepts and their specific code implementations.

### Subagent Definition Structure
This diagram maps the conceptual "Subagent" to its physical file structure and metadata.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Frontend Developer Agent'"]
    end

    subgraph "Code Entity Space"
        B["File: categories/01-core-development/frontend-developer.md"]
        C["YAML Frontmatter"]
        D["System Prompt"]
        E["Tool Permissions"]
    end

    A --- B
    B --> C
    B --> D
    C --> E
```
**Sources:** [README.md:116-116](), [categories/04-quality-security/ai-writing-auditor.md:1-6]()

### Plugin Distribution Flow
This diagram shows how a "Category" of agents is represented in the marketplace configuration.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Cat["'Infrastructure Category'"]
    end

    subgraph "Code Entity Space"
        M["marketplace.json"]
        P["Plugin: voltagent-infra"]
        S["Source: ./categories/03-infrastructure"]
        A["Agent Files: *.md"]
    end

    Cat --- P
    M --> P
    P --> S
    S --> A
```
**Sources:** [.claude-plugin/marketplace.json:29-35](), [categories/03-infrastructure/README.md:1-3]()

## Domain-Specific Jargon

| Term | Definition | Relevant Agent/File |
| :--- | :--- | :--- |
| **A11y** | Abbreviation for Accessibility; ensuring software is usable by people with disabilities. | `accessibility-tester` [categories/04-quality-security/README.md:19-22]() |
| **Block Kit** | Slack's UI framework for building rich, interactive app messages. | `slack-expert` [categories/06-developer-experience/slack-expert.md:43-50]() |
| **DRY IaC** | "Don't Repeat Yourself" Infrastructure as Code; minimizing redundancy in Terraform/Bicep. | `terragrunt-expert` [categories/03-infrastructure/README.md:89-90]() |
| **Hotwire** | An alternative approach to building modern web applications without much JavaScript. | `rails-expert` (implied in Category 4.2.2) |
| **P0/P1/P2** | Severity levels for issues (e.g., "Credibility Killers" vs "Stylistic Polish"). | `ai-writing-auditor` [categories/04-quality-security/ai-writing-auditor.md:52-56]() |
| **RSAT** | Remote Server Administration Tools for managing Windows Server features. | `powershell-5.1-expert` (implied in Category 4.2.1.2) |
| **SLI/SLO** | Service Level Indicators and Objectives used to measure system reliability. | `sre-engineer` [categories/03-infrastructure/README.md:79-83]() |
| **Socket Mode** | A method for Slack apps to communicate over a WebSocket instead of public HTTP. | `slack-expert` [categories/06-developer-experience/slack-expert.md:22-22]() |

**Sources:** [categories/04-quality-security/README.md:19-22](), [categories/06-developer-experience/slack-expert.md:22-50](), [categories/03-infrastructure/README.md:79-90](), [categories/04-quality-security/ai-writing-auditor.md:52-56]()

## Security & Permissions

### Permission Whitelist
A configuration in `.claude/settings.local.json` that defines which shell commands and tools Claude is allowed to execute without explicit user confirmation for every step [.claude/settings.local.json:1-14]().

### Least Privilege
The security principle of granting an agent only the tools and scopes necessary for its task (e.g., `slack-expert` requesting only specific OAuth scopes) [categories/06-developer-experience/slack-expert.md:51-57]().

**Sources:** [.claude/settings.local.json:1-14](), [categories/06-developer-experience/slack-expert.md:51-57]()