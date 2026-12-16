<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · page 3 Core Concepts · fetched 2026-11-19 -->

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

