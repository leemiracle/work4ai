<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 3 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/agent-skills.md](docs/agent-skills.md)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/plugin-eval.md](docs/plugin-eval.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/usage.md](docs/usage.md)
- [plugins/functional-programming/agents/haskell-pro.md](plugins/functional-programming/agents/haskell-pro.md)

</details>



This document provides practical guidance for installing, configuring, and using the `claude-code-workflows` plugin marketplace. It covers the essential steps to add the marketplace, install plugins, and begin using the **185 specialized agents**, **153 skills**, and **100 commands** available across **80 focused plugins** [README.md:9]().

**Scope:** This page covers initial setup, basic usage patterns, and understanding the plugin architecture. For detailed installation procedures, see [Installation & Plugin Management](#3.1). For invocation methods, see [Using Slash Commands vs Natural Language](#3.2). For a complete walkthrough, see [Example: Your First Full-Stack Feature](#3.3).

## Prerequisites

Before installing plugins, you need:
- **Claude Code** - The CLI environment where plugins execute [README.md:9]().
- **Git repository** - A local codebase where Claude operates; plugins work within your project context [usage.md:148]().
- **Command-line access** - Plugin commands execute via slash commands in Claude [usage.md:14]().

**Note:** The marketplace and plugins do not load into context until explicitly installed. Adding the marketplace registry makes plugins available but does not consume significant tokens [README.md:52]().

## Understanding the Architecture

The system implements a three-tier hierarchy: marketplace → plugins → components. This granular design minimizes token usage by loading only what you need [README.md:15-19](), [architecture.md:3-12]().

### Marketplace Registry Architecture

The `marketplace.json` registry defines the marketplace metadata and lists all plugins with their source paths and categories.

```mermaid
graph TB
    subgraph "Marketplace Registry"
        MJ["marketplace.json<br/>.claude-plugin/marketplace.json<br/>80 plugin definitions"]
    end
    
    subgraph "Plugin Structure"
        P1["python-development<br/>plugins/python-development/"]
        P2["full-stack-orchestration<br/>plugins/full-stack-orchestration/"]
        P3["kubernetes-operations<br/>plugins/kubernetes-operations/"]
    end
    
    subgraph "Plugin Components"
        A["agents/<br/>python-pro.md<br/>django-pro.md<br/>fastapi-pro.md"]
        C["commands/<br/>python-scaffold.md"]
        S["skills/<br/>async-python-patterns/<br/>python-testing-patterns/"]
    end
    
    MJ -->|"Defines source path"| P1
    MJ -->|"Defines source path"| P2
    MJ -->|"Defines source path"| P3
    
    P1 -->|"Contains"| A
    P1 -->|"Contains"| C
    P1 -->|"Contains"| S
```

**Sources:** [README.md:15-19](), [.claude-plugin/marketplace.json:1-12](), [CLAUDE.md:7-16](), [architecture.md:79-127]()

### Plugin Installation Flow

When you add the marketplace, Claude registers the registry but loads no content. Installing a specific plugin like `python-development` loads only that plugin's agents, commands, and skill metadata layers [README.md:52-82]().

```mermaid
sequenceDiagram
    participant User
    participant Claude["Claude Code"]
    participant MP["marketplace.json"]
    participant Plugin["Plugin Directory<br/>plugins/python-development/"]
    participant Components["Agent/Command/Skill Files"]
    
    User->>Claude: /plugin marketplace add wshobson/agents
    Claude->>MP: Register marketplace
    MP-->>Claude: 80 plugins available<br/>(metadata only)
    Note over Claude: No agents/commands loaded<br/>Zero token cost
    
    User->>Claude: /plugin install python-development
    Claude->>MP: Lookup python-development source
    MP-->>Claude: ./plugins/python-development
    
    Claude->>Plugin: Load plugin manifest
    Plugin->>Components: Load agents/python-pro.md<br/>etc.
    Plugin->>Components: Load commands/python-scaffold.md
    Plugin->>Components: Load skill metadata
    
    Components-->>Claude: Agents, commands, skill metadata loaded
    Claude-->>User: Plugin installed and active
    
    Note over User,Claude: Skill instructions/resources<br/>load on-demand via progressive disclosure
```

**Sources:** [README.md:42-82](), [architecture.md:167-176]()

### Token Efficiency Through Granularity

The system uses a **Progressive Disclosure** architecture for its 153 skills to keep context windows lean [README.md:7]().

| Installation Level | Components Loaded | Token Cost | Example |
|-------------------|-------------------|------------|---------|
| **Marketplace Added** | Registry metadata only | ~0 tokens | `/plugin marketplace add` [README.md:52]() |
| **Plugin Installed** | Agents + Commands + Skill metadata | ~200-400 tokens | `python-development` loads 3 agents, 1 command, 16 skill metadata [README.md:40]() |
| **Skill Activated** | Skill instructions loaded | +200-500 tokens | `async-python-patterns` instructions when request mentions async Python [architecture.md:174]() |
| **Resource Requested** | Skill resources loaded | +500-2000 tokens | Code templates, architecture diagrams on explicit request [architecture.md:175]() |

**Sources:** [README.md:30-40](), [architecture.md:168-176]()

## Installation Quick Start

### Step 1: Add the Marketplace

Add the marketplace to Claude Code to make all 80 plugins available for installation [README.md:44-52]():

```bash
/plugin marketplace add wshobson/agents
```

### Step 2: Install Essential Plugins

Browse available plugins with `/plugin` and install the ones you need for your stack [README.md:54-80]():

```bash
# Essential development plugins
/plugin install python-development          # Python with 16 specialized skills
/plugin install javascript-typescript       # JS/TS with 4 specialized skills
/plugin install backend-development         # Backend APIs with 3 architecture skills

# Infrastructure & operations
/plugin install kubernetes-operations       # K8s with 4 deployment skills
/plugin install cloud-infrastructure        # AWS/Azure/GCP with 4 cloud skills

# Security & quality
/plugin install security-scanning           # SAST with security skill
/plugin install comprehensive-review       # Multi-perspective code analysis

# Full-stack orchestration
/plugin install full-stack-orchestration   # Multi-agent workflows
```

### Plugin vs Agent Naming

You install **plugins**, which bundle agents. You cannot install agents directly [README.md:84-86]().

```mermaid
graph LR
    subgraph "❌ WRONG: Cannot Install Agents Directly"
        W1["/plugin install typescript-pro"]
        W2["/plugin install python-pro"]
    end
    
    subgraph "✅ CORRECT: Install Plugins"
        C1["javascript-typescript"]
        C2["python-development"]
    end
    
    subgraph "Agents Loaded Automatically"
        A1["typescript-pro.md"]
        A2["python-pro.md"]
    end
    
    C1 --> A1
    C2 --> A2
```

**Sources:** [README.md:95-101]()

## Plugin Component Types

### Agents
Domain experts with deep knowledge. The system uses a **Four-Tier Model Strategy** (Opus 4.7, Sonnet 4.6, Haiku 4.5, Inherit) to balance performance and cost [README.md:3](), [CLAUDE.md:81-88]().
- **Opus (Tier 1)**: Used for architecture, security, and complex code review [CLAUDE.md:85]().
- **Sonnet (Tier 3)**: Used for documentation, testing, and general development [CLAUDE.md:87]().
- **Haiku (Tier 4)**: Used for fast operations and simple tasks [CLAUDE.md:88]().

### Commands
Namespaced slash commands for direct invocation of tools and workflows [usage.md:12-14]().
- **Syntax**: `/plugin-name:command-name [arguments]` [usage.md:18-20]().

### Skills
Modular knowledge packages that extend Claude's capabilities. Skills use three layers:
1. **Metadata**: Activation criteria (always loaded) [architecture.md:173]().
2. **Instructions**: Core guidance (loaded when activated) [architecture.md:174]().
3. **Resources**: Templates and examples (loaded on demand) [architecture.md:175]().

## Basic Usage Patterns

### Invocation Method 1: Slash Commands
Direct invocation for precise control and structured workflows [usage.md:30-35]().

```bash
/full-stack-orchestration:full-stack-feature "Implement user auth"
/unit-testing:test-generate path/to/file.py
/comprehensive-review:full-review
```

### Invocation Method 2: Natural Language
Claude reasons about which agents and skills to use based on your request [usage.md:37-45]().

```
"Use backend-architect to design the authentication API"
"Have security-auditor scan for OWASP vulnerabilities"
```

## Agent-Skill Activation Pattern

This diagram illustrates how a request triggers the progressive loading of expertise.

```mermaid
stateDiagram-v2
    [*] --> PluginInstalled: /plugin install backend-development
    
    state "Plugin Installed" as PluginInstalled {
        state "Agents Loaded" as Agents
        state "Skill Metadata Loaded" as Metadata
        
        Agents: backend-architect.md
        Metadata: api-design-principles
        Metadata: architecture-patterns
    }
    
    PluginInstalled --> RequestMatching: User: "Design a REST API"
    
    state "Criteria Matching" as RequestMatching {
        state "Pattern Recognition" as Match
        Match: "REST API" matches api-design-principles
    }
    
    RequestMatching --> SkillActivated: Criteria matched
    
    state "Skill Instructions Loaded" as SkillActivated {
        Patterns: RESTful design principles
        Practices: Versioning & Error handling
    }
    
    SkillActivated --> ResourcesLoaded: User: "Show API templates"
    
    state "Resources On-Demand" as ResourcesLoaded {
        Templates: OpenAPI specs
        Examples: CRUD operations
    }
    
    ResourcesLoaded --> Response: Generate response
    SkillActivated --> Response
    Response --> [*]
```

**Sources:** [README.md:38](), [architecture.md:167-176]()

## Common Troubleshooting

### "Plugin not found"
Use the full plugin name, not the agent name. If multiple marketplaces are registered, use the `@claude-code-workflows` suffix [README.md:103-105]().

### Plugins not loading
Clear the local cache and reinstall:
```bash
rm -rf ~/.claude/plugins/cache/claude-code-workflows && rm ~/.claude/plugins/installed_plugins.json
```
**Sources:** [README.md:107-111]()

## Next Steps

1. **[Installation & Plugin Management](#3.1)** — Detailed setup and marketplace navigation.
2. **[Using Slash Commands vs Natural Language](#3.2)** — Deep dive into invocation strategies.
3. **[Example: Your First Full-Stack Feature](#3.3)** — A complete end-to-end implementation walkthrough.

**Sources:** [README.md:115-130]()

---

