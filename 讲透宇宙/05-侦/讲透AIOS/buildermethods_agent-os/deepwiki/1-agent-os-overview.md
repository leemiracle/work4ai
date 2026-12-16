<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 1 Agent OS Overview · fetched 2026-11-16 -->

# Agent OS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level introduction to Agent OS v3.0, explaining its core philosophy, architecture, and capabilities. It covers what Agent OS is, why it exists, and how it fits into AI-driven development workflows.

For detailed information about specific subsystems:
- Installation procedures: see [Installation and Setup](#3)
- Standards management workflow: see [Standards System](#4)
- Development workflow: see [Development Workflow](#5)
- Command reference: see [Command Reference](#6)
- Architecture details: see [Architecture and Implementation](#7)

---

## What is Agent OS?

Agent OS is a framework for **discovering, documenting, and intelligently deploying development standards** that guide AI coding tools. It operates as a two-tier system: a base installation that serves as a template repository, and project-specific installations that are self-contained and committable to version control.

**Core Philosophy**: Rather than attempting to replace what modern AI tools do well (spec writing, task breakdown, implementation orchestration), Agent OS v3.0 focuses exclusively on what makes your codebase unique: **your patterns, conventions, and standards**.

**Primary Use Cases**:
- Extract patterns from existing codebases into documented standards
- Inject relevant standards into AI tool contexts (conversations, Plan Mode sessions, Claude Skills, custom prompts)
- Enhance spec-driven development by gathering requirements with standards awareness
- Manage standards across multiple projects using profile inheritance

**Sources**: [README.md:1-42](), [CHANGELOG.md:6-44]()

---

## The v3.0 Strategic Shift

Agent OS v3.0 represents a fundamental refocus from earlier versions. The evolution reflects how AI coding tools matured between 2025 and 2026.

### What Changed and Why

| Capability | v1-v2 Approach | v3.0 Approach | Rationale |
|------------|---------------|---------------|-----------|
| **Spec Writing** | `/write-spec` command | Defer to Plan Mode | Claude Code's Plan Mode handles this better than Agent OS |
| **Task Breakdown** | `/create-tasks` command | Native AI tool features | Frontier models automatically create/track todo lists |
| **Implementation** | `/implement-tasks` orchestration | Native AI capabilities | Extended thinking and improved models handle delegation |
| **Standards Discovery** | Manual documentation | `/discover-standards` | Agent OS's unique strength: extracting patterns |
| **Standards Injection** | Claude Skills only | `/inject-standards` | Works with any AI tool, any context |
| **Spec Enhancement** | Full scaffolding | `/shape-spec` | Enhance Plan Mode rather than replace it |

The v3.0 shift eliminates redundancy while doubling down on what Agent OS does uniquely well: **understanding and propagating your codebase's patterns**.

**Sources**: [CHANGELOG.md:6-44](), [CHANGELOG.md:14-19]()

---

## Core Capabilities

Agent OS v3.0 provides five primary commands that form an integrated workflow:

```mermaid
graph LR
    subgraph "Standards Lifecycle"
        A["/discover-standards"] --> B["standards/*.md"]
        B --> C["/index-standards"]
        C --> D["standards/index.yml"]
    end
    
    subgraph "Application"
        E["/inject-standards"] --> F["AI Tool Context"]
        D --> E
        B --> E
    end
    
    subgraph "Product Context"
        G["/plan-product"] --> H["product/*.md"]
        H --> I["/shape-spec"]
        E --> I
        I --> J["specs/*.md"]
    end
    
    style A fill:#e8f5e9
    style C fill:#e8f5e9
    style E fill:#e1f5fe
    style G fill:#fff9c4
    style I fill:#f3e5f5
```

### 1. Discover Standards (`/discover-standards`)

Analyzes your codebase to surface patterns and conventions, creating documented standards files.

**Key Features**:
- AI-powered pattern recognition
- Interactive guidance via `AskUserQuestion` tool
- Creates `.md` files in `standards/` directory
- Supports domain-specific organization (`standards/api/`, `standards/backend/`, etc.)

### 2. Index Standards (`/index-standards`)

Catalogs all standards files and generates automatic detection rules.

**Key Features**:
- Scans all `.md` files in `standards/` directory
- Generates `standards/index.yml` with metadata
- Creates context-aware detection rules
- Preserves manual descriptions

### 3. Inject Standards (`/inject-standards`)

Intelligently injects relevant standards into any AI tool context.

**Two Modes**:
- **Auto-suggest**: Analyzes current context to propose relevant standards
- **Explicit**: User specifies which standards to include

**Works with**:
- Direct conversations
- Plan Mode sessions
- Claude Skills (reference or content)
- Custom prompts and workflows

### 4. Shape Spec (`/shape-spec`)

Enhances Plan Mode by gathering requirements with standards awareness.

**Key Features**:
- Reads product documentation (`mission.md`, `roadmap.md`, `tech-stack.md`)
- Asks targeted questions about requirements
- Automatically invokes `/inject-standards` for relevant patterns
- Outputs to `specs/` directory for Plan Mode consumption

### 5. Plan Product (`/plan-product`)

Establishes product vision and context documentation.

**Creates**:
- `product/mission.md`: Product vision and goals
- `product/roadmap.md`: Development phases and priorities
- `product/tech-stack.md`: Technology choices and architecture

**Sources**: [CHANGELOG.md:24-31](), [README.md:9-14]()

---

## Architecture Overview

### Two-Tier Installation Model

```mermaid
graph TB
    subgraph "Base Installation: ~/agent-os/"
        BaseConfig["config.yml<br/>(version, profiles)"]
        BaseProfiles["profiles/<br/>(default, custom)"]
        BaseScripts["scripts/<br/>(base-install.sh<br/>project-install.sh<br/>common-functions.sh)"]
        BaseCommands["commands/<br/>(Agent OS commands)"]
    end
    
    subgraph "Project Installation: .agent-os/"
        ProjStandards["standards/<br/>(merged from profiles)"]
        ProjIndex["standards/index.yml<br/>(auto-generated catalog)"]
        ProjProduct["product/<br/>(mission, roadmap, tech-stack)"]
        ProjSpecs["specs/<br/>(feature specifications)"]
    end
    
    subgraph "AI Tool Integration"
        ClaudeCommands[".claude/commands/agent-os/<br/>(copied commands)"]
    end
    
    BaseScripts -->|"base-install.sh"| BaseConfig
    BaseScripts -->|"project-install.sh"| ProjStandards
    BaseProfiles -->|"inheritance chain"| ProjStandards
    BaseCommands -->|"copied"| ClaudeCommands
    
    Developer["Developer"] -->|"commits"| ProjStandards
    Developer -->|"commits"| ProjProduct
    Developer -->|"commits"| ProjSpecs
    Developer -->|"commits"| ClaudeCommands
```

**Base Installation** (`~/agent-os/` or custom location):
- Source of truth for profiles and standards
- Stores `config.yml` for version and profile management
- Contains installation scripts and common utilities
- Optional but recommended for multi-project workflows

**Project Installation** (`.agent-os/` in project root):
- Self-contained, committable to version control
- Inherits standards from base profiles with merging
- No external dependencies on base installation
- Team-shareable through git

**Sources**: [CHANGELOG.md:252-294]()

---

## Profile System

Profiles enable different sets of standards for different project types (e.g., Rails vs Node.js vs Python).

### Profile Inheritance Chain

```mermaid
graph LR
    config["config.yml<br/>(defines profiles)"]
    default["profiles/default/<br/>standards/"]
    rails["profiles/rails/<br/>standards/<br/>inherits_from: default"]
    custom["profiles/custom/<br/>standards/<br/>inherits_from: rails"]
    
    config --> default
    config --> rails
    config --> custom
    default -.->|"base standards"| rails
    rails -.->|"overrides + additions"| custom
    
    merged["Merged Standards<br/>(base → specific)"]
    
    default --> merged
    rails --> merged
    custom --> merged
```

**Inheritance Rules**:
1. Child profiles inherit all standards from parent profiles
2. Child standards with same filename override parent standards
3. Inheritance chains are resolved using `get_profile_inheritance_chain()` in `common-functions.sh`
4. Circular dependencies are detected and rejected

**Configuration Location**: All profile relationships are defined in `config.yml` at the base installation level.

**Sources**: [CHANGELOG.md:295-311]()

---

## File System Structure (Code Entity Mapping)

This section maps conceptual components to actual filesystem paths and script names.

### Base Installation Structure

```
~/agent-os/                              # Base installation root
├── config.yml                           # Version & profile config
├── scripts/
│   ├── base-install.sh                  # Base installation script
│   ├── project-install.sh               # Project installation script
│   ├── project-update.sh                # Project update script
│   ├── create-profile.sh                # Profile creation utility
│   └── common-functions.sh              # Shared utilities (YAML parsing, inheritance)
├── profiles/
│   ├── default/
│   │   └── standards/                   # Base standards (*.md files)
│   ├── rails/
│   │   └── standards/                   # Rails-specific standards
│   └── [custom]/
│       └── standards/                   # Custom profile standards
└── commands/                            # Agent OS command definitions
    ├── discover-standards.md
    ├── inject-standards.md
    ├── shape-spec.md
    ├── index-standards.md
    └── plan-product.md
```

### Project Installation Structure

```
.agent-os/                               # Project installation root
├── standards/                           # Merged standards from profiles
│   ├── index.yml                        # Auto-generated catalog
│   ├── *.md                             # Standard files
│   ├── api/                             # Domain-specific standards
│   │   └── *.md
│   └── backend/
│       └── *.md
├── product/                             # Product documentation
│   ├── mission.md
│   ├── roadmap.md
│   └── tech-stack.md
└── specs/                               # Feature specifications
    └── [feature-name]/
        └── spec.md

.claude/
└── commands/
    └── agent-os/                        # Claude Code commands (copied)
        ├── discover-standards.md
        ├── inject-standards.md
        ├── shape-spec.md
        ├── index-standards.md
        └── plan-product.md
```

**Sources**: [CHANGELOG.md:259-283]()

---

## Key Scripts and Functions

### Installation Scripts

| Script | Location | Function | Key Features |
|--------|----------|----------|--------------|
| `base-install.sh` | `scripts/` | Install base Agent OS | Creates `config.yml`, profiles, commands |
| `project-install.sh` | `scripts/` | Install into project | Resolves profiles, copies standards, generates index |
| `project-update.sh` | `scripts/` | Update project installation | Syncs standards, preserves customizations |
| `create-profile.sh` | `scripts/` | Create new profile | Adds profile to `config.yml`, creates directory structure |

### Common Functions Library

The `common-functions.sh` script provides shared utilities used by all installation scripts:

**Key Functions**:
- `parse_yaml()`: Parses YAML configuration files
- `get_profile_inheritance_chain()`: Resolves profile inheritance with circular dependency detection
- `merge_standards()`: Merges standards from multiple profiles (base → specific)
- Output utilities: `print_success()`, `print_error()`, `print_info()`, `print_warning()`
- File operations: `safe_copy()`, `ensure_directory()`

**Sources**: [CHANGELOG.md:252-322]()

---

## Data Flow Through the System

```mermaid
graph TD
    subgraph "1. Installation Phase"
        ConfigYML["config.yml<br/>(base installation)"]
        ProfileResolver["get_profile_inheritance_chain()<br/>(common-functions.sh)"]
        ProfileMerge["merge_standards()<br/>(common-functions.sh)"]
    end
    
    subgraph "2. Standards Discovery"
        Codebase["Existing Codebase"]
        DiscoverCmd["/discover-standards"]
        StandardsMD["standards/*.md"]
    end
    
    subgraph "3. Standards Indexing"
        IndexCmd["/index-standards"]
        IndexYML["standards/index.yml"]
    end
    
    subgraph "4. Standards Application"
        InjectCmd["/inject-standards"]
        AIContext["AI Tool Context"]
    end
    
    subgraph "5. Spec Development"
        ProductDocs["product/*.md"]
        ShapeCmd["/shape-spec"]
        SpecMD["specs/*/spec.md"]
    end
    
    ConfigYML --> ProfileResolver
    ProfileResolver --> ProfileMerge
    ProfileMerge --> StandardsMD
    
    Codebase --> DiscoverCmd
    DiscoverCmd --> StandardsMD
    
    StandardsMD --> IndexCmd
    IndexCmd --> IndexYML
    
    IndexYML --> InjectCmd
    StandardsMD --> InjectCmd
    InjectCmd --> AIContext
    
    ProductDocs --> ShapeCmd
    InjectCmd --> ShapeCmd
    ShapeCmd --> SpecMD
    AIContext --> ShapeCmd
```

**Flow Description**:

1. **Installation**: `project-install.sh` reads `config.yml`, resolves profile inheritance via `get_profile_inheritance_chain()`, merges standards, and copies to project
2. **Discovery**: `/discover-standards` analyzes codebase patterns and creates `.md` files in `standards/`
3. **Indexing**: `/index-standards` scans all `.md` files and generates `index.yml` with detection rules
4. **Injection**: `/inject-standards` queries `index.yml`, reads relevant `.md` files, and injects into AI tool context
5. **Spec Development**: `/shape-spec` reads `product/*.md`, calls `/inject-standards`, asks questions, and outputs to `specs/`

**Sources**: Diagram synthesis from [CHANGELOG.md:6-44](), [CHANGELOG.md:24-31]()

---

## Integration with AI Tools

Agent OS v3.0 is designed to work alongside modern AI coding tools rather than replace them.

### Supported AI Tools

| Tool | Integration Method | Key Features |
|------|-------------------|--------------|
| **Claude Code** | Commands in `.claude/commands/agent-os/` | Plan Mode enhancement, Skills support |
| **Cursor** | Direct command invocation | Conversation injection, custom prompts |
| **Antigravity** | Direct command invocation | Standards-aware development |
| **Other AI Tools** | Direct command invocation | Universal standards injection |

### How It Works

```mermaid
graph LR
    subgraph "AI Tool Workspace"
        PlanMode["Plan Mode Session"]
        Conversation["Direct Conversation"]
        Skills["Claude Skills"]
        CustomPrompt["Custom Prompt"]
    end
    
    subgraph "Agent OS"
        InjectStandards["/inject-standards"]
        ShapeSpec["/shape-spec"]
        StandardsIndex["standards/index.yml"]
        StandardsFiles["standards/*.md"]
    end
    
    PlanMode --> ShapeSpec
    ShapeSpec --> InjectStandards
    
    Conversation --> InjectStandards
    Skills --> InjectStandards
    CustomPrompt --> InjectStandards
    
    InjectStandards --> StandardsIndex
    InjectStandards --> StandardsFiles
    
    StandardsIndex -.->|"detection rules"| InjectStandards
    StandardsFiles -.->|"full content"| InjectStandards
```

**Plan Mode Enhancement**: `/shape-spec` reads product docs, asks targeted questions, and automatically injects relevant standards before handing off to Plan Mode.

**Direct Injection**: `/inject-standards` can inject standards into any context—conversations, Skills, or custom prompts—working with any AI tool.

**Sources**: [README.md:5-7](), [CHANGELOG.md:30-31]()

---

## Version and Configuration Management

### config.yml Structure

Located at the base installation root (`~/agent-os/config.yml`):

```yaml
version: "3.0"
default_profile: "default"

profiles:
  default:
    path: "profiles/default"
    
  rails:
    path: "profiles/rails"
    inherits_from: "default"
    
  [custom]:
    path: "profiles/[custom]"
    inherits_from: "[parent]"
```

**Key Fields**:
- `version`: Agent OS version number (for compatibility checking)
- `default_profile`: Profile used when none specified during project installation
- `profiles`: Dictionary of available profiles with inheritance relationships

**Sources**: [CHANGELOG.md:295-311](), [CHANGELOG.md:34-35]()

---

## Getting Started

To begin using Agent OS v3.0:

1. **Install Base**: Install Agent OS base system for profile management
   - See [Base Installation](#3.1) for detailed instructions

2. **Install into Project**: Install Agent OS into a specific project
   - See [Project Installation](#3.2) for detailed instructions

3. **Discover Standards**: Extract patterns from your existing codebase
   - See [Discovering Standards](#4.1) for workflow details

4. **Shape Specs**: Create feature specifications enhanced by standards
   - See [Shaping Specifications](#5.2) for usage guidance

5. **Inject Standards**: Use standards in any AI tool context
   - See [Injecting Standards](#4.3) for integration patterns

**Complete Documentation**: [https://buildermethods.com/agent-os](https://buildermethods.com/agent-os)

**Sources**: [README.md:18-20](), [CHANGELOG.md:6-44]()

---

## System Requirements and Compatibility

**Supported Platforms**:
- macOS, Linux, Unix-based systems
- Bash shell environment

**Compatible AI Tools**:
- Claude Code (official integration)
- Cursor (official integration)
- Antigravity
- Any AI coding assistant with file access and command invocation

**Language/Framework Support**:
- Language-agnostic design
- Framework-agnostic design
- Works with any technology stack

**Version Control**:
- Git-based workflows
- All project files committable and shareable
- Team collaboration ready

**Sources**: [README.md:7](), [CHANGELOG.md:252-294]()

---

