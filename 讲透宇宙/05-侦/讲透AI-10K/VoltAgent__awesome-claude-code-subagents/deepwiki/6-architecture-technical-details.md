<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · page 6 Architecture & Technical Details · fetched 2026-11-19 -->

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

