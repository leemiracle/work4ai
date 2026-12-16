# Page: Agent OS Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This document explains the four fundamental concepts that define Agent OS v3.0: standards discovery and management, intelligent standards injection, spec-driven development enhancement, and profile inheritance. These concepts work together to create a system where coding patterns are extracted, cataloged, and intelligently deployed based on context.

For installation and configuration details, see [Installation and Setup](#3). For detailed command usage, see [Command Reference](#6). For the philosophical rationale behind v3.0's focus, see [v3.0 Philosophical Shift](#8.1).

---

## Overview of the Four Core Concepts

Agent OS v3.0 organizes around four interrelated capabilities that form a cohesive workflow for managing development standards.

### Standards Lifecycle Diagram

```mermaid
graph TD
    Codebase["Codebase\n(existing patterns)"]
    Discover["/discover-standards\ncommand"]
    Standards[".agent-os/standards/\n(markdown files)"]
    Index["/index-standards\ncommand"]
    IndexFile["index.yml\n(catalog)"]
    Inject["/inject-standards\ncommand"]
    Context["Context\n(conversation/plan/skill)"]
    Shape["/shape-spec\ncommand"]
    Specs[".agent-os/specs/\n(feature plans)"]
    Product[".agent-os/product/\n(mission/roadmap)"]
    
    Codebase -->|"analyze"| Discover
    Discover -->|"creates"| Standards
    Standards -->|"scans"| Index
    Index -->|"generates"| IndexFile
    IndexFile -->|"queries"| Inject
    Standards -->|"reads content"| Inject
    Inject -->|"injects into"| Context
    Product -->|"reads"| Shape
    IndexFile -->|"identifies relevant"| Shape
    Standards -->|"includes"| Shape
    Shape -->|"creates"| Specs
```

**Sources:** [CHANGELOG.md:6-44](), [commands/agent-os/discover-standards.md:1-262](), [commands/agent-os/inject-standards.md:1-292](), [commands/agent-os/shape-spec.md:1-268]()

| Concept | Primary Command | Key Files | Purpose |
|---------|----------------|-----------|---------|
| Standards Discovery | `/discover-standards` | `.agent-os/standards/*.md` | Extract patterns from codebase into documented standards |
| Standards Injection | `/inject-standards` | `index.yml` | Deploy relevant standards into AI context |
| Spec Enhancement | `/shape-spec` | `.agent-os/specs/`, `.agent-os/product/` | Create feature plans that consider standards and product context |
| Profile Inheritance | `base-install.sh`, `project-install.sh` | `config.yml`, `profiles/` | Organize and merge standards across project types |

**Sources:** [CHANGELOG.md:6-44](), High-level diagrams (Diagram 3, Diagram 4)

---

## Standards Discovery and Management

Standards discovery is the process of analyzing a codebase to identify patterns that should be documented as reusable standards. The `/discover-standards` command leads an interactive process where AI analyzes code and proposes standards based on patterns it finds.

### Discovery Process Flow

```mermaid
flowchart TD
    Start["/discover-standards"]
    Area["Determine Focus Area"]
    AreaQ["AskUserQuestion:\nWhich area?"]
    Analyze["Analyze 5-10 files\nin area"]
    Patterns["Identify patterns:\n- Unusual\n- Opinionated\n- Consistent"]
    Present["AskUserQuestion:\nWhich patterns to document?"]
    Why["AskUserQuestion:\nWhy this pattern?"]
    Draft["Draft standard\n(markdown)"]
    Confirm["AskUserQuestion:\nCreate file?"]
    Create["Write to\n.agent-os/standards/folder/"]
    IndexQ["AskUserQuestion:\nIndex description?"]
    UpdateIndex["Update index.yml"]
    More["AskUserQuestion:\nContinue?"]
    
    Start --> Area
    Area -->|"not specified"| AreaQ
    AreaQ --> Analyze
    Area -->|"specified"| Analyze
    Analyze --> Patterns
    Patterns --> Present
    Present --> Why
    Why --> Draft
    Draft --> Confirm
    Confirm -->|"approved"| Create
    Confirm -->|"rejected"| Present
    Create --> IndexQ
    IndexQ --> UpdateIndex
    UpdateIndex --> More
    More -->|"yes"| Area
    More -->|"no"| End["Complete"]
```

**Sources:** [commands/agent-os/discover-standards.md:12-161]()

### Standards File Structure

Standards are stored as markdown files organized by domain:

```
.agent-os/standards/
├── index.yml              # Catalog with descriptions
├── api/
│   ├── response-format.md
│   └── error-handling.md
├── database/
│   └── migrations.md
├── javascript/
│   └── state-management.md
└── global/
    └── naming.md
```

Each standard file contains concise, scannable documentation focused on what AI agents need to know:

- The rule or pattern (stated first)
- Code examples showing the pattern
- Exceptions or edge cases
- Rationale (brief)

**Sources:** [commands/agent-os/discover-standards.md:90-165](), [commands/agent-os/index-standards.md:10-24]()

### Key Guidelines for Standard Creation

The discovery process enforces specific guidelines to keep standards useful:

| Guideline | Implementation | Location |
|-----------|---------------|----------|
| Use `AskUserQuestion` tool | Every user interaction must use this tool | [commands/agent-os/discover-standards.md:7]() |
| Write concisely | Minimal words, scannable format | [commands/agent-os/discover-standards.md:8]() |
| Ask "why" questions | Understand rationale before documenting | [commands/agent-os/discover-standards.md:72-86]() |
| One standard per loop | Complete ask→draft→confirm→create cycle per standard | [commands/agent-os/discover-standards.md:72-86]() |

**Sources:** [commands/agent-os/discover-standards.md:5-10](), [commands/agent-os/discover-standards.md:166-197]()

### index.yml Catalog Structure

The `index.yml` file provides a searchable catalog enabling intelligent injection:

```yaml
api:
  response-format:
    description: API response envelope structure and error format
  error-handling:
    description: Error codes, exception handling, error responses

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns

root:
  naming:
    description: File naming, variable naming, class naming conventions
```

The `root` key refers to markdown files directly in `.agent-os/standards/` (not in subfolders).

**Sources:** [commands/agent-os/index-standards.md:68-99](), [commands/agent-os/inject-standards.md:23-26]()

For detailed implementation of discovery and indexing, see [Standards Discovery and Management](#2.1).

---

## Intelligent Standards Injection

Standards injection deploys relevant standards into AI contexts using the `index.yml` catalog. The `/inject-standards` command operates in two modes and adapts output format based on the scenario.

### Injection Modes and Scenarios

```mermaid
graph TD
    InjectCmd["/inject-standards"]
    Mode{"Arguments\nprovided?"}
    Auto["Auto-Suggest Mode"]
    Explicit["Explicit Mode"]
    ReadIndex["Read index.yml"]
    ParseArgs["Parse arguments:\n- folder name\n- folder/file\n- root/file"]
    AnalyzeCtx["Analyze current\nconversation context"]
    Match["Match descriptions\nto context"]
    Suggest["AskUserQuestion:\nInject these?"]
    Validate["Validate\nfiles exist"]
    
    Scenario{"Detect Scenario"}
    Conv["Conversation"]
    Skill["Creating Skill"]
    Plan["Shaping/Planning"]
    
    FormatConv["Read standards\ninto conversation"]
    FormatSkill["Output file references\nor copy content"]
    FormatPlan["Output file references\nor copy content"]
    
    InjectCmd --> Mode
    Mode -->|"no"| Auto
    Mode -->|"yes"| Explicit
    Auto --> ReadIndex
    Explicit --> ParseArgs
    ReadIndex --> AnalyzeCtx
    AnalyzeCtx --> Match
    Match --> Suggest
    Suggest --> Scenario
    ParseArgs --> Validate
    Validate --> Scenario
    
    Scenario --> Conv
    Scenario --> Skill
    Scenario --> Plan
    
    Conv --> FormatConv
    Skill --> FormatSkill
    Plan --> FormatPlan
```

**Sources:** [commands/agent-os/inject-standards.md:6-24](), [commands/agent-os/inject-standards.md:28-58]()

### Auto-Suggest Mode

When invoked without arguments (`/inject-standards`), the command:

1. Reads `index.yml` to get available standards
2. Analyzes current conversation to determine work context
3. Matches index descriptions to context
4. Presents 2-5 suggestions via `AskUserQuestion`
5. Injects selected standards in appropriate format

**Sources:** [commands/agent-os/inject-standards.md:9-13](), [commands/agent-os/inject-standards.md:59-91]()

### Explicit Mode

When invoked with arguments, the command directly injects specified standards:

```
/inject-standards api                           # All in api/ folder
/inject-standards api/response-format           # Single file
/inject-standards api/response-format api/auth  # Multiple files
/inject-standards root                          # All in root folder
/inject-standards root/naming                   # Single root file
```

**Sources:** [commands/agent-os/inject-standards.md:15-23](), [commands/agent-os/inject-standards.md:244-279]()

### Context-Aware Output Formats

The command detects three scenarios and formats output accordingly:

| Scenario | Detection | Output Format | Purpose |
|----------|-----------|---------------|---------|
| **Conversation** | Not in plan mode, not creating skill | Read full content, announce with delimiters | Direct implementation work |
| **Creating a Skill** | Mentions `.claude/skills/`, "skill", or "reusable procedure" | File references or copied content | Building reusable tools |
| **Shaping/Planning** | In plan mode or mentions "spec", "plan", "shape" | File references or copied content | Feature planning |

**Sources:** [commands/agent-os/inject-standards.md:29-57](), [commands/agent-os/inject-standards.md:93-228]()

### Example: Conversation Format

```
I've read the following standards as they are relevant to what we're working on:

--- Standard: api/response-format ---

[full content of the standard file]

--- End Standard ---

**Key points:**
- All API responses use { success, data, error } envelope
- Error codes follow AUTH_xxx, DB_xxx pattern
```

**Sources:** [commands/agent-os/inject-standards.md:98-120]()

### Example: Skill/Plan Format (References)

```
Be sure to include references to the following standards files:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
```

**Sources:** [commands/agent-os/inject-standards.md:138-150](), [commands/agent-os/inject-standards.md:190-203]()

For detailed injection mechanics and usage examples, see [Intelligent Standards Injection](#2.2).

---

## Spec-Driven Development Enhancement

The `/shape-spec` command enhances AI-powered planning (specifically Plan Mode) by gathering context, asking targeted questions, and creating structured specification folders that include relevant standards.

### Shape-Spec Architecture

```mermaid
flowchart TD
    Start["/shape-spec\n(must be in plan mode)"]
    Check{"In plan\nmode?"}
    Stop["Stop:\nMust be in plan mode"]
    
    Clarify["AskUserQuestion:\nWhat are we building?"]
    Visuals["AskUserQuestion:\nAny visuals?"]
    Refs["AskUserQuestion:\nSimilar code to reference?"]
    
    ProdCheck{"product/\nexists?"}
    ReadProd["Read mission.md,\nroadmap.md,\ntech-stack.md"]
    ProdQ["AskUserQuestion:\nAlign with product?"]
    
    SurfaceStd["Read index.yml,\nidentify relevant standards"]
    StdQ["AskUserQuestion:\nInclude these standards?"]
    ReadStd["Read confirmed\nstandard files"]
    
    GenFolder["Generate folder name:\nYYYY-MM-DD-HHMM-feature-slug"]
    Structure["Structure plan with\nTask 1: Save spec docs"]
    
    Task1["Task 1 creates:\n- plan.md\n- shape.md\n- standards.md\n- references.md\n- visuals/"]
    
    Tasks["Task 2+:\nImplementation tasks"]
    
    Start --> Check
    Check -->|"no"| Stop
    Check -->|"yes"| Clarify
    Clarify --> Visuals
    Visuals --> Refs
    Refs --> ProdCheck
    ProdCheck -->|"yes"| ReadProd
    ProdCheck -->|"no"| SurfaceStd
    ReadProd --> ProdQ
    ProdQ --> SurfaceStd
    SurfaceStd --> StdQ
    StdQ --> ReadStd
    ReadStd --> GenFolder
    GenFolder --> Structure
    Structure --> Task1
    Task1 --> Tasks
```

**Sources:** [commands/agent-os/shape-spec.md:11-24](), [commands/agent-os/shape-spec.md:25-179]()

### Integration with Plan Mode

The command operates as a pre-planning step that runs while the AI is in Plan Mode. It gathers information that informs the plan but doesn't write the plan itself—Plan Mode does that.

**Key distinction:** `/shape-spec` enhances Plan Mode by:
- Gathering requirements through targeted questions
- Identifying relevant standards from `index.yml`
- Reading product context from `.agent-os/product/`
- Structuring Task 1 to save all spec documentation

The AI in Plan Mode then uses this enriched context to build better implementation tasks.

**Sources:** [commands/agent-os/shape-spec.md:1-3](), [CHANGELOG.md:29-31](), [commands/agent-os/shape-spec.md:126-179]()

### Spec Folder Structure

Every spec folder follows this structure:

```
.agent-os/specs/2026-01-15-1430-user-comments/
├── plan.md           # Full plan created by Plan Mode
├── shape.md          # Shaping decisions and context
├── standards.md      # Full content of relevant standards
├── references.md     # Pointers to similar code studied
└── visuals/          # Mockups, screenshots (if provided)
```

**Sources:** [commands/agent-os/shape-spec.md:182-192]()

### shape.md Content Structure

The `shape.md` file captures the shaping process:

```markdown
# {Feature Name} — Shaping Notes

## Scope
[What we're building]

## Decisions
- [Key decisions made]
- [Constraints noted]

## Context
- **Visuals:** [List or "None"]
- **References:** [Code studied]
- **Product alignment:** [Notes or "N/A"]

## Standards Applied
- api/response-format — [why relevant]
- api/error-handling — [why relevant]
```

**Sources:** [commands/agent-os/shape-spec.md:194-220]()

### Product Context Integration

If `.agent-os/product/` exists (created by `/plan-product`), the shape-spec command reads:
- `mission.md` — Product vision and target users
- `roadmap.md` — Planned features and phases
- `tech-stack.md` — Technology choices

These inform the questions asked and help align feature specs with overall product direction.

**Sources:** [commands/agent-os/shape-spec.md:75-90](), [commands/agent-os/plan-product.md:1-205]()

For practical usage and integration with AI tools, see [Shaping Specifications](#5.2) and [Spec-Driven Development Enhancement](#2.3).

---

## Profile System and Inheritance

Profiles organize standards and configurations into reusable templates that can be customized per project type. The profile inheritance system allows specialized profiles to extend base profiles.

### Profile Architecture

```mermaid
graph TD
    BaseConfig["~/agent-os/config.yml\nversion: 3.0\ndefault_profile: default"]
    ProfilesDir["~/agent-os/profiles/"]
    
    DefaultProf["profiles/default/\n(base standards)"]
    RailsProf["profiles/rails/\ninherits_from: default"]
    ReactProf["profiles/react/\ninherits_from: default"]
    
    InheritFunc["get_profile_inheritance_chain()\ncommon-functions.sh"]
    
    CircCheck{"Circular\ndependency?"}
    ExistCheck{"All profiles\nexist?"}
    
    MergeStd["Merge standards:\nbase → specific"]
    
    ProjInstall["project-install.sh"]
    AgentOS[".agent-os/standards/\n(merged, self-contained)"]
    
    BaseConfig --> ProfilesDir
    ProfilesDir --> DefaultProf
    ProfilesDir --> RailsProf
    ProfilesDir --> ReactProf
    
    RailsProf -.->|"inherits_from"| DefaultProf
    ReactProf -.->|"inherits_from"| DefaultProf
    
    ProjInstall --> InheritFunc
    InheritFunc --> CircCheck
    CircCheck -->|"yes"| Error["Error:\nCircular reference"]
    CircCheck -->|"no"| ExistCheck
    ExistCheck -->|"no"| Error2["Error:\nProfile not found"]
    ExistCheck -->|"yes"| MergeStd
    
    DefaultProf --> MergeStd
    RailsProf --> MergeStd
    MergeStd --> AgentOS
```

**Sources:** High-level diagrams (Diagram 2), [CHANGELOG.md:33-35]()

### config.yml Structure

The base installation's `config.yml` defines available profiles and inheritance:

```yaml
version: "3.0"
default_profile: "default"

profiles:
  default:
    path: "profiles/default"
  
  rails:
    path: "profiles/rails"
    inherits_from: "default"
  
  react:
    path: "profiles/react"
    inherits_from: "default"
```

When a project is installed, the system:
1. Resolves the inheritance chain (e.g., `rails` → `default`)
2. Validates no circular dependencies exist
3. Merges standards from base to specific
4. Copies merged result to `.agent-os/standards/`

**Sources:** [CHANGELOG.md:33-35](), High-level diagrams (Diagram 2, Diagram 5)

### Profile Directory Structure

Each profile contains standards organized by domain:

```
~/agent-os/profiles/
├── default/
│   └── standards/
│       ├── api/
│       │   └── response-format.md
│       └── global/
│           └── naming.md
└── rails/
    └── standards/
        ├── api/
        │   └── response-format.md    # Overrides default
        └── backend/
            └── active-record.md       # Rails-specific
```

Child profiles can:
- **Override** standards from parent (same folder/filename replaces parent version)
- **Extend** with new standards (new folders/files added to merge)

**Sources:** High-level diagrams (Diagram 2, Diagram 6)

### Inheritance Resolution Process

The `get_profile_inheritance_chain()` function in `common-functions.sh` resolves inheritance:

1. Start with requested profile (or `default_profile` from config)
2. Check if profile has `inherits_from` field
3. Recursively resolve parent chain
4. Detect circular dependencies
5. Return ordered list: `[base, ..., specific]`
6. Merge standards in order (later profiles override earlier)

**Sources:** High-level diagrams (Diagram 2, Diagram 5)

### Two-Tier Installation Model

The profile system supports a two-tier architecture:

| Tier | Location | Purpose | Contents |
|------|----------|---------|----------|
| **Base Installation** | `~/agent-os/` | Source of truth, customizable | `config.yml`, `profiles/`, scripts |
| **Project Installation** | `.agent-os/` | Self-contained, committable | Merged standards, commands, specs |

When `project-install.sh` runs:
1. Reads base `config.yml`
2. Resolves profile inheritance chain
3. Merges standards from all profiles in chain
4. Copies merged result to project's `.agent-os/standards/`
5. Copies commands to project's `.claude/commands/agent-os/`

The project installation is self-contained and can be committed to version control for team collaboration.

**Sources:** [CHANGELOG.md:254-293](), High-level diagrams (Diagram 1, Diagram 2, Diagram 6)

### Use Cases for Custom Profiles

Common scenarios for creating custom profiles:

| Scenario | Profile Setup | Example |
|----------|--------------|---------|
| **Framework-specific** | Create `rails` profile inheriting from `default` | Add `backend/active-record.md`, override `api/response-format.md` |
| **Team standards** | Create `company` profile with organizational conventions | Add `global/code-review.md`, `global/git-workflow.md` |
| **Project type** | Create `mobile` or `embedded` profiles | Different tech stack, different constraints |

**Sources:** [CHANGELOG.md:302-311]()

For creating and managing profiles, see [Managing Profiles](#3.4). For profile inheritance implementation details, see [Profile Inheritance System](#7.2).

---

## How the Concepts Work Together

The four core concepts form an integrated workflow:

### Complete Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Discover as /discover-standards
    participant Standards as .agent-os/standards/
    participant Index as /index-standards
    participant IndexFile as index.yml
    participant Plan as /plan-product
    participant Product as .agent-os/product/
    participant Shape as /shape-spec
    participant Inject as /inject-standards
    participant Specs as .agent-os/specs/
    
    User->>Discover: Analyze codebase
    Discover->>Standards: Create pattern.md
    Discover->>Index: Trigger indexing
    Index->>Standards: Scan all .md files
    Index->>IndexFile: Update catalog
    
    User->>Plan: Define product vision
    Plan->>Product: Create mission.md,<br/>roadmap.md,<br/>tech-stack.md
    
    User->>Shape: Plan feature (in Plan Mode)
    Shape->>Product: Read context
    Shape->>IndexFile: Query relevant standards
    Shape->>Inject: Call internally
    Inject->>Standards: Read standard files
    Inject->>Shape: Return content
    Shape->>Specs: Create spec folder
    
    User->>Inject: During implementation
    Inject->>IndexFile: Query
    Inject->>Standards: Read files
    Inject->>User: Inject into conversation
```

**Sources:** [CHANGELOG.md:6-44](), High-level diagrams (Diagram 1, Diagram 3, Diagram 5)

### Typical Development Sequence

1. **Initial Setup** (one-time per project)
   - Run `base-install.sh` to create base installation
   - Customize profiles if needed
   - Run `project-install.sh` to install into project

2. **Extract Standards** (ongoing)
   - Run `/discover-standards` to analyze patterns
   - System creates `.agent-os/standards/*.md` files
   - `index.yml` updated with descriptions

3. **Define Product** (one-time, optional)
   - Run `/plan-product` to create product documentation
   - Creates `.agent-os/product/mission.md`, `roadmap.md`, `tech-stack.md`

4. **Plan Features** (per feature)
   - Enter Plan Mode in AI tool
   - Run `/shape-spec` to gather context
   - AI reads relevant standards from `index.yml`
   - Plan Mode creates implementation plan
   - Spec saved to `.agent-os/specs/YYYY-MM-DD-HHMM-feature/`

5. **Implement** (ongoing)
   - Run `/inject-standards` to get relevant patterns
   - Standards injected into conversation
   - AI implements following documented patterns

**Sources:** [CHANGELOG.md:6-44](), [README.md:9-15]()

### Data Flow: Natural Language to Code Entities

| User Concept | Command | File/Directory | Code Entity |
|--------------|---------|----------------|-------------|
| "Discover patterns" | `/discover-standards` | `.agent-os/standards/api/response-format.md` | Standard markdown file |
| "Catalog standards" | `/index-standards` | `.agent-os/standards/index.yml` | YAML catalog structure |
| "Inject standards" | `/inject-standards` | Read from `index.yml`, inject content from `.md` files | Standards content in AI context |
| "Plan feature" | `/shape-spec` | `.agent-os/specs/{timestamp}-{feature}/plan.md` | Spec folder structure |
| "Product vision" | `/plan-product` | `.agent-os/product/mission.md` | Product documentation |
| "Base setup" | `base-install.sh` | `~/agent-os/config.yml`, `~/agent-os/profiles/` | Base installation |
| "Project setup" | `project-install.sh` | `.agent-os/standards/`, `.claude/commands/` | Project installation |
| "Ask user" | `AskUserQuestion` tool | Interactive prompt/response | Claude Code integration |

**Sources:** [commands/agent-os/discover-standards.md:1-262](), [commands/agent-os/inject-standards.md:1-292](), [commands/agent-os/shape-spec.md:1-268](), [commands/agent-os/index-standards.md:1-125](), [commands/agent-os/plan-product.md:1-205]()

---

## Key Design Principles

Agent OS v3.0 embodies specific design principles that inform all four core concepts:

### Principle: Standards Over Scaffolding

v3.0 retired implementation and orchestration commands to focus exclusively on standards management. Modern AI tools (Claude Code Plan Mode, improved frontier models) now handle task breakdown and implementation better than Agent OS v2.x did.

**What Agent OS does uniquely well:**
- Discovering patterns from codebases (`/discover-standards`)
- Cataloging patterns for quick lookup (`index.yml`)
- Injecting standards intelligently based on context (`/inject-standards`)
- Enhancing spec planning with standards and product context (`/shape-spec`)

**What modern AI tools do better:**
- Spec writing → Plan Mode
- Task breakdown → AI-native task lists
- Implementation orchestration → Frontier models with extended thinking

**Sources:** [CHANGELOG.md:6-44](), High-level diagrams (Diagram 4)

### Principle: Context-Aware Injection

Standards injection adapts to three distinct scenarios (conversation, skill creation, planning) with different output formats appropriate to each:

| Scenario | Format | Rationale |
|----------|--------|-----------|
| Conversation | Full content read into context | AI needs to reference standards during implementation |
| Skill | File references or copied content | Skills should be reusable across conversations |
| Planning | File references or copied content | Plans document which standards apply |

**Sources:** [commands/agent-os/inject-standards.md:29-228]()

### Principle: Self-Contained Installations

Project installations contain all files needed to operate:
- Standards copied from base installation (via profile merge)
- Commands copied to `.claude/commands/agent-os/`
- Specs and product docs in `.agent-os/`
- No external references to `~/agent-os/`

This enables:
- Version control of standards and commands
- Team collaboration without base installation dependencies
- Project-specific customization without affecting base

**Sources:** [CHANGELOG.md:254-293](), High-level diagrams (Diagram 1, Diagram 6)

### Principle: Interactive Discovery

All commands use `AskUserQuestion` tool for user interaction, following a pattern:
1. Analyze and identify options
2. Present suggestions (not open-ended questions)
3. Wait for user selection
4. Proceed with confirmed approach

This makes commands feel conversational while keeping the user in control.

**Sources:** [commands/agent-os/discover-standards.md:5-10](), [commands/agent-os/inject-standards.md:44-57](), [commands/agent-os/shape-spec.md:5-10]()

---

## Summary

The four core concepts work together to create a complete system:

1. **Standards Discovery** extracts tribal knowledge into documented patterns
2. **Intelligent Injection** deploys those patterns context-appropriately using `index.yml`
3. **Spec Enhancement** combines standards with product context for better feature planning
4. **Profile Inheritance** organizes standards into reusable, customizable templates

These concepts replace Agent OS v2.x's full-scaffolding approach with a focused system that enhances modern AI tools rather than duplicating their capabilities.

For implementation details of each concept, see their respective child pages: [Standards Discovery and Management](#2.1), [Intelligent Standards Injection](#2.2), [Spec-Driven Development Enhancement](#2.3), and [Profile System and Inheritance](#2.4).

**Sources:** [CHANGELOG.md:6-44](), [README.md:1-42](), High-level diagrams (all six diagrams)

---

# Page: Standards Discovery and Management

# Standards Discovery and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

This document explains how Agent OS discovers patterns from existing codebases and manages them as documented standards. It covers the `/discover-standards` and `/index-standards` commands, the standards repository structure, and the `index.yml` catalog system.

For information about how standards are injected into AI contexts, see [Intelligent Standards Injection](#2.2). For information about how standards enhance spec-driven development, see [Spec-Driven Development Enhancement](#2.3).

---

## What Are Standards in Agent OS

Standards are documented patterns, conventions, and decisions from your codebase. They capture tribal knowledge that would otherwise exist only in developers' heads or scattered across code comments. Examples include:

- API response envelope structures
- Error code naming conventions
- Database migration patterns
- File naming rules
- Authentication flows

Each standard is a concise markdown file stored in the `agent-os/standards/` directory. Standards are written to be **scannable by AI agents** without bloating context windows, using minimal words and code examples.

Sources: [commands/agent-os/discover-standards.md:1-10](), [CHANGELOG.md:24-26]()

---

## Standards Repository Structure

Standards are organized in a hierarchical folder structure within the project's `agent-os/standards/` directory.

### Directory Organization

```
agent-os/standards/
├── index.yml                    # Catalog of all standards
├── naming.md                    # Root-level standards (no folder)
├── coding-style.md              # Root-level standards
├── api/                         # API-related standards
│   ├── response-format.md
│   ├── error-handling.md
│   └── authentication.md
├── database/                    # Database standards
│   ├── migrations.md
│   └── queries.md
├── frontend/                    # Frontend standards
│   ├── components.md
│   └── state-management.md
└── testing/                     # Testing standards
    └── test-structure.md
```

### The "root" Folder Convention

Standards files placed directly in `agent-os/standards/` (not in a subfolder) are referenced using the special keyword `root`. This is **not an actual folder**—it's a logical grouping used in the index and injection system.

**Example:** The file `agent-os/standards/naming.md` is referenced as `root/naming` in commands and in `index.yml`.

Sources: [commands/agent-os/index-standards.md:13-23](), [commands/agent-os/inject-standards.md:20-25]()

---

## The Discovery Workflow

### Discovery Process Overview

**Diagram: Standards Discovery Workflow**

```mermaid
flowchart TD
    Start["User runs /discover-standards"] --> CheckArea{Area specified?}
    
    CheckArea -->|No| AnalyzeCodebase["Analyze codebase structure<br/>(folders, file types)"]
    CheckArea -->|Yes| AnalyzeFiles
    
    AnalyzeCodebase --> SuggestAreas["Suggest 3-5 areas via<br/>AskUserQuestion"]
    SuggestAreas --> UserSelectArea["User selects area"]
    UserSelectArea --> AnalyzeFiles
    
    AnalyzeFiles["Read 5-10 representative files<br/>in selected area"]
    AnalyzeFiles --> IdentifyPatterns["Identify patterns:<br/>- Unconventional<br/>- Opinionated<br/>- Tribal<br/>- Consistent"]
    
    IdentifyPatterns --> PresentFindings["Present findings via<br/>AskUserQuestion"]
    PresentFindings --> UserSelect["User selects which<br/>patterns to document"]
    
    UserSelect --> LoopStandard{"For each<br/>selected<br/>pattern"}
    
    LoopStandard --> AskWhy["Ask 1-2 clarifying<br/>questions about 'why'"]
    AskWhy --> WaitResponse["Wait for user response"]
    WaitResponse --> DraftStandard["Draft standard content"]
    DraftStandard --> ConfirmDraft["Confirm draft via<br/>AskUserQuestion"]
    ConfirmDraft --> Decision{Approved?}
    
    Decision -->|Yes| CreateFile["Create/update .md file<br/>in agent-os/standards/"]
    Decision -->|Edit| DraftStandard
    Decision -->|Skip| NextPattern
    
    CreateFile --> NextPattern{More<br/>patterns?}
    NextPattern -->|Yes| LoopStandard
    NextPattern -->|No| UpdateIndex
    
    UpdateIndex["Update index.yml<br/>(ask for descriptions)"]
    UpdateIndex --> OfferContinue["Offer to continue with<br/>another area"]
    OfferContinue --> Done{Continue?}
    
    Done -->|Yes| CheckArea
    Done -->|No| End["Complete"]
    
    style Start fill:#e1f5ff
    style End fill:#e1f5ff
    style AskWhy fill:#fff4e1
    style ConfirmDraft fill:#fff4e1
    style CreateFile fill:#e8f5e9
```

Sources: [commands/agent-os/discover-standards.md:12-161]()

### Step-by-Step Process

#### Step 1: Determine Focus Area

The command first identifies which part of the codebase to analyze. If the user didn't specify an area, it:

1. Analyzes the codebase structure (folders, file types, patterns)
2. Identifies 3-5 major areas (e.g., "API Routes", "Database", "React Components", "Authentication")
3. Uses the `AskUserQuestion` tool to present options

Sources: [commands/agent-os/discover-standards.md:13-37]()

#### Step 2: Analyze & Present Findings

Once an area is selected:

1. Reads 5-10 representative files in that area
2. Looks for patterns that are:
   - **Unusual or unconventional** — Not standard framework/library patterns
   - **Opinionated** — Specific choices that could have gone differently
   - **Tribal** — Things a new developer wouldn't know without being told
   - **Consistent** — Patterns repeated across multiple files
3. Presents findings via `AskUserQuestion` for user selection

Sources: [commands/agent-os/discover-standards.md:39-68]()

#### Step 3: Ask Why, Then Draft Each Standard

**Critical workflow rule:** For each selected standard, the command completes a full loop before moving to the next:

1. Ask 1-2 clarifying questions about the "why" behind the pattern
2. Wait for user response
3. Draft the standard incorporating their answer
4. Confirm with user before creating the file
5. Create the file if approved

**Important:** Questions are NOT batched upfront. Each standard is processed individually through the complete loop.

Example questions:
- "What problem does this pattern solve? Why not use the default/common approach?"
- "Are there exceptions where this pattern shouldn't be used?"
- "What's the most common mistake a developer or agent makes with this?"

Sources: [commands/agent-os/discover-standards.md:70-87](), [commands/agent-os/discover-standards.md:198-261]()

#### Step 4: Create the Standard File

For each approved standard:

1. Determines the appropriate folder (creates if needed): `api/`, `database/`, `javascript/`, `css/`, `backend/`, `testing/`, `global/`
2. Checks if a related standard file already exists — appends if so
3. Drafts the content and confirms via `AskUserQuestion`
4. Creates or updates the file in `agent-os/standards/[folder]/`

Sources: [commands/agent-os/discover-standards.md:89-122]()

#### Step 5: Update the Index

After all standards are created, the command updates `agent-os/standards/index.yml`:

1. Scans `agent-os/standards/` for all `.md` files
2. For each new file without an index entry, asks for description via `AskUserQuestion`
3. Updates the YAML structure, alphabetized by folder then filename

Sources: [commands/agent-os/discover-standards.md:124-148]()

#### Step 6: Offer to Continue

The command asks if the user wants to discover standards in another area or complete the process.

Sources: [commands/agent-os/discover-standards.md:150-159]()

---

## Writing Concise Standards

Standards are injected into AI context windows during development. Every word costs tokens. The `/discover-standards` command enforces these writing rules:

| Rule | Description | Example |
|------|-------------|---------|
| **Lead with the rule** | State what to do first, explain why second | ✓ "Use error codes: `AUTH_001`..." <br> ✗ "When an error occurs, we have established..." |
| **Use code examples** | Show, don't tell | Include JSON/code snippets |
| **Skip the obvious** | Don't document what code already makes clear | Omit framework defaults |
| **One standard per concept** | Don't combine unrelated patterns | Separate "error format" from "logging" |
| **Bullet points over paragraphs** | Scannable beats readable | Use `-` lists instead of prose |

**Good example:**
```markdown
# Error Responses

Use error codes: `AUTH_001`, `DB_001`, `VAL_001`

\`\`\`json
{ "success": false, "error": { "code": "AUTH_001", "message": "..." } }
\`\`\`

- Always include both code and message
- Log full error server-side, return safe message to client
```

**Bad example:**
```markdown
# Error Handling Guidelines

When an error occurs in our application, we have established a consistent 
pattern for how errors should be formatted and returned to the client. 
This helps maintain consistency across our API and makes it easier for 
frontend developers to handle errors appropriately...
[continues for 3 more paragraphs]
```

Sources: [commands/agent-os/discover-standards.md:166-197]()

---

## The Index Catalog System

### Index Structure

The `index.yml` file catalogs all standards with brief descriptions. This enables the `/inject-standards` command to suggest relevant standards without reading all files.

**Diagram: Index.yml Structure**

```mermaid
graph TD
    IndexFile["index.yml"] --> RootFolder["root:<br/>(files in standards/ root)"]
    IndexFile --> APIFolder["api:<br/>(files in standards/api/)"]
    IndexFile --> DBFolder["database:<br/>(files in standards/database/)"]
    IndexFile --> OtherFolders["[other folders...]"]
    
    RootFolder --> RootFile1["naming:<br/>description: 'File naming, variable naming conventions'"]
    RootFolder --> RootFile2["coding-style:<br/>description: 'General coding style, formatting rules'"]
    
    APIFolder --> APIFile1["response-format:<br/>description: 'API response envelope structure'"]
    APIFolder --> APIFile2["error-handling:<br/>description: 'Error codes, exception handling'"]
    
    DBFolder --> DBFile1["migrations:<br/>description: 'Migration file structure, naming'"]
    
    style IndexFile fill:#e1f5ff
    style RootFolder fill:#fff4e1
    style APIFolder fill:#fff4e1
    style DBFolder fill:#fff4e1
```

### Example Index File

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
```

Sources: [commands/agent-os/index-standards.md:66-97]()

### Index Organization Rules

1. **Alphabetize folders** — `api` before `database`
2. **Alphabetize files within folders** — `error-handling` before `response-format`
3. **File names without extension** — `response-format`, not `response-format.md`
4. **One-line descriptions only** — Brief, scannable summaries

Sources: [commands/agent-os/index-standards.md:74-79]()

---

## The Indexing Command

### Purpose

The `/index-standards` command rebuilds and maintains `index.yml`. It's called automatically by `/discover-standards` but can also be run manually.

### When to Run

- After manually creating or deleting standards files
- If `/inject-standards` suggestions seem out of sync
- To clean up a messy or outdated index

**Note:** You typically don't need to run this after `/discover-standards` since it runs automatically as the final step.

Sources: [commands/agent-os/index-standards.md:116-121]()

### Indexing Process

**Diagram: Index-Standards Workflow**

```mermaid
flowchart TD
    Start["User runs /index-standards"] --> Scan["Scan agent-os/standards/<br/>for all .md files"]
    
    Scan --> BuildList["Build list organized by folder:<br/>- root/* (files in root)<br/>- api/*<br/>- database/*<br/>- etc."]
    
    BuildList --> LoadExisting["Load existing index.yml<br/>(if exists)"]
    
    LoadExisting --> Compare["Compare file scan<br/>with existing index"]
    
    Compare --> Categorize["Categorize:<br/>- New files (no index entry)<br/>- Deleted (index but no file)<br/>- Existing (already indexed)"]
    
    Categorize --> HandleNew{New files?}
    
    HandleNew -->|Yes| LoopNew["For each new file"]
    HandleNew -->|No| HandleDeleted
    
    LoopNew --> ReadFile["Read file to understand content"]
    ReadFile --> ProposeDesc["Propose description via<br/>AskUserQuestion"]
    ProposeDesc --> UserConfirm["User accepts or<br/>provides better description"]
    UserConfirm --> NextNew{More new files?}
    NextNew -->|Yes| LoopNew
    NextNew -->|No| HandleDeleted
    
    HandleDeleted{Deleted files?}
    HandleDeleted -->|Yes| RemoveStale["Remove stale entries<br/>(no confirmation needed)"]
    HandleDeleted -->|No| WriteIndex
    RemoveStale --> WriteIndex
    
    WriteIndex["Write updated index.yml:<br/>- Alphabetize folders<br/>- Alphabetize files<br/>- One-line descriptions"]
    
    WriteIndex --> Report["Report results:<br/>- New entries added<br/>- Stale entries removed<br/>- Unchanged entries<br/>- Total indexed"]
    
    Report --> End["Complete"]
    
    style Start fill:#e1f5ff
    style End fill:#e1f5ff
    style ProposeDesc fill:#fff4e1
    style WriteIndex fill:#e8f5e9
```

Sources: [commands/agent-os/index-standards.md:9-112]()

### Handling Changes

The command identifies three types of changes:

1. **New files** — Standards files without index entries
   - Reads the file to understand content
   - Proposes a description via `AskUserQuestion`
   - Waits for user acceptance or correction
   
2. **Deleted files** — Index entries for files that no longer exist
   - Lists them for the user
   - Removes them automatically (no confirmation needed)
   - Reports: "Removed 2 stale index entries: api/old-pattern.md, testing/deprecated.md"
   
3. **Existing files** — Already indexed, keeps as-is

Sources: [commands/agent-os/index-standards.md:28-62]()

---

## Standards File Lifecycle

**Diagram: Complete Standards Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Discovered: /discover-standards command
    
    Discovered --> Drafted: User Q&A about "why"
    Drafted --> Confirmed: User approves draft
    Confirmed --> Created: File written to<br/>agent-os/standards/folder/
    
    Created --> Indexed: /index-standards adds entry<br/>to index.yml
    
    Indexed --> InUse: Available for /inject-standards
    
    InUse --> Updated: Manual edit or<br/>/discover-standards update
    Updated --> ReIndexed: /index-standards updates<br/>description if needed
    ReIndexed --> InUse
    
    InUse --> Deleted: File manually removed
    Deleted --> Cleaned: /index-standards removes<br/>stale entry
    Cleaned --> [*]
    
    note right of Discovered
        Command analyzes codebase,
        identifies patterns
    end note
    
    note right of Indexed
        Description cataloged for
        quick matching by injection
    end note
    
    note right of InUse
        Standards injected into
        conversations, plans, skills
    end note
```

Sources: [commands/agent-os/discover-standards.md:12-161](), [commands/agent-os/index-standards.md:9-112]()

---

## Interactive User Guidance

Both discovery and indexing commands use the `AskUserQuestion` tool extensively to provide interactive guidance. This ensures:

1. **User validation** — Patterns and descriptions are confirmed before creation
2. **Tribal knowledge capture** — "Why" questions extract reasoning behind patterns
3. **Minimal cognitive load** — Commands offer suggestions rather than requiring user ideation

Examples of `AskUserQuestion` usage:

- Suggesting focus areas: "Which area should we focus on for discovering standards?"
- Presenting findings: "I analyzed [area] and found these potential standards worth documenting..."
- Clarifying intent: "What problem does this pattern solve? Why not use the default approach?"
- Confirming drafts: "Create this file? (yes / edit: [your changes] / skip)"
- Proposing descriptions: "Suggested description: 'API response envelope structure' — Accept? (yes / or type a better one)"

Sources: [commands/agent-os/discover-standards.md:6-10](), [commands/agent-os/discover-standards.md:23-36](), [commands/agent-os/discover-standards.md:50-66](), [commands/agent-os/discover-standards.md:74-85](), [commands/agent-os/discover-standards.md:98-118](), [commands/agent-os/index-standards.md:42-53]()

---

## Integration with Other Commands

The standards discovery and management system integrates with other Agent OS commands:

| Command | Integration Point | Description |
|---------|------------------|-------------|
| `/inject-standards` | Reads `index.yml` | Uses catalog to suggest relevant standards based on context |
| `/shape-spec` | Calls `/inject-standards` internally | Surfaces relevant standards during spec shaping (Step 5) |
| `/plan-product` | Optional reference | May reference `global/tech-stack.md` if it exists |

For details on how standards are injected into various contexts, see [Intelligent Standards Injection](#2.2).

Sources: [commands/agent-os/inject-standards.md:59-91](), [commands/agent-os/shape-spec.md:92-109](), [commands/agent-os/plan-product.md:89-122]()

---

## Key Files and Directories

| Path | Type | Purpose |
|------|------|---------|
| `agent-os/standards/` | Directory | Root directory for all standards files |
| `agent-os/standards/index.yml` | YAML | Catalog of all standards with descriptions |
| `agent-os/standards/api/` | Directory | Example folder for API-related standards |
| `agent-os/standards/database/` | Directory | Example folder for database standards |
| `agent-os/standards/naming.md` | Markdown | Example root-level standard (referenced as `root/naming`) |
| `commands/agent-os/discover-standards.md` | Command | Discovery command implementation |
| `commands/agent-os/index-standards.md` | Command | Indexing command implementation |

Sources: [commands/agent-os/discover-standards.md:162-164](), [commands/agent-os/index-standards.md:124]()

---

# Page: Intelligent Standards Injection

# Intelligent Standards Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

This document describes the intelligent standards injection system, which forms the core of Agent OS v3.0's capability to deliver relevant coding standards into AI contexts. The system analyzes the current work context, matches it against cataloged standards, and injects them in the appropriate format for the situation—whether that's a conversation, Claude Skill, or Plan Mode session.

For information about discovering and creating standards, see [Standards Discovery and Management](#2.1). For details on how standards are cataloged, see [Indexing Standards](#4.2). For practical usage of the injection command, see [Injecting Standards](#4.3).

---

## Overview

The injection system operates through the `/inject-standards` command, which queries `agent-os/standards/index.yml` to identify relevant standards without reading every file. The system supports two operational modes and automatically adapts its output format based on the detected scenario.

**System Architecture**

```mermaid
graph TD
    User["User invokes /inject-standards"]
    Command["inject-standards.md command"]
    IndexFile["agent-os/standards/index.yml"]
    StandardFiles["agent-os/standards/**/*.md"]
    
    User -->|"runs"| Command
    Command -->|"Step 1: Detect scenario"| ScenarioDetect["Scenario Detection Logic"]
    Command -->|"Step 2: Read"| IndexFile
    Command -->|"Step 3: Analyze"| Context["Current Work Context"]
    
    ScenarioDetect -->|"conversation"| ConvFormat["Conversation Format"]
    ScenarioDetect -->|"skill"| SkillFormat["Skill Format"]
    ScenarioDetect -->|"plan"| PlanFormat["Plan Format"]
    
    IndexFile -->|"descriptions"| Matcher["Context Matcher"]
    Context -->|"keywords, tech, goals"| Matcher
    Matcher -->|"Step 4: Suggest"| Suggestions["Standard Suggestions"]
    
    Suggestions -->|"user confirms"| Command
    Command -->|"Step 5: Read files"| StandardFiles
    StandardFiles -->|"formatted output"| ConvFormat
    StandardFiles -->|"formatted output"| SkillFormat
    StandardFiles -->|"formatted output"| PlanFormat
```

Sources: [commands/agent-os/inject-standards.md:1-292](), [CHANGELOG.md:6-43]()

---

## The Index System

### Index Structure

The `agent-os/standards/index.yml` file serves as a lightweight catalog that enables fast matching without reading all standard files. Each entry contains a folder name, file name, and brief description optimized for context matching.

**Index File Format**

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
```

**Key characteristics:**

| Aspect | Implementation |
|--------|---------------|
| Folder organization | Alphabetized, `root` keyword for files in standards/ root |
| File names | Without `.md` extension |
| Descriptions | One short sentence per standard |
| Purpose | Enable matching without reading file contents |
| Update mechanism | Rebuilt by `/index-standards` command |

The `root` keyword represents standards files located directly in `agent-os/standards/` rather than in subfolders. This is a reserved keyword and should not be used as an actual folder name.

Sources: [commands/agent-os/index-standards.md:1-125](), [commands/agent-os/inject-standards.md:59-67]()

### Detection Rules

The index descriptions function as detection rules. The context matcher compares these descriptions against:

- Technology keywords mentioned in conversation
- Type of work being performed (API, database, UI, etc.)
- Current goals or tasks
- File paths being edited
- Error messages or debugging context

The matching algorithm prioritizes brevity—typically suggesting 2-5 relevant standards rather than overwhelming with comprehensive lists.

Sources: [commands/agent-os/inject-standards.md:70-91]()

---

## Operational Modes

### Auto-Suggest Mode

**Command Invocation**
```bash
/inject-standards
```

Auto-suggest mode performs intelligent context analysis and presents suggestions to the user. The process flow:

```mermaid
graph TB
    Invoke["User runs /inject-standards"]
    ReadIndex["Read index.yml"]
    AnalyzeContext["Analyze current conversation<br/>Extract: tech, task type, goals"]
    Match["Match descriptions<br/>against context"]
    Suggest["Present 2-5 suggestions<br/>via AskUserQuestion"]
    UserResponse["User confirms/adjusts"]
    Inject["Inject selected standards"]
    
    Invoke --> ReadIndex
    ReadIndex --> AnalyzeContext
    AnalyzeContext --> Match
    Match --> Suggest
    Suggest --> UserResponse
    UserResponse --> Inject
```

**Example suggestion output:**

```
Based on your task, these standards may be relevant:

1. **api/response-format** — API response envelope structure, status codes
2. **api/error-handling** — Error codes, exception handling, error responses
3. **global/naming** — File naming, variable naming conventions

Inject these standards? (yes / just 1 and 3 / add: database/migrations / none)
```

The user can accept all, select specific standards by number, add additional standards, or decline injection entirely.

Sources: [commands/agent-os/inject-standards.md:9-13](), [commands/agent-os/inject-standards.md:59-91]()

### Explicit Mode

**Command Invocation Patterns**

| Pattern | Effect |
|---------|--------|
| `/inject-standards api` | All standards in `agent-os/standards/api/` |
| `/inject-standards api/response-format` | Single file: `agent-os/standards/api/response-format.md` |
| `/inject-standards api/response-format api/auth` | Multiple files |
| `/inject-standards root` | All `.md` files in `agent-os/standards/` root |
| `/inject-standards root/naming` | Single file: `agent-os/standards/naming.md` |

Explicit mode skips the suggestion phase but still performs scenario detection to format output appropriately. The system validates that specified files exist and provides suggestions if a path is invalid.

```mermaid
graph LR
    Invoke["User runs /inject-standards api"]
    ParseArgs["Parse arguments:<br/>api = folder"]
    Validate["Check folder/files exist"]
    ValidFail["Show available options"]
    DetectScenario["Detect scenario"]
    InjectFiles["Read and inject files"]
    
    Invoke --> ParseArgs
    ParseArgs --> Validate
    Validate -->|"not found"| ValidFail
    Validate -->|"exists"| DetectScenario
    DetectScenario --> InjectFiles
```

**Validation example:**

```
Standard not found: api/nonexistent

Available standards in api/:
- response-format
- error-handling
- authentication

Did you mean one of these?
```

Sources: [commands/agent-os/inject-standards.md:15-23](), [commands/agent-os/inject-standards.md:244-279]()

---

## Scenario Detection and Context-Aware Formatting

### Three Injection Scenarios

The injection system adapts its output format based on the detected usage scenario. Proper scenario detection ensures standards are formatted appropriately for their destination.

```mermaid
graph TD
    Start["inject-standards command starts"]
    CheckPlanMode{"Currently in<br/>plan mode?"}
    CheckConv{"Conversation mentions<br/>skill/plan/spec?"}
    AskUser["AskUserQuestion:<br/>Which scenario? 1/2/3"]
    
    Conversation["Scenario: Conversation"]
    Skill["Scenario: Creating a Skill"]
    Plan["Scenario: Shaping/Planning"]
    
    Start --> CheckPlanMode
    CheckPlanMode -->|"yes"| Plan
    CheckPlanMode -->|"no"| CheckConv
    CheckConv -->|"mentions spec/plan/shape"| Plan
    CheckConv -->|"mentions skill/.claude/skills"| Skill
    CheckConv -->|"unclear"| AskUser
    
    AskUser -->|"1"| Conversation
    AskUser -->|"2"| Skill
    AskUser -->|"3"| Plan
```

**Detection Logic Summary**

| Condition | Detected Scenario |
|-----------|-------------------|
| Currently in plan mode | Shaping/Planning |
| Conversation mentions "spec", "plan", "shape" | Shaping/Planning |
| Conversation mentions "skill", ".claude/skills/", "reusable procedure" | Creating a Skill |
| Ambiguous context | Prompt user to clarify |

The system never assumes "Conversation" by default—it explicitly asks when unclear.

Sources: [commands/agent-os/inject-standards.md:29-57]()

### Conversation Format

When injecting for regular conversation (implementation work, debugging, answering questions), the system reads the full content of each standard file and includes it directly in the chat context.

**Output Format**

```
I've read the following standards as they are relevant to what we're working on:

--- Standard: api/response-format ---

[full content of agent-os/standards/api/response-format.md]

--- End Standard ---

--- Standard: api/error-handling ---

[full content of agent-os/standards/api/error-handling.md]

--- End Standard ---

**Key points:**
- All API responses use { success, data, error } envelope
- Error codes follow AUTH_xxx, DB_xxx pattern
```

After injecting standards, the system checks if `.claude/skills/` exists and surfaces any related skills (without invoking them):

```
Related Skills you might want to use:
- create-api-endpoint — Scaffolds new API endpoints following these standards
```

Sources: [commands/agent-os/inject-standards.md:98-121](), [commands/agent-os/inject-standards.md:230-240]()

### Skill Format

When building a Claude Skill file (`.claude/skills/*.md`), the system offers two inclusion methods via `AskUserQuestion`:

**Option 1: File References (Recommended)**

```
Be sure to include references to the following standards files in the appropriate location in the file(s) that make up this skill:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
@agent-os/standards/global/naming.md

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
- File naming, variable naming conventions
```

This approach keeps the skill lightweight and ensures it stays synchronized with evolving standards.

**Option 2: Copy Content**

```
Include the following standards content in your skill:

--- Standard: api/response-format ---

[full content of the standard file]

--- End Standard ---

[Additional standards...]

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
```

This approach creates a self-contained skill but won't reflect future updates to the standards.

Sources: [commands/agent-os/inject-standards.md:123-174]()

### Plan Format

When in Plan Mode or building specifications (detected via plan mode flag or conversation context mentioning "spec"/"plan"/"shape"), the system uses the same two-option approach as Skills:

**Option 1: File References**

```
Be sure to include references to the following standards files in the appropriate location in the plan we're building:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
@agent-os/standards/global/naming.md

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
- File naming, variable naming conventions
```

**Option 2: Copy Content**

Full standards content is pasted into the plan for self-contained documentation.

The choice between references and copied content involves the same trade-offs: lightweight synchronization vs. self-contained documentation.

Sources: [commands/agent-os/inject-standards.md:177-227]()

---

## Integration with Other Commands

### shape-spec Integration

The `/shape-spec` command integrates standards injection as part of its workflow. During Step 5 of the shaping process, it reads `index.yml` and suggests relevant standards based on the feature being built.

**Integration Flow**

```mermaid
graph TD
    ShapeSpec["shape-spec command"]
    Step1["Step 1: Clarify scope"]
    Step2["Step 2: Gather visuals"]
    Step3["Step 3: Reference implementations"]
    Step4["Step 4: Product context"]
    Step5["Step 5: Surface relevant standards"]
    InjectCmd["Call inject-standards logic"]
    Step6["Step 6: Generate spec folder name"]
    Step7["Step 7-9: Build plan"]
    
    ShapeSpec --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> InjectCmd
    InjectCmd --> Step6
    Step6 --> Step7
    
    IndexYml["agent-os/standards/index.yml"]
    StandardFiles["Selected standards"]
    SpecFolder["agent-os/specs/YYYY-MM-DD-HHMM-feature/"]
    StandardsMd["standards.md in spec folder"]
    
    Step5 -->|"reads"| IndexYml
    InjectCmd -->|"reads"| StandardFiles
    Step7 -->|"creates"| SpecFolder
    StandardFiles -->|"copied to"| StandardsMd
```

When `/shape-spec` reaches Step 5, it:

1. Reads `agent-os/standards/index.yml`
2. Matches descriptions against the feature scope from Step 1
3. Uses `AskUserQuestion` to confirm which standards apply
4. Reads the confirmed standard files
5. Later (in Task 1 of the plan) saves them to `agent-os/specs/{folder}/standards.md`

Sources: [commands/agent-os/shape-spec.md:93-109](), [commands/agent-os/shape-spec.md:221-242]()

### Standalone Usage

The command can also be invoked directly in any context:

- During implementation work: `/inject-standards` (auto-suggest)
- When creating skills: `/inject-standards api database` (explicit)
- Before starting a complex task: `/inject-standards root/naming api/auth`
- To explore available standards: `/inject-standards api` (load all API standards)

This flexibility enables developers to pull in relevant standards at any point in their workflow, not just during spec shaping.

Sources: [commands/agent-os/inject-standards.md:286-292]()

---

## File System Structure

### Standards Repository Layout

```
agent-os/standards/
├── index.yml                      # Catalog file
├── coding-style.md               # Root-level standard (root/coding-style)
├── naming.md                     # Root-level standard (root/naming)
├── api/
│   ├── response-format.md
│   ├── error-handling.md
│   └── authentication.md
├── database/
│   ├── migrations.md
│   └── queries.md
├── frontend/
│   ├── components.md
│   └── state-management.md
└── testing/
    └── unit-tests.md
```

**Path Resolution Rules**

| Reference | Resolves To |
|-----------|-------------|
| `api` | All `.md` files in `agent-os/standards/api/` |
| `api/response-format` | `agent-os/standards/api/response-format.md` |
| `root` | All `.md` files directly in `agent-os/standards/` |
| `root/naming` | `agent-os/standards/naming.md` |

The `root` keyword is special—it refers to standards files at the repository root level, not in subfolders. This allows standards that apply globally (naming conventions, coding style) to be distinguished from domain-specific standards (api/, database/, etc.).

Sources: [commands/agent-os/index-standards.md:12-23](), [commands/agent-os/inject-standards.md:253-257]()

### Spec Folder Integration

When standards are injected during spec shaping, they're saved to the spec folder:

```
agent-os/specs/2026-01-15-1430-user-auth/
├── plan.md                        # Full plan from Plan Mode
├── shape.md                       # Shaping decisions
├── standards.md                   # Injected standards content
├── references.md                  # Reference implementations
└── visuals/                       # Optional mockups
```

The `standards.md` file contains the full content of all standards that were deemed relevant during shaping. This creates a self-contained record of which standards applied to this feature.

Sources: [commands/agent-os/shape-spec.md:182-193](), [commands/agent-os/shape-spec.md:221-242]()

---

## Command Execution Flow

### Auto-Suggest Execution Path

```mermaid
graph TD
    Invoke["User: /inject-standards"]
    ReadIdx["Read index.yml<br/>(Step 2)"]
    NoIdx["Output: Run /discover-standards<br/>or /index-standards"]
    Analyze["Analyze conversation context<br/>(Step 3)"]
    Match["Match descriptions to context<br/>(Step 4)"]
    Suggest["AskUserQuestion with suggestions<br/>(Step 4)"]
    UserResp["User: 'yes' / 'just 1 and 3' / 'add: X'"]
    DetectScen["Detect scenario<br/>(Step 1, after confirmation)"]
    ReadFiles["Read selected standard files<br/>(Step 5)"]
    Format["Format output for scenario<br/>(Step 5)"]
    Surface["Surface related skills if conversation<br/>(Step 6)"]
    
    Invoke --> ReadIdx
    ReadIdx -->|"exists"| Analyze
    ReadIdx -->|"missing"| NoIdx
    Analyze --> Match
    Match --> Suggest
    Suggest --> UserResp
    UserResp --> DetectScen
    DetectScen --> ReadFiles
    ReadFiles --> Format
    Format --> Surface
```

**Error Handling**

| Condition | System Response |
|-----------|-----------------|
| No `index.yml` exists | Prompt to run `/discover-standards` or `/index-standards` |
| Index is empty | Same as above |
| No matching standards | Inform user, offer to show all available standards |
| User declines injection | Exit gracefully |

Sources: [commands/agent-os/inject-standards.md:59-121]()

### Explicit Mode Execution Path

```mermaid
graph TD
    Invoke["User: /inject-standards api/response-format"]
    ParseArgs["Parse arguments<br/>(Step 2)"]
    Validate["Validate paths exist<br/>(Step 3)"]
    ShowOpts["Show available options"]
    DetectScen["Detect scenario<br/>(Step 1)"]
    ReadFiles["Read specified files<br/>(Step 4)"]
    Format["Format for scenario<br/>(Step 4)"]
    
    Invoke --> ParseArgs
    ParseArgs --> Validate
    Validate -->|"invalid path"| ShowOpts
    Validate -->|"valid"| DetectScen
    DetectScen --> ReadFiles
    ReadFiles --> Format
```

**Argument Parsing Logic**

1. Split arguments by whitespace
2. For each argument:
   - Check if it's a folder name (exists in `agent-os/standards/`)
   - If folder: expand to all `.md` files within
   - If folder/file: resolve to specific `.md` file
   - If `root`: special case for root-level standards
   - If `root/file`: resolve to specific root-level file
3. Validate all resolved paths exist
4. If any path invalid, show available options for that folder

Sources: [commands/agent-os/inject-standards.md:244-279]()

---

## Implementation Details

### Key Code Entities

**Commands**

| File | Purpose |
|------|---------|
| `commands/agent-os/inject-standards.md` | Main injection command implementation |
| `commands/agent-os/index-standards.md` | Index catalog management |
| `commands/agent-os/discover-standards.md` | Standard creation (updates index) |
| `commands/agent-os/shape-spec.md` | Calls injection during spec shaping |

**Data Files**

| File | Purpose |
|------|---------|
| `agent-os/standards/index.yml` | Standards catalog with descriptions |
| `agent-os/standards/**/*.md` | Standard content files |
| `agent-os/specs/{folder}/standards.md` | Injected standards in spec folder |
| `.claude/skills/*.md` | Skills that may reference standards |

Sources: [commands/agent-os/inject-standards.md:1-292](), [commands/agent-os/index-standards.md:1-125](), [commands/agent-os/shape-spec.md:1-268]()

### Context Matching Algorithm

The context matcher operates on keyword extraction and semantic similarity:

1. **Extract context keywords** from:
   - Last 5-10 conversation messages
   - Files currently open/mentioned
   - Error messages in recent output
   - Technology names mentioned

2. **Extract standard keywords** from:
   - Index descriptions
   - Folder names (api → API, database → database/DB)

3. **Score matches**:
   - Direct keyword match: high score
   - Technology family match (e.g., "postgres" matches "database"): medium score
   - Contextual relevance (working on auth + auth standard exists): high score

4. **Rank and filter**:
   - Take top 2-5 matches
   - Exclude standards with very low scores
   - Present to user for confirmation

This algorithm prioritizes recall (suggesting relevant standards) over precision (filtering out irrelevant ones), relying on user confirmation to refine the selection.

Sources: [commands/agent-os/inject-standards.md:70-91]()

### AskUserQuestion Integration

The command uses `AskUserQuestion` tool at multiple decision points:

**Decision Point 1: Scenario Confirmation**
```
[commands/agent-os/inject-standards.md:46-56]
```

When scenario is unclear, presents three options and waits for user selection.

**Decision Point 2: Standard Suggestions**
```
[commands/agent-os/inject-standards.md:79-89]
```

Presents matched standards with ability to accept all, select specific ones, add additional standards, or decline.

**Decision Point 3: Inclusion Method (Skills/Plans)**
```
[commands/agent-os/inject-standards.md:127-135, 179-187]
```

For Skills and Plans, asks whether to use file references or copy full content.

This interactive approach ensures the system doesn't make incorrect assumptions about user intent or context.

Sources: [commands/agent-os/inject-standards.md:46-227]()

---

## Integration with Standards Discovery

The injection system forms the "read" side of the standards lifecycle, complementing the "write" side handled by `/discover-standards`.

**Standards Lifecycle**

```mermaid
graph LR
    Codebase["Existing Codebase<br/>Patterns & Conventions"]
    Discover["discover-standards<br/>Extract patterns"]
    Standards["agent-os/standards/**/*.md<br/>Standard files"]
    Index["index-standards<br/>Rebuild catalog"]
    IndexFile["agent-os/standards/index.yml"]
    Inject["inject-standards<br/>Query & inject"]
    Context["AI Conversation<br/>Claude Skill<br/>Plan Mode"]
    
    Codebase -->|"analyze"| Discover
    Discover -->|"creates"| Standards
    Standards -->|"scan"| Index
    Index -->|"generates"| IndexFile
    IndexFile -->|"queries"| Inject
    Standards -->|"reads"| Inject
    Inject -->|"delivers to"| Context
```

When `/discover-standards` creates new standard files, it automatically invokes the index rebuild logic (Step 5-6 of its workflow), ensuring the index stays synchronized. This means:

1. Developer runs `/discover-standards api`
2. New standards created: `api/response-format.md`, `api/error-codes.md`
3. Index automatically updated with new entries
4. Immediately available for `/inject-standards` queries

The system maintains consistency between the standards repository and its index without manual intervention.

Sources: [commands/agent-os/discover-standards.md:124-161](), [commands/agent-os/index-standards.md:1-125]()

---

## Performance Considerations

### Token Efficiency

The index.yml catalog is specifically designed to minimize token usage:

- **Small footprint**: Typically 50-200 lines, ~2-5KB
- **Fast scanning**: Loaded once per injection, not per standard
- **Efficient descriptions**: One sentence per standard
- **Selective reading**: Only reads standard files after user confirms selection

Without the index, the system would need to read all standard files to suggest relevant ones, consuming 10-50x more tokens.

### Context Window Management

The injection system respects context window constraints:

**In Conversation Scenario**: Standards are read directly into context, consuming tokens but enabling immediate use.

**In Skill/Plan Scenarios**: 
- File references (Option 1) consume minimal tokens (~1 line per standard)
- Copied content (Option 2) consumes full standard tokens but creates self-contained documentation

The system recommends file references by presenting it as Option 1, balancing token efficiency with practical usability.

Sources: [commands/agent-os/inject-standards.md:127-227](), [commands/agent-os/discover-standards.md:166-197]()

---

## Best Practices

### When to Use Auto-Suggest vs Explicit Mode

**Use Auto-Suggest When:**
- Starting new work and unsure which standards apply
- Exploring an unfamiliar area of the codebase
- Want the system to help identify relevant patterns

**Use Explicit Mode When:**
- You know exactly which standards are needed
- Building a skill or plan with specific requirements
- Quickly referencing a known standard

### Optimal Injection Timing

**Early Injection (Recommended):**
- Run `/inject-standards` before starting implementation
- Include standards in the initial context
- Standards guide decisions from the start

**Just-in-Time Injection:**
- Run when encountering a pattern-related question
- Add standards mid-task when context shifts
- Useful for debugging or refactoring work

**Spec-Time Injection (Best Practice):**
- Let `/shape-spec` handle injection automatically
- Standards become part of the feature's permanent documentation
- Ensures consistency across implementation tasks

### Maintaining Index Quality

**Keep Descriptions Concise:**
- One sentence maximum
- Focus on keywords that will match context
- Example: "API response envelope structure, status codes" not "Guidelines for structuring API responses to ensure consistency"

**Update Index When:**
- After creating multiple new standards
- When suggestions seem out-of-sync
- After reorganizing standard files

The `/index-standards` command handles updates, but understanding when to run it improves system effectiveness.

Sources: [commands/agent-os/inject-standards.md:283-292](), [commands/agent-os/index-standards.md:117-121]()

---

# Page: Spec-Driven Development Enhancement

# Spec-Driven Development Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

This document explains how Agent OS v3.0 enhances spec-driven development by integrating with modern AI tools like Claude Code's Plan Mode. Agent OS does not replace these tools—it augments them by providing product context, relevant standards, and structured spec management.

For information about discovering and managing standards themselves, see [Standards Discovery and Management](#2.1). For details on injecting standards into other contexts, see [Intelligent Standards Injection](#2.2). For practical workflow guidance, see [Shaping Specifications](#5.2).

---

## The Enhancement Philosophy

Agent OS v3.0 recognizes that modern AI tools like Claude Code Plan Mode, Cursor, and frontier models excel at breaking down work, writing specifications, and managing implementation. Rather than compete with these capabilities, Agent OS focuses on what the tools cannot do on their own:

| What AI Tools Handle Well | What Agent OS Adds |
|---------------------------|-------------------|
| Generating task breakdowns | Product mission and roadmap awareness |
| Writing clear specifications | Project-specific standards and patterns |
| Planning implementation steps | Reference to similar code in the codebase |
| Managing todo lists | Structured spec persistence and discoverability |

This division of labor means you use Plan Mode (or similar tools) for what they do best, while Agent OS provides the context and structure they need to work within your project's conventions.

Sources: [CHANGELOG.md:6-44](), [commands/agent-os/shape-spec.md:1-10]()

---

## How Enhancement Works

**Enhancement Diagram: Agent OS + Plan Mode Integration**

```mermaid
graph TB
    subgraph "User Context"
        UserIdea["User describes feature"]
    end
    
    subgraph "Agent OS Preparation"
        ShapeCmd["/shape-spec command"]
        GatherProduct["Read product/<br/>mission, roadmap, tech-stack"]
        GatherStandards["Query index.yml<br/>Read relevant standards"]
        GatherRefs["Analyze reference<br/>implementations"]
        GatherVisuals["Collect mockups,<br/>screenshots"]
    end
    
    subgraph "Plan Mode Session"
        PlanMode["Claude Code Plan Mode<br/>(or equivalent tool)"]
        StructuredPlan["Task breakdown<br/>Implementation plan"]
    end
    
    subgraph "Agent OS Output"
        SpecFolder["agent-os/specs/<br/>YYYY-MM-DD-HHMM-slug/"]
        PlanFile["plan.md"]
        ShapeFile["shape.md"]
        StandardsFile["standards.md"]
        RefsFile["references.md"]
    end
    
    UserIdea --> ShapeCmd
    ShapeCmd --> GatherProduct
    ShapeCmd --> GatherStandards
    ShapeCmd --> GatherRefs
    ShapeCmd --> GatherVisuals
    
    GatherProduct --> PlanMode
    GatherStandards --> PlanMode
    GatherRefs --> PlanMode
    GatherVisuals --> PlanMode
    
    PlanMode --> StructuredPlan
    StructuredPlan --> SpecFolder
    SpecFolder --> PlanFile
    SpecFolder --> ShapeFile
    SpecFolder --> StandardsFile
    SpecFolder --> RefsFile
```

The enhancement process follows this sequence:

1. **Context Gathering**: `/shape-spec` collects product documentation, relevant standards, and reference implementations
2. **Enriched Planning**: Plan Mode receives this context and generates a structured task breakdown
3. **Persistent Storage**: The plan and all context are saved to a dated spec folder

This approach ensures that AI-generated plans are informed by your project's conventions and goals, not just the immediate task description.

Sources: [commands/agent-os/shape-spec.md:25-167]()

---

## The `/shape-spec` Command

The `/shape-spec` command orchestrates the enhancement process. It must be run while in Plan Mode to work correctly.

**Prerequisite Check**

The command first verifies it's running in Plan Mode:

```
Prerequisites: This command must be run in plan mode.
Before proceeding, check if you are currently in plan mode.
If NOT in plan mode, stop immediately and tell the user...
```

This enforcement ensures the command integrates with the planning tool rather than attempting to replace it.

Sources: [commands/agent-os/shape-spec.md:12-23]()

**Process Steps**

| Step | Purpose | Output |
|------|---------|--------|
| 1. Clarify Scope | Understand what's being built | Feature description, constraints |
| 2. Gather Visuals | Collect mockups, wireframes, examples | Visual assets for reference |
| 3. Identify References | Find similar code in the codebase | File paths to study |
| 4. Check Product Context | Read mission, roadmap, tech stack | Product alignment |
| 5. Surface Standards | Query index.yml for relevant patterns | Standards files |
| 6. Generate Folder Name | Create timestamped identifier | YYYY-MM-DD-HHMM-feature-slug |
| 7. Structure Plan | Build task list with Task 1 always being "Save spec documentation" | Plan outline |
| 8. Complete Plan | Fill in implementation tasks | Full plan |

**Task 1 Enforcement**

Every plan generated through `/shape-spec` begins with the same first task:

```markdown
## Task 1: Save Spec Documentation

Create `agent-os/specs/{folder-name}/` with:
- plan.md — This full plan
- shape.md — Shaping notes (scope, decisions, context)
- standards.md — Relevant standards that apply
- references.md — Pointers to reference implementations
- visuals/ — Any mockups or screenshots provided
```

This ensures all context is persisted before implementation begins, making specs discoverable and reviewable later.

Sources: [commands/agent-os/shape-spec.md:126-157]()

---

## Product Context Integration

**Product Documentation Flow**

```mermaid
graph LR
    subgraph "Product Documentation"
        Mission["agent-os/product/<br/>mission.md"]
        Roadmap["agent-os/product/<br/>roadmap.md"]
        TechStack["agent-os/product/<br/>tech-stack.md"]
    end
    
    subgraph "/shape-spec Process"
        CheckProduct["Check if product/<br/>exists"]
        ReadDocs["Read key files"]
        AskAlignment["AskUserQuestion:<br/>alignment check"]
    end
    
    subgraph "Spec Output"
        ShapeMD["shape.md<br/>Context section"]
    end
    
    Mission --> CheckProduct
    Roadmap --> CheckProduct
    TechStack --> CheckProduct
    
    CheckProduct --> ReadDocs
    ReadDocs --> AskAlignment
    AskAlignment --> ShapeMD
```

The `/shape-spec` command reads product documentation created by `/plan-product`:

1. **Mission**: What problem the product solves, target users, unique solution
2. **Roadmap**: MVP features and post-launch plans
3. **Tech Stack**: Technologies, frameworks, hosting choices

When product docs exist, `/shape-spec` asks the user to confirm alignment:

```
I found product context in agent-os/product/. Should this feature 
align with any specific product goals or constraints?

Key points from your product docs:
- [summarize relevant points]

(Confirm alignment or note any adjustments)
```

This prevents features from drifting away from the product vision and ensures consistency across the codebase.

Sources: [commands/agent-os/shape-spec.md:75-90](), [commands/agent-os/plan-product.md:1-205]()

---

## Standards Integration

**Standards Injection During Shaping**

```mermaid
graph TB
    subgraph "Standards Repository"
        IndexYML["agent-os/standards/<br/>index.yml"]
        StdFiles["standards/<br/>*.md files"]
    end
    
    subgraph "Injection Logic"
        QueryIndex["Query index.yml<br/>based on feature type"]
        MatchStandards["Match descriptions<br/>to context"]
        ConfirmUser["AskUserQuestion:<br/>confirm selection"]
    end
    
    subgraph "Plan Mode Context"
        ReadStandards["Read selected<br/>standards files"]
        IncludeInPlan["Standards inform<br/>task breakdown"]
    end
    
    subgraph "Spec Output"
        StandardsMD["standards.md<br/>Full standard content"]
    end
    
    IndexYML --> QueryIndex
    QueryIndex --> MatchStandards
    MatchStandards --> ConfirmUser
    ConfirmUser --> StdFiles
    StdFiles --> ReadStandards
    ReadStandards --> IncludeInPlan
    StdFiles --> StandardsMD
```

During Step 5 of `/shape-spec`, the command queries `agent-os/standards/index.yml` to identify relevant standards:

**Example Interaction:**

```
Based on what we're building, these standards may apply:

1. api/response-format — API response envelope structure
2. api/error-handling — Error codes and exception handling
3. database/migrations — Migration patterns

Should I include these in the spec? (yes / adjust: remove 3, add frontend/forms)
```

The user confirms which standards apply, and `/shape-spec` reads those files. This content:

1. Informs Plan Mode's task generation
2. Gets saved to `standards.md` in the spec folder
3. Ensures implementation follows project conventions

Sources: [commands/agent-os/shape-spec.md:92-109](), [commands/agent-os/inject-standards.md:177-226]()

---

## Spec Folder Structure

**File System Mapping: Spec Output**

```mermaid
graph TD
    SpecRoot["agent-os/specs/"]
    
    SpecFolder["YYYY-MM-DD-HHMM-feature-slug/"]
    
    PlanMD["plan.md<br/>Full task breakdown from Plan Mode"]
    ShapeMD["shape.md<br/>Scope, decisions, context notes"]
    StandardsMD["standards.md<br/>Full content of relevant standards"]
    ReferencesMD["references.md<br/>Pointers to similar code"]
    VisualsDir["visuals/<br/>Mockups, screenshots, wireframes"]
    
    SpecRoot --> SpecFolder
    SpecFolder --> PlanMD
    SpecFolder --> ShapeMD
    SpecFolder --> StandardsMD
    SpecFolder --> ReferencesMD
    SpecFolder --> VisualsDir
```

Each spec folder is timestamped and self-contained:

| File | Purpose | Content Source |
|------|---------|----------------|
| `plan.md` | Complete implementation plan | Generated by Plan Mode |
| `shape.md` | Shaping decisions and context | Captured during `/shape-spec` conversation |
| `standards.md` | Applicable project standards | Copied from `agent-os/standards/` |
| `references.md` | Similar implementations to study | User-provided file paths |
| `visuals/` | Design assets | User-uploaded images |

**Folder Naming Convention**

Format: `YYYY-MM-DD-HHMM-{feature-slug}/`

Example: `2026-01-15-1430-user-comment-system/`

This naming scheme:
- Chronologically sorts specs
- Identifies features at a glance
- Avoids naming conflicts

Sources: [commands/agent-os/shape-spec.md:111-124](), [commands/agent-os/shape-spec.md:182-192]()

---

## Content Templates

**shape.md Structure**

The shaping notes capture the "why" behind planning decisions:

```markdown
# {Feature Name} — Shaping Notes

## Scope

[What we're building, from initial conversation]

## Decisions

- [Key decisions made during shaping]
- [Constraints or requirements noted]

## Context

- **Visuals:** [List of visuals provided, or "None"]
- **References:** [Code references studied]
- **Product alignment:** [Notes from product context, or "N/A"]

## Standards Applied

- api/response-format — [why it applies]
- api/error-handling — [why it applies]
```

**standards.md Structure**

This file contains the full text of each relevant standard:

```markdown
# Standards for {Feature Name}

The following standards apply to this work.

---

## api/response-format

[Full content of the standard file]

---

## api/error-handling

[Full content of the standard file]
```

**references.md Structure**

Points to similar code in the codebase:

```markdown
# References for {Feature Name}

## Similar Implementations

### {Reference 1 name}

- **Location:** `src/features/comments/`
- **Relevance:** [Why this is relevant]
- **Key patterns:** [What to borrow from this]
```

Sources: [commands/agent-os/shape-spec.md:194-261]()

---

## Integration with AI Tools

**Tool-Agnostic Enhancement**

```mermaid
graph TB
    ShapeSpec["/shape-spec<br/>context gathering"]
    
    ClaudeCode["Claude Code<br/>Plan Mode"]
    Cursor["Cursor<br/>Composer with Planning"]
    OtherTools["Other AI Tools<br/>with planning features"]
    
    SpecFolder["agent-os/specs/<br/>timestamped folders"]
    
    ShapeSpec --> ClaudeCode
    ShapeSpec --> Cursor
    ShapeSpec --> OtherTools
    
    ClaudeCode --> SpecFolder
    Cursor --> SpecFolder
    OtherTools --> SpecFolder
```

While `/shape-spec` is designed to work with Claude Code's Plan Mode, the approach is tool-agnostic:

| AI Tool | Integration Method |
|---------|-------------------|
| Claude Code Plan Mode | Run `/shape-spec` in plan mode; Task 1 saves context |
| Cursor Composer | Manually include context; use output structure |
| Other frontier models | Provide context upfront; follow spec folder pattern |

The key principle: **Agent OS prepares context and manages output structure, while the AI tool handles task breakdown and planning logic.**

This division ensures Agent OS remains useful as AI tooling evolves, focusing on project-specific knowledge rather than planning algorithms.

Sources: [CHANGELOG.md:6-44](), [commands/agent-os/shape-spec.md:1-10]()

---

## Workflow Example

**Complete Enhancement Flow**

```mermaid
sequenceDiagram
    participant U as User
    participant AOS as Agent OS
    participant PM as Plan Mode
    participant FS as File System
    
    U->>AOS: Enter Plan Mode
    U->>AOS: /shape-spec
    
    AOS->>U: What are we building?
    U->>AOS: User comment system
    
    AOS->>U: Any visuals?
    U->>AOS: [provides mockup]
    
    AOS->>U: Similar code to reference?
    U->>AOS: src/features/notifications/
    
    AOS->>FS: Read agent-os/product/
    AOS->>U: Confirm alignment with mission?
    U->>AOS: Yes, fits roadmap Phase 2
    
    AOS->>FS: Query index.yml
    AOS->>U: Include api/response-format?
    U->>AOS: Yes
    
    AOS->>PM: Provide all context
    PM->>PM: Generate task breakdown
    PM->>U: Present plan
    
    U->>PM: Approve plan
    
    PM->>FS: Create agent-os/specs/2026-01-15-1430-user-comment-system/
    PM->>FS: Write plan.md
    PM->>FS: Write shape.md
    PM->>FS: Write standards.md
    PM->>FS: Write references.md
    PM->>FS: Copy visuals/
```

**Example: Adding User Comments**

**Step 1: User initiates**
```
User enters Plan Mode, runs /shape-spec
```

**Step 2: Scope clarification**
```
Agent OS: What are we building?
User: A comment system where users can comment on posts
```

**Step 3: Context gathering**
```
Agent OS: Any visuals?
User: [uploads mockup showing comment form and thread]

Agent OS: Similar code to reference?
User: The notifications feature is similar - src/features/notifications/
```

**Step 4: Product alignment**
```
Agent OS: Your roadmap mentions "community features" in Phase 2. 
Should comments support nested threads?
User: Yes, up to 3 levels deep
```

**Step 5: Standards injection**
```
Agent OS: These standards may apply:
1. api/response-format
2. api/error-handling
3. database/associations

Include all? (yes / adjust)
User: yes
```

**Step 6: Plan generation**
Plan Mode creates:
```
Task 1: Save spec documentation
Task 2: Create comments table migration
Task 3: Add Comment model with associations
Task 4: Build API endpoints (POST, GET, DELETE)
Task 5: Implement frontend component
Task 6: Add tests for comment threading logic
```

**Step 7: Spec persistence**
Folder created: `agent-os/specs/2026-01-15-1430-user-comment-system/`

Contains:
- `plan.md` — Full task list from Plan Mode
- `shape.md` — Notes about 3-level threading constraint
- `standards.md` — Full text of api/response-format, api/error-handling, database/associations
- `references.md` — Analysis of src/features/notifications/ patterns
- `visuals/comment-mockup.png` — Uploaded mockup

**Outcome**: Implementation proceeds with full context preserved and discoverable.

Sources: [commands/agent-os/shape-spec.md:25-180]()

---

## Benefits of Enhancement

| Without Agent OS | With Agent OS Enhancement |
|------------------|---------------------------|
| Plan Mode works from task description only | Plan Mode receives product context, standards, and references |
| Implementation may diverge from conventions | Standards ensure consistency with existing patterns |
| Context lost after plan executes | All shaping notes and context saved to spec folder |
| Hard to find "why" decisions were made | shape.md documents constraints and rationale |
| References forgotten during implementation | references.md persists pointers to similar code |

The enhancement model recognizes that AI tools excel at generation but need project-specific knowledge. Agent OS provides that knowledge systematically, making spec-driven development more consistent and reviewable.

Sources: [CHANGELOG.md:6-44](), [commands/agent-os/shape-spec.md:1-268]()

---

# Page: Profile System and Inheritance

# Profile System and Inheritance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [config.yml](config.yml)
- [scripts/common-functions.sh](scripts/common-functions.sh)

</details>



## Purpose and Scope

This document explains the profile inheritance mechanism in Agent OS v3.0, which allows standards to be organized into reusable profiles that can extend and override each other. This enables customization for different project types (e.g., Rails, Django, Next.js) while maintaining a base set of shared standards.

For information about:
- Installing and configuring profiles, see [Managing Profiles](#3.4)
- The overall configuration system, see [Configuration System](#3.3)
- How profiles fit into the installation architecture, see [Two-Tier Installation Model](#7.1)

---

## Overview

Profiles in Agent OS are named collections of standards stored in the base installation's `profiles/` directory. Each profile can optionally inherit from another profile, creating an inheritance chain. During project installation, Agent OS resolves this chain and merges standards from base to specific, allowing child profiles to override parent standards.

**Key Characteristics:**

| Feature | Description |
|---------|-------------|
| Location | `~/agent-os/profiles/{profile-name}/` |
| Contents | `standards/` directory containing `.md` files |
| Inheritance | Defined in `config.yml` using `inherits_from` |
| Merging | Base standards copied first, then child profiles override |
| Validation | Circular dependency detection and profile existence checks |

Sources: [config.yml:1-11](), [CHANGELOG.md:259-312]()

---

## Configuration Structure

Profile inheritance is configured in the base installation's `config.yml`. The structure supports arbitrary inheritance depths with cycle detection.

### config.yml Format

```yaml
version: 3.0
default_profile: default

# Optional: define inheritance relationships for profiles
# Profiles not listed here still work, they just have no inheritance
profiles:
  rails:
    inherits_from: default
  django:
    inherits_from: default
  nextjs:
    inherits_from: default
  custom-rails:
    inherits_from: rails
```

### Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `version` | string | Agent OS version number |
| `default_profile` | string | Profile used when none specified during project install |
| `profiles` | object | Optional inheritance definitions |
| `profiles.{name}.inherits_from` | string | Parent profile name |

**Sources:** [config.yml:1-11](), [CHANGELOG.md:293-299]()

---

## Inheritance Chain Resolution

When installing Agent OS into a project, the system resolves the complete inheritance chain by walking up parent references. The resulting chain is ordered from base to specific, ensuring child profiles can override parent standards.

### Profile Inheritance Chain Resolution Process

```mermaid
flowchart TD
    Start["get_profile_inheritance_chain<br/>(config, profile, profiles_dir)"] --> Init["Initialize:<br/>chain = ''<br/>visited = ''<br/>current = profile_name"]
    Init --> Loop{"current<br/>not empty?"}
    
    Loop -->|No| Return["Return chain<br/>(base → specific)"]
    Loop -->|Yes| CheckCircular{"current in<br/>visited?"}
    
    CheckCircular -->|Yes| BuildCycle["Build cycle path<br/>for error message"]
    BuildCycle --> ErrorCircular["Return 'CIRCULAR:cycle_path'<br/>Exit code 1"]
    
    CheckCircular -->|No| CheckExists{"Profile directory<br/>exists?"}
    CheckExists -->|No| ErrorNotFound["Return 'NOTFOUND:profile_name'<br/>Exit code 1"]
    
    CheckExists -->|Yes| AddVisited["Add current to visited list"]
    AddVisited --> Prepend["Prepend current to chain<br/>(ensures base-first order)"]
    Prepend --> GetParent["current = get_profile_inherits_from<br/>(config, current)"]
    GetParent --> Loop
    
    style Start fill:#e1f5ff
    style Loop fill:#fff3cd
    style Return fill:#d4edda
    style ErrorCircular fill:#f8d7da
    style ErrorNotFound fill:#f8d7da
```

### Implementation Details

The chain resolution is implemented in [scripts/common-functions.sh:117-178]():

**`get_profile_inheritance_chain(config_file, profile_name, profiles_dir)`**
- Walks up the inheritance chain using `get_profile_inherits_from()`
- Prepends each profile to the chain (resulting in base-first order)
- Tracks visited profiles to detect circular dependencies
- Validates that each profile directory exists
- Returns newline-separated list or error prefix

**`get_profile_inherits_from(config_file, profile_name)`**
- Uses `awk` to parse YAML structure [scripts/common-functions.sh:101-112]()
- Finds the `inherits_from:` value under `profiles.{profile-name}`
- Returns empty string if no inheritance defined
- Handles indentation-based YAML hierarchy

**Sources:** [scripts/common-functions.sh:85-178](), [CHANGELOG.md:293-312]()

---

## Standards Merging Process

Once the inheritance chain is resolved, standards are copied from each profile in order (base → specific). Files in child profiles override identically-named files from parent profiles.

### Standards Merge Order Diagram

```mermaid
graph TD
    subgraph "Base Installation"
        ConfigYML["config.yml"]
        ProfilesDir["profiles/"]
        DefaultStd["profiles/default/standards/<br/>api-conventions.md<br/>error-handling.md<br/>testing.md"]
        RailsStd["profiles/rails/standards/<br/>api-conventions.md (override)<br/>active-record-patterns.md (new)"]
    end
    
    subgraph "Resolution Phase"
        ChainResolver["get_profile_inheritance_chain()"]
        Chain["Chain: ['default', 'rails']"]
    end
    
    subgraph "Merge Phase"
        CopyDefault["copy_standards()<br/>default → .agent-os/standards/"]
        CopyRails["copy_standards()<br/>rails → .agent-os/standards/<br/>(overrides existing)"]
    end
    
    subgraph "Project Installation"
        ProjectStd[".agent-os/standards/<br/>api-conventions.md (from rails)<br/>error-handling.md (from default)<br/>testing.md (from default)<br/>active-record-patterns.md (from rails)"]
    end
    
    ConfigYML --> ChainResolver
    ProfilesDir --> ChainResolver
    ChainResolver --> Chain
    Chain --> CopyDefault
    DefaultStd --> CopyDefault
    CopyDefault --> CopyRails
    RailsStd --> CopyRails
    CopyRails --> ProjectStd
```

### Merge Implementation

The merge process is executed during project installation:

1. **Chain Resolution:** [scripts/common-functions.sh:117-178]()
   ```bash
   chain=$(get_profile_inheritance_chain "$config_file" "$profile_name" "$profiles_dir")
   ```

2. **Iterative Copying:** Each profile's standards copied in order
   ```bash
   for profile in $chain; do
       count=$(copy_standards "$base_profiles/$profile/standards" "$project_standards")
   done
   ```

3. **File Overwriting:** [scripts/common-functions.sh:203-226]()
   - `copy_standards()` uses `cp` without `-n` flag
   - Later profiles overwrite earlier files with same path
   - Subdirectory structure preserved

**Sources:** [scripts/common-functions.sh:203-226](), Diagram 2 from system overview, Diagram 6 from system overview

---

## Profile Directory Structure

Each profile follows a standardized directory structure within the base installation.

### File System Layout

```
~/agent-os/
├── config.yml                           # Defines inheritance
├── profiles/
│   ├── default/
│   │   └── standards/
│   │       ├── api/
│   │       │   ├── rest-conventions.md
│   │       │   └── error-responses.md
│   │       ├── backend/
│   │       │   └── database-patterns.md
│   │       └── frontend/
│   │           └── component-structure.md
│   └── rails/
│       └── standards/
│           ├── api/
│           │   └── rest-conventions.md   # Overrides default
│           └── backend/
│               ├── active-record.md       # New file
│               └── service-objects.md     # New file
```

### Standards Directory Requirements

| Requirement | Description |
|-------------|-------------|
| Location | `profiles/{profile-name}/standards/` |
| File Format | Markdown (`.md`) files only |
| Organization | Arbitrary subdirectory structure supported |
| Naming | Descriptive lowercase with hyphens |
| Exclusions | `.backups/` directories ignored during copy |

**Sources:** [scripts/common-functions.sh:203-226](), Diagram 6 from system overview

---

## Creating Custom Profiles

Custom profiles enable project-specific or organization-specific standards while inheriting from base profiles.

### Creation Steps

1. **Create Profile Directory**
   ```bash
   cd ~/agent-os
   mkdir -p profiles/my-profile/standards
   ```

2. **Add Standards Files**
   ```bash
   # Create standards organized by domain
   touch profiles/my-profile/standards/api-conventions.md
   mkdir -p profiles/my-profile/standards/backend
   touch profiles/my-profile/standards/backend/database-patterns.md
   ```

3. **Define Inheritance** in `config.yml`
   ```yaml
   profiles:
     my-profile:
       inherits_from: default
   ```

4. **Install to Project**
   ```bash
   cd /path/to/project
   ~/agent-os/scripts/project-install.sh --profile=my-profile
   ```

### Override Behavior

To override a parent standard, create a file with the identical relative path:

| Parent File | Child Override File | Result |
|-------------|---------------------|--------|
| `profiles/default/standards/api-conventions.md` | `profiles/rails/standards/api-conventions.md` | Rails version used |
| `profiles/default/standards/backend/db.md` | `profiles/rails/standards/backend/db.md` | Rails version used |
| `profiles/default/standards/testing.md` | _(none)_ | Default version used |

**Sources:** [CHANGELOG.md:293-312](), [scripts/common-functions.sh:203-226]()

---

## Use Cases and Patterns

### Common Profile Hierarchies

```mermaid
graph TB
    Default["default<br/>(base standards)"]
    
    Rails["rails<br/>(inherits: default)"]
    Django["django<br/>(inherits: default)"]
    NextJS["nextjs<br/>(inherits: default)"]
    
    OrgRails["org-rails<br/>(inherits: rails)"]
    OrgDjango["org-django<br/>(inherits: django)"]
    
    Default --> Rails
    Default --> Django
    Default --> NextJS
    
    Rails --> OrgRails
    Django --> OrgDjango
    
    DefaultContent["General standards:<br/>- Code style<br/>- Git conventions<br/>- Documentation"]
    RailsContent["Rails-specific:<br/>- ActiveRecord patterns<br/>- Service objects<br/>- API serialization"]
    OrgContent["Organization:<br/>- Auth patterns<br/>- Deployment<br/>- Monitoring"]
    
    Default -.-> DefaultContent
    Rails -.-> RailsContent
    OrgRails -.-> OrgContent
```

### Typical Use Cases

| Use Case | Profile Structure | Benefits |
|----------|------------------|----------|
| **Framework-Specific** | `default` → `rails` | Framework conventions without reinventing base standards |
| **Organization Standards** | `default` → `framework` → `org-framework` | Company-wide patterns on top of community standards |
| **Team Customization** | `default` → `framework` → `team` | Team preferences while maintaining framework standards |
| **Project Evolution** | Base profile changes sync to projects | Central updates propagate via `project-update.sh` |

### Anti-Patterns to Avoid

| Anti-Pattern | Problem | Solution |
|--------------|---------|----------|
| Deep hierarchies (>3 levels) | Complexity in understanding final standards | Flatten by consolidating intermediate profiles |
| Circular dependencies | `A→B→C→A` breaks resolution | Use `get_profile_inheritance_chain()` validation |
| Profile names with spaces | Breaks shell script parsing | Use hyphens: `org-rails` not `org rails` |
| Empty profiles | Adds no value in chain | Remove from `config.yml` or add standards |

**Sources:** Diagram 2 from system overview, [CHANGELOG.md:293-312]()

---

## Error Handling and Validation

The profile system includes comprehensive error detection during chain resolution.

### Validation Rules

```mermaid
flowchart LR
    Input["Profile Name"] --> Validate{"Validation"}
    
    Validate -->|"Circular dependency"| ErrCircular["Error: CIRCULAR:A→B→C→A<br/>Exit code 1"]
    Validate -->|"Profile not found"| ErrNotFound["Error: NOTFOUND:profile-name<br/>Exit code 1"]
    Validate -->|"All checks pass"| Success["Chain resolved<br/>Standards merged"]
    
    ErrCircular --> ScriptExit["Installation script exits"]
    ErrNotFound --> ScriptExit
    Success --> ProjectInstall["Project installation continues"]
```

### Error Detection Implementation

**Circular Dependency Detection:** [scripts/common-functions.sh:131-151]()
```bash
if echo "$visited" | grep -q "^${current}$"; then
    # Build the cycle path for error message
    cycle_path="$current"
    # ... build readable path like "rails → org-rails → custom → rails"
    echo "CIRCULAR:$cycle_path"
    return 1
fi
```

**Profile Existence Check:** [scripts/common-functions.sh:153-157]()
```bash
if [[ ! -d "$profiles_dir/$current" ]]; then
    echo "NOTFOUND:$current"
    return 1
fi
```

### Error Messages

| Error Type | Output Format | Script Behavior |
|------------|---------------|-----------------|
| Circular | `CIRCULAR:profile-a → profile-b → profile-a` | Exit with code 1, display error |
| Not Found | `NOTFOUND:missing-profile` | Exit with code 1, list available profiles |
| No Inheritance | _(empty string)_ | Continue with single profile |

**Sources:** [scripts/common-functions.sh:117-178]()

---

## Integration with Project Installation

The profile system integrates with project installation scripts to deliver merged standards to projects.

### Installation Flow with Profiles

```mermaid
sequenceDiagram
    participant User
    participant ProjectScript as "project-install.sh"
    participant CommonFuncs as "common-functions.sh"
    participant ConfigYML as "config.yml"
    participant ProfilesDir as "profiles/"
    participant ProjectDir as ".agent-os/"
    
    User->>ProjectScript: Run with --profile=rails<br/>or use default_profile
    ProjectScript->>ConfigYML: Read configuration
    ProjectScript->>CommonFuncs: get_profile_inheritance_chain()<br/>(config, "rails", profiles/)
    CommonFuncs->>ConfigYML: get_profile_inherits_from("rails")
    ConfigYML-->>CommonFuncs: "default"
    CommonFuncs->>ConfigYML: get_profile_inherits_from("default")
    ConfigYML-->>CommonFuncs: "" (no parent)
    CommonFuncs->>ProfilesDir: Validate profiles exist
    CommonFuncs-->>ProjectScript: ["default", "rails"]
    
    loop For each profile in chain
        ProjectScript->>CommonFuncs: copy_standards()<br/>(profile/standards, .agent-os/standards)
        CommonFuncs->>ProfilesDir: Read standards/*.md
        CommonFuncs->>ProjectDir: Copy/overwrite files
    end
    
    ProjectScript->>ProjectDir: Generate index.yml
    ProjectScript-->>User: Installation complete
```

### Command-Line Options

| Flag | Description | Default Behavior |
|------|-------------|------------------|
| `--profile=name` | Specify profile to install | Uses `default_profile` from config.yml |
| _(none)_ | Install default profile | Reads `default_profile` setting |

**Sources:** [CHANGELOG.md:293-312](), Diagram 2 from system overview, [scripts/common-functions.sh:85-226]()

---

## Key Functions Reference

### Profile Resolution Functions

| Function | Location | Parameters | Returns | Purpose |
|----------|----------|------------|---------|---------|
| `get_yaml_value` | [scripts/common-functions.sh:65-83]() | `file, key, default` | Value or default | Simple YAML key extraction |
| `get_profile_inherits_from` | [scripts/common-functions.sh:85-115]() | `config_file, profile_name` | Parent profile or empty | Extract single inheritance link |
| `get_profile_inheritance_chain` | [scripts/common-functions.sh:117-178]() | `config_file, profile_name, profiles_dir` | Newline-separated chain or error | Build complete inheritance chain |
| `copy_standards` | [scripts/common-functions.sh:203-226]() | `source_dir, dest_dir` | Count of files copied | Copy standards with override support |

### Usage Examples

**Check if profile has parent:**
```bash
parent=$(get_profile_inherits_from "~/agent-os/config.yml" "rails")
# Returns: "default" or ""
```

**Resolve full chain:**
```bash
chain=$(get_profile_inheritance_chain \
    "~/agent-os/config.yml" \
    "custom-rails" \
    "~/agent-os/profiles")
# Returns: "default\nrails\ncustom-rails"
# or: "CIRCULAR:..." / "NOTFOUND:..."
```

**Copy with overrides:**
```bash
count=$(copy_standards \
    "~/agent-os/profiles/rails/standards" \
    ".agent-os/standards")
# Returns: number of files copied
```

**Sources:** [scripts/common-functions.sh:65-226]()

---

## Summary

The profile system enables flexible, hierarchical organization of standards through:

- **Configuration:** Simple YAML-based inheritance definitions in `config.yml`
- **Resolution:** Automatic chain building with cycle detection via `get_profile_inheritance_chain()`
- **Merging:** Base-to-specific copying with override support via `copy_standards()`
- **Validation:** Comprehensive error checking for circular dependencies and missing profiles
- **Extensibility:** Arbitrary depth inheritance for framework, organization, and team-specific standards

This architecture supports diverse use cases from simple framework-specific profiles to complex organizational hierarchies, while maintaining clarity through explicit inheritance declarations and robust error handling.

**Sources:** [config.yml:1-11](), [scripts/common-functions.sh:1-227](), [CHANGELOG.md:6-312](), System overview diagrams 1, 2, and 6

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



Agent OS v3.0 uses a two-tier installation system that separates shared standards and profiles (base installation) from project-specific deployments (project installation). This design enables centralized standards management while providing self-contained, version-controlled project installations.

For conceptual details on the profile system, see page 2.4. For standards management, see page 4. For development workflow, see page 5.

---

## Installation System Overview

Agent OS uses a two-tier installation architecture:

- **Base Installation** (`~/agent-os/`): Central repository of profiles, standards templates, commands, and installation scripts. Serves as the source of truth for organizational standards.
- **Project Installation** (`agent-os/`): Self-contained folder within each project containing merged standards from resolved profile inheritance chain, commands accessible to AI tools, and project-specific index.

### Diagram: Two-Tier Installation Architecture

```mermaid
graph TB
    subgraph "Base [~/agent-os/]"
        BaseConfig["config.yml"]
        ProfilesDir["profiles/"]
        DefaultProfile["profiles/default/standards/"]
        CustomProfile["profiles/rails/standards/"]
        CommandsBase["commands/"]
        ScriptsDir["scripts/"]
    end

    subgraph "Project [project-root/agent-os/]"
        ProjStandards["standards/"]
        ProjIndex["standards/index.yml"]
        ProjProduct["product/"]
        ProjSpecs["specs/"]
    end

    subgraph "Claude Integration"
        ClaudeCommands[".claude/commands/agent-os/"]
    end

    ScriptsDir -->|"base-install.sh"| BaseConfig
    ScriptsDir -->|"project-install.sh"| ProjStandards
    BaseConfig -->|"defines profiles"| ProfilesDir
    DefaultProfile -.->|"inheritance chain"| ProjStandards
    CustomProfile -.->|"override/extend"| ProjStandards
    CommandsBase -.->|"copy"| ClaudeCommands
    ProjStandards -->|"index-standards"| ProjIndex
```

Sources: [scripts/project-install.sh:1-478](), [scripts/common-functions.sh:1-227]()

## Prerequisites

| Requirement           | Purpose                               | How to Check                |
|-----------------------|---------------------------------------|-----------------------------|
| Unix-like environment | Required for bash scripts             | `echo $SHELL`               |
| `bash`                | Shell interpreter                     | `bash --version`            |
| Standard Unix tools   | `grep`, `awk`, `sed`, `find`          | `which grep awk sed find`   |
| Write permissions     | Creates `~/agent-os/` directory       | `touch ~/.test && rm ~/.test` |
| Git (recommended)     | Version control for project standards | `git --version`             |

The installation scripts use `set -e` to exit on errors, preventing partial installations.

Sources: [scripts/project-install.sh:8](), [scripts/common-functions.sh:1-227]()

## Base Installation

The base installation creates the central Agent OS repository at `~/agent-os/`, containing all profiles, standards templates, commands, and management scripts. This serves as the source from which project installations are derived.

### Base Installation Structure

After installation, `~/agent-os/` contains:

```
~/agent-os/
├── config.yml                    # Version and default profile configuration
├── profiles/                     # Profile templates
│   ├── default/                  # Base profile (always present)
│   │   └── standards/            # Default standards
│   └── rails/                    # Example custom profile
│       └── standards/            # Rails-specific standards
├── commands/                     # Command definitions
│   └── agent-os/                 # Core commands
│       ├── discover-standards.md
│       ├── inject-standards.md
│       ├── shape-spec.md
│       └── plan-product.md
└── scripts/                      # Installation and management scripts
    ├── base-install.sh
    ├── project-install.sh
    ├── project-update.sh
    └── common-functions.sh
```

Sources: [scripts/project-install.sh:11-16](), [scripts/common-functions.sh:86-178]()

### Installing the Base System

Clone the Agent OS repository to `~/agent-os/`:

```bash
git clone https://github.com/buildermethods/agent-os.git ~/agent-os
```

Or use a different location and set `BASE_DIR` when installing into projects:

```bash
git clone https://github.com/buildermethods/agent-os.git /path/to/custom/location
```

The base installation is now ready to serve as the template source for project installations.

Sources: [scripts/project-install.sh:11-16]()

## Project Installation

The `project-install.sh` script installs Agent OS into a project by resolving the profile inheritance chain, merging standards, and copying commands to make them accessible to AI tools.

### Project Installation Process Flow

```mermaid
flowchart TD
    Start["Navigate to project directory"] --> RunScript["~/agent-os/scripts/project-install.sh"]
    RunScript --> ParseArgs["parse_arguments()"]
    ParseArgs --> ValidateBase["validate_base_installation()"]
    ValidateBase --> ValidateNotBase["validate_not_in_base()"]
    ValidateNotBase --> LoadConfig["load_configuration()"]
    LoadConfig --> GetProfile["get_yaml_value(config.yml, 'default_profile')"]
    GetProfile --> BuildChain["get_profile_inheritance_chain()"]
    BuildChain --> CheckCircular{"Circular<br/>dependency?"}
    CheckCircular -->|Yes| ErrorCircular["Error: CIRCULAR:<cycle_path>"]
    CheckCircular -->|No| CheckExists{"Profile<br/>exists?"}
    CheckExists -->|No| ErrorNotFound["Error: NOTFOUND:<profile>"]
    CheckExists -->|Yes| CreateStructure["create_project_structure()"]
    CreateStructure --> InstallStandards["install_standards()"]
    InstallStandards --> CreateIndex["create_index()"]
    CreateIndex --> InstallCommands["install_commands()"]
    InstallCommands --> Complete["Installation complete"]
```

Sources: [scripts/project-install.sh:417-474](), [scripts/common-functions.sh:120-178]()

### Installing into a Project

Navigate to your project directory and run the installation script:

```bash
cd /path/to/your/project
~/agent-os/scripts/project-install.sh
```

This creates the following structure in your project:

```
project-root/
├── agent-os/
│   └── standards/
│       ├── index.yml
│       └── *.md (merged from profile inheritance chain)
└── .claude/
    └── commands/
        └── agent-os/
            ├── discover-standards.md
            ├── inject-standards.md
            ├── shape-spec.md
            ├── plan-product.md
            └── index-standards.md
```

Sources: [scripts/project-install.sh:195-276](), [scripts/project-install.sh:384-411]()

### Profile Inheritance Chain Resolution

When installing, the script resolves the profile inheritance chain using `get_profile_inheritance_chain()` from `common-functions.sh`:

1. Reads `default_profile` from `~/agent-os/config.yml`
2. Follows `inherits_from` links to build the chain
3. Detects circular dependencies (returns `CIRCULAR:<cycle_path>`)
4. Validates all profiles exist (returns `NOTFOUND:<profile>` if missing)
5. Returns newline-separated list of profiles, base-to-specific order

Standards are copied in order, so child profiles override parent standards.

Sources: [scripts/common-functions.sh:120-178](), [scripts/project-install.sh:112-158]()

### Command Options

| Flag              | Purpose                                      | Example                          |
|-------------------|----------------------------------------------|----------------------------------|
| `--profile`       | Use specific profile instead of default      | `--profile rails`                |
| `--commands-only` | Update commands only, preserve standards     | `--commands-only`                |
| `--verbose`       | Show detailed output                         | `--verbose`                      |
| `-h, --help`      | Show help message                            | `-h`                             |

Examples:

```bash
# Use default profile from config.yml
~/agent-os/scripts/project-install.sh

# Use specific profile
~/agent-os/scripts/project-install.sh --profile rails

# Update commands without touching standards
~/agent-os/scripts/project-install.sh --commands-only
```

Sources: [scripts/project-install.sh:55-79](), [scripts/project-install.sh:164-189]()

### Standards Overwrite Protection

If `agent-os/standards/` already exists, the script prompts for confirmation before overwriting (unless `--commands-only` is specified). This prevents accidental loss of discovered standards.

```bash
⚠️  Existing standards folder detected at: /path/to/project/agent-os/standards

This will overwrite your existing standards with standards from the 'default' profile.

Do you want to continue? (y/N)
```

To update only commands without touching standards:

```bash
~/agent-os/scripts/project-install.sh --commands-only
```

Sources: [scripts/project-install.sh:164-189]()

## Configuration System

Agent OS uses `config.yml` in the base installation to define version information and profile inheritance relationships.

### config.yml Structure

```yaml
# Agent OS Configuration
version: "3.0"
default_profile: default

# Profile inheritance definitions
profiles:
  default:
    # Base profile - no inheritance
    
  rails:
    inherits_from: default
    
  django:
    inherits_from: default
    
  rails-api:
    inherits_from: rails
```

Sources: [scripts/common-functions.sh:86-115]()

### Configuration Fields

| Field             | Purpose                                          | Example Value |
|-------------------|--------------------------------------------------|---------------|
| `version`         | Agent OS version number                          | `"3.0"`       |
| `default_profile` | Profile used when none specified                 | `default`     |
| `profiles`        | Profile inheritance definitions                  | (see above)   |

### Profile Inheritance Rules

The `get_profile_inheritance_chain()` function enforces:

1. **Base-to-Specific Ordering**: Chain is built from base profile to most specific
2. **Circular Dependency Detection**: Returns error if cycle detected (e.g., `A → B → A`)
3. **Existence Validation**: All profiles in chain must have directories in `~/agent-os/profiles/`
4. **Override Semantics**: Later profiles in chain override earlier ones

Example chain for `rails-api` profile:
```
default → rails → rails-api
```

Sources: [scripts/common-functions.sh:120-178]()

### Reading Configuration Values

The `get_yaml_value()` function provides simple YAML parsing:

```bash
# From common-functions.sh
get_yaml_value() {
    local file=$1
    local key=$2
    local default=$3
    
    # Reads: key: value
    # Returns value or default if not found
}
```

Usage in scripts:

```bash
default_profile=$(get_yaml_value "$BASE_DIR/config.yml" "default_profile" "default")
```

Sources: [scripts/common-functions.sh:66-83](), [scripts/project-install.sh:116]()

## Post-Installation Configuration

After successful installation, Agent OS is ready for use but may require customization based on your development preferences and project requirements.

### Immediate Next Steps

1. **Customize Standards**: Edit files in `~/.agent-os/standards/` to match your preferred technology stack and coding practices
2. **Initialize Project**: Use `/plan-product` (Claude Code) or `@plan-product` (Cursor) to start a new project
3. **Analyze Existing Project**: Use `/analyze-product` or `@analyze-product` to integrate Agent OS with existing codebases

### Integration Testing

Test your AI tool integration by invoking one of the core commands:

**Claude Code**: Type `/plan-product` in a new chat
**Cursor**: Type `@plan-product` in the Cursor interface

Successful integration will display the Agent OS workflow instructions and begin the structured development process.

Sources: [setup-claude-code.sh:68-78](), [setup-cursor.sh:79-83]()

---

# Page: Base Installation

# Base Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [scripts/common-functions.sh](scripts/common-functions.sh)

</details>



The base installation process establishes Agent OS v3.0 on your system using the `scripts/base-install.sh` script. This installation creates a base directory at `~/agent-os/` containing profiles with standards, management scripts, and configuration that serves as the template source for project installations. For project-specific installation that copies from this base, see page 3.2.

## Installation Overview

The base installation creates a template repository at `~/agent-os/` that serves as the source for all project installations. This directory contains profiles with documented standards that can be copied, customized, and extended for individual projects through the profile inheritance system.

### Base Installation Components

The base installation provides:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Default Profile** | `profiles/default/` | Base profile containing core standards for development |
| **Custom Profiles** | `profiles/<name>/` | Optional specialized profiles (e.g., `rails`) that inherit from default |
| **Management Scripts** | `scripts/` | Installation and update scripts for base and project installations |
| **Commands** | `commands/` | Agent OS command templates for standards discovery and injection |
| **Base Configuration** | `config.yml` | Version tracking, profile definitions, and inheritance configuration |
| **Change History** | `CHANGELOG.md` | Version history and update notes |

### Profile Directory Structure

Each profile contains a `standards/` directory with documented patterns and conventions:

- **Standards**: `profiles/<name>/standards/` - Development standards as markdown files (e.g., `api-conventions.md`, `testing-patterns.md`)
- **Index**: `profiles/<name>/standards/index.yml` - Automatic detection rules catalog (generated, not required in base)

The v3.0 architecture eliminates the roles, workflows, commands, and agents subdirectories from profiles. These were retired in favor of focusing on standards management.

Sources: [scripts/base-install.sh:1-14](), [CHANGELOG.md:6-44]()

## Installation Command

Execute the base installation by running the installation script directly from the repository:

```bash
curl -sSL https://raw.githubusercontent.com/buildermethods/agent-os/main/scripts/base-install.sh | bash
```

This command downloads and executes the `base-install.sh` script, which:
1. Downloads the `common-functions.sh` helper library to a temporary location
2. Sources the common functions for installation utilities (YAML parsing, profile inheritance resolution)
3. Checks for an existing installation at `~/agent-os/`
4. Either performs a fresh installation or prompts for update options
5. Downloads all repository files (excluding internal files) to `~/agent-os/`
6. Sets up the default profile and any custom profiles in the repository

### Download and Run Locally

Alternatively, download the script and run it locally:

```bash
curl -sSL https://raw.githubusercontent.com/buildermethods/agent-os/main/scripts/base-install.sh -o base-install.sh
chmod +x base-install.sh
./base-install.sh
```

Sources: [scripts/base-install.sh:1-54](), [scripts/common-functions.sh:1-227]()

## Command-Line Options

The `base-install.sh` script accepts the following command-line arguments:

| Option | Description |
|--------|-------------|
| `-v`, `--verbose` | Display detailed output during installation including file downloads and API responses |
| `-h`, `--help` | Display usage information and exit |

### Usage Examples

```bash
# Standard installation
curl -sSL https://raw.githubusercontent.com/buildermethods/agent-os/main/scripts/base-install.sh | bash

# Verbose installation (shows detailed progress)
curl -sSL https://raw.githubusercontent.com/buildermethods/agent-os/main/scripts/base-install.sh | bash -s -- --verbose

# Local execution with help
./base-install.sh --help
```

Sources: [scripts/base-install.sh:664-688]()

## Installation Flow

### Fresh Installation Process

```mermaid
flowchart TD
    Start["base-install.sh execution"] --> ParseArgs["Parse command-line arguments<br/>(--verbose, --help)"]
    ParseArgs --> DownloadCommon["Download common-functions.sh<br/>to temp directory"]
    DownloadCommon --> SourceCommon["Source common-functions.sh"]
    SourceCommon --> CheckExisting["check_existing_installation()"]
    
    CheckExisting --> ExistingCheck{Directory exists<br/>at ~/agent-os/?}
    ExistingCheck -->|No| FreshInstall["perform_fresh_installation()"]
    ExistingCheck -->|Yes| PromptUpdate["prompt_overwrite_choice()"]
    
    FreshInstall --> CreateDir["Create ~/agent-os/ directory"]
    CreateDir --> FetchTree["get_all_repo_files()<br/>Fetch file tree from GitHub API"]
    FetchTree --> FilterFiles["Filter files through<br/>exclusion patterns"]
    FilterFiles --> DownloadFiles["download_all_files()<br/>Download each file via curl"]
    DownloadFiles --> MakeExecutable["chmod +x scripts/*.sh"]
    MakeExecutable --> DisplaySuccess["Display success message<br/>and next steps"]
    
    PromptUpdate --> UpdateChoice["See Update Options diagram"]
```

### Base Installation Bootstrap Process

```mermaid
sequenceDiagram
    participant User
    participant Bash
    participant GitHub
    participant TempDir as /tmp/...
    participant BaseDir as ~/agent-os
    
    User->>Bash: curl | bash
    Bash->>GitHub: Download base-install.sh
    GitHub-->>Bash: Script content
    Bash->>GitHub: Download common-functions.sh
    GitHub-->>TempDir: common-functions.sh
    Bash->>Bash: source common-functions.sh
    Bash->>GitHub: GET /repos/.../git/trees/main?recursive=true
    GitHub-->>Bash: JSON file tree
    Bash->>Bash: Parse JSON (jq, python, or awk)
    Bash->>Bash: Filter exclusion patterns
    loop For each file
        Bash->>GitHub: Download file
        GitHub-->>BaseDir: File content
        Bash->>Bash: Update counter
    end
    Bash->>BaseDir: chmod +x scripts/*.sh
    Bash->>User: Display success message
```

Sources: [scripts/base-install.sh:36-54](), [scripts/base-install.sh:124-229](), [scripts/base-install.sh:597-631]()

## Directory Structure

The base installation creates a directory structure at `~/agent-os/` organized around profiles as template repositories containing documented standards.

### Base Installation Directory Layout (v3.0)

```mermaid
graph TB
    Root["~/agent-os/"] --> Profiles["profiles/"]
    Root --> Scripts["scripts/"]
    Root --> Commands["commands/"]
    Root --> Config["config.yml"]
    Root --> Changelog["CHANGELOG.md"]
    Root --> Readme["README.md"]
    
    Profiles --> Default["default/"]
    Profiles --> Rails["rails/<br/>(example custom profile)"]
    
    Default --> DefStandards["standards/"]
    DefStandards --> API["api/"]
    DefStandards --> Backend["backend/"]
    DefStandards --> Frontend["frontend/"]
    DefStandards --> Testing["testing/"]
    
    API --> APIConventions["api-conventions.md"]
    Backend --> BackendPatterns["backend-patterns.md"]
    Frontend --> FrontendPatterns["frontend-patterns.md"]
    Testing --> TestingPatterns["testing-patterns.md"]
    
    Rails --> RailsStandards["standards/"]
    RailsStandards --> RailsAPI["api/<br/>rails-specific overrides"]
    RailsStandards --> RailsBackend["backend/<br/>ActiveRecord patterns"]
    
    Commands --> DiscoverStd["discover-standards.md"]
    Commands --> InjectStd["inject-standards.md"]
    Commands --> IndexStd["index-standards.md"]
    Commands --> ShapeSpec["shape-spec.md"]
    Commands --> PlanProduct["plan-product.md"]
    
    Scripts --> BaseInstall["base-install.sh"]
    Scripts --> ProjectInstall["project-install.sh"]
    Scripts --> ProjectUpdate["project-update.sh"]
    Scripts --> CreateProfile["create-profile.sh"]
    Scripts --> CommonFuncs["common-functions.sh"]
```

### Installed Files by Category

| Category | Location | Contents |
|----------|----------|----------|
| **Default Profile** | `profiles/default/standards/` | Base standards organized by domain (api, backend, frontend, testing) |
| **Custom Profiles** | `profiles/<name>/standards/` | Specialized profiles that inherit and extend default (e.g., `rails`) |
| **Commands** | `commands/` | Command templates: `discover-standards.md`, `inject-standards.md`, `index-standards.md`, `shape-spec.md`, `plan-product.md` |
| **Management Scripts** | `scripts/` | `base-install.sh`, `project-install.sh`, `project-update.sh`, `create-profile.sh`, `common-functions.sh` |
| **Configuration** | `config.yml` | Version, default_profile, and profile inheritance definitions |
| **Documentation** | Root directory | `README.md`, `CHANGELOG.md`, `LICENSE` |

### File Exclusion Patterns

The installation script excludes certain files from being downloaded:

```bash
# Defined in scripts/base-install.sh
EXCLUSIONS=(
    "scripts/base-install.sh"     # Script excludes itself
    "old-versions/*"               # Archived versions
    ".git*"                        # Git metadata
    ".github/*"                    # GitHub workflows
)
```

These exclusions prevent the installation script from downloading its own source, archived content, and repository metadata.

Sources: [scripts/base-install.sh:95-122](), [scripts/base-install.sh:124-193]()

## Base Configuration File

The base installation includes a `config.yml` file that tracks version information, defines the default profile, and configures the profile inheritance system.

### config.yml Structure (v3.0)

The base `config.yml` contains:

```yaml
version: 3.0

# Default profile for new project installations
default_profile: default

# Profile definitions with inheritance
profiles:
  default:
    # No inheritance - this is the base profile
  
  rails:
    inherits_from: default
    # Rails profile inherits default standards, adds/overrides with rails-specific ones
  
  # Additional custom profiles can be defined here
  # nextjs:
  #   inherits_from: default
```

### Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `version` | String | Current Agent OS version (e.g., `3.0`) |
| `default_profile` | String | Profile name used when no `--profile` flag is specified during project installation |
| `profiles` | Object | Profile definitions with inheritance relationships |
| `profiles.<name>.inherits_from` | String | Parent profile name for inheritance chain resolution |

### Profile Inheritance Rules

The `get_profile_inheritance_chain()` function in `common-functions.sh` resolves inheritance:

1. Validates that all profiles in the chain exist in `profiles/` directory
2. Detects circular dependencies and exits with error
3. Returns profiles in order from base to most specific (e.g., `default` → `rails`)
4. During project installation, standards are merged in this order, with child profiles overriding parent files

Example inheritance resolution for `rails` profile:

```mermaid
flowchart LR
    Config["config.yml<br/>profiles.rails.inherits_from: default"] --> Resolve["get_profile_inheritance_chain()"]
    Resolve --> Chain["Inheritance chain:<br/>default → rails"]
    Chain --> Merge["Merge standards:<br/>1. Copy default/*.md<br/>2. Copy rails/*.md<br/>(overrides default)"]
```

Sources: [scripts/common-functions.sh:86-178](), [CHANGELOG.md:34-35]()

## Update Mechanisms

When an existing installation is detected at `~/agent-os/`, the script prompts the user with update options.

### Update Options

```mermaid
flowchart TD
    ExistingInstall["Existing installation detected"] --> ReadVersion["Read current version<br/>from config.yml"]
    ReadVersion --> FetchLatest["Fetch latest version<br/>from GitHub API"]
    FetchLatest --> DisplayPrompt["Display update menu"]
    
    DisplayPrompt --> Choice1["1. Full update"]
    DisplayPrompt --> Choice2["2. Update default profile only"]
    DisplayPrompt --> Choice3["3. Update scripts only"]
    DisplayPrompt --> Choice4["4. Update commands only"]
    DisplayPrompt --> Choice5["5. Update config.yml only"]
    DisplayPrompt --> Choice6["6. Delete & reinstall fresh"]
    DisplayPrompt --> Choice7["7. Cancel and abort"]
    
    Choice1 --> FullUpdate["full_update()<br/>- profiles/default/standards/*<br/>- commands/*<br/>- scripts/*<br/>- CHANGELOG.md<br/>- Update version in config.yml"]
    Choice2 --> ProfileUpdate["update_default_profile()<br/>- Backup existing<br/>- rm -rf profiles/default<br/>- Download all default standards"]
    Choice3 --> ScriptsUpdate["update_scripts()<br/>- Backup existing<br/>- rm -rf scripts<br/>- Download all scripts<br/>- chmod +x *.sh"]
    Choice4 --> CommandsUpdate["update_commands()<br/>- Backup existing<br/>- rm -rf commands<br/>- Download command templates"]
    Choice5 --> ConfigUpdate["update_config()<br/>- Download config.yml<br/>- Preserve custom profiles section"]
    Choice6 --> FreshInstall["overwrite_all()<br/>- Backup to ~/agent-os.backup<br/>- rm -rf ~/agent-os<br/>- Fresh installation"]
    Choice7 --> Cancel["Exit installation"]
```

### Full Update Process

The full update option (option 1) performs a comprehensive update while preserving custom profiles and configurations:

| Step | Action | Files Affected |
|------|--------|----------------|
| 1. Backup | `cp -R ~/agent-os ~/agent-os.backup` | All existing files |
| 2. Update default profile | Remove and re-download `profiles/default/` | All default standards |
| 3. Update commands | Remove and re-download `commands/` | All command templates |
| 4. Update scripts | Remove and re-download `scripts/` | All management scripts |
| 5. Update CHANGELOG | Download `CHANGELOG.md` | Documentation |
| 6. Update version | Surgical sed replacement in `config.yml` | Version field only |

This selective update strategy ensures that:
- Custom profiles in `profiles/<custom-name>/` remain untouched
- Custom profile definitions in `config.yml` profiles section are preserved
- User modifications to `config.yml` (except version) are preserved
- A backup is created before any changes

### Backup Strategy

All update operations (except cancel) create a backup before making changes:

```bash
# From scripts/base-install.sh
if [[ -d "$BASE_DIR.backup" ]]; then
    rm -rf "$BASE_DIR.backup"
fi
cp -R "$BASE_DIR" "$BASE_DIR.backup"
echo "✓ Backed up existing installation to ~/agent-os.backup"
```

This allows users to revert changes if needed by restoring from `~/agent-os.backup`.

Sources: [scripts/base-install.sh:305-500](), [CHANGELOG.md:160-163]()

## Installation Completion

Upon successful completion, the base installation displays a summary and provides guidance for next steps.

### Success Output

The script displays the following information:

```text
✓ Installed files to ~/agent-os

Agent OS v3.0 has been successfully installed!

Next steps:

1) Customize standards in ~/agent-os/profiles/default/standards/
   - Add your development patterns and conventions
   - Organize by domain: api/, backend/, frontend/, testing/

2) (Optional) Create custom profiles:
   ~/agent-os/scripts/create-profile.sh

3) Navigate to a project directory:
   cd path/to/project-directory

4) Install Agent OS in your project:
   ~/agent-os/scripts/project-install.sh

Visit the docs: https://buildermethods.com/agent-os
```

### File Count Verification

The installation tracks and reports the number of files downloaded:

```bash
# From scripts/base-install.sh:271-289
file_count=$(download_all_files "$BASE_DIR")
if [[ $download_status -eq 0 && $file_count -gt 0 ]]; then
    echo "✓ Installed $file_count files to ~/agent-os"
fi
```

The file count serves as a verification that the installation completed successfully.

### Post-Installation Directory Structure

After installation completes, the `~/agent-os/` directory contains:

```bash
~/agent-os/
├── profiles/
│   └── default/          # Complete default profile
├── scripts/
│   ├── base-install.sh
│   ├── project-install.sh
│   ├── project-update.sh
│   ├── create-role.sh
│   └── common-functions.sh
├── config.yml
├── CHANGELOG.md
└── README.md
```

All scripts in the `scripts/` directory are made executable automatically.

### Next Steps

After base installation:

1. **Customize Standards**: Edit files in `~/agent-os/profiles/default/standards/` to match your development practices
2. **Review Roles**: Examine `~/agent-os/profiles/default/roles/` to understand available implementer and verifier agents
3. **Install in Project**: Navigate to a project and run `~/agent-os/scripts/project-install.sh` to create a project installation
4. **Create Custom Profiles**: (Optional) Create custom profiles in `~/agent-os/profiles/` for different project types

Sources: [scripts/base-install.sh:617-630](), [scripts/base-install.sh:293-296]()

## Relationship to AI Tool Integrations

The core installation serves as the foundation for AI tool-specific integrations. The standards and instructions files installed during core setup are referenced by subsequent integration scripts:

- **Claude Code Integration**: Uses `setup-claude-code.sh` to create commands that reference instruction files
- **Cursor Integration**: Uses `setup-cursor.sh` to generate `.mdc` files that incorporate standards and instructions
- **Manual Configuration**: Allows direct setup of `~/.claude/` directory structure for other AI tools

For detailed information about these integrations, see [AI Tool Integrations](#2.2).

Sources: [setup.sh:171-177]()

---

# Page: Project Installation

# Project Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



## Purpose and Scope

This document explains how to install Agent OS into an individual project directory, creating a self-contained `.agent-os/` installation that includes standards, commands, and catalog files. Project installation is performed after completing the base installation and creates a committable, project-specific Agent OS environment.

For information about setting up the base Agent OS installation in `~/agent-os/`, see [Base Installation](#3.1). For details about the `config.yml` file structure and version management, see [Configuration System](#3.3). For managing and creating custom profiles, see [Managing Profiles](#3.4).

---

## Prerequisites

Before installing Agent OS into a project, the following must be in place:

| Requirement | Description | Verification |
|------------|-------------|--------------|
| Base Installation | Agent OS installed at `~/agent-os/` | Check that `~/agent-os/config.yml` exists |
| Configuration File | Valid `config.yml` with profiles defined | Run `cat ~/agent-os/config.yml` |
| Profile Directory | At least the default profile exists | Check `~/agent-os/profiles/default/` |
| Project Directory | Navigate to project root before installation | Run `pwd` to verify location |

The installation script validates these prerequisites automatically and exits with an error if any are missing.

**Sources:** [scripts/project-install.sh:85-106]()

---

## Installation Command

The project installation is performed using the `project-install.sh` script from the base installation:

```bash
~/agent-os/scripts/project-install.sh [OPTIONS]
```

### Command Syntax

```
project-install.sh [--profile <name>] [--commands-only] [--verbose] [-h|--help]
```

### Basic Installation Examples

```bash
# Install using default profile from config.yml
~/agent-os/scripts/project-install.sh

# Install using a specific profile
~/agent-os/scripts/project-install.sh --profile rails

# Update commands only, preserve existing standards
~/agent-os/scripts/project-install.sh --commands-only

# Installation with verbose output
~/agent-os/scripts/project-install.sh --verbose
```

**Sources:** [scripts/project-install.sh:30-49]()

---

## Installation Process Flow

The following diagram shows the complete installation flow from command invocation through final directory structure creation:

**Diagram: Project Installation Execution Flow**

```mermaid
flowchart TD
    Start["User executes<br/>project-install.sh"] --> ParseArgs["parse_arguments()<br/>Parse command line options"]
    ParseArgs --> ValidateBase["validate_base_installation()<br/>Check ~/agent-os/ exists"]
    ValidateBase --> ValidateNotBase["validate_not_in_base()<br/>Ensure not in base dir"]
    ValidateNotBase --> LoadConfig["load_configuration()<br/>Read config.yml"]
    
    LoadConfig --> GetProfile["Determine EFFECTIVE_PROFILE<br/>CLI arg or default_profile"]
    GetProfile --> BuildChain["get_profile_inheritance_chain()<br/>Build inheritance chain"]
    
    BuildChain --> CheckCircular{Check for<br/>circular deps}
    CheckCircular -->|"CIRCULAR: detected"| ErrorCircular["Exit with error<br/>Show cycle path"]
    CheckCircular -->|"NOTFOUND: profile"| ErrorNotFound["Exit with error<br/>Profile missing"]
    CheckCircular -->|Valid chain| StoreChain["Store INHERITANCE_CHAIN<br/>newline-separated list"]
    
    StoreChain --> CheckExisting{Existing<br/>standards?}
    CheckExisting -->|Yes + not --commands-only| Confirm["confirm_standards_overwrite()<br/>Prompt user"]
    CheckExisting -->|No or --commands-only| CreateStruct["create_project_structure()<br/>Create agent-os/ dirs"]
    Confirm -->|User cancels| Exit1["Exit with message"]
    Confirm -->|User confirms| CreateStruct
    
    CreateStruct --> InstallStds["install_standards()<br/>Copy from profiles"]
    InstallStds --> CreateIdx["create_index()<br/>Generate index.yml"]
    CreateIdx --> InstallCmds["install_commands()<br/>Copy to .claude/"]
    InstallCmds --> Success["Display success message<br/>Show next steps"]
    
    style GetProfile fill:#ffe4b5
    style BuildChain fill:#ffb6c1
    style InstallStds fill:#90ee90
    style CreateIdx fill:#87ceeb
```

**Sources:** [scripts/project-install.sh:417-477](), [scripts/common-functions.sh:120-178]()

---

## Command Line Options

The installation script accepts the following command line options:

| Option | Argument | Description | Default |
|--------|----------|-------------|---------|
| `--profile` | `<name>` | Specify which profile to install | Value from `config.yml` `default_profile` field |
| `--commands-only` | None | Only update commands in `.claude/commands/`, preserve existing standards | `false` |
| `--verbose` | None | Show detailed output including file operations | `false` |
| `-h, --help` | None | Display help message and exit | N/A |

### Option Processing

The script processes options using the `parse_arguments()` function, which sets internal variables:

- `PROFILE`: User-specified profile name (empty if not provided)
- `COMMANDS_ONLY`: Boolean flag for commands-only mode
- `VERBOSE`: Boolean flag for verbose output

**Sources:** [scripts/project-install.sh:55-79]()

---

## Profile Selection and Inheritance Resolution

### Profile Selection Logic

The installation script determines which profile to use through the following logic:

**Diagram: Profile Selection Decision Tree**

```mermaid
flowchart TD
    Start["load_configuration()"] --> CheckCLI{CLI --profile<br/>provided?}
    CheckCLI -->|Yes| UseCLI["EFFECTIVE_PROFILE = PROFILE"]
    CheckCLI -->|No| ReadDefault["Read default_profile<br/>from config.yml"]
    ReadDefault --> UseDefault["EFFECTIVE_PROFILE = default_profile"]
    
    UseCLI --> ValidateExists{Profile directory<br/>exists?}
    UseDefault --> ValidateExists
    
    ValidateExists -->|No| Error["Exit: Profile not found"]
    ValidateExists -->|Yes| CallInheritance["get_profile_inheritance_chain()<br/>config_file, profile, profiles_dir"]
    
    CallInheritance --> BuildChain["Build inheritance chain<br/>Follow inherits_from links"]
    BuildChain --> CheckResult{Check result<br/>type}
    
    CheckResult -->|"CIRCULAR:*"| ErrorCircular["Parse cycle path<br/>Exit with error"]
    CheckResult -->|"NOTFOUND:*"| ErrorMissing["Parse missing profile<br/>Exit with error"]
    CheckResult -->|Valid chain| StoreChain["INHERITANCE_CHAIN =<br/>newline-separated profiles"]
    
    StoreChain --> DisplayChain["Display inheritance<br/>chain to user"]
    
    style UseCLI fill:#ffe4b5
    style UseDefault fill:#ffe4b5
    style CallInheritance fill:#ffb6c1
    style BuildChain fill:#ffb6c1
```

### Inheritance Chain Resolution

The `get_profile_inheritance_chain()` function from `common-functions.sh` builds the complete inheritance chain by following `inherits_from` links in `config.yml`:

```yaml
# Example config.yml excerpt
profiles:
  default:
    # No inheritance - base profile
  
  rails:
    inherits_from: default
  
  rails-api:
    inherits_from: rails
```

For profile `rails-api`, the chain would be: `default → rails → rails-api`

The function performs the following validations:

| Check | Action on Failure |
|-------|-------------------|
| Circular dependency detection | Exit with error showing cycle path |
| Profile directory existence | Exit with error showing missing profile |
| Valid YAML structure | Silent failure with empty chain |

**Sources:** [scripts/project-install.sh:112-158](), [scripts/common-functions.sh:120-178]()

---

## Directory Structure Created

The project installation creates the following directory structure within the project:

**Diagram: Project Directory Structure Mapping**

```mermaid
graph TD
    ProjectRoot["Project Root Directory"] --> AgentOS[".agent-os/"]
    ProjectRoot --> Claude[".claude/"]
    
    AgentOS --> Standards[".agent-os/standards/"]
    Standards --> IndexYML[".agent-os/standards/index.yml"]
    Standards --> RootMD[".agent-os/standards/*.md"]
    Standards --> SubDirs[".agent-os/standards/*/"]
    SubDirs --> SubMD[".agent-os/standards/*/*.md"]
    
    Claude --> Commands[".claude/commands/"]
    Commands --> AgentOSCmd[".claude/commands/agent-os/"]
    AgentOSCmd --> CmdFiles[".claude/commands/agent-os/*.md"]
    
    style AgentOS fill:#90ee90
    style Standards fill:#90ee90
    style IndexYML fill:#87ceeb
    style AgentOSCmd fill:#ffe4b5
```

### Directory Purposes

| Directory | Purpose | Created By | Committed |
|-----------|---------|------------|-----------|
| `.agent-os/` | Root project-specific Agent OS directory | `create_project_structure()` | Yes |
| `.agent-os/standards/` | Merged standards from profile inheritance chain | `install_standards()` | Yes |
| `.agent-os/standards/index.yml` | Auto-generated catalog of all standards | `create_index()` | Yes |
| `.claude/commands/agent-os/` | Claude Code commands | `install_commands()` | Yes |

**Sources:** [scripts/project-install.sh:195-202]()

---

## Standards Installation Process

The `install_standards()` function implements the profile inheritance merge by processing profiles in order from base to specific.

**Diagram: Standards Merge Process**

```mermaid
flowchart TD
    Start["install_standards()"] --> CheckFlag{COMMANDS_ONLY<br/>flag set?}
    CheckFlag -->|Yes| Skip["Skip standards<br/>installation"]
    CheckFlag -->|No| InitTracking["Create temp file<br/>to track sources"]
    
    InitTracking --> ReadChain["Read INHERITANCE_CHAIN<br/>line by line"]
    ReadChain --> ProcessProfile["For each profile_name<br/>in chain order"]
    
    ProcessProfile --> CheckStdDir{Profile has<br/>standards/ dir?}
    CheckStdDir -->|No| NextProfile["Continue to<br/>next profile"]
    CheckStdDir -->|Yes| FindFiles["Find all .md files<br/>excluding .backups/"]
    
    FindFiles --> CopyLoop["For each .md file"]
    CopyLoop --> CalcRelPath["Calculate relative_path<br/>from standards/ root"]
    CalcRelPath --> CopyFile["Copy to<br/>project_standards/relative_path"]
    CopyFile --> TrackSource["Update sources_file<br/>filepath|profile_name"]
    TrackSource --> MoreFiles{More files?}
    MoreFiles -->|Yes| CopyLoop
    MoreFiles -->|No| NextProfile
    
    NextProfile --> MoreProfiles{More profiles?}
    MoreProfiles -->|Yes| ProcessProfile
    MoreProfiles -->|No| CountChain["Count profiles<br/>in chain"]
    
    CountChain --> DisplayFiles["Sort sources_file<br/>Display each file"]
    DisplayFiles --> CheckMulti{Multiple profiles<br/>in chain?}
    CheckMulti -->|Yes| ShowSource["Show (from profile) suffix"]
    CheckMulti -->|No| HideSource["Show filename only"]
    
    ShowSource --> Success["Print success<br/>with counts"]
    HideSource --> Success
    
    style ProcessProfile fill:#ffb6c1
    style CopyFile fill:#90ee90
    style TrackSource fill:#87ceeb
```

### Standards Override Behavior

When multiple profiles in the inheritance chain contain a file at the same relative path, the later profile (more specific) overrides the earlier one:

```
Profile Chain: default → rails → rails-api

File: standards/backend/controller-conventions.md

- default/standards/backend/controller-conventions.md (copied first)
- rails/standards/backend/controller-conventions.md (overrides default)
- rails-api/standards/backend/controller-conventions.md (overrides rails)

Final: .agent-os/standards/backend/controller-conventions.md
       contains content from rails-api profile
```

The `sources_file` temporary file tracks which profile provided each file using the format `relative_path|profile_name`. When a file is copied, any previous entry for that path is removed before adding the new entry.

**Sources:** [scripts/project-install.sh:204-276](), [scripts/common-functions.sh:204-226]()

---

## Index Generation

After standards installation, the `create_index()` function generates the `index.yml` catalog file that enables intelligent standards injection.

**Diagram: Index Generation Process**

```mermaid
flowchart TD
    Start["create_index()"] --> SaveOld["Save existing index.yml<br/>content to old_index"]
    SaveOld --> InitTemp["Create temp_file<br/>for new index"]
    InitTemp --> WriteHeader["Write YAML header<br/># Agent OS Standards Index"]
    
    WriteHeader --> FindRoot["Find root-level .md files<br/>maxdepth 1"]
    FindRoot --> CheckRoot{Root files<br/>exist?}
    CheckRoot -->|Yes| WriteRootSection["Write 'root:' section"]
    WriteRootSection --> ProcessRoot["For each root .md file"]
    CheckRoot -->|No| FindFolders["Find subdirectories<br/>mindepth 1 maxdepth 1"]
    
    ProcessRoot --> GetRootName["filename = basename .md"]
    GetRootName --> LookupRootDesc["get_existing_description()<br/>folder='root', filename"]
    LookupRootDesc --> CheckRootDesc{Description<br/>found?}
    CheckRootDesc -->|No| DefaultRootDesc["description = 'Needs description<br/>- run /index-standards'<br/>Increment new_count"]
    CheckRootDesc -->|Yes| UseRootDesc["Use existing description"]
    
    DefaultRootDesc --> WriteRootEntry["Write to temp_file:<br/>  filename:<br/>    description: ..."]
    UseRootDesc --> WriteRootEntry
    WriteRootEntry --> MoreRoot{More root files?}
    MoreRoot -->|Yes| ProcessRoot
    MoreRoot -->|No| FindFolders
    
    FindFolders --> ProcessFolder["For each subdirectory"]
    ProcessFolder --> FindFolderFiles["Find .md files in folder"]
    FindFolderFiles --> CheckFolderFiles{Files found?}
    CheckFolderFiles -->|Yes| WriteFolderSection["Write 'folder_name:' section"]
    CheckFolderFiles -->|No| NextFolder
    
    WriteFolderSection --> ProcessFile["For each .md file"]
    ProcessFile --> GetFileName["filename = basename .md"]
    GetFileName --> LookupDesc["get_existing_description()<br/>folder_name, filename"]
    LookupDesc --> CheckDesc{Description<br/>found?}
    CheckDesc -->|No| DefaultDesc["description = 'Needs description<br/>- run /index-standards'<br/>Increment new_count"]
    CheckDesc -->|Yes| UseDesc["Use existing description"]
    
    DefaultDesc --> WriteEntry["Write to temp_file:<br/>  filename:<br/>    description: ..."]
    UseDesc --> WriteEntry
    WriteEntry --> MoreFiles{More files?}
    MoreFiles -->|Yes| ProcessFile
    MoreFiles -->|No| NextFolder["Continue to next folder"]
    
    NextFolder --> MoreFolders{More folders?}
    MoreFolders -->|Yes| ProcessFolder
    MoreFolders -->|No| Finalize["mv temp_file to index.yml"]
    
    Finalize --> DisplayCount["Print success with<br/>entry_count and new_count"]
    
    style LookupRootDesc fill:#87ceeb
    style LookupDesc fill:#87ceeb
    style WriteEntry fill:#90ee90
    style Finalize fill:#ffe4b5
```

### Index Structure

The generated `index.yml` follows this structure:

```yaml
# Agent OS Standards Index

root:
  standard-name:
    description: Description text or "Needs description - run /index-standards"

folder-name:
  standard-name:
    description: Description text or "Needs description - run /index-standards"
```

### Description Preservation

The `get_existing_description()` helper function uses AWK to extract descriptions from the old index file, preserving manually-added descriptions across reinstallations. Only descriptions with the placeholder text "Needs description - run /index-standards" are treated as missing.

**Sources:** [scripts/project-install.sh:278-382]()

---

## Commands Installation

The `install_commands()` function copies all command files from the base installation to the project's `.claude/commands/agent-os/` directory.

**Diagram: Commands Installation Flow**

```mermaid
flowchart TD
    Start["install_commands()"] --> CheckSource{commands_source<br/>directory exists?}
    CheckSource -->|No| WarnMissing["Print warning:<br/>No commands found"]
    CheckSource -->|Yes| CreateDest["ensure_dir()<br/>Create commands_dest"]
    
    CreateDest --> InitCount["count = 0"]
    InitCount --> ForEach["For each .md file<br/>in commands_source"]
    ForEach --> CheckFile{File exists?}
    CheckFile -->|Yes| CopyCmd["cp file to commands_dest"]
    CopyCmd --> IncCount["Increment count"]
    CheckFile -->|No| Next
    IncCount --> Next{More files?}
    Next -->|Yes| ForEach
    Next -->|No| CheckCount{count > 0?}
    
    CheckCount -->|Yes| Success["Print success:<br/>Installed N commands"]
    CheckCount -->|No| WarnEmpty["Print warning:<br/>No command files found"]
    
    style CreateDest fill:#ffe4b5
    style CopyCmd fill:#90ee90
```

Commands are always installed, regardless of the `--commands-only` flag. This ensures that projects always have the latest command implementations from the base installation.

**Sources:** [scripts/project-install.sh:384-411]()

---

## Common Installation Scenarios

### Scenario 1: Fresh Project Installation

First-time installation of Agent OS into a new project with no existing `.agent-os/` directory:

```bash
# Navigate to project
cd ~/projects/my-rails-app

# Install with rails profile
~/agent-os/scripts/project-install.sh --profile rails
```

**Expected Output:**
```
=== Agent OS Project Installation ===

Configuration:
  Profile: rails
    ↳ inherits from: default
  Commands only: false

Creating project structure...
✓ Created agent-os/ directory structure

Installing standards...
  backend/controller-conventions.md (from rails)
  backend/model-conventions.md (from default)
  frontend/component-patterns.md (from default)
  ...
✓ Installed 15 standards files (from 2 profiles)

Updating standards index...
✓ Updated index.yml (15 entries, 15 new)

Installing commands...
✓ Installed 6 commands to .claude/commands/agent-os/

✓ Agent OS installed successfully!

Next steps:
  1. Run /discover-standards to extract patterns from your codebase
  2. Run /inject-standards to inject standards into your context
```

### Scenario 2: Updating Commands Only

Update command definitions without modifying existing standards:

```bash
~/agent-os/scripts/project-install.sh --commands-only
```

This scenario is useful when:
- Base installation commands have been updated with bug fixes
- New commands have been added to the base installation
- Project has custom standards that should not be overwritten

**Behavior:**
- Skips `install_standards()` function entirely
- Proceeds directly to `create_index()` (which reads existing standards)
- Updates commands in `.claude/commands/agent-os/`

### Scenario 3: Switching Profiles

Change from one profile to another after initial installation:

```bash
# Currently using default profile, switch to rails-api
~/agent-os/scripts/project-install.sh --profile rails-api
```

**Confirmation Required:**
```
⚠️  Existing standards folder detected at: /path/to/project/agent-os/standards

This will overwrite your existing standards with standards from the 'rails-api' profile.

Do you want to continue? (y/N)
```

If the user enters `n`, the script exits with a message suggesting `--commands-only`.

### Scenario 4: Installation with Custom Profile

Installing using a custom profile created with `create-profile.sh`:

```bash
# Assuming custom profile 'my-company' exists
~/agent-os/scripts/project-install.sh --profile my-company --verbose
```

The `--verbose` flag shows detailed file operations:
```
[VERBOSE] Using profile: my-company
[VERBOSE] Inheritance chain: default my-company
[VERBOSE] Created directory: /path/to/project/agent-os
[VERBOSE] Created directory: /path/to/project/agent-os/standards
[VERBOSE] Copied: ~/agent-os/profiles/default/standards/api/rest-conventions.md -> ...
...
```

**Sources:** [scripts/project-install.sh:164-189](), [scripts/project-install.sh:417-474]()

---

## Validation and Error Handling

The installation script performs comprehensive validation with specific error messages:

### Validation Checks

| Validation | Function | Error Behavior |
|------------|----------|----------------|
| Base installation exists | `validate_base_installation()` | Exit: "Agent OS base installation not found" |
| Not running in base directory | `validate_not_in_base()` | Exit with instructions to navigate to project |
| Profile directory exists | `load_configuration()` | Exit: "Profile not found: <name>" |
| No circular dependencies | `get_profile_inheritance_chain()` | Exit with cycle path display |
| All profiles in chain exist | `get_profile_inheritance_chain()` | Exit: "Profile not found: <name>" |

### Error Message Examples

**Circular Dependency:**
```
✗ Circular dependency detected in profile inheritance chain:
  rails-api → rails → custom → rails-api

Please fix the inheritance configuration in:
  ~/agent-os/config.yml

The 'profiles' section contains a circular reference that must be resolved.
```

**Missing Profile in Chain:**
```
✗ Profile not found: custom

This profile is referenced in the inheritance chain but doesn't exist.
Check the 'profiles' section in: ~/agent-os/config.yml
```

**Running in Base Directory:**
```
✗ Cannot install Agent OS in the base installation directory

Navigate to your project directory first:
  cd /path/to/your/project
```

**Sources:** [scripts/project-install.sh:85-151](), [scripts/common-functions.sh:120-178]()

---

## Files and Functions Reference

### Key Script Functions

| Function | File | Purpose |
|----------|------|---------|
| `parse_arguments()` | `project-install.sh` | Process command line options |
| `validate_base_installation()` | `project-install.sh` | Verify base installation exists |
| `validate_not_in_base()` | `project-install.sh` | Prevent installation in base directory |
| `load_configuration()` | `project-install.sh` | Read config.yml and build inheritance chain |
| `confirm_standards_overwrite()` | `project-install.sh` | Prompt user before overwriting standards |
| `create_project_structure()` | `project-install.sh` | Create `.agent-os/` directory structure |
| `install_standards()` | `project-install.sh` | Copy and merge standards from profiles |
| `create_index()` | `project-install.sh` | Generate `index.yml` catalog |
| `install_commands()` | `project-install.sh` | Copy commands to `.claude/commands/` |
| `get_profile_inheritance_chain()` | `common-functions.sh` | Build and validate profile inheritance chain |
| `get_profile_inherits_from()` | `common-functions.sh` | Extract inherits_from value from config.yml |
| `ensure_dir()` | `common-functions.sh` | Create directory if it doesn't exist |
| `copy_standards()` | `common-functions.sh` | Copy standards excluding .backups/ |

### Important Variables

| Variable | Set By | Purpose |
|----------|--------|---------|
| `SCRIPT_DIR` | Script initialization | Directory containing the script |
| `BASE_DIR` | Script initialization | Base installation directory (`~/agent-os/`) |
| `PROJECT_DIR` | Script initialization | Current working directory |
| `PROFILE` | Command line argument | User-specified profile |
| `COMMANDS_ONLY` | Command line flag | Skip standards installation |
| `EFFECTIVE_PROFILE` | `load_configuration()` | Actual profile to use (CLI or default) |
| `INHERITANCE_CHAIN` | `load_configuration()` | Newline-separated profile list (base first) |

**Sources:** [scripts/project-install.sh:1-478](), [scripts/common-functions.sh:1-227]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [config.yml](config.yml)

</details>



## Purpose and Scope

The Configuration System manages version tracking, profile selection, and profile inheritance relationships in Agent OS v3.0. This document details the `config.yml` file structure, profile inheritance mechanism, and how configuration affects the standards that get installed into projects.

For information about how the configuration system is used during installation, see [Base Installation](#3.1) and [Project Installation](#3.2). For details on creating and managing profiles, see [Managing Profiles](#3.4). For architectural context on the profile inheritance system, see [Profile System and Inheritance](#2.4).

---

## Configuration File Structure

Agent OS uses a YAML-based configuration file located at `~/agent-os/config.yml` in the base installation directory. The file defines the Agent OS version, default profile selection, and optional profile inheritance relationships.

### Core Configuration Fields

The `config.yml` file contains the following fields:

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `version` | String | Agent OS version identifier | `3.0` |
| `default_profile` | String | Profile used when none specified | `default` |
| `profiles` | Object | Optional inheritance definitions | (empty) |

**v3.0 Configuration Structure**

```mermaid
graph TB
    BASE["~/agent-os/"]
    CONFIG["config.yml"]
    VERSION["version: 3.0"]
    DEFAULT["default_profile: default"]
    
    PROFILES["profiles:<br/>(optional)"]
    PROFILE_A["profile-a:<br/>inherits_from: default"]
    PROFILE_B["profile-b:<br/>inherits_from: profile-a"]
    
    BASE --> CONFIG
    CONFIG --> VERSION
    CONFIG --> DEFAULT
    CONFIG --> PROFILES
    PROFILES --> PROFILE_A
    PROFILES --> PROFILE_B
    
    PROFILES_DIR["profiles/"]
    DEFAULT_DIR["profiles/default/"]
    CUSTOM_DIR["profiles/rails/"]
    
    BASE --> PROFILES_DIR
    PROFILES_DIR --> DEFAULT_DIR
    PROFILES_DIR --> CUSTOM_DIR
```

**Minimal Configuration Example:**

```yaml
version: 3.0
default_profile: default
```

**Configuration with Profile Inheritance:**

```yaml
version: 3.0
default_profile: default

profiles:
  rails:
    inherits_from: default
  react-rails:
    inherits_from: rails
```

Sources: [config.yml:1-11](), [CHANGELOG.md:34-36]()

---

## Version Field

The `version` field tracks the Agent OS version of the base installation.

### Version Tracking

```yaml
version: 3.0
```

The version field serves multiple purposes:

- Identifies which Agent OS version is installed
- Used by installation scripts to verify compatibility
- Helps determine upgrade paths
- Updated automatically during base installation upgrades

**Version History:**

| Version | Configuration Structure |
|---------|------------------------|
| 1.0.0 | No configuration file |
| 1.4.0 | Introduced `config.yml` with version tracking, tool flags, project types |
| 2.0.0 | Added mode selection (`multi_agent_mode`, `single_agent_mode`), tool specification |
| 3.0.0 | Simplified to version + profile system only |

Sources: [config.yml:1](), [CHANGELOG.md:6-36]()

---

## Default Profile Selection

The `default_profile` field specifies which profile to use when no profile is explicitly specified during project installation.

### Default Profile Field

```yaml
default_profile: default
```

The `default_profile` value must correspond to a directory name in `~/agent-os/profiles/`. When running `project-install.sh` without a `--profile` argument, this profile is used.

**Default Profile Usage:**

```bash
# Uses default_profile from config.yml
cd ~/my-project
~/.agent-os/scripts/project-install.sh

# Explicitly specifies a profile, overriding default_profile
~/.agent-os/scripts/project-install.sh --profile rails
```

If `default_profile` is set to `rails`, the system will:
1. Resolve the inheritance chain for the `rails` profile
2. Merge standards from base profiles to the `rails` profile
3. Copy merged standards to `.agent-os/standards/`

Sources: [config.yml:2]()

---

## Profile Inheritance Configuration

The optional `profiles` section defines inheritance relationships between profiles. This allows child profiles to extend and override parent profile standards.

### Profile Inheritance Syntax

```yaml
profiles:
  profile-a:
    inherits_from: default
  profile-b:
    inherits_from: profile-a
```

Each profile entry can specify a single parent profile using the `inherits_from` field. Profiles not listed in this section still work, they just have no inheritance relationship.

**Inheritance Chain Resolution:**

```mermaid
graph LR
    CONFIG["config.yml"]
    PROFILES["profiles:<br/>rails: inherits_from default<br/>react-rails: inherits_from rails"]
    
    PROJECT_INSTALL["project-install.sh<br/>--profile react-rails"]
    
    RESOLVE["get_profile_inheritance_chain<br/>(common-functions.sh)"]
    
    CHAIN["Inheritance Chain:<br/>1. default<br/>2. rails<br/>3. react-rails"]
    
    MERGE["Merge Standards<br/>Base → Specific"]
    
    OUTPUT[".agent-os/standards/"]
    
    CONFIG --> PROFILES
    PROJECT_INSTALL --> RESOLVE
    PROFILES --> RESOLVE
    RESOLVE --> CHAIN
    CHAIN --> MERGE
    MERGE --> OUTPUT
```

**Example Configuration with Multi-Level Inheritance:**

```yaml
version: 3.0
default_profile: default

profiles:
  rails:
    inherits_from: default
  react-rails:
    inherits_from: rails
  api-only:
    inherits_from: rails
```

In this example:
- `rails` inherits from `default`
- `react-rails` inherits from `rails` (which inherits from `default`)
- `api-only` inherits from `rails` (which inherits from `default`)

Sources: [config.yml:4-10](), [CHANGELOG.md:34]()

---

## Profile Inheritance Resolution

The profile inheritance system resolves inheritance chains and merges standards in the correct order during project installation. This process is handled by the `get_profile_inheritance_chain` function in `scripts/common-functions.sh`.

### Inheritance Chain Resolution Process

**Inheritance Resolution Code Entity Mapping:**

```mermaid
graph TB
    CONFIG["config.yml<br/>profiles section"]
    
    PROJECT_INSTALL["project-install.sh<br/>installation script"]
    
    COMMON_FUNCS["common-functions.sh<br/>get_profile_inheritance_chain()"]
    
    VALIDATE["Validation Checks:<br/>- Profile exists?<br/>- Circular dependency?<br/>- Chain depth limit?"]
    
    CHAIN["Resolved Chain Array:<br/>[default, rails, react-rails]"]
    
    MERGE["merge_profile_standards()<br/>Base → Specific order"]
    
    PROFILES_DIR["~/agent-os/profiles/<br/>default/<br/>rails/<br/>react-rails/"]
    
    OUTPUT[".agent-os/standards/<br/>Merged result"]
    
    CONFIG --> PROJECT_INSTALL
    PROJECT_INSTALL --> COMMON_FUNCS
    COMMON_FUNCS --> VALIDATE
    VALIDATE --> CHAIN
    CHAIN --> MERGE
    PROFILES_DIR --> MERGE
    MERGE --> OUTPUT
```

### Inheritance Chain Algorithm

The `get_profile_inheritance_chain` function performs the following steps:

1. **Initialize**: Start with the requested profile
2. **Traverse**: Follow `inherits_from` references upward
3. **Validate**: Check for circular dependencies
4. **Reverse**: Return chain in base-to-specific order
5. **Merge**: Apply standards from base to specific, with later profiles overriding earlier ones

**Validation Rules:**

| Check | Behavior |
|-------|----------|
| Missing profile directory | Error: Profile not found |
| Circular inheritance | Error: Circular dependency detected |
| Excessive chain depth | Warning or error (safety limit) |
| Missing `inherits_from` | Profile has no parent, chain ends |

Sources: [config.yml:4-10]()

---

## Standards Merging Behavior

When profiles inherit from each other, standards are merged following specific rules that determine precedence and override behavior.

### Merging Rules

**Standards Merge Order:**

```mermaid
graph LR
    BASE["profiles/default/standards/<br/>api-patterns.md<br/>code-style.md"]
    
    CHILD["profiles/rails/standards/<br/>api-patterns.md<br/>rails-conventions.md"]
    
    MERGED[".agent-os/standards/<br/>api-patterns.md (from rails)<br/>code-style.md (from default)<br/>rails-conventions.md (from rails)"]
    
    BASE -->|"Base standards"| MERGED
    CHILD -->|"Override + New"| MERGED
```

**Merge Precedence Rules:**

| Scenario | Result |
|----------|--------|
| File exists only in base | Copy from base |
| File exists only in child | Copy from child |
| File exists in both | Child overrides base (use child version) |
| File in parent's subdirectory | Preserve directory structure |

**Example Merge Scenario:**

Base profile (`default`):
```
profiles/default/standards/
  api-patterns.md
  code-style.md
  testing/
    unit-tests.md
```

Child profile (`rails`):
```
profiles/rails/standards/
  api-patterns.md    # Overrides default version
  rails-conventions.md   # New file
  testing/
    integration-tests.md   # New file
```

Merged result in project:
```
.agent-os/standards/
  api-patterns.md          # From rails (overridden)
  code-style.md            # From default
  rails-conventions.md     # From rails (new)
  testing/
    unit-tests.md          # From default
    integration-tests.md   # From rails (new)
```

Sources: [config.yml:4-10]()

---

## CLI Profile Override

The `default_profile` configuration can be overridden during project installation using the `--profile` CLI argument. This allows per-project profile selection without modifying the base configuration.

### Profile CLI Argument

```bash
# Use profile specified in --profile argument
~/.agent-os/scripts/project-install.sh --profile rails

# Use default_profile from config.yml
~/.agent-os/scripts/project-install.sh
```

**Configuration Resolution Order:**

```mermaid
graph LR
    DEFAULT["System Default<br/>profile: default"]
    CONFIG["config.yml<br/>default_profile: rails"]
    CLI["CLI Argument<br/>--profile react-rails"]
    FINAL["Final Profile Selection"]
    
    DEFAULT -->|"Overridden by"| CONFIG
    CONFIG -->|"Overridden by"| CLI
    CLI --> FINAL
```

The precedence order is:
1. **CLI argument** (highest priority): `--profile rails`
2. **config.yml default_profile**: `default_profile: rails`
3. **System default** (lowest priority): `default`

Sources: [config.yml:2]()

---

## Commands-Only Installation

The `--commands-only` flag allows installing Agent OS commands without copying standards or profiles. This is useful for projects that want to use Agent OS commands but manage their own standards.

### Commands-Only Mode

```bash
# Install commands only (no standards)
~/.agent-os/scripts/project-install.sh --commands-only
```

When `--commands-only` is specified:
- Commands are copied to `.claude/commands/agent-os/`
- No standards are copied to `.agent-os/standards/`
- No profile resolution or merging occurs
- Product directory is not created

This mode is useful for:
- Testing Agent OS commands
- Projects with existing standards systems
- Minimal Agent OS integration

Sources: [config.yml:1-11]()

---

## Configuration Impact on Installation

The configuration system determines which profiles are resolved, how standards are merged, and where files are installed during project installation.

### Installation File Flow

**Profile-Based Installation Flow:**

```mermaid
graph TB
    CONFIG["config.yml<br/>version: 3.0<br/>default_profile: default<br/>profiles: {...}"]
    
    PROJECT_INSTALL["project-install.sh<br/>--profile rails"]
    
    RESOLVE["get_profile_inheritance_chain()<br/>Result: [default, rails]"]
    
    MERGE["merge_profile_standards()<br/>Merge base → specific"]
    
    subgraph "Source: Base Installation"
        BASE_PROFILES["~/agent-os/profiles/<br/>default/<br/>rails/"]
        BASE_COMMANDS["~/agent-os/commands/"]
    end
    
    subgraph "Target: Project Installation"
        PROJ_STANDARDS[".agent-os/standards/<br/>Merged standards"]
        PROJ_INDEX[".agent-os/standards/index.yml"]
        PROJ_PRODUCT[".agent-os/product/"]
        PROJ_SPECS[".agent-os/specs/"]
        CLAUDE_COMMANDS[".claude/commands/agent-os/"]
    end
    
    CONFIG --> PROJECT_INSTALL
    PROJECT_INSTALL --> RESOLVE
    RESOLVE --> MERGE
    BASE_PROFILES --> MERGE
    MERGE --> PROJ_STANDARDS
    
    PROJ_STANDARDS --> PROJ_INDEX
    PROJECT_INSTALL --> PROJ_PRODUCT
    PROJECT_INSTALL --> PROJ_SPECS
    BASE_COMMANDS --> CLAUDE_COMMANDS
```

**Installation Directory Structure:**

| Source Location | Target Location | Content |
|----------------|-----------------|---------|
| `~/agent-os/profiles/*/standards/*.md` | `.agent-os/standards/` | Merged standards from inheritance chain |
| `~/agent-os/commands/` | `.claude/commands/agent-os/` | Agent OS commands |
| N/A (generated) | `.agent-os/standards/index.yml` | Standards catalog |
| N/A (created empty) | `.agent-os/product/` | Product documentation |
| N/A (created empty) | `.agent-os/specs/` | Feature specifications |

Sources: [config.yml:1-11]()

---

## Configuration Validation

The installation scripts validate configuration settings before proceeding with profile resolution and standards installation.

### Validation Checks

**Configuration Validation Process:**

```mermaid
graph TD
    START["project-install.sh"]
    
    CHECK_VERSION{"version field<br/>present?"}
    CHECK_DEFAULT{"default_profile<br/>exists in profiles/?"}
    CHECK_INHERITANCE{"Profile inheritance<br/>valid?"}
    CHECK_CIRCULAR{"Circular<br/>dependencies?"}
    
    ERROR_VERSION["Error: Invalid version"]
    ERROR_PROFILE["Error: Profile directory not found"]
    ERROR_CIRCULAR["Error: Circular inheritance"]
    
    PROCEED["Proceed with installation"]
    
    START --> CHECK_VERSION
    CHECK_VERSION -->|No/Invalid| ERROR_VERSION
    CHECK_VERSION -->|Yes| CHECK_DEFAULT
    CHECK_DEFAULT -->|Not found| ERROR_PROFILE
    CHECK_DEFAULT -->|Exists| CHECK_INHERITANCE
    CHECK_INHERITANCE -->|Invalid| ERROR_PROFILE
    CHECK_INHERITANCE -->|Valid| CHECK_CIRCULAR
    CHECK_CIRCULAR -->|Yes| ERROR_CIRCULAR
    CHECK_CIRCULAR -->|No| PROCEED
```

**Validation Error Messages:**

| Validation | Error Condition | Error Message |
|-----------|-----------------|---------------|
| Version | Missing or invalid version | "Invalid Agent OS version in config.yml" |
| Profile directory | Profile directory doesn't exist | "Profile '[name]' not found in profiles/" |
| Inheritance chain | Referenced parent profile missing | "Inherited profile '[name]' not found" |
| Circular dependency | Profile inherits from itself (directly or indirectly) | "Circular inheritance detected: A → B → A" |

Sources: [config.yml:1-11]()

---

## Configuration Entity Reference

The following table maps configuration concepts to their concrete code entities:

| Concept | Configuration Field | File Location | Related Code Entities |
|---------|-------------------|---------------|----------------------|
| Base configuration | N/A | `~/.agent-os/config.yml` | Used by `project-install.sh` |
| Multi-agent mode | `multi_agent_mode` | `config.yml:15` | Controls subagent installation |
| Multi-agent tool | `multi_agent_tool` | `config.yml:18` | Values: `claude-code` |
| Single-agent mode | `single_agent_mode` | `config.yml:31` | Controls fallback logic |
| Single-agent tool | `single_agent_tool` | `config.yml:32` | Values: `generic`, `cursor` |
| Profile selector | `profile` | `config.yml:44` | Used by installation scripts |
| Version identifier | `version` | `config.yml:1` | Tracks Agent OS version |
| Base install flag | `base_install` | `config.yml:2` | Indicates base installation |

Sources: [config.yml:1-45]()

---

# Page: Managing Profiles

# Managing Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yml](config.yml)
- [scripts/common-functions.sh](scripts/common-functions.sh)

</details>



## Purpose and Scope

This document covers the creation and management of custom profiles in Agent OS. A profile is a collection of standards and configurations that can be inherited and extended to match your technology stack or organizational patterns. This includes creating new profiles, defining inheritance relationships, and organizing profile-specific standards.

For information about the configuration file structure, see [Configuration System](#3.3). For understanding how profile inheritance works at an architectural level, see [Profile System and Inheritance](#2.4) and [Profile Inheritance System](#7.2).

---

## Profile Directory Structure

Profiles are stored in the base Agent OS installation at `~/agent-os/profiles/`. Each profile is a directory containing a `standards/` subdirectory where standards markdown files are organized.

**Standard Profile Layout:**

```
~/agent-os/profiles/
├── default/
│   └── standards/
│       ├── backend/
│       │   ├── error-handling.md
│       │   └── logging.md
│       ├── api/
│       │   └── rest-conventions.md
│       └── testing/
│           └── test-structure.md
├── rails/
│   └── standards/
│       ├── backend/
│       │   └── active-record-patterns.md
│       └── api/
│           └── rails-api-conventions.md
└── nodejs/
    └── standards/
        ├── backend/
        │   └── express-patterns.md
        └── testing/
            └── jest-patterns.md
```

**Directory Conventions:**

| Path Component | Purpose | Example |
|----------------|---------|---------|
| `profiles/{name}/` | Profile root directory | `profiles/rails/` |
| `profiles/{name}/standards/` | All standards for this profile | `profiles/rails/standards/` |
| `profiles/{name}/standards/{domain}/` | Domain-specific standards | `profiles/rails/standards/backend/` |
| `profiles/{name}/standards/{domain}/*.md` | Individual standard documents | `error-handling.md` |

The `standards/` directory structure can be organized by domain (backend, frontend, api, testing, etc.) or any other categorization that suits your project.

**Sources:** [config.yml:1-11](), [scripts/common-functions.sh:203-226]()

---

## Creating a Custom Profile

### Manual Profile Creation

To create a new profile manually:

**Step 1: Create the profile directory structure**

```bash
cd ~/agent-os
mkdir -p profiles/my-profile/standards
```

**Step 2: Add standards files**

Create markdown files in the `standards/` directory or subdirectories:

```bash
mkdir -p profiles/my-profile/standards/backend
echo "# My Custom Pattern" > profiles/my-profile/standards/backend/custom-pattern.md
```

**Step 3: (Optional) Define inheritance**

Edit `~/agent-os/config.yml` to specify parent profile:

```yaml
version: 3.0
default_profile: default

profiles:
  my-profile:
    inherits_from: default
```

### Using the create-profile Script

Agent OS provides a `create-profile.sh` script for guided profile creation. This script is referenced in the installation architecture but not detailed in the provided files.

**Profile Naming Conventions:**

- Use lowercase with hyphens: `rails-api`, `nodejs-express`, `python-django`
- Avoid spaces and special characters
- Keep names descriptive but concise
- Use technology stack as naming guide: `{framework}-{variant}`

**Sources:** [scripts/common-functions.sh:184-191](), high-level diagrams

---

## Defining Inheritance Relationships

### Configuration Syntax

Profile inheritance is defined in `~/agent-os/config.yml` under the `profiles` section. Each profile can specify a single parent via `inherits_from`:

```yaml
version: 3.0
default_profile: default

profiles:
  profile-a:
    inherits_from: default
  profile-b:
    inherits_from: profile-a
  profile-c:
    inherits_from: default
```

**Configuration Fields:**

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `version` | string | Yes | Agent OS version (e.g., "3.0") |
| `default_profile` | string | Yes | Profile used when none specified |
| `profiles` | map | No | Profile inheritance definitions |
| `profiles.{name}` | map | No | Configuration for specific profile |
| `profiles.{name}.inherits_from` | string | No | Parent profile name |

### Inheritance Rules

1. **Single Inheritance:** Each profile can inherit from only one parent
2. **Transitive Inheritance:** `profile-c → profile-b → profile-a` creates a chain
3. **No Inheritance Required:** Profiles work without `inherits_from` (standalone)
4. **Circular Detection:** System validates and rejects circular dependencies
5. **Existence Validation:** All profiles in chain must have directories in `profiles/`

**Diagram: Profile Inheritance Configuration Flow**

```mermaid
graph TD
    ConfigYML["config.yml"]
    ProfilesSection["profiles section"]
    ProfileDef["profile definition"]
    InheritsFrom["inherits_from field"]
    
    ConfigYML --> ProfilesSection
    ProfilesSection -->|"optional"| ProfileDef
    ProfileDef -->|"specifies parent"| InheritsFrom
    
    InheritsFrom -.->|"references"| ParentProfile["parent profile"]
    ParentProfile -.->|"may have"| ParentInherits["parent's inherits_from"]
    
    Validation["Validation Layer"]
    InheritsFrom --> Validation
    Validation -->|"checks"| CircularCheck["Circular Dependency Check"]
    Validation -->|"checks"| ExistCheck["Profile Directory Exists"]
    
    CircularCheck -->|"fail"| ErrorCircular["Error: Circular reference"]
    ExistCheck -->|"fail"| ErrorNotFound["Error: Profile not found"]
    CircularCheck -->|"pass"| ChainBuilt["Inheritance Chain Built"]
    ExistCheck -->|"pass"| ChainBuilt
```

**Sources:** [config.yml:4-10](), [scripts/common-functions.sh:85-115]()

---

## Inheritance Chain Resolution

When a project is installed with a profile, Agent OS resolves the complete inheritance chain and merges standards from base to specific.

### Chain Resolution Algorithm

The `get_profile_inheritance_chain()` function in `common-functions.sh` implements the resolution algorithm:

**Diagram: Inheritance Chain Resolution Process**

```mermaid
graph TB
    Start["get_profile_inheritance_chain()"]
    Input["Input: config_file, profile_name, profiles_dir"]
    
    Start --> Input
    Input --> InitVars["Initialize: chain='', visited='', current=profile_name"]
    
    InitVars --> LoopStart{"current != empty?"}
    LoopStart -->|"no"| ReturnChain["Return chain (newline-separated)"]
    
    LoopStart -->|"yes"| CheckCircular{"current in visited?"}
    CheckCircular -->|"yes"| BuildCyclePath["Build cycle path for error"]
    BuildCyclePath --> ReturnError1["Return 'CIRCULAR:{path}'"]
    
    CheckCircular -->|"no"| CheckExists{"profiles_dir/current exists?"}
    CheckExists -->|"no"| ReturnError2["Return 'NOTFOUND:{current}'"]
    
    CheckExists -->|"yes"| AddVisited["Add current to visited"]
    AddVisited --> PrependChain["Prepend current to chain"]
    PrependChain --> GetParent["current = get_profile_inherits_from(current)"]
    GetParent --> LoopStart
    
    ReturnChain --> End["End"]
    ReturnError1 --> End
    ReturnError2 --> End
```

**Key Functions:**

- [`get_profile_inherits_from(config_file, profile_name)`]() - Returns parent profile or empty string [scripts/common-functions.sh:85-115]()
- [`get_profile_inheritance_chain(config_file, profile_name, profiles_dir)`]() - Returns ordered chain from base to specific [scripts/common-functions.sh:117-178]()

**Chain Output Format:**

The chain is returned as a newline-separated list with the base profile first:

```
default
profile-a
profile-b
```

For a request for `profile-b` that inherits from `profile-a` which inherits from `default`.

**Error Conditions:**

| Error Type | Format | Example |
|------------|--------|---------|
| Circular Dependency | `CIRCULAR:{path}` | `CIRCULAR:rails → custom → rails` |
| Profile Not Found | `NOTFOUND:{profile}` | `NOTFOUND:nonexistent-profile` |

**Sources:** [scripts/common-functions.sh:117-178]()

---

## Standards Merging Process

Once the inheritance chain is resolved, standards are merged from base to specific, with child profiles overriding parent files.

**Diagram: Standards Merging During Project Installation**

```mermaid
graph LR
    Chain["Inheritance Chain"]
    Base["profiles/default/standards/"]
    Mid["profiles/profile-a/standards/"]
    Specific["profiles/profile-b/standards/"]
    
    Dest[".agent-os/standards/"]
    
    Chain -->|"step 1"| Base
    Chain -->|"step 2"| Mid
    Chain -->|"step 3"| Specific
    
    Base -->|"copy_standards()"| Dest
    Mid -->|"copy_standards() - overwrites matching files"| Dest
    Specific -->|"copy_standards() - overwrites matching files"| Dest
    
    Dest --> Final["Final merged standards"]
```

### Merging Rules

**File-Level Override:**
- If `profiles/default/standards/backend/logging.md` exists
- And `profiles/rails/standards/backend/logging.md` exists
- The Rails version completely replaces the default version

**Directory Structure Preservation:**
- Subdirectory structure from all profiles is preserved
- Files from different profiles can coexist in same subdirectory
- Example: default provides `backend/errors.md`, rails provides `backend/active-record.md`

**Exclusions:**
- `.backups/` directories are excluded from copying [scripts/common-functions.sh:223]()
- Only `.md` files are copied
- Hidden files and directories are ignored

### Copy Function Implementation

The `copy_standards()` function handles the actual file copying:

```
Input:  source_dir (e.g., profiles/rails/standards/)
        dest_dir   (e.g., .agent-os/standards/)

Process: 
1. Ensure dest_dir exists
2. Find all *.md files in source_dir (excluding .backups/)
3. For each file:
   - Calculate relative path
   - Ensure destination subdirectory exists
   - Copy file (overwriting if exists)
4. Return count of files copied

Output: Integer count of files copied
```

**Sources:** [scripts/common-functions.sh:203-226]()

---

## Organizing Profile-Specific Standards

### Directory Organization Strategies

**By Domain (Recommended):**
```
profiles/my-profile/standards/
├── backend/
│   ├── database-patterns.md
│   └── service-layer.md
├── frontend/
│   ├── component-structure.md
│   └── state-management.md
├── api/
│   └── endpoint-conventions.md
└── testing/
    └── test-organization.md
```

**By Technology Layer:**
```
profiles/rails/standards/
├── models/
├── controllers/
├── views/
├── jobs/
└── migrations/
```

**Flat Structure (Simple Projects):**
```
profiles/simple/standards/
├── coding-style.md
├── naming-conventions.md
└── project-structure.md
```

### Standard File Best Practices

**File Naming:**
- Use kebab-case: `active-record-patterns.md`
- Be descriptive: `rest-api-error-handling.md` not `errors.md`
- Include technology when ambiguous: `rails-routing.md`

**File Organization:**
- Group related standards in subdirectories
- Mirror your codebase structure when logical
- Keep depth manageable (2-3 levels maximum)
- Use consistent naming across profiles

**Content Guidelines:**
- Each file should cover one cohesive topic
- Include examples from your codebase
- Reference specific files/patterns in your stack
- Update standards as patterns evolve

**Sources:** [scripts/common-functions.sh:184-226]()

---

## Common Profile Patterns

### Pattern 1: Framework-Specific Profile

Create profiles for specific frameworks that inherit from a general profile:

```yaml
profiles:
  web-backend:
    inherits_from: default
  rails-api:
    inherits_from: web-backend
  express-api:
    inherits_from: web-backend
```

**Use Case:** Share common API standards while maintaining framework-specific patterns.

### Pattern 2: Project-Type Profiles

Organize by project architecture:

```yaml
profiles:
  monolith:
    inherits_from: default
  microservices:
    inherits_from: default
  serverless:
    inherits_from: default
```

**Use Case:** Different architectural standards for different project types.

### Pattern 3: Team-Specific Profiles

Layer team conventions on top of organizational standards:

```yaml
profiles:
  company-defaults:
    inherits_from: default
  team-backend:
    inherits_from: company-defaults
  team-frontend:
    inherits_from: company-defaults
```

**Use Case:** Company-wide standards with team-specific additions.

### Pattern 4: Incremental Specialization

Build increasingly specific profiles:

```yaml
profiles:
  ruby:
    inherits_from: default
  rails:
    inherits_from: ruby
  rails-graphql:
    inherits_from: rails
```

**Use Case:** Share language-level standards while specializing for specific stacks.

**Sources:** [config.yml:4-10](), high-level diagrams

---

## Profile Selection During Installation

When installing Agent OS into a project, the profile determines which standards are copied.

**Selection Methods:**

| Method | Command | Behavior |
|--------|---------|----------|
| Explicit | `./project-install.sh --profile rails` | Uses specified profile |
| Default | `./project-install.sh` | Uses `default_profile` from config.yml |
| Interactive | Follow script prompts | Script may prompt for profile selection |

**Installation Flow:**

```mermaid
graph TD
    ProjectInstall["project-install.sh executed"]
    ReadConfig["Read ~/agent-os/config.yml"]
    
    ProjectInstall --> ReadConfig
    ReadConfig --> ProfileArg{"--profile argument?"}
    
    ProfileArg -->|"yes"| UseArg["Use specified profile"]
    ProfileArg -->|"no"| UseDefault["Use default_profile from config"]
    
    UseArg --> ResolveChain["get_profile_inheritance_chain()"]
    UseDefault --> ResolveChain
    
    ResolveChain --> ValidateChain{"Valid chain?"}
    ValidateChain -->|"no - circular"| ErrorCircular["Error: Circular dependency"]
    ValidateChain -->|"no - missing"| ErrorMissing["Error: Profile not found"]
    ValidateChain -->|"yes"| MergeLoop["For each profile in chain (base→specific)"]
    
    MergeLoop --> CopyStandards["copy_standards() from profile"]
    CopyStandards --> NextProfile{"More profiles?"}
    NextProfile -->|"yes"| MergeLoop
    NextProfile -->|"no"| Complete["Standards merged to .agent-os/standards/"]
```

After installation, the `.agent-os/standards/` directory contains the merged standards from the complete inheritance chain, ready for use by Agent OS commands.

**Sources:** [scripts/common-functions.sh:117-178](), [scripts/common-functions.sh:203-226](), high-level diagrams

---

## Validation and Troubleshooting

### Common Issues

**Circular Dependency Error:**
```
Error: Circular profile dependency detected: profile-a → profile-b → profile-a
```

**Solution:** Review `config.yml` and remove the circular reference. Each profile should inherit from at most one parent, and the chain should not loop back.

**Profile Not Found Error:**
```
Error: Profile 'custom-profile' not found in ~/agent-os/profiles/
```

**Solution:** Ensure the profile directory exists and is spelled correctly in both the filesystem and `config.yml`.

**Empty Standards After Installation:**

**Symptoms:** `.agent-os/standards/` is empty or missing expected files.

**Debugging Steps:**
1. Verify profile directories contain `standards/*.md` files
2. Check that files are named with `.md` extension
3. Ensure files are not in `.backups/` directory
4. Confirm inheritance chain resolves correctly

### Verification Commands

**Check profile inheritance:**
```bash
# View the config
cat ~/agent-os/config.yml

# Verify profile directory exists
ls ~/agent-os/profiles/your-profile/standards/
```

**Count standards in profile:**
```bash
# Count markdown files
find ~/agent-os/profiles/your-profile/standards/ -name "*.md" -type f | wc -l
```

**View merged standards after installation:**
```bash
# From project root
find .agent-os/standards/ -name "*.md" -type f
```

**Sources:** [scripts/common-functions.sh:117-178]()

---

## Best Practices Summary

**Profile Design:**
- Start with `default` profile for universal standards
- Create specialized profiles for technology stacks
- Keep inheritance chains shallow (2-3 levels maximum)
- Name profiles clearly after their purpose

**Standards Organization:**
- Use consistent directory structure across profiles
- Group related standards together
- Override parent standards intentionally (document why)
- Keep standards focused and cohesive

**Inheritance Strategy:**
- Inherit from general to specific
- Override files only when necessary
- Document inheritance relationships in profile README
- Test installation to verify merging works correctly

**Maintenance:**
- Review standards regularly for relevance
- Update parent profiles to benefit all children
- Remove obsolete standards from profiles
- Keep `config.yml` synchronized with directory structure

**Sources:** [scripts/common-functions.sh:1-227](), [config.yml:1-11](), high-level diagrams

---

# Page: Update and Maintenance

# Update and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



## Purpose and Scope

This document covers procedures for maintaining Agent OS installations in your projects, including updating commands, refreshing standards from base profiles, syncing discovered standards back to the base installation, and managing the standards index. For initial installation procedures, see [Installation and Setup](#3). For ongoing standards management workflows, see [Standards System](#4).

---

## Update Strategies Overview

Agent OS supports two primary update strategies:

| Strategy | Use Case | Data Modified | Command |
|----------|----------|---------------|---------|
| **Commands Only** | Update Agent OS commands without touching standards | `.claude/commands/agent-os/` | `project-install.sh --commands-only` |
| **Full Refresh** | Update both commands and standards from base profiles | `.claude/commands/agent-os/`<br/>`agent-os/standards/` | `project-install.sh` |

The commands-only approach preserves project-specific standards that have been discovered or customized, while the full refresh overwrites local standards with the current state of the base profile.

**Sources:** [scripts/project-install.sh:1-50]()

---

## Updating Project Commands

### Command Update Process

To update only the Agent OS commands in your project without modifying standards:

```bash
cd /path/to/your/project
~/agent-os/scripts/project-install.sh --commands-only
```

This operation:
1. Copies command files from `~/agent-os/commands/agent-os/` to `.claude/commands/agent-os/`
2. Skips all standards-related operations
3. Preserves existing `agent-os/standards/` and `agent-os/standards/index.yml`

### Command Update Flow

```mermaid
flowchart TD
    User[/"User runs:<br/>project-install.sh --commands-only"/]
    
    ParseArgs["parse_arguments()<br/>Sets COMMANDS_ONLY=true"]
    
    ValidateBase["validate_base_installation()<br/>Checks ~/agent-os/config.yml exists"]
    
    SkipStandards["install_standards()<br/>Early return if COMMANDS_ONLY=true"]
    
    CopyCommands["install_commands()<br/>Copies from ~/agent-os/commands/agent-os/"]
    
    Target[".claude/commands/agent-os/<br/>Updated command files"]
    
    User --> ParseArgs
    ParseArgs --> ValidateBase
    ValidateBase --> SkipStandards
    SkipStandards --> CopyCommands
    CopyCommands --> Target
    
    style SkipStandards fill:#e8e8e8
    style Target fill:#90EE90
```

**Diagram:** Command-only update flow showing function calls and file paths

The `install_commands()` function copies all `.md` files from the base commands directory to the project's `.claude/commands/agent-os/` directory:

**Sources:** [scripts/project-install.sh:384-411](), [scripts/project-install.sh:62-65](), [scripts/project-install.sh:204-208]()

---

## Refreshing Project Standards

### Full Reinstallation

To update both commands and standards, run the project installation script without flags:

```bash
cd /path/to/your/project
~/agent-os/scripts/project-install.sh
```

If existing standards are detected, you'll receive a confirmation prompt:

```
⚠️  Existing standards folder detected at: /path/to/project/agent-os/standards

This will overwrite your existing standards with standards from the 'default' profile.

Do you want to continue? (y/N)
```

### Standards Merge Process

When standards are refreshed, the system:
1. Resolves the profile inheritance chain using `get_profile_inheritance_chain()`
2. Processes profiles in order (base → child → grandchild)
3. Later profiles override earlier ones for conflicting files
4. Tracks the source profile for each file

```mermaid
flowchart TD
    Start["load_configuration()<br/>Resolves inheritance chain"]
    
    ConfirmOverwrite["confirm_standards_overwrite()<br/>Checks for existing standards/"]
    
    ProcessChain["install_standards()<br/>Iterates over INHERITANCE_CHAIN"]
    
    subgraph "For Each Profile in Chain"
        FindFiles["find -name '*.md'<br/>Excludes .backups/"]
        CopyFile["cp to agent-os/standards/<br/>Overwrites if exists"]
        TrackSource["Echo to sources_file<br/>Format: relative_path|profile_name"]
    end
    
    CountFiles["Count and display results<br/>Shows source profile if chain_count > 1"]
    
    RegenIndex["create_index()<br/>Generates index.yml"]
    
    Start --> ConfirmOverwrite
    ConfirmOverwrite --> ProcessChain
    ProcessChain --> FindFiles
    FindFiles --> CopyFile
    CopyFile --> TrackSource
    TrackSource --> CountFiles
    CountFiles --> RegenIndex
    
    style ProcessChain fill:#e8e8e8
    style RegenIndex fill:#87CEEB
```

**Diagram:** Standards refresh process with profile inheritance resolution

The merge process preserves profile override semantics. If `profiles/rails/standards/api/routing.md` exists and `profiles/default/standards/api/routing.md` exists, the Rails version wins because it appears later in the inheritance chain.

**Sources:** [scripts/project-install.sh:204-276](), [scripts/project-install.sh:112-158](), [scripts/common-functions.sh:117-178]()

---

## Profile Changes

### Switching Profiles

To change the profile used by a project:

```bash
cd /path/to/your/project
~/agent-os/scripts/project-install.sh --profile rails
```

This performs a full reinstallation with the new profile's inheritance chain. All existing standards will be replaced.

### Profile Inheritance Chain Display

During installation, the system displays the resolved inheritance chain:

```
Configuration:
  Profile: rails
    ↳ inherits from: default
  Commands only: false
```

The display is generated by reversing the `INHERITANCE_CHAIN` variable and formatting with indentation to show parent relationships:

**Sources:** [scripts/project-install.sh:434-452]()

---

## Index Maintenance

### Automatic Index Updates

The standards index (`agent-os/standards/index.yml`) is automatically updated during:
- Project installation with `project-install.sh`
- Standards refresh operations
- Manual execution of `/index-standards` command

### Index Generation Logic

```mermaid
flowchart TD
    CreateIndex["create_index()<br/>Called from project-install.sh"]
    
    SaveOld["old_index=$(cat index.yml)<br/>Preserve existing descriptions"]
    
    StartTemp["echo headers > .index_temp.yml"]
    
    ProcessRoot["find -maxdepth 1 -name '*.md'<br/>Handle root-level files"]
    
    ProcessFolders["find -mindepth 1 -maxdepth 1 -type d<br/>Process subfolders"]
    
    subgraph "For Each File"
        GetDesc["get_existing_description()<br/>Search old_index with awk"]
        WriteEntry["Write folder:<br/>  filename:<br/>    description:"]
    end
    
    MoveTemp["mv .index_temp.yml index.yml<br/>Atomic update"]
    
    CreateIndex --> SaveOld
    SaveOld --> StartTemp
    StartTemp --> ProcessRoot
    ProcessRoot --> ProcessFolders
    ProcessFolders --> GetDesc
    GetDesc --> WriteEntry
    WriteEntry --> MoveTemp
    
    style GetDesc fill:#e8e8e8
    style MoveTemp fill:#90EE90
```

**Diagram:** Index generation workflow showing function calls and file operations

The `create_index()` function:
1. Preserves descriptions from the existing `index.yml` using `get_existing_description()`
2. Scans for all `.md` files in `agent-os/standards/`
3. Generates entries with preserved or placeholder descriptions
4. Writes atomically to avoid corruption during concurrent operations

**Sources:** [scripts/project-install.sh:278-382](), [scripts/project-install.sh:299-327]()

---

## Standards Syncing Between Base and Projects

### Syncing Workflow

Agent OS enables bidirectional standards flow:

| Direction | Purpose | Mechanism |
|-----------|---------|-----------|
| **Base → Project** | Install shared standards | `project-install.sh` |
| **Project → Base** | Share discovered patterns | Manual sync script (planned) |

```mermaid
flowchart LR
    Base["~/agent-os/profiles/<br/>default/standards/<br/>rails/standards/"]
    
    Project1["project-a/<br/>agent-os/standards/"]
    
    Project2["project-b/<br/>agent-os/standards/"]
    
    Discover["/discover-standards<br/>Finds new patterns"]
    
    SyncScript["Sync Script<br/>(manual copy)"]
    
    Base -->|"project-install.sh"| Project1
    Base -->|"project-install.sh"| Project2
    
    Discover --> Project1
    Discover --> Project2
    
    Project1 -.->|"sync to base"| SyncScript
    Project2 -.->|"sync to base"| SyncScript
    SyncScript -.->|"update"| Base
    
    style Base fill:#FFE4B5
    style Project1 fill:#90EE90
    style Project2 fill:#90EE90
```

**Diagram:** Bidirectional standards flow between base and project installations

### Manual Sync Procedure

To sync discovered standards from a project back to the base installation:

```bash
# Navigate to standards directory
cd /path/to/project/agent-os/standards

# Identify standards to sync (example: api/new-pattern.md)
# Copy to appropriate base profile
cp api/new-pattern.md ~/agent-os/profiles/default/standards/api/

# Optional: Add to custom profile instead
cp api/new-pattern.md ~/agent-os/profiles/rails/standards/api/
```

After syncing standards to base profiles, they become available to all new project installations using that profile.

**Sources:** Diagram 1 and Diagram 3 from system architecture overview

---

## Directory Structure During Updates

### File Path Resolution

```mermaid
graph TD
    subgraph "Base Installation"
        BaseConfig["~/agent-os/config.yml"]
        BaseProfiles["~/agent-os/profiles/default/<br/>~/agent-os/profiles/rails/"]
        BaseCommands["~/agent-os/commands/agent-os/"]
    end
    
    subgraph "Project Installation"
        ProjectStandards["agent-os/standards/"]
        ProjectIndex["agent-os/standards/index.yml"]
        ProjectCommands[".claude/commands/agent-os/"]
    end
    
    subgraph "Update Operations"
        CommandsOnlyFlag["--commands-only flag<br/>COMMANDS_ONLY=true"]
        FullRefresh["No flags<br/>Full reinstall"]
        ProfileChange["--profile flag<br/>Switch inheritance chain"]
    end
    
    BaseConfig -.->|"get_yaml_value()<br/>get_profile_inherits_from()"| BaseProfiles
    
    CommandsOnlyFlag --> BaseCommands
    BaseCommands -->|"install_commands()"| ProjectCommands
    
    FullRefresh --> BaseProfiles
    BaseProfiles -->|"install_standards()<br/>get_profile_inheritance_chain()"| ProjectStandards
    ProjectStandards -->|"create_index()"| ProjectIndex
    
    ProfileChange --> BaseProfiles
    
    style BaseConfig fill:#FFE4B5
    style ProjectStandards fill:#90EE90
    style ProjectIndex fill:#87CEEB
```

**Diagram:** File system paths and functions during update operations

**Sources:** [scripts/project-install.sh:10-13](), [scripts/project-install.sh:196-202](), [scripts/project-install.sh:384-390]()

---

## Update Best Practices

### When to Use Commands-Only

Use `--commands-only` when:
- You have project-specific standards discovered via `/discover-standards`
- You want to preserve customizations to inherited standards
- You only need updated command definitions
- Multiple team members have contributed to local standards

### When to Use Full Refresh

Use full refresh (no flags) when:
- Starting with a clean standards slate
- Base profile standards have been significantly updated
- Switching to a different profile entirely
- Resolving conflicts between local and base standards

### Index Regeneration

The index is automatically updated during installation, but you can manually regenerate it:

```bash
# From within your AI tool (Claude, Cursor, etc)
/index-standards
```

This scans `agent-os/standards/` and rebuilds `index.yml` while preserving any manually-added descriptions.

### Handling Merge Conflicts

When local standards conflict with base standards:

1. **Before refresh:** Back up critical local standards
   ```bash
   cp -r agent-os/standards agent-os/standards.backup
   ```

2. **After refresh:** Review changes
   ```bash
   diff -r agent-os/standards.backup agent-os/standards
   ```

3. **Restore selectively:** Copy back important local standards
   ```bash
   cp agent-os/standards.backup/custom/pattern.md agent-os/standards/custom/
   ```

4. **Rebuild index:** Run `/index-standards` to catalog the merged state

**Sources:** [scripts/project-install.sh:164-189]()

---

## Verbose Mode

For detailed output during updates, use the `--verbose` flag:

```bash
~/agent-os/scripts/project-install.sh --verbose
```

This enables verbose logging via `print_verbose()` which outputs detailed information about:
- Directory creation operations
- File copy operations
- Profile inheritance chain resolution
- Standards source tracking

Verbose output is sent to stderr and prefixed with `[VERBOSE]`:

**Sources:** [scripts/common-functions.sh:54-59](), [scripts/common-functions.sh:188-191](), [scripts/common-functions.sh:199-201]()

---

## Common Update Scenarios

### Scenario 1: New Commands Available

```bash
# Update commands only, preserve standards
cd ~/my-project
~/agent-os/scripts/project-install.sh --commands-only
```

### Scenario 2: Base Profile Updated

```bash
# Full refresh to get latest standards
cd ~/my-project
~/agent-os/scripts/project-install.sh
# Confirm overwrite prompt: y
```

### Scenario 3: Switch from Default to Rails Profile

```bash
# Change profile and refresh everything
cd ~/my-rails-project
~/agent-os/scripts/project-install.sh --profile rails
```

### Scenario 4: Share Discovered Pattern

```bash
# After discovering a useful pattern
cd ~/my-project
# Copy to base profile
cp agent-os/standards/api/graphql-schema.md \
   ~/agent-os/profiles/default/standards/api/
   
# Now available for new projects
cd ~/new-project
~/agent-os/scripts/project-install.sh
```

**Sources:** [scripts/project-install.sh:30-48](), [scripts/project-install.sh:417-474]()

---

# Page: Standards System

# Standards System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The Standards System is the core of Agent OS v3.0, providing a comprehensive workflow for discovering, cataloging, and injecting project-specific patterns and conventions into AI development contexts. This system enables teams to extract tribal knowledge from codebases, maintain it as documented standards, and intelligently inject those standards where needed—whether in conversations, Plan Mode sessions, Claude Skills, or custom prompts.

The Standards System consists of three primary commands that work together:
- `/discover-standards` — Extract patterns from codebases and document them
- `/index-standards` — Catalog standards with descriptions for intelligent matching
- `/inject-standards` — Context-aware injection into any AI tool or prompt

For information on using standards during feature planning, see [Shaping Specifications](#5.2). For details on the profile inheritance system that organizes standards, see [Profile System and Inheritance](#2.4).

---

## Standards Overview

### What Are Standards

Standards are concise markdown documents that capture project-specific patterns, conventions, and tribal knowledge. They are stored in `.agent-os/standards/` and organized by domain (e.g., `api/`, `database/`, `frontend/`). Each standard documents a single pattern or convention with minimal words—designed to be scannable by AI agents without bloating context windows.

Example standards structure:
```
.agent-os/standards/
├── index.yml                    # Catalog with descriptions for matching
├── api/
│   ├── response-format.md       # API response envelope structure
│   ├── error-handling.md        # Error codes and exception patterns
│   └── authentication.md        # Auth middleware patterns
├── database/
│   ├── migrations.md            # Migration naming and structure
│   └── queries.md               # Query optimization patterns
└── frontend/
    ├── components.md            # React component conventions
    └── state-management.md      # Redux/state patterns
```

Standards differ from traditional documentation because they:
- **Lead with rules** — State what to do first, explain why second
- **Use code examples** — Show, don't tell
- **Stay concise** — Every word costs tokens in AI context
- **Focus on the non-obvious** — Document tribal knowledge, not framework defaults

**Sources:** [commands/agent-os/discover-standards.md:166-197](), [CHANGELOG.md:6-42]()

### The Standards Workflow

The three core commands form a continuous workflow:

```mermaid
graph LR
    subgraph "Discovery Phase"
        Codebase["Existing Codebase"]
        Discover["/discover-standards"]
        Standards["standards/*.md files"]
    end
    
    subgraph "Cataloging Phase"
        Index["/index-standards"]
        IndexYML["standards/index.yml"]
    end
    
    subgraph "Injection Phase"
        Inject["/inject-standards"]
        Context["AI Context<br/>Conversation, Plan, Skill"]
    end
    
    Codebase --> Discover
    Discover --> Standards
    Standards --> Index
    Index --> IndexYML
    IndexYML --> Inject
    Standards --> Inject
    Inject --> Context
    
    style Discover fill:#d4edda
    style Index fill:#fff3cd
    style Inject fill:#cce5ff
```

**Key workflow characteristics:**
- **Iterative** — Discover new patterns as the codebase evolves
- **Self-documenting** — Standards become the source of truth for project conventions
- **Context-aware** — Injection adapts to whether you're in conversation, planning, or building skills
- **Tool-agnostic** — Works with Claude Code, Cursor, or any AI coding tool

**Sources:** [CHANGELOG.md:24-27](), [commands/agent-os/discover-standards.md:1-4]()

### Standards vs. Documentation

| Aspect | Standards | Traditional Documentation |
|--------|-----------|---------------------------|
| **Audience** | AI agents (optimized for context windows) | Human developers |
| **Length** | Minimal—typically under 50 lines | Comprehensive—pages of detail |
| **Format** | Rules + code examples | Explanations + tutorials |
| **Scope** | Single pattern or convention | Complete feature or system |
| **Update frequency** | Continuous as patterns evolve | Periodic with major changes |
| **Discovery method** | AI-assisted pattern analysis | Manual writing |

**Sources:** [commands/agent-os/discover-standards.md:166-197]()

---

## Profile System

### Profile Structure

A profile is a directory containing a complete configuration for a project type. The default profile structure is:

```
profiles/default/
├── profile-config.yml (optional, used for custom profiles)
├── standards/
│   ├── tech-stack.md
│   ├── best-practices.md
│   └── code-style/
│       ├── css-style.md
│       ├── html-style.md
│       └── javascript-style.md
├── roles/
│   ├── implementers.yml
│   └── verifiers.yml
├── workflows/
│   ├── planning/
│   ├── specification/
│   └── implementation/
├── commands/
│   ├── single-agent/
│   └── multi-agent/
└── agents/
    ├── spec-writer.md
    ├── implementer-template.md
    └── verifier-template.md
```

**Sources:** [CHANGELOG.md:143-160]()

### Profile Configuration File

Custom profiles use `profile-config.yml` to define inheritance and exclusions:

```yaml
inherits_from: default
exclude_inherited_files:
  - standards/tech-stack.md
  - workflows/planning/*
  - agents/spec-writer.md
```

| Configuration Key | Type | Purpose |
|------------------|------|---------|
| `inherits_from` | string | Parent profile to inherit from (typically "default") |
| `exclude_inherited_files` | array | File patterns to exclude from parent profile |

**Sources:** [common-functions.sh:536-547]()

### Profile Inheritance Mechanism

```mermaid
graph TB
    subgraph "Profile Chain"
        CustomProfile["profiles/rails/<br/>profile-config.yml"]
        DefaultProfile["profiles/default/<br/>no profile-config.yml"]
    end
    
    subgraph "get_profile_file() Resolution"
        CheckCustom["Check profiles/rails/standards/tech-stack.md"]
        CustomExists{"File exists?"}
        CheckConfig["Load profiles/rails/profile-config.yml"]
        ParseInherits["Parse inherits_from: default"]
        CheckExcluded["Check exclude_inherited_files"]
        IsExcluded{"Pattern matches?"}
        CheckDefault["Check profiles/default/standards/tech-stack.md"]
        DefaultExists{"File exists?"}
        ReturnPath["Return file path"]
        ReturnEmpty["Return empty"]
    end
    
    subgraph "Exclusion Checking"
        ExclusionPatterns["Exclusion patterns:<br/>- standards/tech-stack.md<br/>- workflows/planning/*"]
        MatchPattern["match_pattern() function"]
    end
    
    CustomProfile --> CheckCustom
    CheckCustom --> CustomExists
    CustomExists -->|Yes| ReturnPath
    CustomExists -->|No| CheckConfig
    CheckConfig --> ParseInherits
    ParseInherits --> CheckExcluded
    CheckExcluded --> IsExcluded
    ExclusionPatterns --> MatchPattern
    MatchPattern --> IsExcluded
    IsExcluded -->|Yes| ReturnEmpty
    IsExcluded -->|No| CheckDefault
    CheckDefault --> DefaultExists
    DefaultExists -->|Yes| ReturnPath
    DefaultExists -->|No| ReturnEmpty
    DefaultProfile --> CheckDefault
```

**Sources:** [common-functions.sh:508-565]()

The `get_profile_file()` function implements inheritance resolution:

1. **Check current profile**: Look for the requested file in the current profile directory
2. **Load profile config**: If file not found, load `profile-config.yml` to determine parent profile
3. **Check exclusions**: Verify the file path doesn't match any `exclude_inherited_files` patterns using `match_pattern()`
4. **Recurse to parent**: If not excluded, repeat the process for the parent profile
5. **Circular detection**: Track visited profiles to prevent infinite loops

**Sources:** [common-functions.sh:508-565]()

### Exclusion Pattern Matching

The `match_pattern()` function supports wildcard patterns in exclusion lists:

- `standards/tech-stack.md` - Exact file match
- `workflows/planning/*` - All files in directory (single level)
- `agents/**` - All files in directory tree (recursive)

**Sources:** [common-functions.sh:664-677]()

---

## Creating Custom Profiles

### Profile Creation Process

Custom profiles are created in the base installation's `profiles/` directory. The typical workflow:

1. **Create profile directory**: `~/agent-os/profiles/my-profile/`
2. **Create profile config**: `~/agent-os/profiles/my-profile/profile-config.yml`
3. **Override specific files**: Copy and modify only the files you want to customize
4. **Inherit the rest**: All other files are inherited from the default profile

### Profile Configuration Example

```yaml
inherits_from: default
exclude_inherited_files:
  - standards/tech-stack.md
  - workflows/planning/tech-stack-definition
```

This configuration:
- Inherits all files from the `default` profile
- Excludes the default `tech-stack.md` (to provide a custom one)
- Excludes the tech-stack-definition workflow (project-specific requirements differ)

**Sources:** [common-functions.sh:536-547](), [CHANGELOG.md:149-160]()

### Profile File Collection

```mermaid
graph TB
    subgraph "get_profile_files() Process"
        Input["Input: profile='rails', subdir='standards'"]
        CollectExclusions["Collect exclusion patterns<br/>from entire inheritance chain"]
        BuildProfileList["Build profile list:<br/>rails → default"]
        
        subgraph "Process Each Profile"
            FindFiles["find profiles/PROFILE/standards -type f"]
            CheckExcluded["Check against all exclusion patterns"]
            CheckDuplicate["Check if already in list"]
            AddToList["Add to output list"]
        end
        
        Output["Sorted unique list of files"]
    end
    
    subgraph "Inheritance Chain Example"
        RailsProfile["profiles/rails/<br/>exclude: standards/tech-stack.md"]
        DefaultProfile["profiles/default/<br/>no exclusions"]
    end
    
    Input --> CollectExclusions
    RailsProfile --> CollectExclusions
    DefaultProfile --> CollectExclusions
    CollectExclusions --> BuildProfileList
    BuildProfileList --> FindFiles
    FindFiles --> CheckExcluded
    CheckExcluded --> CheckDuplicate
    CheckDuplicate --> AddToList
    AddToList --> Output
```

**Sources:** [common-functions.sh:567-662]()

The `get_profile_files()` function collects all files from a profile and its ancestors:

1. **Collect exclusions**: Walk the inheritance chain to gather all `exclude_inherited_files` patterns
2. **Build profile list**: Create ordered list from most specific to most general (e.g., `rails → default`)
3. **Process in order**: For each profile, find all matching files
4. **Apply exclusions**: Skip files matching any exclusion pattern
5. **Deduplicate**: Skip files already added (specific profile overrides parent)
6. **Return sorted list**: Output unique, sorted file list

**Sources:** [common-functions.sh:567-662]()

### Custom Profile Usage

To use a custom profile during project installation:

```bash
~/agent-os/scripts/project-install.sh --profile=rails
```

To set a default profile for all new projects, edit the base installation's `config.yml`:

```yaml
profile: rails
```

**Sources:** [CHANGELOG.md:149-160]()

---

## Workflow Templates

### Workflow Template System

Workflow templates are reusable instruction components stored in the `workflows/` directory. They enable modular composition of agent instructions and can be nested recursively.

Workflows are organized by phase:

```
workflows/
├── planning/
│   ├── gather-requirements.md
│   ├── tech-stack-definition.md
│   └── roadmap-creation.md
├── specification/
│   ├── spec-research.md
│   ├── spec-writing.md
│   └── task-list-creation.md
└── implementation/
    ├── tdd-workflow.md
    ├── task-execution.md
    └── verification.md
```

**Sources:** [CHANGELOG.md:274-277]()

### Workflow Reference Syntax

Workflows are referenced in agent and command templates using double-brace syntax:

```markdown
{{workflows/planning/gather-requirements}}
{{workflows/specification/spec-writing}}
{{workflows/implementation/tdd-workflow}}
```

References can be nested - a workflow can include other workflows.

**Sources:** [common-functions.sh:692-769]()

### Workflow Compilation Process

```mermaid
graph TB
    subgraph "Template with Workflow Reference"
        Template["agent or command template:<br/>{{workflows/implementation/tdd-workflow}}"]
    end
    
    subgraph "process_workflows() Execution"
        ParseWorkflows["grep -o '{{workflows/[^}]*}}'<br/>Extract all workflow references"]
        LoopRefs["Loop through each reference"]
        CheckCircular["Check processed_files list<br/>for circular references"]
        GetFile["get_profile_file(profile, 'workflows/PATH.md')"]
        LoadContent["cat workflow_file"]
        RecursiveCall["process_workflows(content, ...)<br/>Process nested workflows"]
        SafeReplace["perl script replacement<br/>Preserve newlines and special chars"]
    end
    
    subgraph "Workflow File Resolution"
        CheckProfile["Check profiles/PROFILE/workflows/"]
        CheckDefault["Check profiles/default/workflows/"]
        FallbackWarning["Insert warning if not found"]
    end
    
    Template --> ParseWorkflows
    ParseWorkflows --> LoopRefs
    LoopRefs --> CheckCircular
    CheckCircular -->|Not circular| GetFile
    CheckCircular -->|Circular| FallbackWarning
    GetFile --> CheckProfile
    CheckProfile --> CheckDefault
    CheckDefault --> LoadContent
    LoadContent --> RecursiveCall
    RecursiveCall --> SafeReplace
```

**Sources:** [common-functions.sh:692-769]()

The `process_workflows()` function handles recursive workflow expansion:

1. **Extract references**: Use `grep` to find all `{{workflows/...}}` patterns
2. **Iterate references**: Process each workflow reference sequentially
3. **Check circular refs**: Maintain `processed_files` list to detect infinite recursion
4. **Resolve file**: Call `get_profile_file()` to locate workflow considering inheritance
5. **Load content**: Read workflow file contents
6. **Recursive processing**: Call `process_workflows()` on the loaded content to handle nested workflows
7. **Safe replacement**: Use `perl` script to replace reference with content, preserving newlines and special characters

**Sources:** [common-functions.sh:692-769]()

### Workflow Template Best Practices

| Practice | Rationale |
|----------|-----------|
| Keep workflows focused | Single responsibility makes them more reusable |
| Use descriptive names | Path should indicate purpose: `workflows/specification/task-list-creation.md` |
| Avoid circular references | The compilation process will skip circular refs but issue warnings |
| Document inputs/outputs | Workflows should specify what context they expect |
| Test with both modes | Ensure workflows work in single-agent and multi-agent modes |

**Sources:** [CHANGELOG.md:274-277](), [common-functions.sh:709-711]()

### Creating Custom Workflows

To create a custom workflow:

1. **Choose location**: Create file in appropriate phase directory: `workflows/planning/`, `workflows/specification/`, or `workflows/implementation/`
2. **Write instructions**: Use markdown format with clear, step-by-step instructions
3. **Reference standards**: Include `{{standards/...}}` references where needed
4. **Compose workflows**: Reference other workflows using `{{workflows/...}}`
5. **Test compilation**: Run project installation or update to verify compilation

Example workflow structure:

```markdown
# Workflow: Custom Feature Planning

## Prerequisites
- Mission document exists
- Tech stack is defined

## Process

1. Review existing codebase structure
2. {{workflows/planning/gather-requirements}}
3. Document feature scope
4. Create technical approach

## Output
- Feature planning document in specs/[feature-name]/planning/
```

**Sources:** [common-functions.sh:692-769]()

---

## Standards and Profile Configuration Reference

### Configuration Hierarchy

Standards and profile selections follow a three-tier hierarchy:

| Level | Location | Priority | Purpose |
|-------|----------|----------|---------|
| Command-line | Script arguments | Highest | Override for specific installation |
| Project config | `agent-os/config.yml` | Medium | Project-specific settings |
| Base config | `~/agent-os/config.yml` | Lowest | System-wide defaults |

**Sources:** [common-functions.sh:1068-1086]()

### Key Configuration Functions

```mermaid
graph LR
    subgraph "Configuration Loading"
        load_base_config["load_base_config()<br/>Reads ~/agent-os/config.yml"]
        load_project_config["load_project_config()<br/>Reads PROJECT/agent-os/config.yml"]
        validate_config["validate_config()<br/>Checks modes and profile existence"]
    end
    
    subgraph "Profile Resolution"
        get_profile_file["get_profile_file(profile, file, base_dir)<br/>Resolves single file with inheritance"]
        get_profile_files["get_profile_files(profile, base_dir, subdir)<br/>Collects all files with inheritance"]
        match_pattern["match_pattern(path, pattern)<br/>Wildcard matching for exclusions"]
    end
    
    subgraph "Standards Processing"
        get_role_standards["get_role_standards(yaml, role_type, role_id)<br/>Extracts standards list from role YAML"]
        process_standards["process_standards(content, base_dir, profile, patterns)<br/>Resolves and generates @agent-os paths"]
    end
    
    subgraph "Template Compilation"
        process_workflows["process_workflows(content, base_dir, profile, processed)<br/>Recursive workflow expansion"]
        compile_agent["compile_agent(source, dest, base_dir, profile, role_data)<br/>Full compilation pipeline"]
        compile_command["compile_command(source, dest, base_dir, profile)<br/>Command compilation wrapper"]
    end
    
    load_base_config --> validate_config
    load_project_config --> validate_config
    validate_config --> get_profile_file
    get_profile_file --> get_role_standards
    get_role_standards --> process_standards
    process_standards --> compile_agent
    process_workflows --> compile_agent
    compile_agent --> compile_command
```

**Sources:** [common-functions.sh:508-565](), [common-functions.sh:567-662](), [common-functions.sh:664-677](), [common-functions.sh:329-422](), [common-functions.sh:772-804](), [common-functions.sh:692-769](), [common-functions.sh:806-947](), [common-functions.sh:949-957]()

### YAML Parsing Functions

Agent OS includes robust YAML parsing that handles various formatting styles:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `get_yaml_value()` | Extract simple key-value pairs | Handles quotes, variable spacing, tabs |
| `get_yaml_array()` | Extract array items | Variable indentation, nested arrays |
| `parse_role_yaml()` | Extract role data | Multi-level nesting, field-specific extraction |
| `get_role_standards()` | Extract standards list from role | Flat list format, flexible parsing |

**Sources:** [common-functions.sh:96-138](), [common-functions.sh:140-203](), [common-functions.sh:205-327](), [common-functions.sh:329-422]()

---

# Page: Discovering Standards

# Discovering Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This page explains how to use the `/discover-standards` command to extract tribal knowledge from a codebase and document it as concise, reusable standards. For information about cataloging discovered standards, see [Indexing Standards](#4.2). For information about using discovered standards in development, see [Injecting Standards](#4.3).

## Purpose and Scope

The `/discover-standards` command analyzes existing code to identify patterns that should be documented as standards. It guides users through an interactive process of selecting focus areas, analyzing code, confirming patterns, and creating standard files in `agent-os/standards/`. The command handles the complete workflow from pattern discovery through index updates.

Sources: [commands/agent-os/discover-standards.md:1-12]()

---

## Command Overview

The `/discover-standards` command operates as an interactive, multi-step process that uses the `AskUserQuestion` tool to guide users through pattern discovery. Unlike passive documentation tools, it actively analyzes code, proposes findings, and creates structured documentation files.

### Core Responsibilities

| Responsibility | Implementation |
|---|---|
| **Focus Area Selection** | Analyzes codebase structure to identify major areas (API, database, UI, etc.) or uses user-specified area |
| **Pattern Analysis** | Reads 5-10 representative files to identify unusual, opinionated, tribal, or consistent patterns |
| **Interactive Confirmation** | Presents findings and asks user to select which patterns to document |
| **Standard Creation** | Generates concise markdown files in appropriate subdirectories |
| **Index Management** | Updates `agent-os/standards/index.yml` with new entries |
| **Iterative Discovery** | Offers to continue with additional areas after completing one |

Sources: [commands/agent-os/discover-standards.md:11-66]()

---

## Workflow State Machine

The discover-standards command follows a strict sequential workflow with user confirmation at each decision point:

```mermaid
stateMachine-v2
    [*] --> DetermineFocus
    DetermineFocus --> AnalyzeFindings: "Area selected"
    AnalyzeFindings --> UserSelection: "Present patterns"
    UserSelection --> AskWhy: "Pattern confirmed"
    UserSelection --> OfferContinue: "Skip this area"
    AskWhy --> DraftStandard: "User answered"
    DraftStandard --> ConfirmDraft: "Show draft"
    ConfirmDraft --> CreateFile: "Approved"
    ConfirmDraft --> DraftStandard: "Edit requested"
    CreateFile --> CheckMoreStandards: "File created"
    CheckMoreStandards --> AskWhy: "More selected patterns"
    CheckMoreStandards --> UpdateIndex: "All patterns done"
    UpdateIndex --> OfferContinue: "Index updated"
    OfferContinue --> DetermineFocus: "Continue"
    OfferContinue --> [*]: "Done"
```

**Key Characteristics:**
- Each standard completes the full `Ask Why → Draft → Confirm → Create` cycle before proceeding to the next
- User can abort at multiple points: skip area, skip individual standards, or finish after any area
- Index update happens only after all selected standards are created

Sources: [commands/agent-os/discover-standards.md:12-262]()

---

## Step-by-Step Process

### Step 1: Determine Focus Area

The command either uses a user-specified area from the command invocation or analyzes the codebase to suggest areas.

**When no area is specified:**

1. Analyze codebase structure using directory scanning and file type detection
2. Identify 3-5 major areas with examples:
   - **Frontend areas:** UI components, styling/CSS, state management, forms, routing
   - **Backend areas:** API routes, database/models, authentication, background jobs
   - **Cross-cutting:** Error handling, validation, testing, naming conventions, file structure
3. Present areas using `AskUserQuestion` tool with format:

```markdown
I've identified these areas in your codebase:

1. **API Routes** (src/api/) — Request handling, response formats
2. **Database** (src/models/, src/db/) — Models, queries, migrations
3. **React Components** (src/components/) — UI patterns, props, state
4. **Authentication** (src/auth/) — Login, sessions, permissions

Which area should we focus on for discovering standards?
```

The command waits for user response before proceeding.

Sources: [commands/agent-os/discover-standards.md:13-37]()

### Step 2: Analyze and Present Findings

Once an area is determined, the command analyzes code to identify documentable patterns:

**Analysis Process:**

1. Read 5-10 representative files in the target area
2. Identify patterns matching these criteria:

| Criterion | Description | Example |
|---|---|---|
| **Unusual/Unconventional** | Not standard framework/library patterns | Custom error envelope instead of standard HTTP status codes |
| **Opinionated** | Specific choices that could have gone differently | Cursor-based pagination instead of offset-based |
| **Tribal** | Knowledge a new developer wouldn't know without being told | Internal error code system (AUTH_001, DB_002) |
| **Consistent** | Patterns repeated across multiple files | All API responses use `{ success, data, error }` structure |

3. Present findings using `AskUserQuestion`:

```markdown
I analyzed [area] and found these potential standards worth documenting:

1. **API Response Envelope** — All responses use { success, data, error } structure
2. **Error Codes** — Custom error codes like AUTH_001, DB_002 with specific meanings
3. **Pagination Pattern** — Cursor-based pagination with consistent param names

Which would you like to document?

Options:
- "Yes, all of them"
- "Just 1 and 3"
- "Add: [your suggestion]"
- "Skip this area"
```

Sources: [commands/agent-os/discover-standards.md:39-68]()

### Step 3: Ask Why, Then Draft Each Standard

**Critical implementation detail:** The command processes one standard at a time through the complete loop. It does NOT batch questions upfront.

**For each selected standard:**

1. **Ask 1-2 clarifying questions** about the "why" using `AskUserQuestion`
2. **Wait for user response**
3. **Draft the standard** incorporating the answer
4. **Confirm with user** before creating the file
5. **Create the file** if approved
6. **Then move to next standard**

**Example clarifying questions:**

```markdown
For the Response Envelope pattern:
- What problem does this solve? Why not return raw data?
- Are there any endpoints that don't use this pattern?
```

This ensures the documented standard captures the rationale, not just the pattern.

Sources: [commands/agent-os/discover-standards.md:70-86](), [commands/agent-os/discover-standards.md:198-261]()

### Step 4: Create the Standard File

After completing the Q&A and confirmation for a standard:

**File Creation Process:**

1. **Determine folder** - Create if needed from standard categories:
   - `api/`, `database/`, `javascript/`, `css/`, `backend/`, `testing/`, `global/`

2. **Check for existing files** - If a related standard exists, append to it instead of creating a new file

3. **Draft content and confirm:**

```markdown
Here's the draft for api/response-format.md:

---
# API Response Format

All API responses use this envelope:

\`\`\`json
{ "success": true, "data": { ... } }
{ "success": false, "error": { "code": "...", "message": "..." } }
\`\`\`

- Never return raw data without the envelope
- Error responses must include both code and message
- Success responses omit the error field entirely
---

Create this file? (yes / edit: [your changes] / skip)
```

4. **Create or update** the file at `agent-os/standards/[folder]/[filename].md`

5. **Repeat** for next selected standard

Sources: [commands/agent-os/discover-standards.md:88-122]()

### Step 5: Update the Index

After all standards are created, the command updates `agent-os/standards/index.yml`:

**Index Update Process:**

1. Scan `agent-os/standards/` for all `.md` files
2. For each new file without an index entry, use `AskUserQuestion`:

```markdown
New standard needs an index entry:
  File: api/response-format.md

Suggested description: "API response envelope structure and error format"

Accept this description? (yes / or type a better one)
```

3. Update `agent-os/standards/index.yml` with alphabetized entries:

```yaml
api:
  response-format:
    description: API response envelope structure and error format
```

The index is alphabetized by folder, then by filename within each folder.

Sources: [commands/agent-os/discover-standards.md:124-148]()

### Step 6: Offer to Continue

After completing an area, the command offers to continue:

```markdown
Standards created for [area]:
- api/response-format.md
- api/error-codes.md

Would you like to discover standards in another area, or are we done?
```

If the user chooses to continue, the workflow returns to Step 1.

Sources: [commands/agent-os/discover-standards.md:150-159]()

---

## File Path Resolution

The command writes to specific locations in the `.agent-os/` directory structure:

```mermaid
graph TD
    Command["discover-standards command"]
    Analyze["Analyze codebase<br/>src/, lib/, components/"]
    Determine["Determine folder<br/>api, database, global, etc."]
    Create["Create standard file"]
    Update["Update index"]
    
    StandardsDir["agent-os/standards/"]
    FolderDir["agent-os/standards/[folder]/"]
    StandardFile["agent-os/standards/[folder]/[name].md"]
    IndexFile["agent-os/standards/index.yml"]
    
    Command --> Analyze
    Analyze --> Determine
    Determine --> Create
    Create --> Update
    
    StandardsDir --> FolderDir
    FolderDir --> StandardFile
    StandardsDir --> IndexFile
    
    Create -.->|"writes"| StandardFile
    Update -.->|"updates"| IndexFile
```

**Directory Structure Created:**

```
agent-os/
└── standards/
    ├── index.yml              # Catalog of all standards
    ├── api/
    │   ├── response-format.md
    │   └── error-codes.md
    ├── database/
    │   └── migrations.md
    └── global/
        └── naming.md
```

Sources: [commands/agent-os/discover-standards.md:161-164]()

---

## Concise Writing Guidelines

Standards are injected into AI context windows, so conciseness is critical. The command enforces these rules when drafting standards:

### Writing Rules

| Rule | Rationale |
|---|---|
| **Lead with the rule** | State what to do first, explain why second (if needed) |
| **Use code examples** | Show, don't tell - code is more concise than prose |
| **Skip the obvious** | Don't document what the code already makes clear |
| **One standard per concept** | Don't combine unrelated patterns |
| **Bullet points over paragraphs** | Scannable beats readable for AI consumption |

### Good Example

```markdown
# Error Responses

Use error codes: `AUTH_001`, `DB_001`, `VAL_001`

\`\`\`json
{ "success": false, "error": { "code": "AUTH_001", "message": "..." } }
\`\`\`

- Always include both code and message
- Log full error server-side, return safe message to client
```

### Bad Example (Too Verbose)

```markdown
# Error Handling Guidelines

When an error occurs in our application, we have established a consistent 
pattern for how errors should be formatted and returned to the client. 
This helps maintain consistency across our API and makes it easier for 
frontend developers to handle errors appropriately...
[continues for 3 more paragraphs]
```

The command uses this guidance when drafting standards to ensure token efficiency.

Sources: [commands/agent-os/discover-standards.md:166-196]()

---

## Integration with AskUserQuestion Tool

The `/discover-standards` command uses the `AskUserQuestion` tool at every user interaction point. This is not optional - it's a required implementation detail specified in the command file.

**AskUserQuestion Usage Points:**

```mermaid
graph LR
    Start["Command invoked"]
    Q1["AskUserQuestion:<br/>Select area"]
    Q2["AskUserQuestion:<br/>Select patterns"]
    Q3["AskUserQuestion:<br/>Why this pattern?"]
    Q4["AskUserQuestion:<br/>Confirm draft"]
    Q5["AskUserQuestion:<br/>Confirm description"]
    Q6["AskUserQuestion:<br/>Continue?"]
    
    Start --> Q1
    Q1 --> Q2
    Q2 --> Q3
    Q3 --> Q4
    Q4 --> Q5
    Q5 --> Q6
    Q6 -.->|"yes"| Q1
    Q6 --> End["Complete"]
```

**Key Implementation Note:** The command file explicitly states "Always use AskUserQuestion tool when asking the user anything" and "Offer suggestions — Present options the user can confirm, choose between, or correct."

This ensures:
- Users make explicit decisions rather than the AI making assumptions
- All interactions follow a consistent question-and-confirmation pattern
- The user can correct or adjust suggestions at any point

Sources: [commands/agent-os/discover-standards.md:6-9]()

---

## Pattern Identification Logic

When analyzing code, the command looks for specific pattern characteristics:

```mermaid
graph TD
    ReadFile["Read file in<br/>target area"]
    CheckUnusual{"Unusual or<br/>unconventional?"}
    CheckOpinionated{"Opinionated<br/>choice?"}
    CheckTribal{"Tribal<br/>knowledge?"}
    CheckConsistent{"Consistent<br/>across files?"}
    
    DocumentPattern["Include in<br/>findings"]
    SkipPattern["Skip pattern"]
    
    ReadFile --> CheckUnusual
    CheckUnusual -->|"yes"| DocumentPattern
    CheckUnusual -->|"no"| CheckOpinionated
    CheckOpinionated -->|"yes"| DocumentPattern
    CheckOpinionated -->|"no"| CheckTribal
    CheckTribal -->|"yes"| DocumentPattern
    CheckTribal -->|"no"| CheckConsistent
    CheckConsistent -->|"yes"| DocumentPattern
    CheckConsistent -->|"no"| SkipPattern
```

**Pattern Examples by Type:**

| Type | Example Pattern | Why Document It |
|---|---|---|
| Unusual | Custom response envelope instead of raw HTTP responses | Non-standard approach that won't be obvious to new developers |
| Opinionated | Cursor-based pagination when offset-based is more common | Specific architectural choice with implications |
| Tribal | Error codes like `AUTH_001`, `DB_002` | Internal convention not documented in framework |
| Consistent | All components use same props structure | Repeated pattern that should be followed |

Sources: [commands/agent-os/discover-standards.md:44-48]()

---

## Example: Complete Discovery Session

Here's a full walkthrough of discovering standards in an API area:

### Session Flow

**1. Area Selection:**

```
User runs: /discover-standards

Agent: I've identified these areas in your codebase:
1. **API Routes** (src/api/) — Request handling, response formats
2. **Database** (src/models/) — Models, queries, migrations
3. **Authentication** (src/auth/) — Login, sessions

Which area should we focus on?

User: 1
```

**2. Present Findings:**

```
Agent: I analyzed API Routes and found these patterns:
1. **Response Envelope** — All responses use { success, data, error }
2. **Error Codes** — Custom codes like AUTH_001

Which would you like to document?

User: Both
```

**3. First Standard - Ask Why:**

```
Agent: For the Response Envelope pattern:
- What problem does this solve? Why not return raw data?
- Are there any endpoints that don't use this pattern?

User: Frontend always knows where to find data. All endpoints use it.
```

**4. First Standard - Draft and Confirm:**

```
Agent: Here's the draft for api/response-envelope.md:

---
# Response Envelope

All API responses use this structure:
\`\`\`json
{ "success": true, "data": { ... } }
{ "success": false, "error": { ... } }
\`\`\`

- Frontend checks `success` first, then reads `data` or `error`
- No exceptions — every endpoint uses this format
---

Create this file?

User: Yes
```

**5. Create File and Move to Next Standard:**

```
Agent: [Creates agent-os/standards/api/response-envelope.md]

For the Error Codes pattern:
- What's the naming convention for codes?
- Where should new error codes be documented?

User: Format is AREA_NUMBER like AUTH_001. We keep a list in the wiki.

[Process continues...]
```

**6. Update Index:**

```
Agent: New standard needs an index entry:
  File: api/response-envelope.md

Suggested description: "API response envelope structure for all endpoints"

Accept this description?

User: Yes
```

**7. Offer to Continue:**

```
Agent: Standards created for API Routes:
- api/response-envelope.md
- api/error-codes.md

Would you like to discover standards in another area, or are we done?

User: Done
```

Sources: [commands/agent-os/discover-standards.md:198-261]()

---

## Output Files Generated

The command creates two types of files:

### Standard Files

**Location:** `agent-os/standards/[folder]/[name].md`

**Structure:**
```markdown
# [Standard Title]

[Brief description of the pattern]

\`\`\`[language]
[Code example showing the pattern]
\`\`\`

- [Bullet point rule 1]
- [Bullet point rule 2]
- [Exception or caveat if any]
```

### Index File

**Location:** `agent-os/standards/index.yml`

**Structure:**
```yaml
folder-name:
  file-name:
    description: Brief description here
```

**Example:**
```yaml
api:
  error-codes:
    description: Error code format and naming conventions
  response-envelope:
    description: API response envelope structure for all endpoints

database:
  migrations:
    description: Migration file structure and rollback patterns
```

Sources: [commands/agent-os/discover-standards.md:161-164](), [commands/agent-os/discover-standards.md:139-145]()

---

## Command Implementation Details

The `/discover-standards` command is implemented as a markdown instruction file that AI agents execute:

**File Location:** [commands/agent-os/discover-standards.md:1-262]()

**Key Implementation Constructs:**

| Construct | Purpose |
|---|---|
| `AskUserQuestion` tool invocations | All user interactions |
| Pattern matching criteria (unusual, opinionated, tribal, consistent) | Pattern identification logic |
| One-at-a-time processing loop | Ensures complete Q&A cycle per standard |
| File path determination logic | Maps patterns to appropriate `standards/` subdirectories |
| Index update procedure | Maintains `index.yml` synchronization |

The command integrates with:
- `/index-standards` - Called implicitly in Step 5 to update the catalog
- `/inject-standards` - Consumes the standards and index created by this command
- `/shape-spec` - Uses discovered standards when planning features

Sources: [commands/agent-os/discover-standards.md:1-262]()

---

## Version History

The `/discover-standards` command was introduced in Agent OS v3.0 as part of the strategic refocus on standards management:

**v3.0 Introduction (2026-01-20):**
- Initial release of `/discover-standards` command
- Core functionality: AI-powered codebase analysis to surface patterns
- Integration with `AskUserQuestion` tool for interactive guidance
- Automatic index updates after standard creation

**Design Philosophy:**
> "Rather than reinvent [spec writing, task breakdown, implementation orchestration], v3 focuses on Agent OS's core strengths: establishing standards, injecting them smartly, and enhancing spec-driven development."

The command represents a shift from full scaffolding (v1-v2) to focused pattern discovery and documentation.

Sources: [CHANGELOG.md:6-42]()

---

# Page: Indexing Standards

# Indexing Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The indexing system maintains a catalog of all standards files in `agent-os/standards/index.yml`. This catalog enables the `/inject-standards` command to suggest relevant standards without reading every file in the repository. Each standard is mapped to a brief description that allows context-based matching.

This page covers the structure of `index.yml`, how the index enables intelligent standard injection, and how to use the `/index-standards` command to rebuild the catalog. For information about creating standards files, see [Discovering Standards](#4.1). For information about using the index to inject standards into context, see [Injecting Standards](#4.3).

---

## The Index File

The standards index is a YAML file located at `agent-os/standards/index.yml`. It serves as a lightweight catalog that maps each standards file to a one-sentence description. This design allows the injection system to scan descriptions without loading full file contents.

**Location**: `agent-os/standards/index.yml`

**Purpose**:
- Enable fast lookup of available standards
- Provide descriptions for context-based matching in auto-suggest mode
- Maintain a single source of truth for the standards catalog

The index is automatically updated by `/discover-standards` when new standards are created, and can be manually rebuilt using `/index-standards`.

Sources: [commands/agent-os/index-standards.md:1-9](), [commands/agent-os/inject-standards.md:60-68]()

---

## Index Structure

The `index.yml` file uses a two-level hierarchy: folder names contain file names, which contain descriptions.

### Basic Format

```yaml
folder-name:
  file-name:
    description: Brief description here
```

### Complete Example

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
```

### Structure Rules

| Rule | Description |
|------|-------------|
| **Alphabetization** | Folders are alphabetized, then files within each folder |
| **File names** | Listed without `.md` extension |
| **Descriptions** | Single sentence, optimized for keyword matching |
| **Root keyword** | `root` represents files in `agent-os/standards/` (not in subfolders) |

**Diagram: Index Structure Mapping to File System**

```mermaid
graph TB
    subgraph "File System"
        StandardsDir["agent-os/standards/"]
        RootFile1["coding-style.md"]
        RootFile2["naming.md"]
        ApiDir["api/"]
        ApiFile1["error-handling.md"]
        ApiFile2["response-format.md"]
        DbDir["database/"]
        DbFile1["migrations.md"]
        
        StandardsDir --> RootFile1
        StandardsDir --> RootFile2
        StandardsDir --> ApiDir
        StandardsDir --> DbDir
        ApiDir --> ApiFile1
        ApiDir --> ApiFile2
        DbDir --> DbFile1
    end
    
    subgraph "index.yml Structure"
        Index["index.yml"]
        RootSection["root:"]
        ApiSection["api:"]
        DbSection["database:"]
        RootEntry1["coding-style:<br/>description: ..."]
        RootEntry2["naming:<br/>description: ..."]
        ApiEntry1["error-handling:<br/>description: ..."]
        ApiEntry2["response-format:<br/>description: ..."]
        DbEntry1["migrations:<br/>description: ..."]
        
        Index --> RootSection
        Index --> ApiSection
        Index --> DbSection
        RootSection --> RootEntry1
        RootSection --> RootEntry2
        ApiSection --> ApiEntry1
        ApiSection --> ApiEntry2
        DbSection --> DbEntry1
    end
    
    RootFile1 -.->|"indexed as"| RootEntry1
    RootFile2 -.->|"indexed as"| RootEntry2
    ApiFile1 -.->|"indexed as"| ApiEntry1
    ApiFile2 -.->|"indexed as"| ApiEntry2
    DbFile1 -.->|"indexed as"| DbEntry1
```

Sources: [commands/agent-os/index-standards.md:66-100]()

---

## Detection and Matching

The index enables context-aware standard suggestions in `/inject-standards` auto-suggest mode. The command analyzes the current work context and matches it against index descriptions to identify relevant standards.

### Matching Process

```mermaid
flowchart TD
    Start["User runs /inject-standards<br/>(no arguments)"]
    ReadIndex["Read index.yml<br/>Load all descriptions"]
    AnalyzeContext["Analyze conversation context<br/>- Work type (API, DB, UI)<br/>- Technologies mentioned<br/>- Current goal"]
    Match["Match context keywords<br/>against index descriptions"]
    Rank["Rank by relevance<br/>Limit to 2-5 suggestions"]
    Present["Present suggestions<br/>via AskUserQuestion"]
    UserConfirm["User confirms selection"]
    ReadFiles["Read actual .md files<br/>for confirmed standards"]
    Inject["Inject standards into context"]
    
    Start --> ReadIndex
    ReadIndex --> AnalyzeContext
    AnalyzeContext --> Match
    Match --> Rank
    Rank --> Present
    Present --> UserConfirm
    UserConfirm --> ReadFiles
    ReadFiles --> Inject
```

### Example: API Development Context

**User context**: "I'm building a new API endpoint for user comments"

**Index matching**:
```yaml
api:
  response-format:
    description: API response envelope structure, status codes
  error-handling:
    description: Error codes, exception handling, error responses
  authentication:
    description: JWT tokens, session management, auth middleware

database:
  queries:
    description: Query patterns, N+1 prevention, eager loading
```

**Matched standards**: `api/response-format`, `api/error-handling`, `database/queries`

**Suggested to user**:
```
Based on your task, these standards may be relevant:

1. **api/response-format** — API response envelope structure, status codes
2. **api/error-handling** — Error codes, exception handling, error responses
3. **database/queries** — Query patterns, N+1 prevention, eager loading

Inject these standards? (yes / just 1 and 3 / add: api/authentication / none)
```

Sources: [commands/agent-os/inject-standards.md:60-91]()

---

## The `/index-standards` Command

The `/index-standards` command rebuilds the catalog by scanning the standards directory and generating or updating `index.yml`.

### Command Workflow

**Diagram: Index Standards Command Flow**

```mermaid
flowchart TD
    Start["Run /index-standards"]
    ScanFiles["Scan agent-os/standards/<br/>Find all .md files<br/>Organize by folder"]
    LoadExisting["Read existing index.yml<br/>(if it exists)"]
    Compare["Compare files vs index<br/>- New files (not indexed)<br/>- Deleted files (stale entries)<br/>- Existing files (already indexed)"]
    
    ProcessNew["For each new file:<br/>1. Read file content<br/>2. Generate description suggestion<br/>3. Ask user to confirm<br/>4. Add to index"]
    RemoveStale["Remove stale entries<br/>(files no longer exist)"]
    PreserveExisting["Keep existing entries<br/>(no changes)"]
    
    WriteIndex["Write updated index.yml<br/>- Alphabetize folders<br/>- Alphabetize files<br/>- Format YAML"]
    Report["Report results:<br/>- New entries added<br/>- Stale entries removed<br/>- Total indexed"]
    
    Start --> ScanFiles
    ScanFiles --> LoadExisting
    LoadExisting --> Compare
    Compare --> ProcessNew
    Compare --> RemoveStale
    Compare --> PreserveExisting
    ProcessNew --> WriteIndex
    RemoveStale --> WriteIndex
    PreserveExisting --> WriteIndex
    WriteIndex --> Report
```

### Step-by-Step Process

**Step 1: Scan for Standards Files**

The command lists all `.md` files in `agent-os/standards/` and subfolders:

```
root/coding-style.md        # Files in root use "root" as folder name
root/naming.md
api/response-format.md
api/error-handling.md
database/migrations.md
```

Sources: [commands/agent-os/index-standards.md:10-23]()

**Step 2: Load Existing Index**

Reads `agent-os/standards/index.yml` to preserve existing descriptions:

```yaml
api:
  response-format:
    description: API response envelope structure and error format
```

Sources: [commands/agent-os/index-standards.md:25-28]()

**Step 3: Identify Changes**

Compares scanned files against the index:

| Category | Description | Action |
|----------|-------------|--------|
| **New files** | Standards files without index entries | Prompt user for description |
| **Deleted files** | Index entries for non-existent files | Remove automatically |
| **Existing files** | Already indexed | Keep unchanged |

Sources: [commands/agent-os/index-standards.md:30-36]()

**Step 4: Handle New Files**

For each new standard, the command:

1. Reads the file content
2. Generates a suggested description
3. Uses `AskUserQuestion` to confirm:

```
New standard needs indexing:
  File: api/response-format.md

Suggested description: "API response envelope structure and error format"

Accept? (yes / or type a better description)
```

**Description guidelines**:
- One short sentence
- Focus on keywords for matching
- Not full documentation (that's in the file itself)

Sources: [commands/agent-os/index-standards.md:38-54]()

**Step 5: Handle Deleted Files**

Stale entries are removed automatically and reported:

```
Removed 2 stale index entries: api/old-pattern.md, testing/deprecated.md
```

Sources: [commands/agent-os/index-standards.md:56-62]()

**Step 6: Write Updated Index**

Generates formatted `index.yml`:

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
```

Sources: [commands/agent-os/index-standards.md:64-100]()

**Step 7: Report Results**

```
Index updated:
  ✓ 2 new entries added
  ✓ 1 stale entry removed
  ✓ 8 entries unchanged

Total: 9 standards indexed
```

Sources: [commands/agent-os/index-standards.md:102-112]()

---

## Root Folder Convention

The keyword `root` has special meaning in the indexing system. It represents standards files that exist directly in `agent-os/standards/` without being in a subfolder.

### File System vs Index Representation

| File System Path | Index Representation |
|------------------|---------------------|
| `agent-os/standards/coding-style.md` | `root/coding-style` |
| `agent-os/standards/naming.md` | `root/naming` |
| `agent-os/standards/api/response-format.md` | `api/response-format` |

### Important Notes

- **Do not create a folder named "root"** — it is a reserved keyword
- Root standards appear first in `index.yml` alphabetically
- When using `/inject-standards root`, it injects all root-level standards
- When using `/inject-standards root/naming`, it injects a specific root-level standard

### Example Usage

```bash
# Inject all standards in root directory
/inject-standards root

# Inject specific root standard
/inject-standards root/coding-style

# Mix root and folder standards
/inject-standards root/naming api/response-format
```

Sources: [commands/agent-os/index-standards.md:16-23](), [commands/agent-os/inject-standards.md:20-26]()

---

## Index Maintenance

### When to Rebuild the Index

| Scenario | Action |
|----------|--------|
| **After manual file creation** | Run `/index-standards` |
| **After deleting standards files** | Run `/index-standards` |
| **Injection suggestions seem wrong** | Run `/index-standards` to resync |
| **After `/discover-standards`** | **Not needed** — automatically runs index update |

Sources: [commands/agent-os/index-standards.md:114-120]()

### What Happens During Rebuild

```mermaid
graph LR
    subgraph "Before Rebuild"
        OldIndex["index.yml<br/>5 entries<br/>2 are stale"]
        FileSystem1["Standards files<br/>4 exist<br/>1 is new"]
    end
    
    subgraph "Rebuild Process"
        Scan["Scan file system"]
        Compare["Compare with index"]
        PromptNew["Prompt for new descriptions"]
        RemoveOld["Remove stale entries"]
    end
    
    subgraph "After Rebuild"
        NewIndex["index.yml<br/>5 entries<br/>All current"]
        FileSystem2["Standards files<br/>5 indexed<br/>All synced"]
    end
    
    OldIndex --> Compare
    FileSystem1 --> Scan
    Scan --> Compare
    Compare --> PromptNew
    Compare --> RemoveOld
    PromptNew --> NewIndex
    RemoveOld --> NewIndex
    NewIndex --> FileSystem2
```

### Preservation of Existing Descriptions

When rebuilding, the command:
- **Preserves** descriptions for files that still exist
- **Removes** descriptions for deleted files
- **Prompts** for descriptions for new files

This means you can safely run `/index-standards` multiple times without losing manually crafted descriptions.

Sources: [commands/agent-os/index-standards.md:25-28](), [commands/agent-os/index-standards.md:30-36]()

---

## Integration with Other Commands

### `/discover-standards` Integration

The `/discover-standards` command automatically updates the index as its final step:

**Diagram: Discover Standards and Index Update**

```mermaid
sequenceDiagram
    participant User
    participant discover as "/discover-standards"
    participant FileSystem as "agent-os/standards/"
    participant index as "/index-standards"
    participant IndexFile as "index.yml"
    
    User->>discover: Run command
    discover->>User: Present findings
    User->>discover: Confirm standards to create
    discover->>FileSystem: Create .md files
    discover->>index: Call index update
    index->>FileSystem: Scan for all .md files
    index->>User: Prompt for descriptions (new files only)
    User->>index: Confirm descriptions
    index->>IndexFile: Write updated index.yml
    index->>User: Report results
```

From Step 5 in `/discover-standards`:

```
After all standards are created:

1. Scan agent-os/standards/ for all .md files
2. For each new file without an index entry, use AskUserQuestion
3. Update agent-os/standards/index.yml
```

Sources: [commands/agent-os/discover-standards.md:124-148]()

### `/inject-standards` Integration

The `/inject-standards` command reads the index for auto-suggest mode:

**Diagram: Inject Standards Index Usage**

```mermaid
flowchart TD
    InjectCmd["/inject-standards<br/>(auto-suggest mode)"]
    CheckIndex{"index.yml<br/>exists?"}
    ReadIndex["Read index.yml<br/>Load all descriptions"]
    AnalyzeContext["Analyze work context"]
    MatchDescriptions["Match context<br/>against descriptions"]
    SuggestStandards["Present suggestions<br/>to user"]
    ReadFiles["Read confirmed .md files"]
    OutputStandards["Output standards content"]
    
    ErrorMsg["Error:<br/>No index found<br/>Run /discover-standards<br/>or /index-standards"]
    
    InjectCmd --> CheckIndex
    CheckIndex -->|No| ErrorMsg
    CheckIndex -->|Yes| ReadIndex
    ReadIndex --> AnalyzeContext
    AnalyzeContext --> MatchDescriptions
    MatchDescriptions --> SuggestStandards
    SuggestStandards --> ReadFiles
    ReadFiles --> OutputStandards
```

Error handling when index is missing:

```
No standards index found. Run /discover-standards first to create standards,
or /index-standards if you have standards files without an index.
```

Sources: [commands/agent-os/inject-standards.md:60-68]()

### `/shape-spec` Integration

The `/shape-spec` command uses the index to identify relevant standards during planning:

From Step 5 in `/shape-spec`:

```
Read agent-os/standards/index.yml to identify relevant standards 
based on the feature being built.
```

The command:
1. Reads `index.yml` descriptions
2. Matches them against the feature scope
3. Confirms with user which standards apply
4. Includes those standards in the spec documentation

Sources: [commands/agent-os/shape-spec.md:92-108]()

---

## Index File Location and Structure Summary

### File Paths

| Component | Path |
|-----------|------|
| Index file | `agent-os/standards/index.yml` |
| Standards directory | `agent-os/standards/` |
| Subfolder standards | `agent-os/standards/{folder}/{file}.md` |
| Root standards | `agent-os/standards/{file}.md` |

### YAML Schema

```yaml
# Root-level: folder names (or "root" for root directory)
folder-name:
  # Second level: file names (without .md extension)
  file-name:
    # Third level: description object
    description: One-sentence description for matching

# Example entry structure
api:
  response-format:
    description: API response envelope structure, status codes, pagination
```

### Key Properties

| Property | Value |
|----------|-------|
| **Format** | YAML |
| **Encoding** | UTF-8 |
| **Indentation** | 2 spaces |
| **Alphabetization** | Folders, then files |
| **Generated by** | `/index-standards` command |
| **Used by** | `/inject-standards`, `/shape-spec` |
| **Manually editable** | Yes, but descriptions may be overwritten on rebuild for new files |

Sources: [commands/agent-os/index-standards.md:64-100]()

---

# Page: Injecting Standards

# Injecting Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

This page documents the `/inject-standards` command, which loads relevant standards from `agent-os/standards/` into the current context. The command intelligently determines which standards to inject based on either automatic context analysis or explicit user specification, and formats the output appropriately for the current scenario (conversation, skill creation, or planning).

For information about creating standards from codebases, see [Discovering Standards](#4.1). For information about the index catalog that enables intelligent injection, see [Indexing Standards](#4.2). For repository structure conventions, see [Standards Repository Structure](#4.4).

---

## Command Invocation Modes

The `/inject-standards` command operates in two distinct modes based on how it is invoked.

### Mode Comparison

| Mode | Invocation | Behavior | Use Case |
|------|-----------|----------|----------|
| **Auto-Suggest** | `/inject-standards` | Analyzes context and suggests relevant standards | When you want intelligent recommendations |
| **Explicit** | `/inject-standards [args]` | Directly injects specified standards | When you know exactly which standards apply |

### Explicit Mode Syntax

The explicit mode accepts multiple argument patterns:

```bash
/inject-standards api                           # All standards in api/ folder
/inject-standards api/response-format           # Single file
/inject-standards api/response-format api/auth  # Multiple files
/inject-standards root                          # All standards in root folder
/inject-standards root/naming                   # Single root file
```

The `root` keyword is reserved and refers to `.md` files directly in `agent-os/standards/` (not in subfolders). This is a special namespace used by the indexing system.

**Sources:** [commands/agent-os/inject-standards.md:6-26]()

---

## Command Execution Flow

### Overall Process Diagram

```mermaid
graph TD
    Start["User invokes /inject-standards"] --> CheckArgs{"Arguments provided?"}
    
    CheckArgs -->|No| AutoSuggest["Auto-Suggest Mode"]
    CheckArgs -->|Yes| Explicit["Explicit Mode"]
    
    AutoSuggest --> ReadIndex["Read agent-os/standards/index.yml"]
    ReadIndex --> AnalyzeContext["Analyze current conversation"]
    AnalyzeContext --> MatchStandards["Match index descriptions to context"]
    MatchStandards --> AskUser1["AskUserQuestion: Suggest standards"]
    AskUser1 --> UserSelection["User confirms/adjusts selection"]
    
    Explicit --> ParseArgs["Parse arguments (folder/file paths)"]
    ParseArgs --> Validate["Validate paths exist"]
    Validate -->|Invalid| ShowError["Show available options"]
    Validate -->|Valid| UserSelection
    
    UserSelection --> DetectScenario["Detect scenario (Conversation/Skill/Plan)"]
    DetectScenario --> CheckClear{"Scenario clear?"}
    CheckClear -->|No| AskUser2["AskUserQuestion: Which scenario?"]
    CheckClear -->|Yes| FormatOutput
    AskUser2 --> FormatOutput
    
    FormatOutput["Format output based on scenario"] --> Output["Inject standards into context"]
    
    Output --> CheckConversation{"Scenario = Conversation?"}
    CheckConversation -->|Yes| SurfaceSkills["Check for related skills in .claude/skills/"]
    CheckConversation -->|No| Done["Done"]
    SurfaceSkills --> Done
```

**Sources:** [commands/agent-os/inject-standards.md:28-292]()

---

## Context Detection System

The command must determine which of three scenarios applies before formatting output. This detection happens after standards are selected but before injection.

### Scenario Detection Logic

```mermaid
graph TD
    Start["Begin scenario detection"] --> CheckPlanMode{"Currently in plan mode?"}
    
    CheckPlanMode -->|Yes| ScenarioC["Scenario: Shaping/Planning"]
    CheckPlanMode -->|No| CheckConversation["Analyze conversation content"]
    
    CheckConversation --> CheckSkillMentions{"Mentions 'skill', '.claude/skills/', 'reusable procedure'?"}
    CheckSkillMentions -->|Yes| ScenarioB["Scenario: Creating a Skill"]
    
    CheckSkillMentions -->|No| CheckPlanMentions{"Mentions 'spec', 'plan', 'shape'?"}
    CheckPlanMentions -->|Yes| ScenarioC
    CheckPlanMentions -->|No| AskUser["AskUserQuestion: Confirm scenario"]
    
    AskUser --> UserChoice{"User selects..."}
    UserChoice -->|1| ScenarioA["Scenario: Conversation"]
    UserChoice -->|2| ScenarioB
    UserChoice -->|3| ScenarioC
    
    ScenarioA --> Output["Format for conversation"]
    ScenarioB --> AskFormat["AskUserQuestion: References or content?"]
    ScenarioC --> AskFormat
    
    AskFormat --> FormatChoice{"User prefers..."}
    FormatChoice -->|References| OutputRefs["Output @ file paths"]
    FormatChoice -->|Content| OutputContent["Output full content"]
    
    Output --> Done["Inject into context"]
    OutputRefs --> Done
    OutputContent --> Done
```

The detection logic explicitly avoids assumptions. If the scenario is not clearly indicated by plan mode status or conversation keywords, the command prompts the user rather than defaulting to a scenario.

**Sources:** [commands/agent-os/inject-standards.md:29-58]()

---

## Output Formatting by Scenario

### Scenario 1: Conversation

When injecting standards into a regular conversation, the command reads the full content of each standard file and announces them in a readable format:

```markdown
I've read the following standards as they are relevant to what we're working on:

--- Standard: api/response-format ---

[full content of agent-os/standards/api/response-format.md]

--- End Standard ---

--- Standard: api/error-handling ---

[full content of agent-os/standards/api/error-handling.md]

--- End Standard ---

**Key points:**
- All API responses use { success, data, error } envelope
- Error codes follow AUTH_xxx, DB_xxx pattern
```

After injecting standards, the command checks for related skills in `.claude/skills/` and surfaces them for awareness (but does not invoke them automatically).

**Sources:** [commands/agent-os/inject-standards.md:98-121](), [commands/agent-os/inject-standards.md:230-240]()

### Scenario 2: Creating a Skill

When building a Claude Code skill, the command asks whether to include standards as file references or copy their content directly:

#### Option 1: References (Lightweight)

```markdown
Be sure to include references to the following standards files in the appropriate location in the file(s) that make up this skill:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
@agent-os/standards/global/naming.md

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
- File naming, variable naming conventions
```

#### Option 2: Content (Self-contained)

```markdown
Include the following standards content in your skill:

--- Standard: api/response-format ---

[full content of the standard file]

--- End Standard ---

[Additional standards with full content...]
```

The references approach keeps skills lightweight and ensures they stay synchronized with standard updates. The content approach creates self-contained skills that won't update if standards change.

**Sources:** [commands/agent-os/inject-standards.md:124-174]()

### Scenario 3: Shaping/Planning

When working in plan mode or building specifications, the command uses the same reference vs. content choice as skills, but adapts the messaging to the planning context:

```markdown
How should these standards be included in your plan?

1. **References** — Add @ file paths that point to the standards (keeps plan lightweight, standards stay in sync)
2. **Copy content** — Paste the full standards content into the plan (self-contained, but won't update if standards change)

Which approach? (1 or 2)
```

The output format follows the same structure as skills, with @ file paths for references or full content blocks for embedded content.

**Sources:** [commands/agent-os/inject-standards.md:177-227]()

---

## Auto-Suggest Mode Workflow

### Index-Based Matching Process

```mermaid
graph LR
    subgraph "Input Analysis"
        Conversation["Current conversation text"]
        Conversation --> ExtractKeywords["Extract: work type, technologies, goals"]
    end
    
    subgraph "Index Query"
        IndexFile["agent-os/standards/index.yml"]
        IndexFile --> LoadDescriptions["Load all standard descriptions"]
        ExtractKeywords --> LoadDescriptions
        LoadDescriptions --> Match["Match descriptions to context"]
    end
    
    subgraph "Suggestion Generation"
        Match --> Rank["Rank by relevance"]
        Rank --> Select["Select top 2-5 standards"]
        Select --> Present["AskUserQuestion: Present suggestions"]
    end
    
    subgraph "User Interaction"
        Present --> UserResponse["User: yes/adjust/add/none"]
        UserResponse --> FinalSelection["Final standard selection"]
    end
    
    FinalSelection --> DetectScenario["Proceed to scenario detection"]
```

### Example Index Matching

Consider a conversation about building an API endpoint. The command reads `agent-os/standards/index.yml`:

```yaml
api:
  response-format:
    description: API response envelope structure, status codes
  error-handling:
    description: Error codes, exception handling, error responses
  authentication:
    description: JWT tokens, auth middleware, session management

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
```

The matching algorithm detects keywords like "API" and "endpoint" in the conversation, matches them against index descriptions, and presents relevant standards:

```
Based on your task, these standards may be relevant:

1. **api/response-format** — API response envelope structure, status codes
2. **api/error-handling** — Error codes, exception handling, error responses
3. **api/authentication** — JWT tokens, auth middleware, session management

Inject these standards? (yes / just 1 and 2 / add: database/migrations / none)
```

The user can accept, adjust, or add standards not in the initial suggestion.

**Sources:** [commands/agent-os/inject-standards.md:60-91]()

---

## Explicit Mode Workflow

### Argument Parsing

```mermaid
graph TD
    Args["Command arguments"] --> Parse["Parse each argument"]
    
    Parse --> CheckRoot{"Contains 'root'?"}
    CheckRoot -->|Yes, 'root'| ResolveRoot1["Resolve to agent-os/standards/*.md"]
    CheckRoot -->|Yes, 'root/file'| ResolveRoot2["Resolve to agent-os/standards/file.md"]
    CheckRoot -->|No| CheckSlash
    
    CheckSlash{"Contains '/'?"}
    CheckSlash -->|Yes| ResolveFile["Resolve to agent-os/standards/folder/file.md"]
    CheckSlash -->|No| ResolveFolder["Resolve to agent-os/standards/folder/*.md"]
    
    ResolveRoot1 --> Validate["Validate paths exist"]
    ResolveRoot2 --> Validate
    ResolveFile --> Validate
    ResolveFolder --> Validate
    
    Validate -->|Invalid| Error["Show available options"]
    Validate -->|Valid| ReadFiles["Read standard files"]
    
    ReadFiles --> DetectScenario["Proceed to scenario detection"]
```

### Path Resolution Examples

| User Input | Resolved Path | Description |
|-----------|---------------|-------------|
| `api` | `agent-os/standards/api/*.md` | All files in api/ folder |
| `api/response-format` | `agent-os/standards/api/response-format.md` | Single file |
| `root` | `agent-os/standards/*.md` | All root-level files |
| `root/naming` | `agent-os/standards/naming.md` | Single root-level file |

### Validation Error Handling

When a specified path doesn't exist, the command provides contextual help:

```
Standard not found: api/nonexistent

Available standards in api/:
- response-format
- error-handling
- authentication

Did you mean one of these?
```

**Sources:** [commands/agent-os/inject-standards.md:244-279]()

---

## Integration with Other Commands

### Shape-Spec Integration

The `/shape-spec` command invokes `/inject-standards` during Step 5 of its process:

```mermaid
graph LR
    ShapeSpec["/shape-spec command"] --> ReadIndex["Read agent-os/standards/index.yml"]
    ReadIndex --> Analyze["Analyze feature being built"]
    Analyze --> Identify["Identify relevant standards"]
    Identify --> Present["AskUserQuestion: Confirm standards"]
    Present --> CallInject["Invoke /inject-standards logic"]
    CallInject --> ReadStandards["Read confirmed standard files"]
    ReadStandards --> IncludeInPlan["Include in plan context"]
```

The `/shape-spec` command uses the auto-suggest logic but adapts the presentation to the planning context. The standards are then saved to `agent-os/specs/{folder}/standards.md` as part of the spec documentation.

**Sources:** [commands/agent-os/shape-spec.md:93-109](), [commands/agent-os/inject-standards.md:290-292]()

---

## File System Interactions

### File Access Pattern

```mermaid
graph TD
    subgraph "Read Operations"
        Cmd["/inject-standards command"] --> ReadIndex["Read: agent-os/standards/index.yml"]
        ReadIndex --> ReadStandards["Read: agent-os/standards/**/*.md"]
    end
    
    subgraph "Optional Reads"
        ReadStandards --> CheckSkills{"Scenario = Conversation?"}
        CheckSkills -->|Yes| ReadSkillsDir["Read: .claude/skills/"]
        CheckSkills -->|No| Done
        ReadSkillsDir --> SurfaceRelated["Surface related skills"]
        SurfaceRelated --> Done["Done"]
    end
    
    subgraph "No Writes"
        Done -.->|"Command is read-only"| NoWrites["Does not modify any files"]
    end
```

The `/inject-standards` command is purely read-only. It never modifies:
- `index.yml` (modified by `/index-standards`)
- Standard files (modified by `/discover-standards`)
- Skill files (modified by user or other commands)
- Spec files (modified by `/shape-spec`)

**Sources:** [commands/agent-os/inject-standards.md:60-67](), [commands/agent-os/inject-standards.md:230-240]()

---

## Special Keywords and Reserved Paths

### The `root` Keyword

The `root` keyword is a reserved namespace in the explicit mode syntax. It refers to markdown files located directly in `agent-os/standards/` without being in a subfolder.

```
agent-os/standards/
├── naming.md           # Accessed via: root/naming
├── coding-style.md     # Accessed via: root/coding-style
└── api/
    └── response-format.md  # Accessed via: api/response-format
```

In `index.yml`, these root-level files are grouped under a `root:` key:

```yaml
root:
  naming:
    description: File naming, variable naming, class naming conventions
  coding-style:
    description: General coding style, formatting, linting rules

api:
  response-format:
    description: API response envelope structure, status codes
```

There should never be an actual folder named `agent-os/standards/root/`. The `root` keyword is purely a logical namespace for the index and command arguments.

**Sources:** [commands/agent-os/inject-standards.md:21-22](), [commands/agent-os/index-standards.md:14-24]()

---

## Usage Examples

### Example 1: Auto-Suggest in Conversation

**Context:** Developer is implementing a new API endpoint in their editor.

```
User: /inject-standards

Agent: Based on your task, these standards may be relevant:

1. **api/response-format** — API response envelope structure, status codes
2. **api/error-handling** — Error codes, exception handling, error responses

Inject these standards? (yes / just 1 / add: database/queries / none)

User: yes

Agent: I've read the following standards as they are relevant to what we're working on:

--- Standard: api/response-format ---
[Full content of standard]
--- End Standard ---

--- Standard: api/error-handling ---
[Full content of standard]
--- End Standard ---

**Key points:**
- All API responses use { success, data, error } envelope
- Error codes follow AUTH_xxx, DB_xxx pattern

Related Skills you might want to use:
- create-api-endpoint — Scaffolds new API endpoints following these standards
```

### Example 2: Explicit Injection for Skill Creation

**Context:** Developer is creating a Claude Code skill that scaffolds database models.

```
User: /inject-standards database

Agent: I'll inject the relevant standards. How should I format them?

1. **Conversation** — Read standards into our chat (for implementation work)
2. **Skill** — Output file references to include in a skill you're building
3. **Plan** — Output file references to include in a plan/spec

Which scenario? (1, 2, or 3)

User: 2

Agent: How should these standards be included in your skill?

1. **References** — Add @ file paths that point to the standards
2. **Copy content** — Paste the full standards content into the skill

Which approach? (1 or 2)

User: 1

Agent: Be sure to include references to the following standards files in the appropriate location in the file(s) that make up this skill:

@agent-os/standards/database/migrations.md
@agent-os/standards/database/queries.md
@agent-os/standards/database/naming.md

These standards cover:
- Migration file structure, naming conventions, rollback patterns
- Query patterns, N+1 prevention, transaction handling
- Table naming, column naming, index naming conventions
```

### Example 3: Injection During Planning (Shape-Spec)

**Context:** This happens automatically when running `/shape-spec`, but could also be invoked manually during plan mode.

```
User: /inject-standards (in plan mode)

Agent: [Detects plan mode automatically]

How should these standards be included in your plan?

1. **References** — Add @ file paths that point to the standards
2. **Copy content** — Paste the full standards content into the plan

Which approach? (1 or 2)

User: 1

Agent: Be sure to include references to the following standards files in the appropriate location in the plan we're building:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/authentication.md
@agent-os/standards/frontend/forms.md

These standards cover:
- API response envelope structure, status codes
- JWT tokens, auth middleware, session management
- Form validation, error display, submission patterns
```

**Sources:** [commands/agent-os/inject-standards.md:6-292]()

---

## Command Design Principles

### Context-Aware Output

The command adjusts its behavior based on detected context rather than using fixed output formats. This allows the same command to serve multiple use cases:

| Use Case | Detection Method | Output Format |
|----------|------------------|---------------|
| Implementation work | Conversation analysis | Full content in chat |
| Building reusable procedures | Keyword detection or user confirmation | File references or content for skills |
| Feature planning | Plan mode status or keywords | File references or content for specs |

### Interactive Confirmation

The command uses the `AskUserQuestion` tool at multiple decision points:

1. Suggesting standards (auto-suggest mode)
2. Confirming scenario when unclear
3. Choosing reference vs. content format (skills and plans)

This interactive approach prevents incorrect assumptions and gives users control over what gets injected.

### Token Efficiency

By supporting two output formats (references vs. content), the command optimizes for different scenarios:

- **References** keep context windows smaller when standards are stable
- **Content** creates self-contained artifacts when portability matters more than token cost

**Sources:** [commands/agent-os/inject-standards.md:1-292]()

---

## Error Handling

### Missing Index File

If `agent-os/standards/index.yml` doesn't exist:

```
No standards index found. Run /discover-standards first to create standards,
or /index-standards if you have standards files without an index.
```

The command cannot operate in auto-suggest mode without the index, as it relies on descriptions to match context.

### Invalid Explicit Paths

When user-specified paths don't exist:

```
Standard not found: api/nonexistent

Available standards in api/:
- response-format
- error-handling
- authentication

Did you mean one of these?
```

The error message lists valid options in the specified folder to help users correct their command.

### Empty Standard Files

If a standard file exists but is empty or malformed, the command reads it as-is. Standard file validation is the responsibility of `/discover-standards` and `/index-standards`.

**Sources:** [commands/agent-os/inject-standards.md:64-67](), [commands/agent-os/inject-standards.md:263-275]()

---

## Related Workflows

This command is typically used in these workflow sequences:

1. **Discovery → Index → Inject**: Use `/discover-standards` to create standards, `/index-standards` to catalog them, then `/inject-standards` to load them into context
2. **Shape → Inject**: The `/shape-spec` command automatically invokes inject-standards during spec planning
3. **Direct Injection**: Use `/inject-standards` directly anytime you need standards in context without running other commands

For more details on these workflows:
- Standard discovery: See [Discovering Standards](#4.1)
- Index management: See [Indexing Standards](#4.2)
- Spec shaping: See [Shaping Specifications](#5.2)
- Overall workflow: See [Standards-Driven Development](#5.4)

**Sources:** [commands/agent-os/inject-standards.md:286-292](), [commands/agent-os/shape-spec.md:93-109]()

---

# Page: Standards Repository Structure

# Standards Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This document describes the directory organization, file naming conventions, and structure of the `.agent-os/` directory that gets created in each project. It covers where standards files are stored, how they are organized into domains, the special `index.yml` catalog file, and related directories for product documentation and specifications.

For information about creating standards, see [Discovering Standards](#4.1). For details on the index catalog system, see [Indexing Standards](#4.2). For how standards are injected into contexts, see [Injecting Standards](#4.3).

---

## Project Directory Structure

When Agent OS is installed into a project using `project-install.sh`, it creates a self-contained `.agent-os/` directory with the following structure:

```
project-root/
├── .agent-os/
│   ├── standards/           # Standards repository
│   │   ├── index.yml       # Standards catalog
│   │   ├── *.md            # Root-level standards
│   │   ├── api/            # API-related standards
│   │   │   └── *.md
│   │   ├── database/       # Database standards
│   │   │   └── *.md
│   │   ├── global/         # Cross-cutting standards
│   │   │   └── *.md
│   │   └── [domain]/       # Other domain folders
│   │       └── *.md
│   ├── product/            # Product documentation
│   │   ├── mission.md
│   │   ├── roadmap.md
│   │   └── tech-stack.md
│   └── specs/              # Feature specifications
│       └── YYYY-MM-DD-HHMM-feature-slug/
│           ├── plan.md
│           ├── shape.md
│           ├── standards.md
│           ├── references.md
│           └── visuals/
└── .claude/
    └── commands/
        └── agent-os/       # Command files
            └── *.md
```

**Sources:** [commands/agent-os/discover-standards.md:163-164](), [commands/agent-os/shape-spec.md:186-192](), [commands/agent-os/plan-product.md:127-198]()

---

## Standards Directory Organization

### Domain-Based Folder Structure

The `standards/` directory organizes standards by domain or technical area. Standards files are placed in subdirectories that reflect the architectural layer or concern they address.

**Common domain folders:**

| Folder | Purpose | Example Standards |
|--------|---------|-------------------|
| `api/` | API design, endpoints, request/response patterns | response-format.md, error-handling.md, authentication.md |
| `database/` | Database schemas, queries, migrations | migrations.md, query-patterns.md, indexing.md |
| `javascript/` | JavaScript/TypeScript patterns | async-patterns.md, error-handling.md, module-structure.md |
| `css/` | Styling conventions | naming.md, component-styles.md, theming.md |
| `backend/` | Server-side patterns | job-processing.md, caching.md, logging.md |
| `frontend/` | UI component patterns | component-structure.md, state-management.md, forms.md |
| `testing/` | Test organization and patterns | unit-tests.md, integration-tests.md, fixtures.md |
| `global/` | Cross-cutting concerns | naming.md, error-handling.md, tech-stack.md |

The `/discover-standards` command suggests appropriate folders based on codebase analysis and creates them as needed.

**Sources:** [commands/agent-os/discover-standards.md:92-93]()

---

### Root-Level Standards Files

Standards that apply broadly across the entire codebase can be placed directly in `.agent-os/standards/` without a subfolder. These are referenced using the special keyword `root` in commands.

**Example root-level files:**
- `.agent-os/standards/coding-style.md`
- `.agent-os/standards/naming.md`
- `.agent-os/standards/file-structure.md`

**Referencing root files:**
```bash
/inject-standards root                    # All root-level standards
/inject-standards root/naming             # Specific root file
```

The `index.yml` file uses `root:` as a top-level key for these files.

**Sources:** [commands/agent-os/inject-standards.md:20-21](), [commands/agent-os/index-standards.md:16-17,23-24,99]()

---

## Markdown File Conventions

### File Naming

Standards files use kebab-case naming with `.md` extension:
- `response-format.md` (good)
- `error-handling.md` (good)
- `ResponseFormat.md` (avoid)
- `response_format.md` (avoid)

File names should be concise and descriptive, typically 2-3 words maximum.

---

### Standard File Structure

Standards files follow a minimal, scannable format optimized for AI context windows:

```markdown
# [Standard Name]

[Brief description of what this standard covers]

## [Core Rule or Pattern]

[Concise statement of the rule, often with a code example]

\`\`\`[language]
[Code example demonstrating the pattern]
\`\`\`

- [Key constraint or requirement]
- [Exception or edge case]
- [Common mistake to avoid]

## [Secondary Rule or Pattern]

[Additional rules follow the same structure]
```

**Key principles:**
- **Lead with the rule** — State what to do first, explain why second
- **Use code examples** — Show, don't tell
- **Bullet points over paragraphs** — Optimize for scanning
- **Skip the obvious** — Don't document what the code makes clear
- **One standard per concept** — Avoid combining unrelated patterns

**Sources:** [commands/agent-os/discover-standards.md:166-196]()

---

### Example: Well-Structured Standard

```markdown
# API Response Format

All API responses use this envelope structure:

\`\`\`json
{ "success": true, "data": { ... } }
{ "success": false, "error": { "code": "...", "message": "..." } }
\`\`\`

- Never return raw data without the envelope
- Error responses must include both code and message
- Success responses omit the error field entirely
- Frontend always checks `success` first, then reads `data` or `error`

## Status Codes

- 200: Success with data
- 400: Client error (validation)
- 401: Authentication required
- 500: Server error (logged, safe message returned)
```

**Sources:** [commands/agent-os/discover-standards.md:176-188]()

---

## The Index File Structure

### Purpose and Location

The `index.yml` file at `.agent-os/standards/index.yml` serves as a catalog of all standards, enabling intelligent injection without reading every file. It maps each standard to a brief description used for context matching.

---

### Index Schema

The index uses a two-level YAML structure: folder → file → description.

```yaml
folder-name:
  file-name:
    description: Brief one-sentence description

root:
  file-name:
    description: Description for root-level file
```

**Rules:**
- Folders are alphabetized
- Files within each folder are alphabetized
- File names exclude the `.md` extension
- Descriptions are single sentences (not paragraphs)
- The special `root` key contains standards files at the top level

**Sources:** [commands/agent-os/index-standards.md:66-100]()

---

### Complete Index Example

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
  query-patterns:
    description: Query optimization, N+1 prevention, eager loading

global:
  tech-stack:
    description: Primary languages, frameworks, and tools used
```

**Sources:** [commands/agent-os/index-standards.md:80-97]()

---

## Directory Mapping Diagram

**Title:** Standards Repository File System Organization

```mermaid
graph TB
    AgentOS[".agent-os/"]
    Standards["standards/"]
    IndexYML["index.yml"]
    RootFiles["*.md (root files)"]
    
    API["api/"]
    Database["database/"]
    Global["global/"]
    Custom["[domain]/"]
    
    APIFiles["response-format.md<br/>error-handling.md<br/>authentication.md"]
    DBFiles["migrations.md<br/>query-patterns.md"]
    GlobalFiles["naming.md<br/>tech-stack.md"]
    CustomFiles["*.md"]
    
    Product["product/"]
    ProductFiles["mission.md<br/>roadmap.md<br/>tech-stack.md"]
    
    Specs["specs/"]
    SpecFolder["YYYY-MM-DD-HHMM-slug/"]
    SpecFiles["plan.md<br/>shape.md<br/>standards.md<br/>references.md<br/>visuals/"]
    
    AgentOS --> Standards
    AgentOS --> Product
    AgentOS --> Specs
    
    Standards --> IndexYML
    Standards --> RootFiles
    Standards --> API
    Standards --> Database
    Standards --> Global
    Standards --> Custom
    
    API --> APIFiles
    Database --> DBFiles
    Global --> GlobalFiles
    Custom --> CustomFiles
    
    Product --> ProductFiles
    
    Specs --> SpecFolder
    SpecFolder --> SpecFiles
```

**Sources:** [commands/agent-os/discover-standards.md:163-164](), [commands/agent-os/shape-spec.md:186-192](), [commands/agent-os/plan-product.md:127-198]()

---

## Index to File Path Mapping

**Title:** How index.yml Maps to Standards Files

```mermaid
graph LR
    Index["index.yml"]
    
    RootSection["root:<br/>  naming:"]
    APISection["api:<br/>  response-format:<br/>  error-handling:"]
    DBSection["database:<br/>  migrations:"]
    
    RootFile[".agent-os/standards/naming.md"]
    APIFile1[".agent-os/standards/api/response-format.md"]
    APIFile2[".agent-os/standards/api/error-handling.md"]
    DBFile[".agent-os/standards/database/migrations.md"]
    
    Index --> RootSection
    Index --> APISection
    Index --> DBSection
    
    RootSection -.->|"resolves to"| RootFile
    APISection -.->|"resolves to"| APIFile1
    APISection -.->|"resolves to"| APIFile2
    DBSection -.->|"resolves to"| DBFile
```

**Sources:** [commands/agent-os/index-standards.md:66-100](), [commands/agent-os/inject-standards.md:254-260]()

---

## Product Directory

The `product/` directory stores high-level product documentation created by the `/plan-product` command. These files provide context for specification shaping.

### Product File Structure

| File | Purpose | Created By |
|------|---------|------------|
| `mission.md` | Product vision, target users, solution approach | `/plan-product` |
| `roadmap.md` | MVP features and post-launch phases | `/plan-product` |
| `tech-stack.md` | Technologies, frameworks, tools | `/plan-product` |

The `/shape-spec` command reads these files when gathering context for new features.

**Sources:** [commands/agent-os/plan-product.md:127-198](), [commands/agent-os/shape-spec.md:76-90]()

---

### Product File Format

**mission.md structure:**
```markdown
# Product Mission

## Problem

[What problem this product solves]

## Target Users

[Who this product is for]

## Solution

[What makes the solution unique]
```

**roadmap.md structure:**
```markdown
# Product Roadmap

## Phase 1: MVP

[Must-have features for launch]

## Phase 2: Post-Launch

[Planned future features]
```

**tech-stack.md structure:**
```markdown
# Tech Stack

## Frontend

[Frontend technologies]

## Backend

[Backend technologies]

## Database

[Database choice]

## Other

[Additional tools and services]
```

**Sources:** [commands/agent-os/plan-product.md:129-183]()

---

## Specs Directory

The `specs/` directory contains timestamped folders for feature specifications created by `/shape-spec`. Each spec folder captures the complete context and decisions for a piece of work.

### Spec Folder Naming Convention

Format: `YYYY-MM-DD-HHMM-feature-slug/`

**Examples:**
- `2026-01-15-1430-user-comment-system/`
- `2026-02-20-0900-api-rate-limiting/`
- `2026-03-10-1615-search-functionality/`

The timestamp ensures chronological ordering and uniqueness. The feature slug provides human-readable identification.

**Sources:** [commands/agent-os/shape-spec.md:111-121]()

---

### Spec Folder Contents

Each spec folder contains:

| File | Purpose |
|------|---------|
| `plan.md` | Complete plan with tasks |
| `shape.md` | Shaping notes, scope, decisions, context |
| `standards.md` | Relevant standards that apply to this work |
| `references.md` | Pointers to similar code implementations |
| `visuals/` | Mockups, screenshots, wireframes (if any) |

**Sources:** [commands/agent-os/shape-spec.md:182-192]()

---

### Spec File Formats

**shape.md structure:**
```markdown
# {Feature Name} — Shaping Notes

## Scope

[What we're building]

## Decisions

- [Key decisions made during shaping]
- [Constraints or requirements noted]

## Context

- **Visuals:** [List of visuals or "None"]
- **References:** [Code references studied]
- **Product alignment:** [Notes from product context or "N/A"]

## Standards Applied

- api/response-format — [why it applies]
- api/error-handling — [why it applies]
```

**standards.md structure:**
```markdown
# Standards for {Feature Name}

The following standards apply to this work.

---

## api/response-format

[Full content of the standard file]

---

## api/error-handling

[Full content of the standard file]
```

**references.md structure:**
```markdown
# References for {Feature Name}

## Similar Implementations

### {Reference 1 name}

- **Location:** `src/features/comments/`
- **Relevance:** [Why this is relevant]
- **Key patterns:** [What to borrow from this]
```

**Sources:** [commands/agent-os/shape-spec.md:194-260]()

---

## Standards Discovery Workflow

**Title:** How /discover-standards Creates and Organizes Files

```mermaid
graph TB
    User["User runs /discover-standards"]
    Analyze["Analyze codebase structure"]
    SuggestArea["Suggest focus areas:<br/>API, Database, UI, etc."]
    
    AnalyzeArea["Analyze selected area files"]
    FindPatterns["Identify patterns:<br/>- Unusual conventions<br/>- Opinionated choices<br/>- Tribal knowledge"]
    
    AskWhy["Ask clarifying questions<br/>about the 'why'"]
    DraftStandard["Draft standard file"]
    
    DetermineFolder["Determine folder:<br/>api/, database/, global/, etc."]
    CreateFile["Create .agent-os/standards/<br/>[folder]/[standard].md"]
    
    UpdateIndex["Update index.yml with<br/>file description"]
    
    OfferContinue["Offer to discover<br/>more areas"]
    
    User --> Analyze
    Analyze --> SuggestArea
    SuggestArea --> AnalyzeArea
    AnalyzeArea --> FindPatterns
    FindPatterns --> AskWhy
    AskWhy --> DraftStandard
    DraftStandard --> DetermineFolder
    DetermineFolder --> CreateFile
    CreateFile --> UpdateIndex
    UpdateIndex --> OfferContinue
    OfferContinue -.-> SuggestArea
```

**Sources:** [commands/agent-os/discover-standards.md:13-160]()

---

## Standards Reference Resolution

**Title:** How /inject-standards Resolves File References

```mermaid
graph TB
    InjectCmd["/inject-standards api"]
    ParseArg["Parse argument: 'api'"]
    CheckType{"Argument type?"}
    
    Folder["Folder: api"]
    File["File: api/response-format"]
    Root["Root: root/naming"]
    
    ListFiles["List all .md files<br/>in standards/api/"]
    ReadFile["Read standards/api/<br/>response-format.md"]
    ReadRoot["Read standards/naming.md"]
    
    InjectAll["Inject all API standards"]
    InjectSingle["Inject single standard"]
    InjectRootFile["Inject root-level standard"]
    
    InjectCmd --> ParseArg
    ParseArg --> CheckType
    
    CheckType -->|"No slash"| Folder
    CheckType -->|"Has slash"| File
    CheckType -->|"root/ prefix"| Root
    
    Folder --> ListFiles
    File --> ReadFile
    Root --> ReadRoot
    
    ListFiles --> InjectAll
    ReadFile --> InjectSingle
    ReadRoot --> InjectRootFile
```

**Sources:** [commands/agent-os/inject-standards.md:251-279]()

---

## File Organization Best Practices

### When to Create a New Domain Folder

Create a new domain folder when:
- You have 3+ standards that share a common theme
- The domain represents a distinct architectural layer
- The standards would be harder to find if mixed with others

**Examples of good domain separation:**
- `api/` for all API-related patterns (vs. mixing with backend/)
- `frontend/` for UI components (separate from javascript/ which covers language patterns)
- `testing/` for test organization (vs. putting in each domain folder)

---

### When to Use Root-Level Files

Place standards at the root level when they:
- Apply across all domains (e.g., naming conventions)
- Are foundational to the entire codebase (e.g., coding style)
- Don't fit cleanly into any single domain
- Are the only standard of their type (no need for a folder yet)

**Examples:**
- `naming.md` — Applies to all files and variables
- `file-structure.md` — Applies to entire project organization
- `coding-style.md` — Language-agnostic formatting rules

---

### Avoiding Over-Organization

**Don't create folders prematurely:**
- ❌ Creating `api/` for a single standard → Put in root or wait
- ❌ Creating nested folders like `api/rest/` → Keep flat
- ❌ Creating folders by feature like `users/`, `posts/` → Use domain instead

**Do create folders when patterns emerge:**
- ✅ Multiple API standards → Create `api/` folder
- ✅ Multiple database patterns → Create `database/` folder
- ✅ Cross-cutting concerns → Use `global/` folder

---

### Managing Growth

As the standards repository grows:

1. **Consolidate related files** — Merge 2-3 small standards into one comprehensive file
2. **Split overgrown files** — Break apart standards that cover multiple unrelated patterns
3. **Use clear naming** — File names should indicate exact content (not generic terms)
4. **Keep descriptions current** — Run `/index-standards` after reorganizing

**Sources:** [commands/agent-os/discover-standards.md:92-93,166-175](), [commands/agent-os/index-standards.md:9-125]()

---

## Index Maintenance Workflow

**Title:** How /index-standards Maintains the Catalog

```mermaid
graph TB
    IndexCmd["/index-standards"]
    ScanFiles["Scan all .md files<br/>in standards/ tree"]
    LoadIndex["Load existing index.yml"]
    
    Compare["Compare files vs index"]
    
    NewFiles["New files found"]
    Deleted["Deleted files found"]
    Existing["Existing files match"]
    
    ReadContent["Read file content"]
    SuggestDesc["Suggest description"]
    AskUser["Ask user to confirm/<br/>provide better description"]
    
    RemoveStale["Remove stale entries"]
    KeepDesc["Keep existing description"]
    
    WriteIndex["Write updated index.yml:<br/>- Alphabetize folders<br/>- Alphabetize files<br/>- One-line descriptions"]
    
    Report["Report changes:<br/>X new, Y removed, Z unchanged"]
    
    IndexCmd --> ScanFiles
    ScanFiles --> LoadIndex
    LoadIndex --> Compare
    
    Compare --> NewFiles
    Compare --> Deleted
    Compare --> Existing
    
    NewFiles --> ReadContent
    ReadContent --> SuggestDesc
    SuggestDesc --> AskUser
    
    Deleted --> RemoveStale
    Existing --> KeepDesc
    
    AskUser --> WriteIndex
    RemoveStale --> WriteIndex
    KeepDesc --> WriteIndex
    
    WriteIndex --> Report
```

**Sources:** [commands/agent-os/index-standards.md:10-125]()

---

## Version Control Considerations

The entire `.agent-os/` directory is designed to be committed to version control. This enables:

- **Team collaboration** — Everyone has the same standards
- **Historical tracking** — Standards evolution is versioned
- **Project isolation** — No external dependencies required
- **Spec documentation** — Complete context for past features

### What to Commit

```
✅ Commit these:
.agent-os/standards/         # All standards files
.agent-os/standards/index.yml
.agent-os/product/           # Product documentation
.agent-os/specs/             # Feature specifications

❌ Don't commit these:
.claude/                     # Tool-specific, may vary by developer
```

### Merge Conflict Handling

When index.yml has conflicts:
1. Accept both sides of the merge
2. Run `/index-standards` to rebuild
3. The command will detect duplicates and regenerate a clean index

**Sources:** Based on the two-tier installation model and self-contained project design from system architecture

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This document describes the practical workflow for using Agent OS v3.0 commands throughout your development process. It covers the sequence from establishing product vision through standards discovery and spec-driven feature development. For detailed command syntax and options, see [Command Reference](#6). For architectural concepts underlying this workflow, see [Core Concepts](#2).

## Workflow Overview

Agent OS v3.0 organizes development around three core activities: product planning, standards management, and spec shaping. These activities are supported by five commands that work together to create a standards-driven development process.

**Core Workflow Sequence**

```mermaid
graph TB
    Start["New Project or<br/>Existing Codebase"]
    
    PlanProduct["/plan-product<br/>Define product vision"]
    ProductDocs["agent-os/product/<br/>mission.md<br/>roadmap.md<br/>tech-stack.md"]
    
    Discover["/discover-standards<br/>Extract patterns"]
    Standards["agent-os/standards/<br/>api/*.md<br/>database/*.md<br/>etc."]
    
    Index["/index-standards<br/>Rebuild catalog"]
    IndexFile["agent-os/standards/<br/>index.yml"]
    
    Shape["/shape-spec<br/>Plan feature"]
    InjectCall["Calls /inject-standards<br/>internally"]
    SpecFolder["agent-os/specs/<br/>YYYY-MM-DD-HHMM-feature/<br/>plan.md, shape.md,<br/>standards.md"]
    
    Implement["Claude Plan Mode<br/>Execute tasks"]
    
    Start --> PlanProduct
    PlanProduct --> ProductDocs
    ProductDocs --> Discover
    
    Start -.->|"Existing project"| Discover
    
    Discover --> Standards
    Standards --> Index
    Index --> IndexFile
    
    IndexFile --> Shape
    ProductDocs -.->|"Read for context"| Shape
    Shape --> InjectCall
    InjectCall --> SpecFolder
    
    SpecFolder --> Implement
    
    Implement -.->|"New patterns emerge"| Discover
    
    style PlanProduct fill:#f9f9f9
    style Discover fill:#f9f9f9
    style Shape fill:#f9f9f9
    style Index fill:#f9f9f9
```

**Sources:** [commands/agent-os/plan-product.md:1-205](), [commands/agent-os/discover-standards.md:1-262](), [commands/agent-os/shape-spec.md:1-268](), [commands/agent-os/inject-standards.md:1-292](), [commands/agent-os/index-standards.md:1-125](), [CHANGELOG.md:6-44]()

## Product Planning Phase

The `/plan-product` command establishes foundational product documentation through an interactive conversation. This step is optional but recommended, as product context guides both standards discovery and spec shaping.

### Execution Flow

The command uses the `AskUserQuestion` tool to gather information interactively, asking one question at a time to avoid overwhelming the user.

```mermaid
flowchart TD
    Start["/plan-product"]
    CheckExisting{"agent-os/product/<br/>files exist?"}
    
    AskReplace["AskUserQuestion:<br/>Replace/Update/Cancel?"]
    
    GatherMission["AskUserQuestion:<br/>What problem?<br/>Who are users?<br/>What's unique?"]
    
    GatherRoadmap["AskUserQuestion:<br/>MVP features?<br/>Post-launch plans?"]
    
    CheckStandard{"agent-os/standards/<br/>global/tech-stack.md<br/>exists?"}
    
    AskTechReuse["AskUserQuestion:<br/>Use standard or specify?"]
    AskTechStack["AskUserQuestion:<br/>What technologies?"]
    
    CreateFiles["Create:<br/>mission.md<br/>roadmap.md<br/>tech-stack.md"]
    
    Start --> CheckExisting
    CheckExisting -->|Yes| AskReplace
    CheckExisting -->|No| GatherMission
    AskReplace -->|Update| GatherMission
    AskReplace -->|Cancel| End([Stop])
    
    GatherMission --> GatherRoadmap
    GatherRoadmap --> CheckStandard
    
    CheckStandard -->|Yes| AskTechReuse
    CheckStandard -->|No| AskTechStack
    AskTechReuse -->|Different| AskTechStack
    AskTechReuse -->|Same| CreateFiles
    AskTechStack --> CreateFiles
    
    CreateFiles --> End
```

**Sources:** [commands/agent-os/plan-product.md:11-199]()

### Output Files

The command creates three files in `.agent-os/product/`:

| File | Content | Purpose |
|------|---------|---------|
| `mission.md` | Problem statement, target users, solution differentiator | Guides feature prioritization and design decisions |
| `roadmap.md` | Phase 1 (MVP) features, Phase 2 (post-launch) plans | Provides development sequence context |
| `tech-stack.md` | Frontend, backend, database, other tools | Informs technology-specific standards and patterns |

**Sources:** [commands/agent-os/plan-product.md:128-184]()

### When to Run

- **New projects:** Run before writing any code to establish direction
- **Existing projects:** Run to document implicit product knowledge
- **Updates:** Re-run with option 2 to update specific files when product vision evolves

**Sources:** [commands/agent-os/plan-product.md:14-38]()

## Standards Management Cycle

Standards management follows a discovery-index-inject cycle. Standards are discovered from existing code, indexed for automatic detection, and injected into development contexts.

### Discovery Process

The `/discover-standards` command analyzes codebases to extract patterns into documented standards.

```mermaid
sequenceDiagram
    participant User
    participant Command as "/discover-standards"
    participant Codebase
    participant Standards as "agent-os/standards/"
    participant Index as "index.yml"
    
    User->>Command: Run command
    
    Command->>Codebase: Analyze structure
    Command->>User: AskUserQuestion:<br/>Which area? (API, DB, UI, etc.)
    User->>Command: Select area
    
    Command->>Codebase: Read 5-10 representative files
    Command->>Command: Identify patterns:<br/>- Unconventional<br/>- Opinionated<br/>- Tribal<br/>- Consistent
    
    Command->>User: AskUserQuestion:<br/>Present findings, which to document?
    User->>Command: Select patterns
    
    loop For each selected pattern
        Command->>User: AskUserQuestion:<br/>Why this pattern? Exceptions?
        User->>Command: Explain reasoning
        Command->>User: AskUserQuestion:<br/>Show draft, create file?
        User->>Command: Approve/Edit/Skip
        Command->>Standards: Create/Update *.md file
    end
    
    Command->>Standards: Scan all .md files
    Command->>User: AskUserQuestion:<br/>Suggest description for each new file
    User->>Command: Approve/Adjust
    Command->>Index: Update index.yml
    
    Command->>User: Offer to continue with another area
```

**Sources:** [commands/agent-os/discover-standards.md:12-161]()

### Standards File Structure

Standards are organized by domain in subdirectories:

```
agent-os/standards/
├── index.yml                    # Catalog with descriptions
├── api/
│   ├── response-format.md       # API response envelope
│   ├── error-handling.md        # Error codes, exceptions
│   └── authentication.md        # Auth patterns
├── database/
│   ├── migrations.md            # Migration conventions
│   └── queries.md               # Query patterns
├── frontend/
│   ├── components.md            # Component patterns
│   └── state-management.md      # State patterns
└── global/
    ├── naming.md                # Naming conventions
    └── tech-stack.md            # Technology choices
```

Files at the root level (e.g., `agent-os/standards/coding-style.md`) are referenced as `root/coding-style` in the index and commands.

**Sources:** [commands/agent-os/discover-standards.md:90-122](), [commands/agent-os/index-standards.md:13-24]()

### Indexing Standards

The `/index-standards` command rebuilds `index.yml` by scanning all `.md` files and generating detection rules.

**Index Structure Example:**

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
```

The command:
1. Scans `agent-os/standards/` recursively for `.md` files
2. Loads existing `index.yml` to preserve descriptions
3. Identifies new files, deleted files, and unchanged files
4. Uses `AskUserQuestion` to gather descriptions for new entries
5. Removes stale entries automatically
6. Alphabetizes folders and files

**Sources:** [commands/agent-os/index-standards.md:10-112]()

### Standards Injection

The `/inject-standards` command operates in two modes and adapts output to three scenarios.

**Modes:**

| Mode | Syntax | Behavior |
|------|--------|----------|
| Auto-Suggest | `/inject-standards` | Analyzes context, queries `index.yml`, suggests relevant standards |
| Explicit | `/inject-standards api` | Injects specified folder or file directly |
| Explicit | `/inject-standards api/response-format api/auth` | Injects multiple standards |
| Root folder | `/inject-standards root` | Injects all standards at root level |
| Root file | `/inject-standards root/naming` | Injects specific root-level standard |

**Scenarios:**

The command detects the current context and formats output accordingly:

```mermaid
graph LR
    Detect["Detect Scenario"]
    
    Conv["Scenario: Conversation"]
    Skill["Scenario: Creating Skill"]
    Plan["Scenario: Shaping/Planning"]
    
    ConvOut["Read full standards<br/>into context"]
    SkillOut["Ask: References or<br/>Copy content?"]
    PlanOut["Ask: References or<br/>Copy content?"]
    
    SkillRef["Output @file paths"]
    SkillCopy["Output full content"]
    PlanRef["Output @file paths"]
    PlanCopy["Output full content"]
    
    Detect --> Conv
    Detect --> Skill
    Detect --> Plan
    
    Conv --> ConvOut
    Skill --> SkillOut
    Plan --> PlanOut
    
    SkillOut --> SkillRef
    SkillOut --> SkillCopy
    PlanOut --> PlanRef
    PlanOut --> PlanCopy
```

**Scenario Detection Logic:**

- If in Plan Mode OR conversation mentions "spec", "plan", "shape" → **Shaping/Planning**
- If conversation mentions creating skill, editing `.claude/skills/` → **Creating a Skill**
- Otherwise → **Ask user to confirm** via `AskUserQuestion`

**Sources:** [commands/agent-os/inject-standards.md:6-292]()

## Spec Shaping Workflow

The `/shape-spec` command enhances Claude Code Plan Mode by gathering context, surfacing relevant standards, and structuring specifications.

### Prerequisites

**Important:** `/shape-spec` must be run in Plan Mode. The command checks this condition before proceeding.

```mermaid
flowchart LR
    Start["/shape-spec"]
    CheckPlan{"Currently in<br/>Plan Mode?"}
    Stop["Stop: Tell user to<br/>enter Plan Mode first"]
    Proceed["Execute shaping<br/>workflow"]
    
    Start --> CheckPlan
    CheckPlan -->|No| Stop
    CheckPlan -->|Yes| Proceed
```

**Sources:** [commands/agent-os/shape-spec.md:11-23]()

### Shaping Sequence

```mermaid
sequenceDiagram
    participant User
    participant Shape as "/shape-spec"
    participant Product as "agent-os/product/"
    participant Index as "index.yml"
    participant Inject as "/inject-standards"
    participant Specs as "agent-os/specs/"
    
    User->>Shape: Run in Plan Mode
    Shape->>Shape: Verify Plan Mode active
    
    Shape->>User: AskUserQuestion:<br/>What are we building?
    User->>Shape: Describe feature
    Shape->>User: AskUserQuestion:<br/>Clarifying questions (1-2)
    User->>Shape: Clarify scope
    
    Shape->>User: AskUserQuestion:<br/>Visuals? (mockups, screenshots)
    User->>Shape: Provide or skip
    
    Shape->>User: AskUserQuestion:<br/>Similar code to reference?
    User->>Shape: Point to files/folders
    Shape->>Shape: Read and analyze references
    
    Shape->>Product: Check if exists
    Product-->>Shape: mission.md, roadmap.md, tech-stack.md
    Shape->>User: AskUserQuestion:<br/>Align with product goals?
    User->>Shape: Confirm or adjust
    
    Shape->>Index: Read index.yml
    Shape->>User: AskUserQuestion:<br/>Which standards apply?
    User->>Shape: Confirm selection
    Shape->>Inject: Call /inject-standards
    Inject-->>Shape: Standards content
    
    Shape->>Shape: Generate folder name:<br/>YYYY-MM-DD-HHMM-feature-slug
    
    Shape->>User: Present plan structure:<br/>Task 1: Save spec docs<br/>Task 2+: Implementation
    User->>Shape: Approve or adjust
    
    Shape->>Specs: Create folder with:<br/>plan.md, shape.md,<br/>standards.md, references.md,<br/>visuals/
```

**Sources:** [commands/agent-os/shape-spec.md:25-180]()

### Output Structure

The command creates a timestamped folder in `.agent-os/specs/`:

```
agent-os/specs/2026-01-15-1430-user-comment-system/
├── plan.md           # Full Plan Mode plan with tasks
├── shape.md          # Shaping decisions and context
├── standards.md      # Full content of relevant standards
├── references.md     # Pointers to similar code
└── visuals/          # Mockups, screenshots (if any)
```

**File Contents:**

| File | Content |
|------|---------|
| `plan.md` | Complete Plan Mode output with Task 1 (save spec docs) and implementation tasks |
| `shape.md` | Scope, decisions, context (visuals, references, product alignment) |
| `standards.md` | Full text of each standard that applies to this feature |
| `references.md` | File paths and patterns to study from existing codebase |
| `visuals/` | Directory containing any images provided during shaping |

**Sources:** [commands/agent-os/shape-spec.md:181-268]()

### Task 1: Save Spec Documentation

Every spec plan begins with Task 1, which saves the shaping artifacts before implementation:

```markdown
## Task 1: Save Spec Documentation

Create `agent-os/specs/2026-01-15-1430-feature-name/` with:

- **plan.md** — This full plan
- **shape.md** — Shaping notes (scope, decisions, context)
- **standards.md** — Relevant standards that apply to this work
- **references.md** — Pointers to reference implementations
- **visuals/** — Any mockups or screenshots provided
```

This ensures the spec is documented before any code changes, making it discoverable months later.

**Sources:** [commands/agent-os/shape-spec.md:126-158]()

## Practical Examples

### Example 1: New Project Workflow

Starting a new project from scratch:

```bash
# 1. Establish product vision
/plan-product
# Creates: agent-os/product/mission.md, roadmap.md, tech-stack.md

# 2. Build initial features using Plan Mode
# (Enter Plan Mode in Claude Code)
/shape-spec
# Creates: agent-os/specs/2026-01-20-1015-initial-setup/

# 3. After implementing first features, discover patterns
/discover-standards
# Analyzes codebase, creates: agent-os/standards/api/*.md, etc.

# 4. Shape next feature with discovered standards
/shape-spec
# Now injects standards automatically via /inject-standards
```

**Sources:** [CHANGELOG.md:6-44]()

### Example 2: Existing Project Integration

Adding Agent OS to an existing codebase:

```bash
# 1. Document existing patterns
/discover-standards
# Surfaces patterns like response formats, error handling, etc.
# Creates: agent-os/standards/[domain]/*.md

# 2. Build catalog
/index-standards
# Generates: agent-os/standards/index.yml

# 3. Optional: Document product vision
/plan-product
# Creates: agent-os/product/*.md

# 4. Shape new features with context
/shape-spec
# Leverages discovered standards and product docs
```

**Sources:** [commands/agent-os/discover-standards.md:1-262]()

### Example 3: Explicit Standards Injection

Using explicit mode for specific contexts:

```bash
# Inject all API standards into current conversation
/inject-standards api

# Inject specific standards for database work
/inject-standards database/migrations database/queries

# Inject global naming conventions
/inject-standards root/naming

# Inject everything in root folder
/inject-standards root
```

When creating a Claude Skill, the command asks whether to use references or copy content:

```markdown
# Example: Using references (lightweight)
@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md

# Example: Using content (self-contained)
--- Standard: api/response-format ---
[full content pasted]
--- End Standard ---
```

**Sources:** [commands/agent-os/inject-standards.md:15-23](), [commands/agent-os/inject-standards.md:243-279]()

## Integration with AI Tools

Agent OS v3.0 focuses on enhancing AI tools rather than replacing their capabilities.

### Claude Code Plan Mode Integration

```mermaid
graph TB
    subgraph "Agent OS Responsibilities"
        Product["Product Context<br/>agent-os/product/"]
        Standards["Standards Repository<br/>agent-os/standards/"]
        Inject["Smart Injection<br/>/inject-standards"]
        Shape["Context Gathering<br/>/shape-spec"]
    end
    
    subgraph "Claude Plan Mode Responsibilities"
        PlanUI["Plan Mode UI"]
        TaskGen["Task Generation"]
        TaskTrack["Task Tracking"]
        Impl["Implementation"]
    end
    
    Product --> Shape
    Standards --> Inject
    Inject --> Shape
    
    Shape -.->|"Enhances with context"| PlanUI
    PlanUI --> TaskGen
    TaskGen --> TaskTrack
    TaskTrack --> Impl
    
    Impl -.->|"New patterns emerge"| Standards
```

**Division of Responsibilities:**

| Agent OS Handles | Claude Plan Mode Handles |
|------------------|--------------------------|
| Product vision documentation | Plan mode UI and experience |
| Pattern discovery and standardization | Task breakdown and sequencing |
| Context-aware standards injection | Task list management |
| Spec folder structure and archiving | Implementation execution |

**Sources:** [CHANGELOG.md:14-20]()

### Cursor Integration

Cursor users run Agent OS commands in chat to inject standards into context:

```bash
# In Cursor chat
/inject-standards
# Auto-suggests based on files you're editing

/inject-standards api
# Explicitly injects all API standards
```

The standards are read into the conversation context, available for the next request.

**Sources:** [CHANGELOG.md:6-44]()

### Other AI Tools

Agent OS commands work with any AI coding tool that supports:
- Reading from file system
- Interactive question/answer (for `AskUserQuestion` tool)
- Plan mode or multi-turn conversations

The standards injection system is tool-agnostic—it adapts output format based on the detected scenario.

**Sources:** [commands/agent-os/inject-standards.md:29-57]()

## Standards-Driven Development Best Practices

### When to Discover Standards

**Early discovery:**
- After implementing first 2-3 features in a new project
- Patterns have emerged but aren't yet documented
- Team members are asking "how should we do X?"

**Ongoing discovery:**
- After major refactoring that established new patterns
- When onboarding reveals undocumented tribal knowledge
- Before scaling team (standardize before adding developers)

**Sources:** [commands/agent-os/discover-standards.md:40-66]()

### Writing Concise Standards

Standards are injected into AI context windows. Verbosity costs tokens.

**Good standard (concise):**

```markdown
# Error Responses

Use error codes: `AUTH_001`, `DB_001`, `VAL_001`

\`\`\`json
{ "success": false, "error": { "code": "AUTH_001", "message": "..." } }
\`\`\`

- Always include both code and message
- Log full error server-side, return safe message to client
```

**Bad standard (verbose):**

```markdown
# Error Handling Guidelines

When an error occurs in our application, we have established 
a consistent pattern for how errors should be formatted and 
returned to the client. This helps maintain consistency across 
our API and makes it easier for frontend developers...
[continues for 3 more paragraphs]
```

**Key principles:**
- Lead with the rule, explain why second (if needed)
- Use code examples over prose
- Skip the obvious (don't document what code makes clear)
- One standard per concept
- Bullet points over paragraphs

**Sources:** [commands/agent-os/discover-standards.md:166-197]()

### Maintaining Standards

**Update triggers:**
- Pattern evolves during feature development
- Exception to standard discovered
- Standard becomes obsolete due to technology change

**Update process:**
1. Edit the `.md` file directly in `agent-os/standards/[domain]/`
2. Run `/index-standards` to update descriptions if needed
3. Consider syncing to base installation (see [Update and Maintenance](#3.5))

**Sources:** [commands/agent-os/index-standards.md:115-121]()

### Spec Organization

Specs accumulate over time. The timestamped folder structure keeps them organized:

```
agent-os/specs/
├── 2026-01-15-1030-user-authentication/
├── 2026-01-17-1445-email-notifications/
├── 2026-01-20-0915-admin-dashboard/
└── 2026-01-22-1620-export-feature/
```

Benefits:
- Chronological order shows development sequence
- Feature slug makes specs discoverable
- Each spec is self-contained with its own standards snapshot
- Months later, search by feature name or date

**Sources:** [commands/agent-os/shape-spec.md:110-124]()

### Iteration Loop

The workflow is cyclical—implementation reveals new patterns, which become standards, which inform future specs:

```mermaid
graph LR
    Plan["Plan feature<br/>/shape-spec"]
    Implement["Implement<br/>in Plan Mode"]
    Review["Review code<br/>for patterns"]
    Discover["Document patterns<br/>/discover-standards"]
    
    Plan --> Implement
    Implement --> Review
    Review --> Discover
    Discover -.->|"Standards inform<br/>next feature"| Plan
```

This creates a learning system where the codebase's patterns continuously improve the development process.

**Sources:** [CHANGELOG.md:6-44]()

---

**Complete Workflow Sources:** [commands/agent-os/plan-product.md:1-205](), [commands/agent-os/discover-standards.md:1-262](), [commands/agent-os/shape-spec.md:1-268](), [commands/agent-os/inject-standards.md:1-292](), [commands/agent-os/index-standards.md:1-125](), [CHANGELOG.md:6-44]()

---

# Page: Product Planning

# Product Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

Product Planning in Agent OS refers to establishing foundational product documentation that provides context for all future development work. This page covers the `/plan-product` command, which creates three core product documents through an interactive conversation. For information about using these product documents during feature planning, see [Shaping Specifications](#5.2). For broader workflow integration, see [Integration with AI Tools](#5.3).

## Overview

The `/plan-product` command initializes or updates product documentation by guiding you through an interactive questionnaire. It creates three files in the `agent-os/product/` directory:

| File | Purpose | Used By |
|------|---------|---------|
| `mission.md` | Product vision, problem statement, target users | `/shape-spec` for context alignment |
| `roadmap.md` | Development phases, MVP features, future plans | Spec planning and prioritization |
| `tech-stack.md` | Technology choices, frameworks, infrastructure | Code generation, standards discovery |

The command uses the `AskUserQuestion` tool to conduct a lightweight conversation that gathers just enough information to create useful documentation without over-documenting upfront.

**Sources:** [commands/agent-os/plan-product.md:1-10]()

## Command Execution Flow

### Initial State Detection

When you run `/plan-product`, the command first checks for existing product documentation to avoid overwriting your work.

**Diagram: Product Planning Initialization Flow**

```mermaid
flowchart TD
    Start["User runs /plan-product"]
    CheckDir{"agent-os/product/<br/>exists?"}
    CheckFiles{"mission.md,<br/>roadmap.md, or<br/>tech-stack.md<br/>exist?"}
    AskOverwrite["AskUserQuestion:<br/>1. Start fresh<br/>2. Update specific files<br/>3. Cancel"]
    UserChoice{"User<br/>choice?"}
    SelectFiles["AskUserQuestion:<br/>Which files to update?"]
    StartFresh["Proceed to gather<br/>all product info"]
    GatherSelected["Gather info only for<br/>selected files"]
    Cancel["Stop execution"]
    
    Start --> CheckDir
    CheckDir -->|No| StartFresh
    CheckDir -->|Yes| CheckFiles
    CheckFiles -->|None found| StartFresh
    CheckFiles -->|Files found| AskOverwrite
    AskOverwrite --> UserChoice
    UserChoice -->|"1"| StartFresh
    UserChoice -->|"2"| SelectFiles
    UserChoice -->|"3"| Cancel
    SelectFiles --> GatherSelected
    
    StartFresh --> GatherVision
    GatherSelected --> GatherVision
    
    GatherVision["Step 2: Gather<br/>Product Vision"]
```

**Sources:** [commands/agent-os/plan-product.md:13-38]()

### Interactive Questionnaire

The command asks one question at a time to avoid overwhelming the user. Each question targets specific content needed for the output files.

**Diagram: Question Flow and File Mapping**

```mermaid
flowchart LR
    subgraph "Mission Questions"
        Q1["What problem does<br/>this product solve?"]
        Q2["Who is this<br/>product for?"]
        Q3["What makes your<br/>solution unique?"]
    end
    
    subgraph "Roadmap Questions"
        Q4["What are MVP<br/>must-have features?"]
        Q5["What features are<br/>planned for after launch?"]
    end
    
    subgraph "Tech Stack Questions"
        CheckStd{"agent-os/standards/<br/>global/tech-stack.md<br/>exists?"}
        Q6a["Use standard or<br/>specify different?"]
        Q6b["What technologies<br/>does project use?"]
    end
    
    subgraph "Output Files"
        MissionMD["agent-os/product/<br/>mission.md"]
        RoadmapMD["agent-os/product/<br/>roadmap.md"]
        TechStackMD["agent-os/product/<br/>tech-stack.md"]
    end
    
    Q1 --> MissionMD
    Q2 --> MissionMD
    Q3 --> MissionMD
    
    Q4 --> RoadmapMD
    Q5 --> RoadmapMD
    
    CheckStd -->|Yes| Q6a
    CheckStd -->|No| Q6b
    Q6a -->|Different| Q6b
    Q6a -->|Same| TechStackMD
    Q6b --> TechStackMD
```

**Sources:** [commands/agent-os/plan-product.md:41-122]()

### Tech Stack Standard Integration

The command integrates with the standards system by checking for a pre-existing tech stack standard. This allows teams to reuse common technology configurations.

**Table: Tech Stack Decision Logic**

| Condition | User Prompt | Outcome |
|-----------|-------------|---------|
| `agent-os/standards/global/tech-stack.md` exists | "Same as standard or different?" | If same: copy standard content to `product/tech-stack.md` |
| Standard exists, user chooses "Different" | "What technologies does this project use?" | User specifies custom tech stack |
| Standard does not exist | "What technologies does this project use?" | User specifies tech stack from scratch |

**Sources:** [commands/agent-os/plan-product.md:90-122]()

## Output File Structure

### mission.md

The mission file captures the product's core purpose in three sections:

```markdown
# Product Mission

## Problem

[Description of the pain point or problem being solved]

## Target Users

[Description of who the product serves]

## Solution

[What makes this solution unique or different]
```

This concise structure provides enough context for AI agents to understand product goals when planning features without consuming excessive tokens.

**Sources:** [commands/agent-os/plan-product.md:129-145]()

### roadmap.md

The roadmap organizes features by development phases:

```markdown
# Product Roadmap

## Phase 1: MVP

[Must-have features for initial launch]

## Phase 2: Post-Launch

[Planned future features, or "To be determined"]
```

The `/shape-spec` command reads this file to ensure new features align with the current development phase. See [Shaping Specifications](#5.2) for details on how roadmap context influences spec planning.

**Sources:** [commands/agent-os/plan-product.md:147-159]()

### tech-stack.md

The tech stack file documents technology choices organized by layer:

```markdown
# Tech Stack

## Frontend

[Frontend frameworks and technologies, or "N/A"]

## Backend

[Backend frameworks and technologies, or "N/A"]

## Database

[Database system, or "N/A"]

## Other

[Hosting, APIs, third-party services]
```

This file informs code generation patterns and helps the `/discover-standards` command identify technology-specific patterns to document.

**Sources:** [commands/agent-os/plan-product.md:162-183]()

## File System Integration

**Diagram: Product Planning File System Layout**

```mermaid
graph TB
    subgraph "Base Installation"
        BaseStd["~/agent-os/profiles/<br/>default/standards/<br/>global/tech-stack.md"]
    end
    
    subgraph "Project Installation"
        ProjStd["agent-os/standards/<br/>global/tech-stack.md"]
        ProjProduct["agent-os/product/"]
        Mission["mission.md"]
        Roadmap["roadmap.md"]
        TechStack["tech-stack.md"]
    end
    
    subgraph "Command: plan-product"
        ReadStd["Read tech-stack.md<br/>if exists"]
        AskQuestions["Ask interactive<br/>questions"]
        CreateFiles["Create product<br/>documentation"]
    end
    
    subgraph "Commands that Read Product Docs"
        ShapeSpec["/shape-spec<br/>Step 4"]
        DiscoverStd["/discover-standards<br/>tech detection"]
    end
    
    BaseStd -.->|"copied during<br/>project-install"| ProjStd
    ProjStd --> ReadStd
    ReadStd --> AskQuestions
    AskQuestions --> CreateFiles
    CreateFiles --> Mission
    CreateFiles --> Roadmap
    CreateFiles --> TechStack
    
    Mission --> ShapeSpec
    Roadmap --> ShapeSpec
    TechStack --> ShapeSpec
    TechStack --> DiscoverStd
    
    ProjProduct --> Mission
    ProjProduct --> Roadmap
    ProjProduct --> TechStack
```

**Sources:** [commands/agent-os/plan-product.md:90-107](), [commands/agent-os/shape-spec.md:76-90]()

## Integration with Development Workflow

### Context for Spec Shaping

The `/shape-spec` command reads product documentation to align feature planning with product goals. When shaping a spec, the command:

1. Checks if `agent-os/product/` exists
2. Reads `mission.md`, `roadmap.md`, and `tech-stack.md`
3. Summarizes relevant product context
4. Asks: "Should this feature align with any specific product goals or constraints?"

This ensures new features stay aligned with the product vision without requiring manual context gathering.

**Sources:** [commands/agent-os/shape-spec.md:76-90]()

### Standards Discovery

The tech stack file influences pattern discovery. The `/discover-standards` command can reference `tech-stack.md` to:

- Identify technology-specific areas to analyze (e.g., "React Components" if React is listed)
- Suggest appropriate standard categories (e.g., `javascript/` for JS frameworks)
- Validate that discovered patterns align with declared technologies

**Sources:** [commands/agent-os/discover-standards.md:13-36]()

## Command Invocation

### Basic Usage

```bash
/plan-product
```

The command requires no arguments. It conducts an interactive conversation using the `AskUserQuestion` tool, waiting for your response before proceeding to each next question.

### When to Run

| Scenario | Action |
|----------|--------|
| New project setup | Run `/plan-product` first to establish product context |
| Product pivot or major change | Re-run to update `mission.md` and `roadmap.md` |
| Technology stack changes | Re-run and select option 2 to update only `tech-stack.md` |
| Before first feature spec | Ensure product docs exist so `/shape-spec` has context |

**Sources:** [commands/agent-os/plan-product.md:1-10]()

## Completion and Validation

### Confirmation Output

When all files are created, the command outputs:

```
✓ Product documentation created:

  agent-os/product/mission.md
  agent-os/product/roadmap.md
  agent-os/product/tech-stack.md

Review these files to ensure they accurately capture your product vision.
You can edit them directly or run /plan-product again to update.
```

### Post-Creation Actions

After creation, you can:

1. **Review and edit** files directly - they're plain markdown
2. **Commit to version control** - share product vision with your team
3. **Run `/shape-spec`** - start planning features with product context
4. **Update anytime** - re-run `/plan-product` and choose option 2 to update specific files

**Sources:** [commands/agent-os/plan-product.md:186-199]()

## Implementation Details

### AskUserQuestion Tool Usage

The command implements a strict one-question-at-a-time pattern to avoid overwhelming users. Every user interaction uses the `AskUserQuestion` tool rather than plain text prompts.

**Table: Question Patterns**

| Step | Question Type | Example |
|------|---------------|---------|
| Overwrite check | Multiple choice | "1. Start fresh 2. Update specific files 3. Cancel" |
| Vision gathering | Open-ended | "What problem does this product solve?" |
| Tech stack | Conditional | "Same as standard or different?" then "What technologies?" |
| Confirmation | Yes/no | "Accept this description?" |

**Sources:** [commands/agent-os/plan-product.md:6-9]()

### Lightweight Documentation Philosophy

The command is designed to create "just enough" documentation:

- If users provide brief answers, files are created with brief content
- If users want to skip sections, placeholders like "To be defined" are inserted
- Files can be expanded later as the product evolves
- Focus is on getting started, not comprehensive documentation

This philosophy aligns with v3.0's focus on practical, AI-consumable documentation rather than exhaustive human documentation.

**Sources:** [commands/agent-os/plan-product.md:200-205](), [CHANGELOG.md:6-20]()

## Version History

### v3.0 Changes

Version 3.0 streamlined product planning by:

- Integrating `AskUserQuestion` tool throughout the workflow
- Simplifying the interactive flow
- Removing the `decisions.md` file (deprecated in v1.4.1)
- Focusing on three core files that provide maximum value for AI context

### v2.1 and Earlier

Earlier versions included additional product documentation files and more complex workflows. The v3.0 refactor removed implementation orchestration features, keeping only the core product context files that enhance spec planning and standards discovery.

**Sources:** [CHANGELOG.md:6-37](), [CHANGELOG.md:223-229]()

---

# Page: Shaping Specifications

# Shaping Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The `/shape-spec` command enhances AI-powered Plan Mode sessions by gathering relevant context before specification work begins. This page documents how `/shape-spec` integrates standards, product documentation, and reference code to create well-informed feature plans. For information about creating the product documentation that `/shape-spec` references, see [Product Planning](#5.1). For details on how `/shape-spec` works with various AI tools, see [Integration with AI Tools](#5.3). For complete command syntax and options, see [/shape-spec Command Reference](#6.5).

---

## Overview

The `/shape-spec` command operates as a pre-planning assistant that runs within Plan Mode sessions. Unlike earlier Agent OS versions that attempted to write specifications directly, v3.0 defers spec writing to modern AI tools' native planning capabilities (Claude Code's Plan Mode, Cursor's planning features, etc.) while focusing on what Agent OS does best: injecting relevant standards and gathering context.

The command executes an interactive interview process that:

1. Clarifies feature scope through targeted questions
2. Gathers visual references and design materials  
3. Identifies similar implementations in the codebase
4. Surfaces relevant product goals and constraints
5. Injects applicable coding standards
6. Structures the plan with documentation as Task 1

Sources: [commands/agent-os/shape-spec.md:1-10](), [CHANGELOG.md:6-32]()

---

## Plan Mode Requirement

The `/shape-spec` command **must** be executed within a Plan Mode session. The command includes explicit validation logic that checks the execution context before proceeding.

### Validation Check

The command begins with a prerequisite check:

```markdown
**Before proceeding, check if you are currently in plan mode.**

If NOT in plan mode, **stop immediately** and tell the user:
```

Sources: [commands/agent-os/shape-spec.md:11-23]()

### Why Plan Mode Is Required

Plan Mode provides:
- Structured task breakdown capabilities
- Native planning interfaces in AI tools
- Task ordering and dependency management
- Built-in approval workflows

The `/shape-spec` command enhances these native capabilities rather than replacing them. It adds standards awareness and context gathering that Plan Mode sessions would otherwise lack.

Sources: [CHANGELOG.md:16-31]()

---

## Execution Flow

**Diagram: Shape-Spec Execution Sequence**

```mermaid
flowchart TD
    Start["User runs /shape-spec"] --> CheckPlan{"In Plan Mode?"}
    CheckPlan -->|No| StopError["Stop: Must be in Plan Mode"]
    CheckPlan -->|Yes| Step1["Step 1: Clarify scope via AskUserQuestion"]
    
    Step1 --> Step2["Step 2: Gather visuals"]
    Step2 --> Step3["Step 3: Identify reference implementations"]
    Step3 --> CheckProduct{"agent-os/product/ exists?"}
    
    CheckProduct -->|Yes| Step4Read["Step 4: Read mission.md, roadmap.md, tech-stack.md"]
    CheckProduct -->|No| Step5["Step 5: Surface relevant standards"]
    Step4Read --> Step5
    
    Step5 --> CallInject["/inject-standards integration"]
    CallInject --> ReadIndex["Read agent-os/standards/index.yml"]
    ReadIndex --> MatchStandards["Match standards to feature context"]
    MatchStandards --> ConfirmStandards["Confirm standards with user"]
    
    ConfirmStandards --> Step6["Step 6: Generate spec folder name"]
    Step6 --> Step7["Step 7: Structure plan with Task 1 = Save spec docs"]
    Step7 --> Step8["Step 8: Complete implementation tasks"]
    Step8 --> Step9["Step 9: Ready for execution"]
    
    Step9 --> Output["Plan ready in Plan Mode interface"]
```

Sources: [commands/agent-os/shape-spec.md:25-180]()

---

## The Nine-Step Process

### Step 1: Clarify What We're Building

The command uses the `AskUserQuestion` tool to gather feature scope:

```
What are we building? Please describe the feature or change.

(Be as specific as you like — I'll ask follow-up questions if needed)
```

Based on the response, the command may ask 1-2 clarifying questions:
- "Is this a new feature or a change to existing functionality?"
- "What's the expected outcome when this is done?"
- "Are there any constraints or requirements I should know about?"

Sources: [commands/agent-os/shape-spec.md:27-41]()

### Step 2: Gather Visuals

The command requests design materials:

```
Do you have any visuals to reference?

- Mockups or wireframes
- Screenshots of similar features
- Examples from other apps

(Paste images, share file paths, or say "none")
```

Provided visuals are noted for inclusion in the `visuals/` subdirectory of the spec folder.

Sources: [commands/agent-os/shape-spec.md:43-56]()

### Step 3: Identify Reference Implementations

The command asks about similar existing code:

```
Is there similar code in this codebase I should reference?

Examples:
- "The comments feature is similar to what we're building"
- "Look at how src/features/notifications/ handles real-time updates"
- "No existing references"

(Point me to files, folders, or features to study)
```

Referenced implementations are read and analyzed to inform the plan.

Sources: [commands/agent-os/shape-spec.md:58-73]()

### Step 4: Check Product Context

The command checks for the existence of `agent-os/product/` and reads product documentation files if present:

| File | Purpose |
|------|---------|
| `mission.md` | Product vision and target users |
| `roadmap.md` | Development phases and priorities |
| `tech-stack.md` | Technology choices and architecture |

If product documentation exists, the command presents key points and confirms alignment:

```
I found product context in agent-os/product/. Should this feature align with any specific product goals or constraints?

Key points from your product docs:
- [summarize relevant points]

(Confirm alignment or note any adjustments)
```

Sources: [commands/agent-os/shape-spec.md:75-90]()

### Step 5: Surface Relevant Standards

The command reads `agent-os/standards/index.yml` to identify standards that may apply to the feature being built. It presents findings for user confirmation:

```
Based on what we're building, these standards may apply:

1. **api/response-format** — API response envelope structure
2. **api/error-handling** — Error codes and exception handling
3. **database/migrations** — Migration patterns

Should I include these in the spec? (yes / adjust: remove 3, add frontend/forms)
```

Once confirmed, the command reads the selected standards files to include their content in the plan context.

Sources: [commands/agent-os/shape-spec.md:92-109]()

### Step 6: Generate Spec Folder Name

The command creates a folder name using this format:

```
YYYY-MM-DD-HHMM-{feature-slug}/
```

Components:
- `YYYY-MM-DD-HHMM`: Current timestamp
- `{feature-slug}`: Derived from feature description (lowercase, hyphens, max 40 characters)

Example: `2026-01-15-1430-user-comment-system/`

The spec folder will be created in `agent-os/specs/`. If this directory doesn't exist, it's created when saving the spec folder.

Sources: [commands/agent-os/shape-spec.md:111-123]()

### Step 7: Structure the Plan

The command builds the plan with **Task 1 always being "Save spec documentation"**. This ensures all shaping work is preserved before implementation begins.

Task 1 creates the spec folder with:
- `plan.md`: The full plan
- `shape.md`: Shaping notes (scope, decisions, context)
- `standards.md`: Relevant standards that apply
- `references.md`: Pointers to reference implementations
- `visuals/`: Mockups or screenshots (if provided)

Sources: [commands/agent-os/shape-spec.md:125-157]()

### Step 8: Complete the Plan

After Task 1 is confirmed, the command continues building implementation tasks based on:
- Feature scope from Step 1
- Patterns from reference implementations (Step 3)
- Constraints from standards (Step 5)

Each task is specific and actionable.

Sources: [commands/agent-os/shape-spec.md:159-167]()

### Step 9: Ready for Execution

When the plan is complete:

```
Plan complete. When you approve and execute:

1. Task 1 will save all spec documentation first
2. Then implementation tasks will proceed

Ready to start? (approve / adjust)
```

Sources: [commands/agent-os/shape-spec.md:169-179]()

---

## File System Interactions

**Diagram: File System Read and Write Operations**

```mermaid
graph TD
    subgraph Input["Input Files (Read)"]
        ProductDir["agent-os/product/"]
        Mission["mission.md"]
        Roadmap["roadmap.md"]
        TechStack["tech-stack.md"]
        
        StandardsDir["agent-os/standards/"]
        IndexYML["index.yml"]
        StandardFiles["*.md (various folders)"]
        
        RefCode["Reference Implementation Code"]
        
        ProductDir --> Mission
        ProductDir --> Roadmap
        ProductDir --> TechStack
        StandardsDir --> IndexYML
        StandardsDir --> StandardFiles
    end
    
    subgraph Process["shape-spec Process"]
        ShapeCmd["/shape-spec command"]
        Step4["Step 4: Read product context"]
        Step5["Step 5: Query standards index"]
        InjectCall["Call /inject-standards"]
        Step3["Step 3: Analyze reference code"]
    end
    
    subgraph Output["Output Files (Write)"]
        SpecsDir["agent-os/specs/"]
        SpecFolder["YYYY-MM-DD-HHMM-feature-slug/"]
        PlanMD["plan.md"]
        ShapeMD["shape.md"]
        StandardsMD["standards.md"]
        ReferencesMD["references.md"]
        VisualsDir["visuals/"]
        
        SpecsDir --> SpecFolder
        SpecFolder --> PlanMD
        SpecFolder --> ShapeMD
        SpecFolder --> StandardsMD
        SpecFolder --> ReferencesMD
        SpecFolder --> VisualsDir
    end
    
    Mission --> Step4
    Roadmap --> Step4
    TechStack --> Step4
    IndexYML --> Step5
    StandardFiles --> InjectCall
    RefCode --> Step3
    
    ShapeCmd --> Step3
    ShapeCmd --> Step4
    ShapeCmd --> Step5
    Step5 --> InjectCall
    
    InjectCall --> PlanMD
    Step4 --> ShapeMD
    Step5 --> StandardsMD
    Step3 --> ReferencesMD
```

Sources: [commands/agent-os/shape-spec.md:75-90](), [commands/agent-os/shape-spec.md:92-109](), [commands/agent-os/shape-spec.md:181-192]()

---

## Integration with Inject-Standards

The `/shape-spec` command internally invokes `/inject-standards` during Step 5 to surface relevant standards. This integration is automatic and transparent to the user.

**Diagram: Shape-Spec and Inject-Standards Integration**

```mermaid
sequenceDiagram
    participant User
    participant ShapeSpec as "/shape-spec"
    participant InjectStandards as "/inject-standards"
    participant IndexYML as "standards/index.yml"
    participant StandardFiles as "standards/*.md"
    
    User->>ShapeSpec: Run /shape-spec in Plan Mode
    ShapeSpec->>User: Step 1-3: Clarify scope, gather visuals, references
    ShapeSpec->>ShapeSpec: Step 4: Read product context
    
    Note over ShapeSpec,InjectStandards: Step 5: Surface Relevant Standards
    
    ShapeSpec->>InjectStandards: Invoke with feature context
    InjectStandards->>IndexYML: Read standard descriptions
    InjectStandards->>InjectStandards: Match index descriptions to feature context
    InjectStandards->>User: Present suggested standards
    User->>InjectStandards: Confirm selection
    InjectStandards->>StandardFiles: Read confirmed standard files
    InjectStandards->>ShapeSpec: Return standards content
    
    ShapeSpec->>ShapeSpec: Step 6-9: Generate folder, structure plan
    ShapeSpec->>User: Present complete plan
```

Sources: [commands/agent-os/shape-spec.md:92-109](), [commands/agent-os/inject-standards.md:28-91]()

### How Standards Are Selected

The `/inject-standards` command operates in auto-suggest mode when called by `/shape-spec`:

1. Reads `agent-os/standards/index.yml` for standard descriptions
2. Analyzes the feature context gathered in Steps 1-4
3. Matches index descriptions against the work context
4. Presents 2-5 focused suggestions
5. Confirms selection with the user via `AskUserQuestion`
6. Reads the full content of confirmed standards

Sources: [commands/agent-os/inject-standards.md:59-91]()

---

## Spec Folder Structure

The `/shape-spec` command creates a timestamped folder in `agent-os/specs/` containing all shaping documentation. This folder structure enables:
- Discoverability months later
- Understanding what was built and why
- Reference for similar future features

### Directory Layout

```
agent-os/specs/{YYYY-MM-DD-HHMM-feature-slug}/
├── plan.md           # The full plan (Plan Mode output)
├── shape.md          # Shaping decisions and context
├── standards.md      # Which standards apply and key points
├── references.md     # Pointers to similar code
└── visuals/          # Mockups, screenshots (if any)
```

Sources: [commands/agent-os/shape-spec.md:181-192]()

### File Contents

#### shape.md

Captures the shaping conversation and decisions:

```markdown
# {Feature Name} — Shaping Notes

## Scope

[What we're building, from Step 1]

## Decisions

- [Key decisions made during shaping]
- [Constraints or requirements noted]

## Context

- **Visuals:** [List of visuals provided, or "None"]
- **References:** [Code references studied]
- **Product alignment:** [Notes from product context, or "N/A"]

## Standards Applied

- api/response-format — [why it applies]
- api/error-handling — [why it applies]
```

Sources: [commands/agent-os/shape-spec.md:194-220]()

#### standards.md

Includes the full content of each relevant standard:

```markdown
# Standards for {Feature Name}

The following standards apply to this work.

---

## api/response-format

[Full content of the standard file]

---

## api/error-handling

[Full content of the standard file]
```

Sources: [commands/agent-os/shape-spec.md:222-242]()

#### references.md

Documents similar implementations studied:

```markdown
# References for {Feature Name}

## Similar Implementations

### {Reference 1 name}

- **Location:** `src/features/comments/`
- **Relevance:** [Why this is relevant]
- **Key patterns:** [What to borrow from this]

### {Reference 2 name}

...
```

Sources: [commands/agent-os/shape-spec.md:244-260]()

---

## Context Optimization

The `/shape-spec` command is designed to gather context efficiently without overwhelming AI context windows:

| Principle | Implementation |
|-----------|----------------|
| **Lightweight shaping** | Captures enough to start, not exhaustive documentation |
| **Focused standards** | Injects 2-5 relevant standards, not entire standards library |
| **Selective product docs** | Summarizes relevant points from product context |
| **Reference pointers** | Links to code rather than reading entire implementations |
| **One question at a time** | Prevents user overwhelm during interview process |

Sources: [commands/agent-os/shape-spec.md:6-10](), [commands/agent-os/shape-spec.md:262-267]()

---

## Task 1: Save Spec Documentation

A key design principle of `/shape-spec` is that **Task 1 always saves the spec documentation** before implementation begins. This ensures:

1. All shaping work is preserved
2. Context is available if implementation is paused
3. Documentation is discoverable for future reference
4. Standards are recorded for the feature

The plan structure always follows this pattern:

```markdown
## Task 1: Save Spec Documentation

Create `agent-os/specs/{folder-name}/` with:

- **plan.md** — This full plan
- **shape.md** — Shaping notes (scope, decisions, context from our conversation)
- **standards.md** — Relevant standards that apply to this work
- **references.md** — Pointers to reference implementations studied
- **visuals/** — Any mockups or screenshots provided

## Task 2: [First implementation task]

[Description based on the feature]

## Task 3: [Next task]

...
```

Sources: [commands/agent-os/shape-spec.md:127-157]()

---

## AskUserQuestion Usage

The `/shape-spec` command enforces consistent user interaction through the `AskUserQuestion` tool. Every question posed to the user must use this tool.

### Interaction Pattern

The command follows this pattern throughout all steps:

1. Use `AskUserQuestion` to present a question
2. Wait for user response
3. Process the response
4. Continue to next step

This pattern ensures:
- Consistent user experience
- Clear separation between agent reasoning and user input
- No assumptions made without confirmation

Example from Step 1:

```
What are we building? Please describe the feature or change.

(Be as specific as you like — I'll ask follow-up questions if needed)
```

Sources: [commands/agent-os/shape-spec.md:6-10](), [commands/agent-os/shape-spec.md:29-35]()

---

## Relationship to Other Commands

### Dependencies

The `/shape-spec` command depends on:

| Command | Relationship | Optional/Required |
|---------|-------------|-------------------|
| `/plan-product` | Provides product context files that `/shape-spec` reads | Optional but recommended |
| `/discover-standards` | Creates standards that `/shape-spec` injects | Optional but recommended |
| `/inject-standards` | Called internally during Step 5 | Required (automatic) |
| `/index-standards` | Maintains index that `/inject-standards` queries | Required (automatic after discover) |

Sources: [commands/agent-os/shape-spec.md:75-109]()

### Workflow Position

In a complete Agent OS workflow:

1. `/plan-product` — Create mission, roadmap, tech stack
2. `/discover-standards` — Extract patterns from codebase
3. **`/shape-spec`** — Enhance Plan Mode with context and standards
4. Plan Mode execution — AI tool executes the enhanced plan

Sources: [CHANGELOG.md:22-31]()

---

## Version 3.0 Design Philosophy

The `/shape-spec` command embodies Agent OS v3.0's core philosophy: **enhance modern AI tools rather than replace them**.

### What Shape-Spec Does

- Gathers context from product documentation
- Surfaces relevant coding standards
- Asks targeted clarifying questions
- Structures documentation as Task 1

### What Shape-Spec Delegates

- Actual spec writing (to Plan Mode)
- Task breakdown (to Plan Mode)
- Implementation (to frontier models)
- Task execution (to AI coding tools)

This division of responsibility allows Agent OS to focus on its strengths (standards management, context injection) while leveraging the rapidly improving capabilities of AI coding tools.

Sources: [CHANGELOG.md:13-20](), [CHANGELOG.md:29-31]()

---

# Page: Integration with AI Tools

# Integration with AI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how Agent OS integrates with AI coding tools including Claude Code, Cursor, Antigravity, and others. It covers command installation, execution patterns, and how the standards injection system works across different tool contexts. For information about specific commands and their behavior, see [Command Reference](#6). For the overall development workflow, see [Development Workflow](#5).

Agent OS v3.0 is designed with a tool-agnostic philosophy: the core functionality (standards discovery, injection, and spec enhancement) works with any AI tool that can execute commands or read context files. Integration happens through two primary mechanisms: **command execution** and **context injection**.

---

## Command Installation Architecture

Agent OS commands are installed into your project's `.claude/commands/agent-os/` directory during project installation. This makes them available to AI tools that support command execution.

```mermaid
graph TD
    BaseInstall["~/agent-os/commands/"]
    ProjectInstall["project-install.sh"]
    ProjectCommands[".claude/commands/agent-os/"]
    
    ClaudeCode["Claude Code"]
    Cursor["Cursor"]
    OtherTools["Other AI Tools"]
    
    BaseInstall -->|"copies during installation"| ProjectInstall
    ProjectInstall -->|"installs to"| ProjectCommands
    
    ProjectCommands -->|"reads commands"| ClaudeCode
    ProjectCommands -->|"can access"| Cursor
    ProjectCommands -->|"can access"| OtherTools
    
    ClaudeCode -->|"native command palette"| Commands["Command Execution"]
    Cursor -->|"via chat interface"| Commands
    OtherTools -->|"via file reading"| Commands
```

**Sources:** [scripts/project-install.sh:1-300](), [CHANGELOG.md:6-44](), [README.md:1-42]()

### Command File Structure

The `.claude/commands/agent-os/` directory contains all v3.0 commands:

| Command File | Purpose |
|--------------|---------|
| `discover-standards.md` | Analyze codebase to create standards |
| `inject-standards.md` | Add relevant standards to context |
| `shape-spec.md` | Enhance Plan Mode with questions and standards |
| `index-standards.md` | Rebuild the standards catalog |
| `plan-product.md` | Create product vision documentation |

Each command file is a markdown document containing both human-readable instructions and structured directives that AI tools can parse and execute.

**Sources:** [CHANGELOG.md:24-31](), [scripts/project-install.sh:1-300]()

---

## Integration with Claude Code

Claude Code provides the most sophisticated integration with Agent OS through its native command system and Plan Mode support.

### Command Execution in Claude Code

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant CommandFile as "Command File<br/>.claude/commands/agent-os/"
    participant Standards as "Standards<br/>.agent-os/standards/"
    participant Index as "index.yml"
    
    User->>ClaudeCode: "Type / to see commands"
    ClaudeCode->>CommandFile: "Reads available commands"
    ClaudeCode-->>User: "Shows /discover-standards,<br/>/inject-standards, etc."
    User->>ClaudeCode: "Selects /inject-standards"
    ClaudeCode->>CommandFile: "Loads command instructions"
    ClaudeCode->>Index: "Queries detection rules"
    ClaudeCode->>Standards: "Reads relevant .md files"
    ClaudeCode-->>User: "Injects standards into conversation"
```

**Sources:** [CHANGELOG.md:14-20](), [CHANGELOG.md:78-84]()

Claude Code's command palette (triggered with `/`) automatically discovers Agent OS commands from the `.claude/commands/agent-os/` directory. When you invoke a command, Claude reads the command file's instructions and executes the workflow defined within it.

### Plan Mode Integration

Plan Mode is Claude Code's native spec-writing interface. Agent OS enhances Plan Mode through the `/shape-spec` command, which runs before or during a Plan Mode session.

```mermaid
graph LR
    User["Developer Idea"]
    ShapeSpec["/shape-spec"]
    ProductDocs[".agent-os/product/<br/>mission.md<br/>roadmap.md<br/>tech-stack.md"]
    InjectStd["/inject-standards"]
    IndexYML["index.yml<br/>Context detection"]
    Standards["Relevant<br/>Standards"]
    PlanMode["Claude Code<br/>Plan Mode"]
    SpecOutput[".agent-os/specs/<br/>feature-name/"]
    
    User -->|"Rough idea"| ShapeSpec
    ShapeSpec -->|"Reads context"| ProductDocs
    ShapeSpec -->|"Calls internally"| InjectStd
    InjectStd -->|"Queries"| IndexYML
    InjectStd -->|"Retrieves"| Standards
    ShapeSpec -->|"Asks targeted questions"| User
    ShapeSpec -->|"Enhanced with standards"| PlanMode
    PlanMode -->|"Creates plan"| SpecOutput
```

**Sources:** [CHANGELOG.md:29-31](), [CHANGELOG.md:14-20]()

The `/shape-spec` command:
1. Loads product context from `.agent-os/product/` 
2. Internally invokes `/inject-standards` to get relevant standards based on the feature being planned
3. Asks clarifying questions informed by your product mission and standards
4. Prepares enhanced context for Plan Mode
5. Saves the resulting plan to `.agent-os/specs/`

This integration means Plan Mode sessions have access to your codebase patterns and product vision automatically.

### Evolution from Claude Code Skills (v2.1)

Version 2.1 supported converting standards into Claude Code Skills. This approach was deprecated in v3.0 in favor of the more flexible `/inject-standards` command.

**Sources:** [CHANGELOG.md:78-84]()

---

## Integration with Cursor

Cursor can access Agent OS commands through its chat interface, though the integration is less automatic than Claude Code's native command system.

### Using Commands in Cursor

```mermaid
graph TD
    User["Developer"]
    CursorChat["Cursor Chat Interface"]
    CommandFiles[".claude/commands/agent-os/<br/>command files"]
    
    User -->|"Request: 'Run discover-standards'"| CursorChat
    CursorChat -->|"Reads command file"| CommandFiles
    CommandFiles -->|"Provides instructions"| CursorChat
    CursorChat -->|"Executes workflow"| Results["Standards Discovery<br/>or Injection"]
```

**Sources:** [CHANGELOG.md:269-275](), [scripts/project-install.sh:1-300]()

To use Agent OS commands in Cursor:

1. Reference the command file explicitly: `"Read and execute .claude/commands/agent-os/discover-standards.md"`
2. Or describe the desired outcome: `"I need to inject relevant standards for this authentication feature"`

Cursor will read the command file and execute the instructions. The workflow is identical to Claude Code, but requires more explicit direction from the developer.

### Context Injection Patterns

Cursor benefits from Agent OS's context-aware injection system. When working on a feature, you can request standards injection and Cursor will:

1. Read `.agent-os/standards/index.yml`
2. Analyze your current context (files open, conversation history)
3. Inject relevant standards from `.agent-os/standards/`

**Sources:** [CHANGELOG.md:24-28]()

---

## Tool-Agnostic Design Philosophy

Version 3.0 embraces a tool-agnostic architecture. The core functionality works regardless of which AI tool you use.

### Universal Standards Injection

The `/inject-standards` command operates in two modes that work with any AI tool:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Auto-Suggest** | Analyzes context to propose relevant standards | Conversations, Plan Mode sessions |
| **Explicit** | User specifies which standards to include | Skills, custom prompts, specific contexts |

**Sources:** [CHANGELOG.md:24-28]()

### Context-Aware Architecture

```mermaid
graph TB
    subgraph "Any AI Tool"
        Conversation["Active Conversation<br/>or Session"]
        Context["Current Context<br/>(files, chat history)"]
    end
    
    subgraph "Agent OS Core"
        InjectCmd["/inject-standards"]
        AutoSuggest["Auto-Suggest Engine"]
        ExplicitMode["Explicit Selection"]
        IndexEngine["Index Query Engine"]
    end
    
    subgraph "Standards Repository"
        IndexYML["index.yml<br/>Detection Rules"]
        StandardsFiles["standards/*.md<br/>standards/api/*.md<br/>standards/backend/*.md"]
    end
    
    Conversation -->|"Provides context"| InjectCmd
    Context -->|"Analyzed by"| AutoSuggest
    
    InjectCmd -->|"auto mode"| AutoSuggest
    InjectCmd -->|"explicit mode"| ExplicitMode
    
    AutoSuggest -->|"Queries"| IndexEngine
    ExplicitMode -->|"Queries"| IndexEngine
    
    IndexEngine -->|"Reads rules"| IndexYML
    IndexEngine -->|"Retrieves content"| StandardsFiles
    
    StandardsFiles -->|"Injected into"| Conversation
```

**Sources:** [CHANGELOG.md:24-28]()

The system works by:

1. **Context Analysis**: The AI tool provides context about what you're building
2. **Index Query**: The `index.yml` file contains detection rules that map contexts to standards
3. **Intelligent Retrieval**: Relevant standards are retrieved from `.agent-os/standards/`
4. **Injection**: Standards content is added to the conversation or prompt

This architecture means Agent OS works identically whether you're using Claude Code, Cursor, Antigravity, or any other AI coding tool.

---

## Standards Injection Contexts

Agent OS standards can be injected into multiple contexts beyond just conversations.

### Injection Context Types

```mermaid
graph LR
    InjectCmd["/inject-standards"]
    
    Conv["Direct Conversations<br/>Chat interfaces"]
    Plan["Plan Mode Sessions<br/>Spec writing"]
    Skills["AI Tool Skills<br/>Reusable agents"]
    Custom["Custom Prompts<br/>Any context"]
    
    InjectCmd -->|"Context-aware injection"| Conv
    InjectCmd -->|"Enhanced with standards"| Plan
    InjectCmd -->|"Reference or content mode"| Skills
    InjectCmd -->|"User-specified standards"| Custom
    
    Conv -.->|"Auto-suggest based on"| ContextFiles["Open files<br/>Chat history"]
    Plan -.->|"Auto-suggest based on"| ProductDocs["Product docs<br/>Feature type"]
    Skills -.->|"Explicit selection"| UserChoice["User specifies<br/>which standards"]
    Custom -.->|"Explicit selection"| UserChoice
```

**Sources:** [CHANGELOG.md:24-28]()

### Conversation Context

When working directly in an AI tool's chat interface:

1. Invoke `/inject-standards` without arguments (auto-suggest mode)
2. The tool analyzes your current context (open files, conversation history)
3. Relevant standards are injected based on `index.yml` detection rules
4. Standards content is added to the conversation

**Example:**
```
User: "I need to build an authentication endpoint"
User: "/inject-standards"
AI: [Reads index.yml, detects "authentication" context]
AI: [Injects standards/api/authentication-patterns.md]
AI: "Based on your authentication standards, here's the recommended approach..."
```

### Plan Mode Context

The `/shape-spec` command automatically invokes `/inject-standards` during Plan Mode sessions:

1. Developer invokes `/shape-spec` with a feature idea
2. Command reads `.agent-os/product/mission.md`, `roadmap.md`, `tech-stack.md`
3. Internally calls `/inject-standards` with feature context
4. AI asks clarifying questions informed by standards
5. Plan Mode creates enhanced specification

**Sources:** [CHANGELOG.md:29-31]()

### Skills and Custom Prompts

For reusable AI agents or custom prompts:

1. Use explicit mode: `/inject-standards --explicit "api-patterns error-handling"`
2. Specified standards are injected by filename
3. Content can be included directly or referenced by path

This allows you to create custom AI agents that always have access to specific standards.

---

## File System Integration

AI tools integrate with Agent OS through the project's file system structure.

### Directory Layout for AI Tool Access

```mermaid
graph TB
    subgraph "Project Root"
        ClaudeDir[".claude/"]
        AgentOSDir[".agent-os/"]
    end
    
    subgraph ".claude/"
        CommandsDir["commands/agent-os/"]
        DiscoverCmd["discover-standards.md"]
        InjectCmd["inject-standards.md"]
        ShapeCmd["shape-spec.md"]
        IndexCmd["index-standards.md"]
        PlanCmd["plan-product.md"]
    end
    
    subgraph ".agent-os/"
        Standards["standards/"]
        StdIndex["standards/index.yml"]
        Product["product/"]
        Specs["specs/"]
    end
    
    ClaudeDir --> CommandsDir
    CommandsDir --> DiscoverCmd
    CommandsDir --> InjectCmd
    CommandsDir --> ShapeCmd
    CommandsDir --> IndexCmd
    CommandsDir --> PlanCmd
    
    AgentOSDir --> Standards
    AgentOSDir --> StdIndex
    AgentOSDir --> Product
    AgentOSDir --> Specs
    
    AITool["AI Coding Tool<br/>(Claude Code, Cursor, etc.)"]
    AITool -->|"Reads commands from"| CommandsDir
    AITool -->|"Reads standards from"| Standards
    AITool -->|"Queries"| StdIndex
    AITool -->|"Reads context from"| Product
    AITool -->|"Writes specs to"| Specs
```

**Sources:** [scripts/project-install.sh:1-300](), [CHANGELOG.md:283-285]()

### Command Execution Flow

When an AI tool executes an Agent OS command:

1. **Command Discovery**: Tool reads command file from `.claude/commands/agent-os/`
2. **Instruction Parsing**: Tool processes the markdown instructions in the command file
3. **File Access**: Tool reads/writes files in `.agent-os/` as directed by the command
4. **Result Output**: Tool provides results to the developer

This file-based integration means Agent OS is self-contained within your project. All commands and standards can be committed to version control for team access.

**Sources:** [CHANGELOG.md:280-285]()

### Version Control Integration

The file system structure is designed for git:

```
.claude/commands/agent-os/    # Committed - enables team access to commands
.agent-os/standards/          # Committed - shared standards across team
.agent-os/standards/index.yml # Committed - detection rules
.agent-os/product/            # Committed - product documentation
.agent-os/specs/              # Committed - feature specifications
```

All team members have access to the same commands and standards when they clone the repository. AI tools automatically discover and use these files without additional configuration.

**Sources:** [CHANGELOG.md:280-285]()

---

## Multi-Tool Workflows

Agent OS supports workflows that span multiple AI tools.

### Cross-Tool Standards Management

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant ClaudeCode as "Claude Code"
    participant Cursor as "Cursor"
    participant Standards as ".agent-os/standards/"
    participant Index as "index.yml"
    
    Dev->>ClaudeCode: "/discover-standards<br/>Extract API patterns"
    ClaudeCode->>Standards: "Creates standards/api/<br/>rest-patterns.md"
    ClaudeCode->>Index: "Updates detection rules"
    
    Note over Dev,Index: Standards now available<br/>to all tools
    
    Dev->>Cursor: "Build new endpoint"
    Cursor->>Index: "Queries for API context"
    Index-->>Cursor: "Points to rest-patterns.md"
    Cursor->>Standards: "Reads standard"
    Cursor-->>Dev: "Implements with pattern"
```

**Sources:** [CHANGELOG.md:24-28]()

Because standards are file-based and tool-agnostic:

1. Standards discovered in one tool are available to all tools
2. The `index.yml` detection rules work universally
3. Standards can be updated by any tool and changes are immediately available
4. Team members using different tools share the same standards

### Tool-Specific Optimizations

While the core system is tool-agnostic, Agent OS can optimize for tool-specific features:

| Tool | Optimization |
|------|--------------|
| **Claude Code** | Native command palette, Plan Mode integration, automatic command discovery |
| **Cursor** | Context-aware suggestions, chat-based command execution |
| **Antigravity** | Standards injection through file reading, custom prompt integration |
| **Others** | File-based access to commands and standards |

**Sources:** [README.md:7-8](), [CHANGELOG.md:78-111]()

---

## Practical Integration Examples

### Example 1: Using Claude Code with Plan Mode

```
Developer workflow:
1. Open Claude Code in project
2. Type "/shape-spec" in command palette
3. Describe feature: "User registration with email verification"
4. Agent OS:
   - Reads .agent-os/product/mission.md
   - Calls /inject-standards (auto-detects authentication patterns)
   - Asks: "Should we use passwordless auth per your existing patterns?"
5. Enter Plan Mode with enhanced context
6. Plan created in .agent-os/specs/user-registration/
```

### Example 2: Using Cursor for Standards Discovery

```
Developer workflow:
1. Open Cursor in existing codebase
2. In chat: "Read and execute .claude/commands/agent-os/discover-standards.md"
3. Cursor analyzes codebase patterns
4. Cursor asks: "I found a consistent error handling pattern. Document it?"
5. New standard created in .agent-os/standards/error-handling.md
6. index.yml updated with detection rules
```

### Example 3: Cross-Tool Collaboration

```
Team workflow:
1. Developer A (Claude Code):
   - Discovers frontend component patterns
   - Creates standards/frontend/component-structure.md
   
2. Developer B (Cursor):
   - Builds new feature
   - /inject-standards auto-detects frontend context
   - Uses component-structure.md pattern
   
3. Developer C (Antigravity):
   - Reviews code
   - References standards/frontend/component-structure.md
   - Validates implementation matches standard
```

**Sources:** [CHANGELOG.md:24-44](), [README.md:1-42]()

---

## Command-Specific Integration Details

### `/discover-standards` Integration

Works identically across all tools:
1. Analyzes codebase files using tool's file reading capabilities
2. Uses `AskUserQuestion` functionality (if available) for interactive guidance
3. Creates standards files in `.agent-os/standards/`
4. Updates `index.yml` with detection rules

**Sources:** [CHANGELOG.md:25]()

### `/inject-standards` Integration

Auto-suggest mode:
- Claude Code: Analyzes conversation and open files automatically
- Cursor: Uses chat context and editor state
- Others: Requires explicit context description

Explicit mode:
- Works identically in all tools
- Developer specifies standards by filename
- Tool retrieves and injects content

**Sources:** [CHANGELOG.md:26-27]()

### `/shape-spec` Integration

Best integration with Claude Code's Plan Mode:
1. Invokes as pre-Plan Mode command
2. Gathers requirements interactively
3. Launches Plan Mode with enhanced context
4. Saves result to `.agent-os/specs/`

In other tools:
- Manual spec creation workflow
- Same context gathering, no automatic Plan Mode launch
- Developer creates spec based on gathered requirements

**Sources:** [CHANGELOG.md:29-31]()

### `/index-standards` Integration

Universal across all tools:
1. Scans `.agent-os/standards/` directory
2. Rebuilds `index.yml` catalog
3. Preserves manual descriptions
4. Updates detection rules

**Sources:** [CHANGELOG.md:27]()

### `/plan-product` Integration

Simple file creation workflow:
1. Interactive questions about product vision
2. Creates `mission.md`, `roadmap.md`, `tech-stack.md`
3. Works identically in all tools

**Sources:** [CHANGELOG.md:25]()

---

## Advanced Integration Patterns

### Custom AI Agent Integration

Create specialized AI agents that always include specific standards:

```markdown
# Custom Authentication Agent

Always include these standards:
- Run: /inject-standards --explicit "api/authentication api/error-handling"

Then proceed with authentication-related tasks.
```

This pattern works with:
- Claude Code custom agents
- Cursor custom instructions
- Any tool supporting saved prompts

### Pipeline Integration

Agent OS commands can be chained in automated workflows:

```
1. /discover-standards (analyze new code)
2. /index-standards (update catalog)
3. /inject-standards (use in next build)
```

Some tools support command chaining natively; others require manual sequencing.

### Continuous Standards Evolution

As your codebase evolves:

1. Periodically run `/discover-standards` to surface new patterns
2. Run `/index-standards` to update the catalog
3. Standards automatically become available through `/inject-standards`
4. All team members and tools benefit from updated standards

**Sources:** [CHANGELOG.md:24-28]()

---

# Page: Standards-Driven Development

# Standards-Driven Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This document explains how to leverage Agent OS's standards system throughout the development lifecycle. It covers the philosophy of capturing patterns as they emerge, deploying them context-appropriately, and evolving them as your codebase grows.

**Scope:** This page focuses on practical workflows and best practices for using standards in development. For technical details on how standards discovery and injection work, see [Standards System](#4). For integration with specific AI tools, see [Integration with AI Tools](#5.3).

---

## What is Standards-Driven Development

Standards-driven development treats codebase patterns as first-class development artifacts. Rather than keeping conventions in developer memory or scattered documentation, patterns are:

1. **Discovered** systematically from existing code
2. **Documented** as concise, scannable standards
3. **Injected** intelligently based on context
4. **Evolved** as the codebase changes

This approach reduces decision fatigue for both human developers and AI agents by making project-specific conventions explicit and accessible.

### Standards vs. Documentation

| Aspect | Traditional Documentation | Agent OS Standards |
|--------|---------------------------|-------------------|
| **Purpose** | Explain architecture/features | Capture patterns for reuse |
| **Audience** | Humans reading sequentially | AI agents querying contextually |
| **Length** | Comprehensive explanations | Minimal scannable rules |
| **Location** | Wiki/docs site | `.agent-os/standards/` |
| **Maintenance** | Manual updates | Discoverable from code |
| **Usage** | Referenced when needed | Injected automatically |

Sources: [commands/agent-os/discover-standards.md:166-197](), [README.md:10-14]()

---

## The Standards Lifecycle

The following diagram shows how standards flow from codebase analysis through injection into active development contexts, using the actual Agent OS commands.

**Diagram: Standards Lifecycle with Command Integration**

```mermaid
graph TB
    Codebase["Codebase\n(existing patterns)"]
    
    DiscoverCmd["/discover-standards"]
    StandardFiles[".agent-os/standards/\napi/*.md\ndatabase/*.md\nglobal/*.md"]
    
    IndexCmd["/index-standards"]
    IndexYML[".agent-os/standards/index.yml"]
    
    InjectCmd["/inject-standards"]
    
    ShapeCmd["/shape-spec"]
    SpecFolder[".agent-os/specs/\nYYYY-MM-DD-HHMM-feature/"]
    
    Conversation["Active Development\n(conversations, Plan Mode)"]
    
    Codebase -->|analyze| DiscoverCmd
    DiscoverCmd -->|creates| StandardFiles
    StandardFiles -->|catalog| IndexCmd
    IndexCmd -->|generates| IndexYML
    
    IndexYML -->|queries| InjectCmd
    StandardFiles -->|reads| InjectCmd
    
    InjectCmd -->|context-aware| Conversation
    
    ShapeCmd -->|calls| InjectCmd
    ShapeCmd -->|creates| SpecFolder
    SpecFolder -.->|references| StandardFiles
    
    Conversation -->|new patterns emerge| Codebase
```

Sources: [commands/agent-os/discover-standards.md:12-161](), [commands/agent-os/inject-standards.md:29-291](), [commands/agent-os/shape-spec.md:94-108]()

---

## Discovery Patterns

### When to Discover Standards

Run `/discover-standards` when:

- **Starting a new Agent OS installation** in an existing project
- **After implementing a significant feature** with new patterns
- **Before onboarding new team members** to capture tribal knowledge
- **When AI agents repeatedly violate conventions** not yet documented

### Focus Areas to Prioritize

The command prompts for an area to analyze. Prioritize areas with:

1. **High repetition** — patterns used across many files
2. **Non-obvious choices** — decisions that diverge from framework defaults
3. **Error-prone conventions** — rules frequently violated by new code
4. **Cross-cutting concerns** — patterns spanning multiple layers (error handling, validation)

**Example Focus Areas by Project Type:**

| Project Type | High-Value Areas |
|-------------|------------------|
| **API Backend** | API response format, error handling, database patterns, auth flow |
| **Frontend App** | Component structure, state management, form handling, routing |
| **Fullstack** | API contracts, validation rules, naming conventions, file organization |

Sources: [commands/agent-os/discover-standards.md:13-67]()

### Discovery Workflow

The interactive discovery process follows this pattern:

```mermaid
flowchart TD
    Start["/discover-standards"]
    SpecifyArea{Area\nspecified?}
    
    AnalyzeCode["Analyze codebase structure"]
    SuggestAreas["AskUserQuestion:\nPresent 3-5 areas"]
    SelectArea["User selects area"]
    
    ReadFiles["Read 5-10 representative files"]
    IdentifyPatterns["Identify unusual/opinionated patterns"]
    PresentFindings["AskUserQuestion:\nPresent potential standards"]
    
    AskWhy["AskUserQuestion:\nWhy this pattern?"]
    DraftStandard["Draft standard.md"]
    ConfirmDraft["AskUserQuestion:\nConfirm draft"]
    
    CreateFile["Create .agent-os/standards/\nfolder/standard.md"]
    
    MoreStandards{More standards\nin selection?}
    
    UpdateIndex["Update .agent-os/standards/\nindex.yml"]
    
    Start --> SpecifyArea
    SpecifyArea -->|No| AnalyzeCode
    SpecifyArea -->|Yes| ReadFiles
    
    AnalyzeCode --> SuggestAreas
    SuggestAreas --> SelectArea
    SelectArea --> ReadFiles
    
    ReadFiles --> IdentifyPatterns
    IdentifyPatterns --> PresentFindings
    PresentFindings --> AskWhy
    
    AskWhy --> DraftStandard
    DraftStandard --> ConfirmDraft
    ConfirmDraft --> CreateFile
    
    CreateFile --> MoreStandards
    MoreStandards -->|Yes| AskWhy
    MoreStandards -->|No| UpdateIndex
```

Sources: [commands/agent-os/discover-standards.md:12-161]()

---

## Injection Patterns

### Context Detection

The `/inject-standards` command adapts output format based on context. Understanding these scenarios helps you use standards effectively.

**Diagram: Context Detection and Output Formatting**

```mermaid
graph LR
    InjectCmd["/inject-standards"]
    
    DetectContext["Detect Context"]
    
    ConvContext["Conversation Context"]
    SkillContext["Creating Skill Context"]
    PlanContext["Plan Mode Context"]
    
    ConvOutput["Read standards into chat\nAnnounce key points"]
    SkillOutput["AskUserQuestion:\nReferences vs. Content\nOutput @ paths or full text"]
    PlanOutput["AskUserQuestion:\nReferences vs. Content\nOutput @ paths or full text"]
    
    InjectCmd --> DetectContext
    
    DetectContext --> ConvContext
    DetectContext --> SkillContext
    DetectContext --> PlanContext
    
    ConvContext --> ConvOutput
    SkillContext --> SkillOutput
    PlanContext --> PlanOutput
```

Sources: [commands/agent-os/inject-standards.md:29-57]()

### Auto-Suggest vs. Explicit Mode

**Auto-Suggest Mode** — No arguments:

```bash
/inject-standards
```

Agent OS analyzes conversation context, queries `index.yml`, and suggests 2-5 relevant standards.

**Explicit Mode** — Specify standards:

```bash
/inject-standards api/response-format api/error-handling
/inject-standards database
/inject-standards root/naming
```

Directly injects specified standards without suggestions.

| Use Auto-Suggest When | Use Explicit When |
|----------------------|-------------------|
| Starting new feature work | Building reusable skills |
| Exploring what standards apply | You know exactly what's needed |
| Working in unfamiliar area | Creating specs with known requirements |
| Want AI to surface patterns | Injecting into non-conversation contexts |

Sources: [commands/agent-os/inject-standards.md:6-23](), [commands/agent-os/inject-standards.md:243-279]()

### Injection Timing

**Early in Development Session:**

```
User: I need to add a new API endpoint for updating user profiles
Agent: /inject-standards
Agent: [suggests api/response-format, api/error-handling, api/auth]
```

Injecting standards before implementation ensures the agent builds with patterns in mind.

**During Spec Shaping:**

The `/shape-spec` command automatically calls `/inject-standards` during Step 5:

[commands/agent-os/shape-spec.md:92-108]()

**When Creating Reusable Skills:**

```
User: Create a skill for scaffolding CRUD API endpoints
Agent: /inject-standards api
Agent: [asks reference vs. content mode for skill inclusion]
```

Sources: [commands/agent-os/inject-standards.md:1-291](), [commands/agent-os/shape-spec.md:92-108]()

---

## Standards in Development Workflows

### Pattern: Feature Implementation

**Typical workflow:**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Agent as AI Agent
    participant Standards as .agent-os/standards/
    
    Dev->>Agent: Describe new feature
    Agent->>Standards: /inject-standards (auto-suggest)
    Standards-->>Agent: Relevant standards
    Agent->>Dev: Confirm standards apply?
    Dev->>Agent: Yes
    Agent->>Dev: Implement with standards applied
    
    Note over Dev,Agent: Code follows patterns automatically
```

**Example conversation:**

```
Developer: Add an endpoint to fetch user notifications

Agent: /inject-standards

Agent: Based on your task, these standards may be relevant:
  1. api/response-format — API response envelope structure
  2. api/pagination — Cursor-based pagination pattern
  3. api/error-handling — Error codes and responses

  Inject these standards? (yes / adjust)

Developer: yes

Agent: [reads standards]
  Key points:
  - All responses use { success, data, error } envelope
  - Paginated responses include cursor and hasMore fields
  - Errors use DB_xxx, AUTH_xxx code format

  I'll create the endpoint following these patterns...
```

Sources: [commands/agent-os/inject-standards.md:73-120]()

### Pattern: Spec-Driven Feature

When using Plan Mode, standards enhance specifications:

```mermaid
flowchart LR
    PlanMode["Enter Plan Mode"]
    ShapeSpec["/shape-spec"]
    
    GatherContext["Gather:\n- Product context\n- Visuals\n- References"]
    
    InjectStandards["Inject relevant standards\n(automatic)"]
    
    GeneratePlan["Generate plan with:\n- Standards applied\n- Task breakdown\n- Spec folder"]
    
    SpecFolder[".agent-os/specs/\nYYYY-MM-DD-HHMM-feature/\nplan.md\nstandards.md\nshape.md"]
    
    Execute["Execute plan\n(standards in context)"]
    
    PlanMode --> ShapeSpec
    ShapeSpec --> GatherContext
    GatherContext --> InjectStandards
    InjectStandards --> GeneratePlan
    GeneratePlan --> SpecFolder
    SpecFolder --> Execute
```

The spec folder preserves which standards applied, making specs self-documenting.

Sources: [commands/agent-os/shape-spec.md:1-262]()

### Pattern: Skill Creation

When building reusable skills, standards provide the foundation:

**References approach** (recommended):

```markdown
# Skill: create-api-endpoint

Create a new API endpoint following project standards.

## Standards

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
@agent-os/standards/api/auth.md

## Process

[skill steps that reference the standards above]
```

**Content approach** (for self-contained skills):

```markdown
# Skill: create-api-endpoint

## Standards

--- Standard: api/response-format ---

[full standard content copied]

--- End Standard ---

[additional standards...]

## Process

[skill steps using the copied standards]
```

The references approach keeps skills synchronized with evolving standards.

Sources: [commands/agent-os/inject-standards.md:122-173]()

---

## Standards Organization

### Directory Structure

```
.agent-os/standards/
├── index.yml                    # Auto-generated catalog
├── naming.md                    # Root-level standards
├── coding-style.md
├── api/
│   ├── response-format.md
│   ├── error-handling.md
│   ├── pagination.md
│   └── auth.md
├── database/
│   ├── migrations.md
│   ├── queries.md
│   └── naming.md
├── frontend/
│   ├── components.md
│   ├── state.md
│   └── forms.md
└── global/
    ├── error-handling.md
    └── tech-stack.md
```

**Folder organization guidelines:**

| Folder | Contents |
|--------|----------|
| **Root** | Cross-cutting standards (naming, style) |
| **api/** | API-specific patterns (routes, responses, auth) |
| **database/** | Data layer patterns (models, queries, migrations) |
| **frontend/** | UI layer patterns (components, state, forms) |
| **backend/** | Backend logic patterns (services, jobs, webhooks) |
| **global/** | Project-wide conventions (tech stack, structure) |

Create folders as needed. The structure should mirror how developers think about the codebase.

Sources: [commands/agent-os/discover-standards.md:92-94](), [commands/agent-os/index-standards.md:10-24]()

### The index.yml Catalog

The index enables context-aware injection:

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  auth:
    description: Authentication middleware, token validation, session handling
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
  queries:
    description: Query builder patterns, N+1 prevention, eager loading
```

**How descriptions enable smart injection:**

When you run `/inject-standards` with no arguments, the agent:
1. Reads your conversation context
2. Queries `index.yml` descriptions
3. Matches keywords (e.g., "API endpoint" → api/*, "database query" → database/*)
4. Suggests relevant standards

Keep descriptions to **one short sentence** focused on matching terms.

Sources: [commands/agent-os/index-standards.md:6-99]()

### Maintaining the Index

Run `/index-standards` to rebuild the catalog:

```
/index-standards
```

**When to run:**

- After manually creating/deleting standard files
- If `/inject-standards` suggestions seem wrong
- To clean up stale entries

The command:
1. Scans `.agent-os/standards/` for all `.md` files
2. Compares against existing `index.yml`
3. Prompts for descriptions of new files
4. Removes entries for deleted files
5. Preserves existing descriptions

**Note:** `/discover-standards` automatically runs indexing as its final step, so you typically don't need to run it separately after discovery.

Sources: [commands/agent-os/index-standards.md:1-125]()

---

## Standards Evolution

### When to Update Standards

Standards should evolve with your codebase:

| Trigger | Action |
|---------|--------|
| **Pattern violation** | Clarify the standard or update if pattern changed |
| **New constraint** | Add exceptions or caveats to existing standard |
| **Framework upgrade** | Update standards to reflect new capabilities |
| **Performance optimization** | Document the preferred approach |
| **Team feedback** | Refine based on developer/agent confusion |

### Update Workflow

```mermaid
flowchart TD
    Observe["Observe pattern drift\nor new convention"]
    
    Decide{Standard\nexists?}
    
    UpdateFile["Edit .agent-os/standards/\nfolder/standard.md"]
    
    Discover["/discover-standards\nfor new area"]
    
    IndexCheck{Index\nneeds update?}
    
    RunIndex["/index-standards"]
    
    Test["Test with /inject-standards\nVerify suggestions"]
    
    Observe --> Decide
    Decide -->|Yes| UpdateFile
    Decide -->|No| Discover
    
    UpdateFile --> IndexCheck
    Discover --> IndexCheck
    
    IndexCheck -->|Yes| RunIndex
    IndexCheck -->|No| Test
    RunIndex --> Test
```

**Example update scenario:**

```
Initial standard (api/response-format.md):
  All API responses use { success, data, error } envelope

After adopting GraphQL for some endpoints:
  All REST API responses use { success, data, error } envelope
  GraphQL endpoints use standard GraphQL response format

  When to use each:
  - REST: CRUD operations, simple queries
  - GraphQL: Complex nested data, client-specific queries
```

Sources: [commands/agent-os/discover-standards.md:2-3](), [commands/agent-os/index-standards.md:119-120]()

### Preventing Standards Bloat

Standards should be concise to avoid bloating context windows:

**Good standard** (scannable):

```markdown
# API Response Format

All responses use this envelope:

{
  "success": true,
  "data": { ... }
}

{
  "success": false,
  "error": { "code": "...", "message": "..." }
}

- Never return raw data without envelope
- Error responses must include both code and message
- Success responses omit error field
```

**Bad standard** (verbose):

```markdown
# API Response Handling Guidelines

When designing API responses in our application, we have established
a consistent pattern that helps maintain uniformity across all endpoints.
This pattern involves using a response envelope that wraps all data...

[continues for 3 more paragraphs before showing actual format]
```

**Writing concise standards:**

- Lead with the rule, explain why second (if needed)
- Use code examples instead of prose
- Skip the obvious — don't document what code shows
- Bullet points over paragraphs
- One standard per concept

Sources: [commands/agent-os/discover-standards.md:166-197]()

---

## Best Practices

### Start Small

**Don't try to document everything upfront:**

```
❌ Bad: Run /discover-standards for every possible area before building
✅ Good: Discover standards as patterns emerge during development
```

Begin with 3-5 high-impact standards:
- API response format
- Error handling
- Naming conventions
- File organization

Add more as you encounter repeated patterns.

### Use Standards, Don't Enforce Them

Standards guide development but shouldn't block progress:

```
Developer: Can I use a different error format for this webhook endpoint?

Agent: The api/error-handling standard uses this format: { code, message }
       
       For webhooks, you could use a different format if needed.
       Should I note this as an exception in the standard?

Developer: Yes, webhooks use the third-party service's format
```

Update standards to reflect intentional deviations.

### Integrate with Team Workflow

**For solo developers:**
- Commit `.agent-os/standards/` to version control
- Let standards evolve with your learning
- Use standards to maintain consistency across AI tool switches

**For teams:**
- Review standard updates in PRs
- Use standards during code review
- Onboard new developers by walking through standards
- Periodically review standards in team meetings

Sources: [README.md:5-14]()

### Leverage Profile Inheritance

If working on multiple projects with shared conventions:

```
~/agent-os/profiles/
├── default/
│   └── standards/
│       ├── naming.md
│       └── coding-style.md
└── rails-api/
    ├── inherits_from: default
    └── standards/
        ├── api/
        │   ├── response-format.md
        │   └── error-handling.md
        └── database/
            └── migrations.md
```

The `rails-api` profile inherits base standards from `default`, then adds Rails-specific patterns.

When installing into a Rails project:

```bash
./scripts/project-install.sh rails-api
```

You get both the base standards and Rails-specific ones.

Sources: See [Profile System and Inheritance](#2.4)

---

## Measuring Standards Effectiveness

### Qualitative Indicators

Standards are working when:

- **Fewer clarifying questions** — AI agents ask less about conventions
- **Consistent code** — Similar features use identical patterns
- **Faster onboarding** — New developers/agents align quickly
- **Reduced rework** — Less code rejected for style/pattern violations

### Quantitative Metrics

Track in your project:

| Metric | How to Measure |
|--------|---------------|
| **Standards count** | Number of `.md` files in `.agent-os/standards/` |
| **Coverage** | % of codebase areas with documented standards |
| **Injection frequency** | How often `/inject-standards` is used per session |
| **Update cadence** | How often standards are modified |

**Healthy patterns:**

- 10-30 standards for most projects (not 100+)
- Standards updated monthly as codebase evolves
- High injection frequency (used most development sessions)
- Broad coverage across major areas (API, database, UI, etc.)

---

## Common Pitfalls

### Over-Documentation

**Problem:** Documenting framework defaults or obvious patterns

```markdown
❌ Bad: Document that React components use JSX
✅ Good: Document your specific component structure pattern

❌ Bad: Document Rails routing conventions
✅ Good: Document your custom API versioning approach
```

**Rule:** Only document what's unique to your project.

### Stale Standards

**Problem:** Standards drift from actual codebase patterns

**Solution:** Treat standards as living documentation:
- Review during major refactors
- Update when adopting new patterns
- Delete standards for deprecated approaches

### Missing Index Updates

**Problem:** New standards don't appear in `/inject-standards` suggestions

**Symptom:**

```
Developer: /inject-standards
Agent: No standards seem relevant to your task

(But you know api/new-pattern.md should apply)
```

**Solution:** Run `/index-standards` to rebuild the catalog.

### Wrong Abstraction Level

**Problem:** Standards too specific (brittle) or too general (useless)

```markdown
❌ Too specific: "UserController#create must validate email format using regex /^[...]$/"
✅ Right level: "Email validation uses built-in validator with custom error messages"

❌ Too general: "Write good tests"
✅ Right level: "Test files mirror src/ structure. Use describe/it for behavior specs."
```

**Rule:** Standards should constrain choices without dictating implementation details.

---

## Integration Examples

### Example: API Development Workflow

```
1. Developer: I need to add user profile endpoints

2. Agent: /inject-standards
   [Auto-suggests api/response-format, api/auth, api/error-handling]

3. Developer: Yes

4. Agent: [Reads standards]
   Creating endpoints following these patterns:
   - Response envelope: { success, data, error }
   - Auth: JWT middleware on all routes
   - Errors: Use AUTH_xxx, VAL_xxx codes

5. Agent: [Implements endpoints with standards applied]

6. Developer: Also add pagination to the list endpoint

7. Agent: [Checks if pagination standard exists]
   I don't see a pagination standard. Should I follow a specific pattern?

8. Developer: Use cursor-based pagination

9. Agent: Should I document this as a standard for future endpoints?

10. Developer: Yes, run /discover-standards

11. Agent: [Creates api/pagination.md]
    [Updates index.yml]
```

### Example: Frontend Feature with Spec

```
1. Developer: [Enters Plan Mode]

2. Developer: /shape-spec

3. Agent: What are we building?

4. Developer: A comments section for posts

5. Agent: [Asks about visuals, references, etc.]

6. Agent: [Step 5: Surface Relevant Standards]
   Based on what we're building, these standards may apply:
   - frontend/components — Component structure and props patterns
   - frontend/state — Redux slice patterns
   - frontend/forms — Form validation and submission

   Should I include these in the spec?

7. Developer: Yes

8. Agent: [Generates plan with Task 1 = Save spec documentation]
   [Creates .agent-os/specs/2026-01-15-1430-comments-section/]
   [Includes standards.md with full content of selected standards]

9. Developer: [Approves plan]

10. Agent: [Executes, building feature with standards already in context]
```

Sources: [commands/agent-os/shape-spec.md:1-262](), [commands/agent-os/inject-standards.md:29-120]()

---

## Summary

Standards-driven development with Agent OS follows this cycle:

1. **Discover** patterns as they emerge using `/discover-standards`
2. **Document** them concisely in `.agent-os/standards/`
3. **Catalog** with `/index-standards` for intelligent querying
4. **Inject** context-appropriately using `/inject-standards`
5. **Evolve** standards as the codebase changes

This approach reduces decision fatigue, improves consistency, and helps both human developers and AI agents align with project conventions automatically.

**Key principles:**

- Start small and grow standards organically
- Keep standards concise (every word costs tokens)
- Document the unusual, not the obvious
- Use standards to guide, not enforce
- Evolve standards with the codebase

Standards are most effective when integrated into your natural workflow — discovered during development, injected before implementation, and updated as patterns change.

Sources: [README.md:1-42](), [commands/agent-os/discover-standards.md:1-262](), [commands/agent-os/inject-standards.md:1-291]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This section provides comprehensive reference documentation for all Agent OS commands. Commands are the primary interface through which developers interact with Agent OS, enabling standards discovery, intelligent injection, spec enhancement, and product planning.

For step-by-step usage instructions and workflow examples, see [Development Workflow](#5). For implementation details of how commands are installed and loaded, see [Architecture and Implementation](#7).

---

## Command System Overview

Agent OS commands are markdown files stored in `commands/agent-os/` that define executable procedures for AI coding tools. When installed into a project, these commands are copied to `.claude/commands/agent-os/` where they become available for invocation.

### Command Storage and Access

```mermaid
graph TD
    BaseCommands["~/agent-os/commands/agent-os/"]
    ProjectInstall["project-install.sh"]
    ProjectCommands[".claude/commands/agent-os/"]
    AITools["AI Coding Tools"]
    
    BaseCommands -->|"copied by"| ProjectInstall
    ProjectInstall -->|"creates"| ProjectCommands
    ProjectCommands -->|"read by"| AITools
    
    BaseCommands -.->|"discover-standards.md"| ProjectCommands
    BaseCommands -.->|"inject-standards.md"| ProjectCommands
    BaseCommands -.->|"index-standards.md"| ProjectCommands
    BaseCommands -.->|"shape-spec.md"| ProjectCommands
    BaseCommands -.->|"plan-product.md"| ProjectCommands
```

**Command Installation Flow**

Sources: [commands/agent-os/discover-standards.md:1-10](), [commands/agent-os/inject-standards.md:1-10]()

### Command Invocation

Commands are invoked using the slash syntax in AI coding tools:

```
/discover-standards
/inject-standards api
/shape-spec
```

The AI tool reads the corresponding `.md` file from `.claude/commands/agent-os/` and executes the instructions it contains. Commands can accept arguments, interact with the user, read project files, and create outputs.

Sources: [commands/agent-os/inject-standards.md:6-23](), [commands/agent-os/shape-spec.md:1-5]()

---

## Command Categories

Agent OS v3.0 provides five core commands organized into two functional categories:

### Standards Management Commands

These commands form the core of Agent OS's standards discovery and injection system:

| Command | Purpose | Primary Output |
|---------|---------|----------------|
| `/discover-standards` | Extract patterns from codebases into documented standards | `.agent-os/standards/**/*.md` |
| `/inject-standards` | Insert relevant standards into current context | Context window content |
| `/index-standards` | Rebuild the standards catalog for intelligent suggestions | `.agent-os/standards/index.yml` |

### Development Workflow Commands

These commands enhance the development workflow by considering product context and standards:

| Command | Purpose | Primary Output |
|---------|---------|----------------|
| `/shape-spec` | Gather context and structure planning for features | `.agent-os/specs/{timestamp-feature}/` |
| `/plan-product` | Establish foundational product documentation | `.agent-os/product/*.md` |

Sources: [commands/agent-os/discover-standards.md:1-5](), [commands/agent-os/inject-standards.md:1-5](), [commands/agent-os/index-standards.md:1-10](), [commands/agent-os/shape-spec.md:1-5](), [commands/agent-os/plan-product.md:1-5]()

---

## Command Interaction Model

Commands interact with each other to provide a cohesive workflow. Understanding these relationships helps you use commands effectively.

```mermaid
graph TB
    User["User Invocation"]
    
    Discover["/discover-standards"]
    Inject["/inject-standards"]
    Index["/index-standards"]
    Shape["/shape-spec"]
    Plan["/plan-product"]
    
    StdFiles["standards/**/*.md"]
    IndexFile["standards/index.yml"]
    SpecsDir["specs/{timestamp}/"]
    ProductDir["product/*.md"]
    
    User -->|"manual"| Discover
    User -->|"manual"| Inject
    User -->|"manual"| Index
    User -->|"manual"| Shape
    User -->|"manual"| Plan
    
    Discover -->|"creates"| StdFiles
    Discover -->|"calls"| Index
    
    Index -->|"scans"| StdFiles
    Index -->|"generates"| IndexFile
    
    Inject -->|"queries"| IndexFile
    Inject -->|"reads"| StdFiles
    
    Shape -->|"calls"| Inject
    Shape -->|"reads"| ProductDir
    Shape -->|"reads"| IndexFile
    Shape -->|"creates"| SpecsDir
    
    Plan -->|"creates"| ProductDir
```

**Command Dependencies and Data Flow**

### Key Interaction Patterns

1. **Discovery → Index**: `/discover-standards` automatically calls `/index-standards` as its final step to catalog newly created standards.

2. **Shape → Inject**: `/shape-spec` invokes `/inject-standards` to include relevant standards in the spec context.

3. **Shape → Product**: `/shape-spec` reads product documentation created by `/plan-product` to align features with product vision.

4. **Inject → Index**: `/inject-standards` queries `index.yml` to intelligently suggest relevant standards based on context.

Sources: [commands/agent-os/discover-standards.md:124-148](), [commands/agent-os/shape-spec.md:92-108](), [commands/agent-os/inject-standards.md:9-14]()

---

## Command Execution Architecture

All Agent OS commands follow a common execution pattern that ensures consistency and predictability.

```mermaid
graph TD
    Start["Command Invoked"]
    ParseArgs["Parse Arguments"]
    CheckPrereqs["Check Prerequisites"]
    ReadFiles["Read Project Files"]
    UserInteract["User Interaction Loop"]
    AskUser["AskUserQuestion Tool"]
    ProcessData["Process & Transform"]
    CreateOutput["Create Output Files"]
    Report["Report Results"]
    End["Command Complete"]
    
    Start --> ParseArgs
    ParseArgs --> CheckPrereqs
    CheckPrereqs -->|"missing"| Report
    CheckPrereqs -->|"ok"| ReadFiles
    ReadFiles --> UserInteract
    UserInteract --> AskUser
    AskUser -->|"response"| UserInteract
    UserInteract -->|"complete"| ProcessData
    ProcessData --> CreateOutput
    CreateOutput --> Report
    Report --> End
```

**Standard Command Execution Flow**

### Common Command Patterns

**Interactive Question Flow**

All commands use the `AskUserQuestion` tool for user interaction rather than assuming responses:

```markdown
Use AskUserQuestion:

```
Which area should we focus on?
1. API Routes
2. Database
3. React Components

(Pick one, or suggest a different area)
```
```

Sources: [commands/agent-os/discover-standards.md:5-9](), [commands/agent-os/shape-spec.md:6-9]()

**Process Step Structure**

Commands are organized into numbered steps that define a clear procedure:

```
### Step 1: Determine Focus Area
[Instructions for this step]

### Step 2: Analyze & Present Findings
[Instructions for this step]

### Step 3: Ask Why, Then Draft Each Standard
[Instructions for this step]
```

Sources: [commands/agent-os/discover-standards.md:13-38](), [commands/agent-os/inject-standards.md:29-56]()

**Output Conventions**

Commands that create files follow consistent patterns:

- Standards files: `.agent-os/standards/{category}/{name}.md`
- Spec folders: `.agent-os/specs/{YYYY-MM-DD-HHMM-feature-slug}/`
- Product files: `.agent-os/product/{mission|roadmap|tech-stack}.md`
- Index catalog: `.agent-os/standards/index.yml`

Sources: [commands/agent-os/discover-standards.md:161-164](), [commands/agent-os/shape-spec.md:113-122](), [commands/agent-os/plan-product.md:127-184]()

---

## Standards Workflow Integration

The standards management commands work together to create a complete discovery-to-injection workflow.

```mermaid
graph LR
    Codebase["Existing Codebase"]
    Discover["/discover-standards"]
    StdFiles["standards/api/*.md<br/>standards/database/*.md"]
    Index["/index-standards"]
    IndexYML["standards/index.yml"]
    Inject["/inject-standards"]
    Context["AI Context Window"]
    
    Codebase -->|"analyze patterns"| Discover
    Discover -->|"creates"| StdFiles
    Discover -->|"auto-invokes"| Index
    StdFiles -->|"scans"| Index
    Index -->|"generates"| IndexYML
    IndexYML -->|"queries"| Inject
    StdFiles -->|"reads content"| Inject
    Inject -->|"injects into"| Context
```

**Standards Discovery and Injection Pipeline**

### Workflow Stages

1. **Discovery Phase**: `/discover-standards` analyzes code to identify patterns, asks clarifying questions, and creates documented standards in `.agent-os/standards/`.

2. **Indexing Phase**: `/index-standards` (called automatically by discover) scans all standards files and generates `index.yml` with searchable descriptions.

3. **Injection Phase**: `/inject-standards` queries the index based on current context, suggests relevant standards, and injects them appropriately.

Sources: [commands/agent-os/discover-standards.md:13-148](), [commands/agent-os/index-standards.md:9-124](), [commands/agent-os/inject-standards.md:59-89]()

---

## Command File Structure

Each command is defined in a markdown file with a specific structure that AI tools parse and execute.

### Standard Command Template

```markdown
# Command Name

Brief description of what this command does.

## Important Guidelines

- Key rules for execution
- Important constraints

## Process

### Step 1: [Step Name]

Detailed instructions for this step.

### Step 2: [Step Name]

Detailed instructions for this step.

## Output Location

Where files are created.
```

### Command File Locations

```
commands/agent-os/
├── discover-standards.md      # Standards discovery from codebase
├── inject-standards.md        # Context-aware standards injection
├── index-standards.md         # Standards catalog maintenance
├── shape-spec.md             # Spec enhancement with Plan Mode
└── plan-product.md           # Product documentation creation
```

After installation, these files are copied to:

```
.claude/commands/agent-os/
├── discover-standards.md
├── inject-standards.md
├── index-standards.md
├── shape-spec.md
└── plan-product.md
```

Sources: [commands/agent-os/discover-standards.md:1-262](), [commands/agent-os/shape-spec.md:1-268]()

---

## Context-Aware Execution

Several commands adapt their behavior based on the current context, providing different output formats for different scenarios.

### Scenario Detection in inject-standards

The `/inject-standards` command detects three contexts and formats output accordingly:

```mermaid
graph TD
    Invoke["/inject-standards"]
    Detect["Detect Context"]
    Conversation["Scenario: Conversation"]
    Skill["Scenario: Creating a Skill"]
    Planning["Scenario: Shaping/Planning"]
    
    FormatConv["Read standards into chat<br/>with full content"]
    FormatSkill["Output file references<br/>or copy content"]
    FormatPlan["Output file references<br/>or copy content"]
    
    Invoke --> Detect
    Detect -->|"regular chat"| Conversation
    Detect -->|"building .claude/skills/"| Skill
    Detect -->|"plan mode or /shape-spec"| Planning
    
    Conversation --> FormatConv
    Skill --> FormatSkill
    Planning --> FormatPlan
```

**Context-Aware Output Formatting**

#### Conversation Scenario

Standards are read directly into the context window:

```
I've read the following standards as they are relevant to what we're working on:

--- Standard: api/response-format ---
[full content]
--- End Standard ---
```

#### Skill/Plan Scenarios

User chooses between file references (lightweight) or copied content (self-contained):

```
Be sure to include references to the following standards files:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
```

Sources: [commands/agent-os/inject-standards.md:29-56](), [commands/agent-os/inject-standards.md:96-228]()

---

## Prerequisite Checking

Some commands require specific conditions before execution.

### Plan Mode Requirement

The `/shape-spec` command must be run in Plan Mode and checks this before proceeding:

```markdown
## Prerequisites

This command **must be run in plan mode**.

**Before proceeding, check if you are currently in plan mode.**

If NOT in plan mode, **stop immediately** and tell the user:

```
Shape-spec must be run in plan mode. Please enter plan mode first,
then run /shape-spec again.
```
```

This ensures the command has access to Plan Mode's extended capabilities for spec creation.

Sources: [commands/agent-os/shape-spec.md:11-23]()

---

## Command Arguments and Modes

Several commands support both interactive and explicit modes.

### inject-standards Argument Handling

```
# Auto-suggest mode (no arguments)
/inject-standards

# Explicit mode (with arguments)
/inject-standards api                           # All standards in api/
/inject-standards api/response-format           # Single file
/inject-standards api/response-format api/auth  # Multiple files
/inject-standards root                          # All standards in root folder
/inject-standards root/naming                   # Single file from root
```

**Argument Parsing Logic**:
- Folder name → inject all `.md` files in that folder
- Folder/file → inject specific file
- `root` → special keyword for standards directly in `.agent-os/standards/`
- Multiple arguments → inject multiple standards

Sources: [commands/agent-os/inject-standards.md:6-26](), [commands/agent-os/inject-standards.md:243-279]()

---

## Output Directory Conventions

Commands create outputs in standardized locations within `.agent-os/`:

| Command | Output Path | Structure |
|---------|-------------|-----------|
| `/discover-standards` | `.agent-os/standards/{category}/` | `{name}.md` files organized by category |
| `/index-standards` | `.agent-os/standards/` | `index.yml` catalog file |
| `/inject-standards` | N/A | Context window only (no files) |
| `/shape-spec` | `.agent-os/specs/` | `{YYYY-MM-DD-HHMM-feature-slug}/` folder with multiple files |
| `/plan-product` | `.agent-os/product/` | `mission.md`, `roadmap.md`, `tech-stack.md` |

### Spec Folder Structure

When `/shape-spec` creates a spec, it generates this structure:

```
.agent-os/specs/2026-01-15-1430-user-comment-system/
├── plan.md           # The full plan
├── shape.md          # Shaping decisions and context
├── standards.md      # Which standards apply and key points
├── references.md     # Pointers to similar code
└── visuals/          # Mockups, screenshots (if any)
```

Sources: [commands/agent-os/shape-spec.md:113-122](), [commands/agent-os/shape-spec.md:182-192](), [commands/agent-os/discover-standards.md:161-164](), [commands/agent-os/plan-product.md:127-184]()

---

## Writing Concise Standards

The `/discover-standards` command includes specific guidance on writing standards that minimize token consumption while maximizing clarity.

### Standards Writing Principles

**Lead with the rule** — State what to do first, explain why second (if needed)

**Use code examples** — Show, don't tell

**Skip the obvious** — Don't document what the code already makes clear

**One standard per concept** — Don't combine unrelated patterns

**Bullet points over paragraphs** — Scannable beats readable

### Example Comparison

**Good Standard** (concise, scannable):
```markdown
# Error Responses

Use error codes: `AUTH_001`, `DB_001`, `VAL_001`

```json
{ "success": false, "error": { "code": "AUTH_001", "message": "..." } }
```

- Always include both code and message
- Log full error server-side, return safe message to client
```

**Bad Standard** (verbose, paragraph form):
```markdown
# Error Handling Guidelines

When an error occurs in our application, we have established a consistent
pattern for how errors should be formatted and returned to the client...
[continues for 3 more paragraphs]
```

Sources: [commands/agent-os/discover-standards.md:166-197]()

---

## Interactive Question Patterns

All commands use consistent patterns for asking users questions and presenting choices.

### Option Presentation Format

Commands present choices clearly with numbered options:

```
I've identified these areas in your codebase:

1. **API Routes** (src/api/) — Request handling, response formats
2. **Database** (src/models/, src/db/) — Models, queries, migrations
3. **React Components** (src/components/) — UI patterns, props, state
4. **Authentication** (src/auth/) — Login, sessions, permissions

Which area should we focus on for discovering standards?
(Pick one, or suggest a different area)
```

### Confirmation Patterns

Commands confirm actions before creating files:

```
Here's the draft for api/response-format.md:

---
[content preview]
---

Create this file? (yes / edit: [your changes] / skip)
```

Sources: [commands/agent-os/discover-standards.md:24-35](), [commands/agent-os/discover-standards.md:98-118]()

---

## Command Implementation Details

Understanding the underlying structure helps when customizing or extending commands.

### File Format Specifications

Commands are markdown files processed by AI tools. They contain:

1. **Title** (H1): Command name displayed to users
2. **Description**: Brief explanation of purpose
3. **Guidelines**: Important rules and constraints
4. **Process**: Step-by-step procedure with substeps
5. **Output**: Where results are stored
6. **Tips**: Best practices and usage notes

### Reserved Keywords

Certain keywords have special meaning:

- `root` in `/inject-standards` and `/index-standards`: refers to `.md` files directly in `standards/` without a subfolder
- `AskUserQuestion`: tool name for user interaction
- `plan mode`: execution context for `/shape-spec`

Sources: [commands/agent-os/inject-standards.md:20-26](), [commands/agent-os/index-standards.md:23-24](), [commands/agent-os/shape-spec.md:11-23]()

---

## Error Handling and Validation

Commands include validation logic to handle common error cases.

### File Existence Checks

Commands validate file paths before operating on them:

```markdown
### Step 3: Validate

Check that specified files/folders exist. If not:

```
Standard not found: api/nonexistent

Available standards in api/:
- response-format
- error-handling
- authentication

Did you mean one of these?
```
```

### Circular Dependency Detection

When commands interact, they check for problematic patterns. For example, `/index-standards` removes stale entries automatically when referenced files no longer exist.

Sources: [commands/agent-os/inject-standards.md:263-275](), [commands/agent-os/index-standards.md:55-62]()

---

## Integration Points

Commands integrate with external tools and other Agent OS components.

### Claude Code Plan Mode Integration

The `/shape-spec` command is specifically designed to enhance Claude Code's Plan Mode:

1. Checks that Plan Mode is active before proceeding
2. Gathers context through interactive questions
3. Injects relevant standards via `/inject-standards`
4. Creates structured spec output that Plan Mode can execute

### Skills Integration

The `/inject-standards` command can format output for use in Claude Skills:

```
Be sure to include references to the following standards files in
the appropriate location in the file(s) that make up this skill:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
```

Sources: [commands/agent-os/shape-spec.md:1-5](), [commands/agent-os/shape-spec.md:11-23](), [commands/agent-os/inject-standards.md:123-174]()

---

For detailed documentation of each individual command including all options, arguments, and output formats, see the subsections:

- [Command Overview](#6.1) — Summary of all commands and when to use each
- [/discover-standards](#6.2) — Complete reference for standards discovery
- [/inject-standards](#6.3) — Complete reference for standards injection
- [/index-standards](#6.4) — Complete reference for index management
- [/shape-spec](#6.5) — Complete reference for spec enhancement
- [/plan-product](#6.6) — Complete reference for product planning

---

# Page: Command Overview

# Command Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This page provides a summary of all Agent OS commands, their purposes, and when to use each one. Agent OS v3.0 includes five core commands that support standards discovery, intelligent injection, spec shaping, and product planning.

For detailed reference documentation on each command, see pages [6.2](#6.2) through [6.6](#6.6). For information about integrating these commands into your development workflow, see [Development Workflow](#5).

## Available Commands

Agent OS commands are installed in `.claude/commands/agent-os/` for Claude Code or made available through project-specific installation. Each command is implemented as a markdown instruction file that guides AI agents through a specific process.

| Command | File | Primary Use Case | Typical Frequency |
|---------|------|------------------|-------------------|
| `/discover-standards` | [discover-standards.md]() | Extract patterns from codebase into documented standards | Once per codebase area, or when patterns change |
| `/inject-standards` | [inject-standards.md]() | Add relevant standards to current context (conversation, plan, or skill) | Multiple times per feature/task |
| `/index-standards` | [index-standards.md]() | Rebuild `index.yml` catalog of standards for auto-suggestion | After adding/removing standard files |
| `/shape-spec` | [shape-spec.md]() | Gather context and structure planning in Plan Mode | Once per significant feature |
| `/plan-product` | [plan-product.md]() | Establish product mission, roadmap, and tech stack | Once per project, occasionally updated |

Sources: [commands/agent-os/discover-standards.md:1-262](), [commands/agent-os/inject-standards.md:1-292](), [commands/agent-os/index-standards.md:1-125](), [commands/agent-os/shape-spec.md:1-268](), [commands/agent-os/plan-product.md:1-205]()

## Command Categories

Commands fall into three functional categories:

### Standards Management

Commands that build and maintain the standards repository:

- **`/discover-standards`** — Analyzes codebase files to identify patterns, creates standard markdown files in `agent-os/standards/`, and updates `index.yml`
- **`/index-standards`** — Scans `agent-os/standards/` directory, catalogs all `.md` files into `index.yml` with descriptions for intelligent matching

### Context Enhancement

Commands that inject information into AI agent contexts:

- **`/inject-standards`** — Operates in two modes: auto-suggest (analyzes current context to propose relevant standards) or explicit (injects specified standards by path). Adapts output format based on whether user is in conversation, creating a skill, or building a plan

### Workflow Support

Commands that structure development activities:

- **`/shape-spec`** — Must be run in Plan Mode. Gathers requirements, visuals, reference implementations, product context, and relevant standards. Structures work into tasks with Task 1 always being "Save spec documentation" to `agent-os/specs/{timestamp-slug}/`
- **`/plan-product`** — Interactive session creating `agent-os/product/mission.md`, `roadmap.md`, and `tech-stack.md`

Sources: [commands/agent-os/discover-standards.md:1-17](), [commands/agent-os/inject-standards.md:1-10](), [commands/agent-os/shape-spec.md:1-10](), [commands/agent-os/plan-product.md:1-10]()

## Command Execution Flow

**Diagram: Command Execution Architecture**

```mermaid
graph TD
    User["User runs command"]
    
    subgraph "Standards Management Commands"
        Discover["/discover-standards"]
        Index["/index-standards"]
    end
    
    subgraph "Context Enhancement"
        Inject["/inject-standards"]
    end
    
    subgraph "Workflow Commands"
        Shape["/shape-spec"]
        Plan["/plan-product"]
    end
    
    subgraph "File System"
        Standards["agent-os/standards/*.md"]
        IndexYML["agent-os/standards/index.yml"]
        Product["agent-os/product/"]
        Specs["agent-os/specs/{timestamp-slug}/"]
    end
    
    subgraph "AI Tool Integration"
        Conversation["Conversation Context"]
        PlanMode["Plan Mode Session"]
        Skills[".claude/skills/"]
    end
    
    User --> Discover
    User --> Index
    User --> Inject
    User --> Shape
    User --> Plan
    
    Discover -->|"creates/updates"| Standards
    Discover -->|"updates"| IndexYML
    
    Index -->|"scans"| Standards
    Index -->|"rebuilds"| IndexYML
    
    Inject -->|"reads"| IndexYML
    Inject -->|"reads"| Standards
    Inject -->|"outputs to"| Conversation
    Inject -->|"outputs to"| PlanMode
    Inject -->|"references"| Skills
    
    Shape -->|"must run in"| PlanMode
    Shape -->|"reads"| Product
    Shape -->|"calls"| Inject
    Shape -->|"creates"| Specs
    
    Plan -->|"creates"| Product
```

Sources: [commands/agent-os/discover-standards.md:12-165](), [commands/agent-os/inject-standards.md:27-56](), [commands/agent-os/shape-spec.md:11-24](), [commands/agent-os/index-standards.md:5-8]()

## Command Relationships and Dependencies

**Diagram: Command Dependency Graph**

```mermaid
graph LR
    subgraph "Initial Setup"
        Plan["/plan-product"]
    end
    
    subgraph "Standards Discovery Phase"
        Discover["/discover-standards"]
        Index["/index-standards"]
    end
    
    subgraph "Feature Development Phase"
        Inject["/inject-standards"]
        Shape["/shape-spec"]
    end
    
    subgraph "Outputs"
        ProductDocs["agent-os/product/"]
        StandardsFiles["agent-os/standards/*.md"]
        IndexFile["agent-os/standards/index.yml"]
        SpecFolder["agent-os/specs/{timestamp}/"]
    end
    
    Plan -->|"creates"| ProductDocs
    
    Discover -->|"creates"| StandardsFiles
    Discover -->|"calls internally"| Index
    
    Index -->|"reads"| StandardsFiles
    Index -->|"generates"| IndexFile
    
    Shape -->|"calls internally"| Inject
    Shape -->|"reads"| ProductDocs
    
    Inject -->|"queries"| IndexFile
    Inject -->|"reads"| StandardsFiles
    
    Shape -->|"saves to"| SpecFolder
    
    ProductDocs -.->|"informs"| Shape
    IndexFile -.->|"enables auto-suggest"| Inject
```

Sources: [commands/agent-os/discover-standards.md:125-165](), [commands/agent-os/shape-spec.md:91-109](), [commands/agent-os/inject-standards.md:59-91]()

## Command Usage Patterns

### First-Time Project Setup

Typical sequence for a new project:

1. **`/plan-product`** — Establish foundational product documentation
2. **`/discover-standards`** — Extract patterns from existing codebase (if any)
3. **`/shape-spec`** — Plan first feature

### Ongoing Development

For each new feature:

1. **`/shape-spec`** — Run in Plan Mode to structure the work (automatically calls `/inject-standards`)
2. Execute the generated plan
3. **`/inject-standards`** — Manually inject during implementation if additional standards become relevant

### Standards Maintenance

When standards change:

1. Manually edit standard files in `agent-os/standards/`
2. **`/index-standards`** — Rebuild catalog if descriptions need updating
3. **`/discover-standards`** — Extract new patterns from codebase

Note: `/discover-standards` automatically calls `/index-standards` at completion, so manual indexing is only needed when editing existing standards.

Sources: [CHANGELOG.md:20-36](), [commands/agent-os/discover-standards.md:125-165](), [commands/agent-os/index-standards.md:114-120]()

## Command Implementation Details

### Interactive Tools

All commands use the `AskUserQuestion` tool for user interaction. This ensures consistent interactive patterns across commands.

| Command | Number of Interactive Questions | Decision Points |
|---------|--------------------------------|-----------------|
| `/discover-standards` | 4-8 (varies by area) | Focus area selection, pattern confirmation, file creation approval, continue/stop |
| `/inject-standards` | 1-2 | Scenario detection (if ambiguous), standards selection (auto-suggest mode) |
| `/index-standards` | 1 per new file | Description confirmation for each unindexed standard |
| `/shape-spec` | 6-8 | Scope clarification, visuals, references, product alignment, standards selection, plan confirmation |
| `/plan-product` | 6-7 | Update vs fresh start, problem/users/solution, MVP features, post-launch features, tech stack |

Sources: [commands/agent-os/discover-standards.md:7-9](), [commands/agent-os/inject-standards.md:45-57](), [commands/agent-os/shape-spec.md:7-9](), [commands/agent-os/plan-product.md:6-9]()

### File System Integration

**Diagram: Command File System Access Patterns**

```mermaid
graph TB
    subgraph "Read Operations"
        ReadIndex["index.yml queries"]
        ReadStandards["standards/*.md reads"]
        ReadProduct["product/ reads"]
        ReadCodebase["Codebase analysis"]
    end
    
    subgraph "Write Operations"
        WriteStandards["Create/update standards/*.md"]
        WriteIndex["Update index.yml"]
        WriteProduct["Create product/ files"]
        WriteSpecs["Create specs/ folder"]
    end
    
    subgraph "Commands"
        Discover2["/discover-standards"]
        Inject2["/inject-standards"]
        Index2["/index-standards"]
        Shape2["/shape-spec"]
        Plan2["/plan-product"]
    end
    
    Discover2 --> ReadCodebase
    Discover2 --> WriteStandards
    Discover2 --> WriteIndex
    
    Inject2 --> ReadIndex
    Inject2 --> ReadStandards
    
    Index2 --> ReadStandards
    Index2 --> WriteIndex
    
    Shape2 --> ReadProduct
    Shape2 --> ReadIndex
    Shape2 --> ReadStandards
    Shape2 --> WriteSpecs
    
    Plan2 --> WriteProduct
```

Sources: [commands/agent-os/discover-standards.md:89-165](), [commands/agent-os/inject-standards.md:59-120](), [commands/agent-os/shape-spec.md:76-109]()

### Output Format Adaptation

The `/inject-standards` command adapts its output format based on detected context:

**Conversation Scenario:**
- Reads full standard content into context
- Formats with clear delimiters: `--- Standard: {path} ---`
- Includes key points summary
- Surfaces related skills from `.claude/skills/`

**Skill Creation Scenario:**
- Asks user: references vs. full content
- References mode: outputs `@agent-os/standards/{path}.md` file paths
- Content mode: outputs full standard text for embedding

**Planning/Shaping Scenario:**
- Asks user: references vs. full content
- References mode: outputs `@agent-os/standards/{path}.md` for plan file
- Content mode: outputs full standards for spec documentation
- Automatically invoked by `/shape-spec` during Step 5

Sources: [commands/agent-os/inject-standards.md:27-229]()

## Command Modes and Arguments

### `/inject-standards` Modes

The inject command operates in two distinct modes:

**Auto-Suggest Mode** (no arguments):
```
/inject-standards
```
- Analyzes current conversation context
- Queries `index.yml` for relevant standards
- Presents 2-5 suggestions via `AskUserQuestion`
- User confirms/adjusts selection

**Explicit Mode** (with arguments):
```
/inject-standards api
/inject-standards api/response-format
/inject-standards api/response-format database/migrations
/inject-standards root
/inject-standards root/naming
```
- Directly injects specified standards
- Arguments can be folder names or folder/file paths
- `root` keyword refers to files in `agent-os/standards/` (not subfolders)
- Still detects scenario for appropriate output formatting

Sources: [commands/agent-os/inject-standards.md:5-24](), [commands/agent-os/inject-standards.md:244-279]()

### `/shape-spec` Prerequisites

This command has a hard requirement:

```markdown
This command **must be run in plan mode**.

Before proceeding, check if you are currently in plan mode.

If NOT in plan mode, **stop immediately** and tell the user:

Shape-spec must be run in plan mode. Please enter plan mode first, then run /shape-spec again.
```

The command performs a pre-flight check and will not proceed if not in Plan Mode. This ensures the structured planning output integrates properly with Claude Code's Plan Mode features.

Sources: [commands/agent-os/shape-spec.md:11-24]()

## Integration with AI Tools

Agent OS commands integrate with multiple AI coding tools:

### Claude Code Integration

- Commands installed in `.claude/commands/agent-os/`
- `/shape-spec` designed specifically for Plan Mode
- Skills can reference standards via `@agent-os/standards/` paths
- Commands use `AskUserQuestion` tool for interactive flows

### Cursor and Other Tools

- Commands work in any AI tool that supports markdown instruction files
- `/inject-standards` adapts to conversation context regardless of tool
- No tool-specific dependencies in command logic

### Universal Standards System

The standards discovery and injection system is tool-agnostic:
- `index.yml` provides metadata for any matching algorithm
- Standard files are plain markdown, readable by any AI
- No proprietary formats or tool-specific features required

Sources: [CHANGELOG.md:26-31](), [commands/agent-os/shape-spec.md:1-3](), [commands/agent-os/inject-standards.md:1-4]()

## Command Versioning and Evolution

Commands in v3.0 represent a focused subset compared to earlier versions:

### Retired Commands (v1-v2)

Previous versions included commands that have been removed:
- `/write-spec` — Replaced by Claude Code Plan Mode
- `/create-tasks` — Task breakdown now handled by AI tools directly
- `/implement-tasks` — Implementation delegation now handled by frontier models
- `/orchestrate-tasks` — Extended thinking handles orchestration

### Current Command Philosophy

v3.0 commands focus exclusively on:
1. **Standards management** — What Agent OS does uniquely well
2. **Context enhancement** — Injecting the right information at the right time
3. **Workflow support** — Enhancing (not replacing) modern AI tool workflows

This philosophy shift reflects the maturation of AI coding tools and Agent OS's strategic positioning as a standards system rather than a full scaffolding framework.

Sources: [CHANGELOG.md:6-44](), [CHANGELOG.md:130-149]()

---

# Page: /discover-standards

# /discover-standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



This document provides a complete reference for the `/discover-standards` command, which analyzes codebases to surface patterns and tribal knowledge, then transforms them into documented standards that can be injected into AI contexts.

For information about using discovered standards in your workflow, see [Standards-Driven Development](#5.4). For details on how standards are indexed and made discoverable, see [Indexing Standards](#4.2). For injecting standards into AI contexts, see [/inject-standards](#6.3).

## Purpose and Scope

The `/discover-standards` command enables extraction of implicit patterns, conventions, and tribal knowledge from existing codebases. It analyzes code to identify unusual, opinionated, or consistent patterns that should be documented as standards. The command guides users through an interactive workflow to select areas of focus, confirm findings, answer "why" questions, and create concise standard documents that can later be injected into AI tool contexts.

This command is the primary entry point for populating the standards repository and works in conjunction with `/index-standards` (which catalogs the standards) and `/inject-standards` (which injects them into contexts).

**Sources:** [commands/agent-os/discover-standards.md:1-11]()

## Command Invocation

```bash
/discover-standards [optional-area]
```

**Arguments:**
- `[optional-area]` (optional): Specific area of codebase to analyze (e.g., "API routes", "React components"). If omitted, the command analyzes the entire codebase and presents area options.

**When to use:**
- Starting a new project to document existing patterns
- After implementing new features that establish conventions
- When onboarding requires documenting tribal knowledge
- To expand the standards repository with new domains

**Sources:** [commands/agent-os/discover-standards.md:13-37]()

## Core Workflow

### Workflow Overview Diagram

```mermaid
graph TB
    Start["User invokes<br/>/discover-standards"] --> CheckArea{Area<br/>specified?}
    
    CheckArea -->|No| AnalyzeCodebase["Analyze codebase structure<br/>folders, file types, patterns"]
    AnalyzeCodebase --> IdentifyAreas["Identify 3-5 major areas<br/>frontend, backend, cross-cutting"]
    IdentifyAreas --> AskArea["AskUserQuestion:<br/>Which area to focus on?"]
    AskArea --> WaitArea["Wait for user selection"]
    
    CheckArea -->|Yes| WaitArea
    WaitArea --> ReadFiles["Read 5-10 representative files<br/>in selected area"]
    
    ReadFiles --> LookPatterns["Look for patterns:<br/>- Unusual/unconventional<br/>- Opinionated<br/>- Tribal knowledge<br/>- Consistent across files"]
    
    LookPatterns --> PresentFindings["AskUserQuestion:<br/>Present findings,<br/>let user select"]
    PresentFindings --> WaitSelection["Wait for user selection"]
    
    WaitSelection --> LoopStart{Standards<br/>remaining?}
    
    LoopStart -->|Yes| AskWhy["AskUserQuestion:<br/>1-2 clarifying questions<br/>about 'why'"]
    AskWhy --> WaitWhy["Wait for user response"]
    WaitWhy --> DraftStd["Draft standard file<br/>incorporating answer"]
    DraftStd --> ConfirmDraft["AskUserQuestion:<br/>Confirm draft"]
    ConfirmDraft --> WaitConfirm["Wait for approval"]
    WaitConfirm --> CreateFile["Create/update file in<br/>agent-os/standards/folder/"]
    CreateFile --> LoopStart
    
    LoopStart -->|No| ScanFiles["Scan agent-os/standards/<br/>for all .md files"]
    ScanFiles --> LoopIndex{New files<br/>without index?}
    
    LoopIndex -->|Yes| SuggestDesc["AskUserQuestion:<br/>Suggest description<br/>for index entry"]
    SuggestDesc --> WaitDesc["Wait for confirmation"]
    WaitDesc --> LoopIndex
    
    LoopIndex -->|No| UpdateIndex["Update<br/>agent-os/standards/index.yml<br/>alphabetized by folder, file"]
    
    UpdateIndex --> OfferContinue["AskUserQuestion:<br/>Continue with another area<br/>or done?"]
    OfferContinue --> CheckContinue{Continue?}
    
    CheckContinue -->|Yes| AnalyzeCodebase
    CheckContinue -->|No| End["Complete"]
```

**Sources:** [commands/agent-os/discover-standards.md:13-159]()

## Step-by-Step Process

### Step 1: Determine Focus Area

If the user did not specify an area when invoking the command, the system:

1. **Analyzes codebase structure** by examining folders, file types, and patterns
2. **Identifies 3-5 major areas** such as:
   - Frontend: UI components, styling/CSS, state management, forms, routing
   - Backend: API routes, database/models, authentication, background jobs
   - Cross-cutting: Error handling, validation, testing, naming conventions, file structure
3. **Presents options** via `AskUserQuestion` tool with specific examples from the codebase
4. **Waits for user selection**

If an area was specified, this step is skipped.

**Example interaction:**
```
I've identified these areas in your codebase:

1. **API Routes** (src/api/) — Request handling, response formats
2. **Database** (src/models/, src/db/) — Models, queries, migrations
3. **React Components** (src/components/) — UI patterns, props, state
4. **Authentication** (src/auth/) — Login, sessions, permissions

Which area should we focus on for discovering standards?
```

**Sources:** [commands/agent-os/discover-standards.md:13-37]()

### Step 2: Analyze and Present Findings

Once an area is determined:

1. **Reads 5-10 representative files** in that area to gather evidence
2. **Identifies patterns** that qualify as standards based on these criteria:
   - **Unusual or unconventional** — Not standard framework/library patterns
   - **Opinionated** — Specific choices that could have gone differently
   - **Tribal** — Things a new developer wouldn't know without being told
   - **Consistent** — Patterns repeated across multiple files
3. **Presents findings** and allows user to select which to document
4. **Waits for selection** before proceeding

**Example interaction:**
```
I analyzed API Routes and found these potential standards worth documenting:

1. **API Response Envelope** — All responses use { success, data, error } structure
2. **Error Codes** — Custom error codes like AUTH_001, DB_002 with specific meanings
3. **Pagination Pattern** — Cursor-based pagination with consistent param names

Which would you like to document?

Options:
- "Yes, all of them"
- "Just 1 and 3"
- "Add: [your suggestion]"
- "Skip this area"
```

**Sources:** [commands/agent-os/discover-standards.md:39-67]()

### Step 3: Ask Why, Then Draft Each Standard

**Critical requirement:** This step operates on **one standard at a time** through the complete loop before moving to the next. The workflow is:

1. **Ask 1-2 clarifying questions** about the "why" behind the pattern
2. **Wait for user response**
3. **Draft the standard** incorporating their answer
4. **Confirm draft with user** before creating file
5. **Create the file** if approved
6. **Repeat for next standard**

**Never batch all questions upfront.** Each standard completes the full loop before the next begins.

**Example questions:**
- "What problem does this pattern solve? Why not use the default/common approach?"
- "Are there exceptions where this pattern shouldn't be used?"
- "What's the most common mistake a developer or agent makes with this?"

**Sources:** [commands/agent-os/discover-standards.md:70-86]()

### Step 4: Create the Standard File

For each approved standard:

1. **Determines appropriate folder** (creates if needed):
   - Common folders: `api/`, `database/`, `javascript/`, `css/`, `backend/`, `testing/`, `global/`
   - Custom folders allowed for domain-specific patterns
2. **Checks for related standard files** — appends to existing file if appropriate
3. **Drafts content** following concise writing guidelines
4. **Confirms via AskUserQuestion**
5. **Creates or updates file** in `.agent-os/standards/[folder]/[filename].md`

**Example confirmation:**
```
Here's the draft for api/response-format.md:

---
# API Response Format

All API responses use this envelope:

\`\`\`json
{ "success": true, "data": { ... } }
{ "success": false, "error": { "code": "...", "message": "..." } }
\`\`\`

- Never return raw data without the envelope
- Error responses must include both code and message
- Success responses omit the error field entirely
---

Create this file? (yes / edit: [your changes] / skip)
```

After creating the file, the process returns to Step 3 for the next selected standard.

**Sources:** [commands/agent-os/discover-standards.md:88-122]()

### Step 5: Update the Index

After all standards for the current area are created:

1. **Scans `.agent-os/standards/`** for all `.md` files
2. **For each new file** without an index entry, uses `AskUserQuestion` to suggest a description
3. **Updates `.agent-os/standards/index.yml`** with new entries
4. **Alphabetizes** by folder name, then by filename

**Example index confirmation:**
```
New standard needs an index entry:
  File: api/response-format.md

Suggested description: "API response envelope structure and error format"

Accept this description? (yes / or type a better one)
```

The resulting `index.yml` structure:
```yaml
api:
  response-format:
    description: API response envelope structure and error format
```

**Sources:** [commands/agent-os/discover-standards.md:124-148]()

### Step 6: Offer to Continue

After completing an area, the command asks whether to discover standards in another area:

```
Standards created for API Routes:
- api/response-format.md
- api/error-codes.md

Would you like to discover standards in another area, or are we done?
```

If the user chooses to continue, the workflow returns to Step 1 to select a new area.

**Sources:** [commands/agent-os/discover-standards.md:149-159]()

## File System Mapping

### Standards File Creation Diagram

```mermaid
graph LR
    Codebase["Codebase analysis<br/>src/api/<br/>src/models/<br/>src/components/"] --> Patterns["Identified patterns:<br/>Response envelope<br/>Error codes<br/>Pagination"]
    
    Patterns --> Draft1["Draft standard:<br/>api/response-format.md"]
    Patterns --> Draft2["Draft standard:<br/>api/error-codes.md"]
    Patterns --> Draft3["Draft standard:<br/>api/pagination.md"]
    
    Draft1 --> File1[".agent-os/standards/api/<br/>response-format.md"]
    Draft2 --> File2[".agent-os/standards/api/<br/>error-codes.md"]
    Draft3 --> File3[".agent-os/standards/api/<br/>pagination.md"]
    
    File1 --> IndexUpdate["Update<br/>.agent-os/standards/index.yml"]
    File2 --> IndexUpdate
    File3 --> IndexUpdate
    
    IndexUpdate --> IndexContent["index.yml content:<br/>api:<br/>  error-codes:<br/>    description: ...<br/>  pagination:<br/>    description: ...<br/>  response-format:<br/>    description: ..."]
```

**Sources:** [commands/agent-os/discover-standards.md:161-164](), [commands/agent-os/discover-standards.md:88-148]()

## Output Location and Structure

| Output Type | Location | Format |
|-------------|----------|--------|
| Standard files | `.agent-os/standards/[folder]/[standard].md` | Markdown with concise content |
| Index catalog | `.agent-os/standards/index.yml` | YAML with folder/file hierarchy |

### Directory Structure Example

```
.agent-os/standards/
├── index.yml                    # Catalog of all standards
├── api/
│   ├── response-format.md
│   ├── error-codes.md
│   └── pagination.md
├── database/
│   ├── migrations.md
│   └── queries.md
└── global/
    └── naming.md
```

**Sources:** [commands/agent-os/discover-standards.md:161-164]()

## Writing Concise Standards

Standards are injected into AI context windows where every word consumes tokens. The command enforces these principles:

### Writing Guidelines

| Principle | Description |
|-----------|-------------|
| **Lead with the rule** | State what to do first, explain why second (if needed) |
| **Use code examples** | Show, don't tell with concrete code snippets |
| **Skip the obvious** | Don't document what the code already makes clear |
| **One standard per concept** | Don't combine unrelated patterns |
| **Bullet points over paragraphs** | Scannable beats readable |

### Good Example

```markdown
# Error Responses

Use error codes: `AUTH_001`, `DB_001`, `VAL_001`

\`\`\`json
{ "success": false, "error": { "code": "AUTH_001", "message": "..." } }
\`\`\`

- Always include both code and message
- Log full error server-side, return safe message to client
```

### Bad Example (Too Verbose)

```markdown
# Error Handling Guidelines

When an error occurs in our application, we have established a consistent 
pattern for how errors should be formatted and returned to the client. This 
helps maintain consistency across our API and makes it easier for frontend 
developers to handle errors appropriately...
[continues for 3 more paragraphs]
```

**Sources:** [commands/agent-os/discover-standards.md:166-197]()

## Interactive Loop Example

### Complete Loop for One Standard

This diagram shows the mandatory one-at-a-time processing of standards:

```mermaid
sequenceDiagram
    participant U as User
    participant C as /discover-standards
    participant FS as File System
    
    Note over C: Step 2: Present findings
    C->>U: I found these patterns:<br/>1. Response Envelope<br/>2. Error Codes<br/>Which to document?
    U->>C: Both
    
    Note over C: Step 3: First standard - Ask why
    C->>U: For Response Envelope:<br/>- What problem does this solve?<br/>- Any endpoints that don't use it?
    U->>C: Frontend always knows where<br/>to find data. All endpoints use it.
    
    Note over C: Step 3: Draft first standard
    C->>U: Draft for api/response-envelope.md:<br/>[shows content]<br/>Create this file?
    U->>C: Yes
    
    Note over C: Step 4: Create file
    C->>FS: Create .agent-os/standards/api/<br/>response-envelope.md
    
    Note over C: Back to Step 3: Second standard
    C->>U: For Error Codes pattern:<br/>- What's the naming convention?<br/>- Where are codes documented?
    U->>C: Format is AREA_NUMBER.<br/>We keep list in wiki.
    
    Note over C: Step 3: Draft second standard
    C->>U: Draft for api/error-codes.md:<br/>[shows content]<br/>Create this file?
    U->>C: Yes
    
    Note over C: Step 4: Create file
    C->>FS: Create .agent-os/standards/api/<br/>error-codes.md
    
    Note over C: Step 5: Update index
    C->>U: New standard needs indexing:<br/>api/response-envelope.md<br/>Description: "..."<br/>Accept?
    U->>C: Yes
    C->>FS: Update .agent-os/standards/index.yml
```

**Key point:** The command completes the full ask → draft → confirm → create cycle for each standard before starting the next one. This prevents overwhelming the user with batched questions and ensures context is maintained for each standard.

**Sources:** [commands/agent-os/discover-standards.md:198-261]()

## Command Guidelines

### Important Requirements

The command follows strict guidelines from the command file:

| Requirement | Rationale |
|-------------|-----------|
| **Always use AskUserQuestion tool** | Ensures proper interaction in Claude environment |
| **Write concise standards** | Minimizes token consumption in context windows |
| **Offer suggestions** | Reduces cognitive load on users by presenting options |
| **Process one standard at a time** | Maintains context and prevents question overload |

**Sources:** [commands/agent-os/discover-standards.md:5-10](), [commands/agent-os/discover-standards.md:70-86]()

## Integration with Other Commands

### Command Integration Flow

```mermaid
graph TB
    Discover["/discover-standards<br/>discovers and creates<br/>standards files"] --> Files[".agent-os/standards/<br/>folder/file.md"]
    
    Discover --> Index["/index-standards<br/>automatically invoked<br/>as final step"]
    
    Files --> IndexFile[".agent-os/standards/index.yml<br/>cataloged standards"]
    Index --> IndexFile
    
    IndexFile --> Inject["/inject-standards<br/>queries index for<br/>context-aware injection"]
    
    Files --> Inject
    
    Inject --> Context["AI context:<br/>Conversations<br/>Plan Mode<br/>Skills<br/>Custom prompts"]
    
    IndexFile --> Shape["/shape-spec<br/>calls inject internally"]
    Files --> Shape
    Shape --> Specs[".agent-os/specs/<br/>feature specifications"]
```

**Integration points:**

1. **Automatic indexing:** `/discover-standards` calls `/index-standards` as its final step (Step 5)
2. **Standard availability:** Created standards become immediately available to `/inject-standards`
3. **Spec enhancement:** `/shape-spec` uses the index to identify relevant standards for feature planning
4. **Catalog maintenance:** Manual edits to standards require running `/index-standards` to update the catalog

**Sources:** [commands/agent-os/discover-standards.md:124-148](), [commands/agent-os/inject-standards.md:289-292](), [commands/agent-os/shape-spec.md:94-108]()

## Pattern Detection Criteria

The command looks for patterns that meet these criteria when analyzing code:

| Criterion | Description | Example |
|-----------|-------------|---------|
| **Unusual/Unconventional** | Deviates from framework defaults | Custom response envelope instead of raw JSON |
| **Opinionated** | Deliberate choice among alternatives | Cursor-based pagination vs offset-based |
| **Tribal** | Not obvious from code alone | Error code naming scheme and registry |
| **Consistent** | Repeated across multiple files | All API routes follow same auth pattern |

**What NOT to document:**
- Standard framework patterns (e.g., React's useState)
- Library-specific conventions already documented elsewhere
- One-off implementations without repetition
- Obvious code structure visible from reading files

**Sources:** [commands/agent-os/discover-standards.md:42-48]()

## Common Usage Patterns

### Initial Project Setup

```bash
# Run without area to see all available domains
/discover-standards

# User selects "API Routes"
# Command analyzes src/api/, presents findings
# User confirms patterns to document
# Standards created in .agent-os/standards/api/
```

### Targeted Standard Discovery

```bash
# Focus on specific area immediately
/discover-standards authentication

# Skips area selection, goes directly to analysis
# Reads src/auth/, middleware/, etc.
# Presents auth-related patterns
```

### Iterative Refinement

```bash
# First pass: document API patterns
/discover-standards
> User selects: API Routes
> Creates: api/response-format.md, api/error-codes.md

# Second pass: document database patterns
# Command asks: "Continue with another area?"
> User selects: Database
> Creates: database/migrations.md, database/queries.md

# Or run separately:
/discover-standards database
```

**Sources:** [commands/agent-os/discover-standards.md:13-159]()

## Technical Implementation Notes

### File Path Resolution

The command determines folder structure dynamically:
- Analyzes area names to suggest appropriate folder (e.g., "API Routes" → `api/`)
- Creates folders as needed when standards are approved
- Checks for existing related files to potentially append rather than create new files

### Index Management

The index is always updated atomically:
- All new files get descriptions before index write
- Alphabetization happens automatically (folder first, then filename)
- Stale entries (files deleted from disk) are removed without confirmation

### AskUserQuestion Usage

Every user interaction uses the `AskUserQuestion` tool as specified in [commands/agent-os/discover-standards.md:7](). This ensures:
- Proper formatting in Claude environment
- Consistent interaction patterns
- Ability to present multi-line suggestions and wait for responses

**Sources:** [commands/agent-os/discover-standards.md:5-10](), [commands/agent-os/discover-standards.md:88-148]()

## Error Handling and Edge Cases

### No Patterns Found

If analysis reveals no unusual patterns in the selected area:
```
I analyzed [area] but didn't find any patterns that qualify as standards.
This could mean:
- The code follows standard framework patterns
- The area is too small or simple
- Patterns exist but aren't consistent enough yet

Would you like to:
1. Try a different area
2. Skip discovery for now
```

### Existing Standard Files

When a closely related standard already exists:
```
Found existing standard: api/responses.md

Should I:
1. Append this pattern to the existing file
2. Create a new file: api/response-envelope.md
3. Skip this pattern

Which option?
```

### Index Out of Sync

If `index.yml` entries reference deleted files, Step 5 automatically removes them and reports:
```
Removed 2 stale index entries: api/old-pattern.md, testing/deprecated.md
```

**Sources:** [commands/agent-os/discover-standards.md:88-122](), [commands/agent-os/index-standards.md:57-65]()

---

# Page: /inject-standards

# /inject-standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The `/inject-standards` command injects relevant standards from the project's standards repository into the current context. It operates in two modes: auto-suggest (analyzes context and proposes relevant standards) and explicit (directly injects specified standards). The command adapts its output format based on the detected scenario (conversation, skill creation, or planning).

For conceptual understanding of the intelligent injection system, see [Intelligent Standards Injection](#2.2). For workflow guidance on using this command during development, see [Injecting Standards](#4.3). This page provides complete technical reference for the command's operation, arguments, and output formats.

Sources: [commands/agent-os/inject-standards.md:1-10]()

---

## Usage Modes

The command supports two distinct operating modes determined by the presence of arguments.

### Auto-Suggest Mode

```bash
/inject-standards
```

When invoked without arguments, the command analyzes the current conversation context, queries `standards/index.yml` for matching standards, and presents suggestions to the user for confirmation.

Sources: [commands/agent-os/inject-standards.md:9-13]()

### Explicit Mode

```bash
/inject-standards api                           # All standards in api/
/inject-standards api/response-format           # Single file
/inject-standards api/response-format api/auth  # Multiple files
/inject-standards root                          # All standards in root folder
/inject-standards root/naming                   # Single file from root
```

When invoked with arguments, the command directly injects the specified standards without analysis or suggestions. The `root` keyword refers to `.md` files directly in `agent-os/standards/` (not in subfolders).

Sources: [commands/agent-os/inject-standards.md:15-25]()

---

## Context Scenarios

The command detects three distinct usage scenarios that determine output formatting.

| Scenario | Detection Logic | Output Format |
|----------|----------------|---------------|
| **Conversation** | Regular chat, implementing code, answering questions | Full standard content read into chat with summary |
| **Creating a Skill** | Conversation mentions creating a skill or editing `.claude/skills/` | File references or copied content for skill inclusion |
| **Shaping/Planning** | In plan mode OR conversation mentions "spec", "plan", "shape" | File references or copied content for spec inclusion |

When the scenario is ambiguous, the command uses `AskUserQuestion` to confirm:

```
I'll inject the relevant standards. How should I format them?

1. **Conversation** — Read standards into our chat (for implementation work)
2. **Skill** — Output file references to include in a skill you're building
3. **Plan** — Output file references to include in a plan/spec

Which scenario? (1, 2, or 3)
```

Sources: [commands/agent-os/inject-standards.md:29-57]()

---

## Auto-Suggest Mode Process

### Context Detection and Analysis Flow

```mermaid
flowchart TD
    Start["/inject-standards invoked"] --> DetectScenario["Detect scenario<br/>(Conversation/Skill/Plan)"]
    DetectScenario --> CheckPlan{"In plan mode?"}
    CheckPlan -->|Yes| SetPlan["Scenario: Shaping/Planning"]
    CheckPlan -->|No| CheckKeywords{"Mentions skill<br/>or spec?"}
    CheckKeywords -->|Skill| SetSkill["Scenario: Creating a Skill"]
    CheckKeywords -->|Spec/Plan| SetPlan
    CheckKeywords -->|Neither| AskUser["AskUserQuestion:<br/>Confirm scenario"]
    AskUser --> ScenarioSet["Scenario determined"]
    SetPlan --> ScenarioSet
    SetSkill --> ScenarioSet
    
    ScenarioSet --> ReadIndex["Read agent-os/standards/index.yml"]
    ReadIndex --> IndexExists{"index.yml<br/>exists?"}
    IndexExists -->|No| Error["Error: No standards index<br/>Suggest /discover-standards or /index-standards"]
    IndexExists -->|Yes| AnalyzeContext["Analyze conversation:<br/>- Work type (API/DB/UI)<br/>- Technologies<br/>- Goal"]
    
    AnalyzeContext --> MatchStandards["Match index descriptions<br/>against context"]
    MatchStandards --> SuggestStandards["AskUserQuestion:<br/>Present 2-5 relevant standards"]
    SuggestStandards --> UserResponse{"User response"}
    UserResponse -->|Accept| InjectSelected["Inject confirmed standards"]
    UserResponse -->|Adjust| ModifySelection["Adjust selection"]
    UserResponse -->|None| Exit["Exit without injecting"]
    ModifySelection --> InjectSelected
    InjectSelected --> FormatOutput["Format based on scenario"]
```

Sources: [commands/agent-os/inject-standards.md:29-91]()

### Index Query and Matching

The command reads `agent-os/standards/index.yml` which contains entries in the format:

```yaml
folder-name:
  file-name:
    description: Brief description here
```

The matching algorithm:
1. Extracts keywords from conversation context (technologies, work type, goals)
2. Compares against `description` fields in index entries
3. Ranks matches by relevance
4. Limits suggestions to 2-5 most relevant standards

Sources: [commands/agent-os/inject-standards.md:61-91]()

---

## Explicit Mode Process

### Argument Parsing and Validation

```mermaid
flowchart TD
    Start["/inject-standards with args"] --> DetectScenario["Detect scenario<br/>(same as auto-suggest)"]
    DetectScenario --> ScenarioSet["Scenario determined"]
    
    ScenarioSet --> ParseArgs["Parse arguments"]
    ParseArgs --> ArgType{"Argument type?"}
    
    ArgType -->|"folder"| CheckFolder["Check agent-os/standards/folder/<br/>exists"]
    ArgType -->|"folder/file"| CheckFile["Check agent-os/standards/folder/file.md<br/>exists"]
    ArgType -->|"root"| CheckRoot["Check agent-os/standards/*.md<br/>files exist"]
    ArgType -->|"root/file"| CheckRootFile["Check agent-os/standards/file.md<br/>exists"]
    
    CheckFolder --> FolderExists{"Exists?"}
    CheckFile --> FileExists{"Exists?"}
    CheckRoot --> RootExists{"Exists?"}
    CheckRootFile --> RootFileExists{"Exists?"}
    
    FolderExists -->|Yes| InjectAll["Inject all .md files<br/>in folder"]
    FolderExists -->|No| ShowError1["Error: Folder not found<br/>List available folders"]
    
    FileExists -->|Yes| InjectFile["Inject specified file"]
    FileExists -->|No| ShowError2["Error: File not found<br/>List available files in folder"]
    
    RootExists -->|Yes| InjectRootAll["Inject all .md files<br/>in standards/ root"]
    RootFileExists -->|Yes| InjectRootFile["Inject specified root file"]
    
    InjectAll --> FormatOutput["Format based on scenario"]
    InjectFile --> FormatOutput
    InjectRootAll --> FormatOutput
    InjectRootFile --> FormatOutput
```

Sources: [commands/agent-os/inject-standards.md:244-279]()

### Path Resolution

| Argument Format | Resolved Path | Behavior |
|----------------|---------------|----------|
| `api` | `agent-os/standards/api/*.md` | All markdown files in folder |
| `api/response-format` | `agent-os/standards/api/response-format.md` | Single file |
| `root` | `agent-os/standards/*.md` (excluding subfolders) | All markdown files in root |
| `root/naming` | `agent-os/standards/naming.md` | Single file from root |
| `api/auth global/naming` | Multiple files | Multiple standards injected |

The `root` keyword is reserved and refers to files directly in `agent-os/standards/` that are not in subfolders. Do not create a folder named "root".

Sources: [commands/agent-os/inject-standards.md:252-259]()

---

## Output Formats by Scenario

### Conversation Scenario Format

Full standard content is read into the chat context:

```markdown
I've read the following standards as they are relevant to what we're working on:

--- Standard: api/response-format ---

[full content of agent-os/standards/api/response-format.md]

--- End Standard ---

--- Standard: api/error-handling ---

[full content of agent-os/standards/api/error-handling.md]

--- End Standard ---

**Key points:**
- All API responses use { success, data, error } envelope
- Error codes follow AUTH_xxx, DB_xxx pattern
```

After injecting, the command checks for related skills in `.claude/skills/` and surfaces them (without automatic invocation).

Sources: [commands/agent-os/inject-standards.md:98-121](), [commands/agent-os/inject-standards.md:230-239]()

### Skill Creation Scenario Format

The command first asks how to include standards:

```
How should these standards be included in your skill?

1. **References** — Add @ file paths that point to the standards (keeps skill lightweight, standards stay in sync)
2. **Copy content** — Paste the full standards content into the skill (self-contained, but won't update if standards change)

Which approach? (1 or 2)
```

**Option 1 (References):**

```markdown
Be sure to include references to the following standards files in the appropriate location in the file(s) that make up this skill:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
@agent-os/standards/global/naming.md

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
- File naming, variable naming conventions
```

**Option 2 (Copy Content):**

```markdown
Include the following standards content in your skill:

--- Standard: api/response-format ---

[full content of the standard file]

--- End Standard ---

--- Standard: api/error-handling ---

[full content of the standard file]

--- End Standard ---

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
```

Sources: [commands/agent-os/inject-standards.md:124-173]()

### Shaping/Planning Scenario Format

The command first asks how to include standards (identical prompt to skill scenario):

**Option 1 (References):**

```markdown
Be sure to include references to the following standards files in the appropriate location in the plan we're building:

@agent-os/standards/api/response-format.md
@agent-os/standards/api/error-handling.md
@agent-os/standards/global/naming.md

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
- File naming, variable naming conventions
```

**Option 2 (Copy Content):**

```markdown
Include the following standards content in your plan:

--- Standard: api/response-format ---

[full content of the standard file]

--- End Standard ---

--- Standard: api/error-handling ---

[full content of the standard file]

--- End Standard ---

These standards cover:
- API response envelope structure, status codes
- Error codes, exception handling, error responses
```

Sources: [commands/agent-os/inject-standards.md:177-226]()

---

## Integration Points

### Integration with /shape-spec

The `/shape-spec` command calls `/inject-standards` internally during Step 5 of its process:

1. Reads `agent-os/standards/index.yml`
2. Identifies relevant standards based on feature being built
3. Presents standards to user for confirmation
4. Reads confirmed standards and includes in plan context

The standards are then included in the `standards.md` file within the spec folder.

Sources: [commands/agent-os/shape-spec.md:92-109]()

### Integration with Standards Index

```mermaid
graph TB
    DiscoverStds["discover-standards.md<br/>Creates standards files"] --> StandardsFiles["agent-os/standards/**/*.md"]
    StandardsFiles --> IndexStds["index-standards.md<br/>Catalogs files"]
    IndexStds --> IndexYML["agent-os/standards/index.yml<br/>description mappings"]
    IndexYML --> InjectStds["inject-standards.md<br/>Queries index"]
    InjectStds --> ReadFiles["Read matched .md files"]
    ReadFiles --> Output["Formatted output"]
    
    InjectStds -.->|"explicit mode<br/>bypasses index"| StandardsFiles
```

The index acts as a catalog enabling auto-suggest mode. Explicit mode can bypass the index entirely by directly specifying file paths.

Sources: [commands/agent-os/inject-standards.md:61-67](), [commands/agent-os/index-standards.md:1-8]()

---

## Technical Implementation Details

### File Structure Requirements

The command expects this directory structure:

```
agent-os/
└── standards/
    ├── index.yml              # Required for auto-suggest mode
    ├── naming.md              # Root-level standards (referenced as root/naming)
    ├── coding-style.md        # Root-level standards (referenced as root/coding-style)
    ├── api/
    │   ├── response-format.md
    │   └── error-handling.md
    ├── database/
    │   └── migrations.md
    └── global/
        └── tech-stack.md
```

Sources: [commands/agent-os/index-standards.md:13-22]()

### AskUserQuestion Tool Usage

The command uses the `AskUserQuestion` tool at multiple decision points:

| Decision Point | Line Reference | Purpose |
|---------------|----------------|---------|
| Scenario confirmation | [commands/agent-os/inject-standards.md:45-55]() | When scenario is ambiguous |
| Standard selection | [commands/agent-os/inject-standards.md:79-88]() | Confirm suggested standards |
| Skill/Plan format choice | [commands/agent-os/inject-standards.md:127-135]() | References vs content |

All interactions follow the pattern: present options, wait for response, act on confirmation.

Sources: [commands/agent-os/inject-standards.md:45-188]()

### Error Handling

**Missing Index File:**
```
No standards index found. Run /discover-standards first to create standards,
or /index-standards if you have standards files without an index.
```

**Invalid Explicit Argument:**
```
Standard not found: api/nonexistent

Available standards in api/:
- response-format
- error-handling
- authentication

Did you mean one of these?
```

Sources: [commands/agent-os/inject-standards.md:64-67](), [commands/agent-os/inject-standards.md:263-274]()

---

## Command File Structure

The complete command implementation resides in `commands/agent-os/inject-standards.md` with this structure:

| Section | Lines | Content |
|---------|-------|---------|
| Header and modes | [1-25]() | Command description, usage syntax |
| Process overview | [27-57]() | Context detection logic |
| Auto-suggest steps | [59-91]() | Index reading, matching, suggestion |
| Output: Conversation | [98-121]() | Full content injection format |
| Output: Skill | [124-173]() | References vs content options |
| Output: Planning | [177-226]() | References vs content options |
| Related skills | [230-239]() | Skill surfacing (conversation only) |
| Explicit mode | [244-279]() | Argument parsing, validation |
| Tips and integration | [283-291]() | Usage guidance |

Sources: [commands/agent-os/inject-standards.md:1-292]()

---

# Page: /index-standards

# /index-standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The `/index-standards` command rebuilds and maintains the `agent-os/standards/index.yml` file, which serves as a catalog of all available standards in a project. This catalog enables intelligent standards injection by mapping each standard file to a searchable description. The index is used by [`/inject-standards`](#6.3) to match relevant standards to work context without reading every standards file.

For information about discovering and creating new standards, see [`/discover-standards`](#6.2). For details on how the index is consumed during injection, see [`/inject-standards`](#6.3).

## Command Overview

The `/index-standards` command performs three primary operations:

| Operation | Description |
|-----------|-------------|
| **Scan** | Lists all `.md` files in `agent-os/standards/` and subfolders |
| **Reconcile** | Compares filesystem state with existing index entries |
| **Update** | Adds new entries, removes stale entries, preserves existing descriptions |

The command is idempotent and safe to run multiple times. Existing index entries retain their descriptions, ensuring manually curated metadata persists across rebuilds.

**Sources:** [commands/agent-os/index-standards.md:1-125]()

## Index Structure and Organization

The `index.yml` file uses a two-level YAML structure organizing standards by folder, then by filename:

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
```

### The `root` Keyword

Files located directly in `agent-os/standards/` (not in subfolders) are indexed under the reserved keyword `root`. This is a logical grouping, not a physical directory. Do not create an actual folder named "root".

| Location | Index Key | Example |
|----------|-----------|---------|
| `agent-os/standards/naming.md` | `root/naming` | Top-level standard |
| `agent-os/standards/api/auth.md` | `api/auth` | Subfolder standard |

**Sources:** [commands/agent-os/index-standards.md:16-23](), [commands/agent-os/index-standards.md:68-100]()

## Command Execution Flow

### Execution Process Diagram

```mermaid
flowchart TD
    Start["User invokes<br/>/index-standards"] --> Scan["Scan agent-os/standards/<br/>for all .md files"]
    Scan --> BuildList["Build file list<br/>by folder"]
    BuildList --> LoadIndex["Load existing<br/>index.yml if present"]
    LoadIndex --> Compare["Compare filesystem<br/>vs index entries"]
    
    Compare --> HasNew{"New files<br/>found?"}
    Compare --> HasStale{"Stale entries<br/>found?"}
    
    HasNew -->|Yes| AskDesc["For each new file:<br/>Read content<br/>AskUserQuestion<br/>for description"]
    HasNew -->|No| CheckStale
    AskDesc --> CheckStale["Check for stale entries"]
    
    HasStale -->|Yes| RemoveStale["Remove entries for<br/>deleted files<br/>Report removal"]
    HasStale -->|No| WriteIndex
    CheckStale --> RemoveStale
    CheckStale --> WriteIndex["Write updated<br/>index.yml"]
    
    RemoveStale --> WriteIndex
    WriteIndex --> Alphabetize["Sort folders<br/>alphabetically<br/>Sort files within<br/>folders"]
    Alphabetize --> Report["Report results:<br/>added, removed,<br/>unchanged, total"]
    Report --> End["Command complete"]
    
    style Start fill:#e1f5ff
    style Report fill:#e1f5ff
    style AskDesc fill:#fff4e6
```

**Sources:** [commands/agent-os/index-standards.md:9-125]()

## Detailed Step-by-Step Process

### Step 1: Scan for Standards Files

The command recursively scans `agent-os/standards/` and builds a map of all `.md` files organized by folder:

```
root/coding-style.md        # Files in standards/ root
root/naming.md
api/response-format.md      # Files in standards/api/
api/error-handling.md
database/migrations.md      # Files in standards/database/
```

Files are identified by their relative path from the `standards/` directory, with the folder portion becoming their index grouping.

**Sources:** [commands/agent-os/index-standards.md:11-23]()

### Step 2: Load Existing Index

If `agent-os/standards/index.yml` exists, the command reads it to determine which entries already have descriptions. This step is critical for preserving manually curated descriptions during rebuild operations.

| Index State | Behavior |
|-------------|----------|
| File missing | All discovered standards treated as new |
| File exists | Existing descriptions preserved, only new files need input |
| File empty | Treated same as missing |

**Sources:** [commands/agent-os/index-standards.md:25-27]()

### Step 3: Identify Changes

The command categorizes each discovered file and existing index entry:

```mermaid
graph TD
    subgraph "Filesystem State"
        FS1["api/response-format.md"]
        FS2["api/error-handling.md"]
        FS3["database/migrations.md"]
    end
    
    subgraph "Index State"
        IDX1["api/response-format<br/>(has description)"]
        IDX2["api/old-pattern<br/>(file deleted)"]
    end
    
    subgraph "Categorization"
        NEW["New Files<br/>Need descriptions"]
        EXIST["Existing Files<br/>Keep descriptions"]
        STALE["Stale Entries<br/>Remove from index"]
    end
    
    FS1 --> EXIST
    FS2 --> NEW
    FS3 --> NEW
    IDX1 --> EXIST
    IDX2 --> STALE
    
    NEW --> Action1["AskUserQuestion<br/>for each"]
    EXIST --> Action2["Preserve as-is"]
    STALE --> Action3["Auto-remove<br/>Report to user"]
```

**Sources:** [commands/agent-os/index-standards.md:29-36]()

### Step 4: Handle New Files

For each new standard file requiring an index entry, the command:

1. Reads the file content to understand the standard's purpose
2. Generates a suggested one-sentence description
3. Uses the `AskUserQuestion` tool to confirm or revise the description

Example interaction:

```
New standard needs indexing:
  File: api/response-format.md

Suggested description: "API response envelope structure and error format"

Accept? (yes / or type a better description)
```

Descriptions must be concise single sentences optimized for context matching by [`/inject-standards`](#6.3). They are not full documentation, just search metadata.

**Sources:** [commands/agent-os/index-standards.md:38-54]()

### Step 5: Handle Deleted Files

When index entries exist for files that no longer exist on the filesystem, the command:

1. Identifies all stale entries
2. Removes them automatically (no confirmation required)
3. Reports the removals to the user

Example output:

```
Removed 2 stale index entries: api/old-pattern.md, testing/deprecated.md
```

This automatic cleanup ensures the index stays synchronized with the actual standards repository.

**Sources:** [commands/agent-os/index-standards.md:56-63]()

### Step 6: Write Updated Index

The command generates `agent-os/standards/index.yml` following strict structural rules:

| Rule | Requirement |
|------|-------------|
| **Organization** | Folder-first, then file within folder |
| **Sorting** | Alphabetical for both folders and files |
| **File naming** | Filenames without `.md` extension |
| **Descriptions** | Single line per standard |
| **Root placement** | `root` folder appears first in file |

Example output structure:

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination
```

**Sources:** [commands/agent-os/index-standards.md:65-100]()

### Step 7: Report Results

The command concludes by summarizing all changes made:

```
Index updated:
  ✓ 2 new entries added
  ✓ 1 stale entry removed
  ✓ 8 entries unchanged

Total: 9 standards indexed
```

This report provides immediate feedback on the index state and what changed during the rebuild.

**Sources:** [commands/agent-os/index-standards.md:102-112]()

## File System Relationships

### Index and Standards File Mapping

```mermaid
graph LR
    subgraph "Standards Repository"
        Root["agent-os/standards/"]
        RootFile1["naming.md"]
        RootFile2["coding-style.md"]
        ApiDir["api/"]
        ApiFile1["response-format.md"]
        ApiFile2["error-handling.md"]
        DbDir["database/"]
        DbFile1["migrations.md"]
        
        Root --> RootFile1
        Root --> RootFile2
        Root --> ApiDir
        Root --> DbDir
        ApiDir --> ApiFile1
        ApiDir --> ApiFile2
        DbDir --> DbFile1
    end
    
    subgraph "Index Entries"
        IndexFile["index.yml"]
        RootSection["root:<br/>  naming<br/>  coding-style"]
        ApiSection["api:<br/>  response-format<br/>  error-handling"]
        DbSection["database:<br/>  migrations"]
        
        IndexFile --> RootSection
        IndexFile --> ApiSection
        IndexFile --> DbSection
    end
    
    RootFile1 -.->|"indexed as"| RootSection
    RootFile2 -.->|"indexed as"| RootSection
    ApiFile1 -.->|"indexed as"| ApiSection
    ApiFile2 -.->|"indexed as"| ApiSection
    DbFile1 -.->|"indexed as"| DbSection
```

**Sources:** [commands/agent-os/index-standards.md:11-23](), [commands/agent-os/index-standards.md:68-100]()

## When to Run the Command

| Scenario | Reason |
|----------|--------|
| **After manual file changes** | Created or deleted standards files directly |
| **Injection seems out of sync** | `/inject-standards` suggestions don't match available files |
| **Index cleanup** | Remove stale entries or fix corrupted index |
| **After profile merge** | Project installation copied standards from multiple profiles |

**Note:** The `/discover-standards` command runs `/index-standards` automatically as its final step, so manual execution is not required after using that command.

**Sources:** [commands/agent-os/index-standards.md:115-121]()

## Integration with Other Commands

### Command Relationships

```mermaid
graph TD
    Discover["/discover-standards<br/>Creates new standards"]
    Index["/index-standards<br/>Catalogs all standards"]
    Inject["/inject-standards<br/>Uses index for matching"]
    Shape["/shape-spec<br/>Enhances plans"]
    
    Discover -->|"Step 5:<br/>Update the Index"| Index
    Index -->|"Creates/updates<br/>index.yml"| IndexFile["agent-os/standards/<br/>index.yml"]
    IndexFile -->|"Step 2:<br/>Read the Index"| Inject
    Inject -->|"Called by<br/>Step 5"| Shape
    
    User["Manual standard<br/>file changes"] -.->|"Requires"| Index
    IndexFile -.->|"Used by"| Shape
```

### Workflow Position

The `/index-standards` command serves as a maintenance operation within the larger standards workflow:

1. **[`/discover-standards`](#6.2)** creates or updates standards files
2. **`/index-standards`** catalogs those files into searchable metadata
3. **[`/inject-standards`](#6.3)** queries the index to suggest relevant standards
4. **[`/shape-spec`](#6.5)** uses injection to enhance planning

**Sources:** [commands/agent-os/index-standards.md:120-121](), [commands/agent-os/discover-standards.md:125-148](), [commands/agent-os/inject-standards.md:59-68](), [commands/agent-os/shape-spec.md:93-109]()

## Output File Specification

The `index.yml` file is written to `agent-os/standards/index.yml` and follows this schema:

```yaml
# Top-level keys are folder names (or "root" for top-level files)
folder-name:
  # Second-level keys are filenames without .md extension
  file-name:
    # Single property: concise description for matching
    description: Brief one-sentence description
```

### Schema Rules

| Element | Constraint |
|---------|-----------|
| Folder keys | Lowercase, no special characters except hyphens |
| File keys | Lowercase, no special characters except hyphens, no `.md` extension |
| Description values | Single line, typically 50-100 characters |
| Sorting | Alphabetical at both folder and file levels |
| Reserved keywords | `root` is reserved, represents files in `standards/` root |

### Example Index File

```yaml
root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  authentication:
    description: JWT tokens, session management, OAuth flows
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  indexes:
    description: Database index creation, naming, performance considerations
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
  queries:
    description: Query patterns, N+1 prevention, eager loading strategies

frontend:
  components:
    description: React component structure, props patterns, composition
  state-management:
    description: Redux patterns, action creators, reducer organization
```

**Sources:** [commands/agent-os/index-standards.md:65-100]()

## Command Invocation

The command is invoked without arguments:

```
/index-standards
```

It automatically discovers all standards files and rebuilds the complete index. There are no configuration options or flags.

**Sources:** [commands/agent-os/index-standards.md:1-4]()

## Error Handling

| Scenario | Behavior |
|----------|----------|
| No `agent-os/standards/` directory | Command fails with error message |
| No `.md` files found | Creates empty index with warning |
| User cancels description input | Skips that entry, continues with others |
| Invalid YAML in existing index | Treats as corrupted, rebuilds from scratch |

**Sources:** [commands/agent-os/index-standards.md:1-125]()

## Best Practices

### Description Writing Guidelines

When the command asks for descriptions of new standards, follow these guidelines:

- **Be specific**: "API response envelope structure" not "API patterns"
- **Include key terms**: Use words likely to appear in work context
- **Stay concise**: Target 50-80 characters
- **Focus on "what"**: Not "why" or "how" (that's in the standard file itself)
- **Use consistent terminology**: Match terms used elsewhere in the codebase

### When to Manually Edit

While the command rebuilds the index, you can manually edit `index.yml` to:

- Refine descriptions for better matching
- Add synonyms or alternate terminology in descriptions
- Standardize description formats across entries

After manual edits, running `/index-standards` again will preserve your changes for existing entries while adding any new files.

**Sources:** [commands/agent-os/index-standards.md:38-54]()

## Technical Implementation Notes

The command relies on:

- **AskUserQuestion tool**: For interactive description gathering during new file indexing [commands/agent-os/index-standards.md:42-51]()
- **File system scanning**: Recursive directory traversal of `agent-os/standards/` [commands/agent-os/index-standards.md:11-23]()
- **YAML parsing/generation**: Reading existing index and writing updated version [commands/agent-os/index-standards.md:25-27](), [commands/agent-os/index-standards.md:65-100]()
- **Alphabetical sorting**: Ensures consistent, predictable index structure [commands/agent-os/index-standards.md:75-79]()

The command is designed to be safe and non-destructive, preserving all user-provided metadata while synchronizing the index with filesystem reality.

**Sources:** [commands/agent-os/index-standards.md:1-125]()

---

# Page: /shape-spec

# /shape-spec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The `/shape-spec` command gathers context and structures planning for significant development work. It must be run in Claude Code's Plan Mode and produces a timestamped spec folder containing planning documents, relevant standards, and reference materials. This command serves as the entry point for spec-driven development by combining product context, codebase references, and applicable standards before implementation begins.

For general information about spec-driven development practices, see [Standards-Driven Development](#5.4). For details about the `/plan-product` command that creates product documentation referenced by `/shape-spec`, see [/plan-product](#6.6). For information about the `/inject-standards` command that `/shape-spec` invokes internally, see [/inject-standards](#6.3).

**Sources:** [commands/agent-os/shape-spec.md:1-10]()

---

## Prerequisites

### Plan Mode Requirement

The `/shape-spec` command has a strict prerequisite: it must be executed while in Claude Code's Plan Mode. The command checks for Plan Mode status at the beginning of execution and halts immediately if not in Plan Mode.

**Prerequisite Check Behavior:**

| Condition | Action |
|-----------|--------|
| In Plan Mode | Proceeds with shaping process |
| Not in Plan Mode | Stops immediately with error message |
| Plan Mode status unclear | Command detects and validates before proceeding |

The command outputs the following message if Plan Mode is not active:

```
Shape-spec must be run in plan mode. Please enter plan mode first, 
then run /shape-spec again.
```

**Sources:** [commands/agent-os/shape-spec.md:11-23]()

---

## Command Execution Flow

### Overview Diagram

**Diagram: /shape-spec Command Execution Sequence**

```mermaid
flowchart TD
    Start["User runs /shape-spec<br/>in Plan Mode"] --> CheckPlanMode{Plan Mode<br/>active?}
    CheckPlanMode -->|No| ErrorStop["Stop: Output error message<br/>'must be run in plan mode'"]
    CheckPlanMode -->|Yes| ClarifyScope["Step 1: AskUserQuestion<br/>What are we building?"]
    
    ClarifyScope --> GatherVisuals["Step 2: AskUserQuestion<br/>Any visuals to reference?"]
    GatherVisuals --> FindRefs["Step 3: AskUserQuestion<br/>Similar code in codebase?"]
    FindRefs --> CheckProduct{".agent-os/product/<br/>exists?"}
    
    CheckProduct -->|Yes| ReadProduct["Step 4: Read mission.md,<br/>roadmap.md, tech-stack.md"]
    CheckProduct -->|No| SkipProduct["Step 4: Skip product context"]
    ReadProduct --> SurfaceStd["Step 5: Read index.yml,<br/>suggest standards"]
    SkipProduct --> SurfaceStd
    
    SurfaceStd --> GenFolder["Step 6: Generate folder name<br/>YYYY-MM-DD-HHMM-feature-slug"]
    GenFolder --> StructurePlan["Step 7: Present plan structure<br/>Task 1: Save spec docs"]
    StructurePlan --> CompletePlan["Step 8: Build implementation tasks"]
    CompletePlan --> Ready["Step 9: Ready for execution"]
    
    Ready --> CreateFiles["Task 1 execution creates:<br/>.agent-os/specs/{folder}/"]
    CreateFiles --> OutputSpec["plan.md, shape.md,<br/>standards.md, references.md,<br/>visuals/"]
```

**Sources:** [commands/agent-os/shape-spec.md:25-179]()

### Step-by-Step Process

The command executes nine distinct steps, each using the `AskUserQuestion` tool for interactive guidance:

| Step | Action | Tool Usage | Output |
|------|--------|------------|--------|
| 1 | Clarify scope | AskUserQuestion for feature description | Feature understanding |
| 2 | Gather visuals | AskUserQuestion for mockups/screenshots | Visual reference list |
| 3 | Identify references | AskUserQuestion for similar code | File/folder paths |
| 4 | Check product context | Read `.agent-os/product/` files | Product alignment notes |
| 5 | Surface standards | Read `index.yml`, AskUserQuestion to confirm | Standard file list |
| 6 | Generate folder name | Timestamp + feature slug | `YYYY-MM-DD-HHMM-feature-slug` |
| 7 | Structure plan | AskUserQuestion to confirm | Task 1 definition |
| 8 | Complete plan | Build implementation tasks | Full task list |
| 9 | Ready for execution | AskUserQuestion for approval | Execution readiness |

**Sources:** [commands/agent-os/shape-spec.md:25-179]()

---

## Integration with Other Commands

### Command Dependencies Diagram

**Diagram: /shape-spec Integration Architecture**

```mermaid
graph TB
    subgraph "Input Sources"
        ProductDocs[".agent-os/product/<br/>mission.md, roadmap.md,<br/>tech-stack.md"]
        StandardsIndex[".agent-os/standards/<br/>index.yml"]
        StandardsFiles[".agent-os/standards/<br/>**/*.md"]
        CodebaseRefs["Codebase<br/>Reference Files"]
    end
    
    subgraph "shape-spec.md Execution"
        ShapeSpec["/shape-spec command"]
        InjectCall["Internal call to<br/>/inject-standards"]
    end
    
    subgraph "Output Artifacts"
        SpecFolder[".agent-os/specs/<br/>YYYY-MM-DD-HHMM-slug/"]
        PlanMD["plan.md"]
        ShapeMD["shape.md"]
        StandardsMD["standards.md"]
        RefsMD["references.md"]
        VisualsDir["visuals/"]
    end
    
    ProductDocs -->|Step 4: Read if exists| ShapeSpec
    StandardsIndex -->|Step 5: Query for matches| ShapeSpec
    ShapeSpec -->|Step 5: Invoke| InjectCall
    InjectCall -->|Reads| StandardsFiles
    CodebaseRefs -->|Step 3: User identifies| ShapeSpec
    
    ShapeSpec -->|Step 6-7: Creates| SpecFolder
    SpecFolder -->|Contains| PlanMD
    SpecFolder -->|Contains| ShapeMD
    SpecFolder -->|Contains| StandardsMD
    SpecFolder -->|Contains| RefsMD
    SpecFolder -->|Contains| VisualsDir
```

**Sources:** [commands/agent-os/shape-spec.md:74-109](), [commands/agent-os/shape-spec.md:182-262]()

### /inject-standards Integration

The `/shape-spec` command internally invokes `/inject-standards` at Step 5 to surface relevant standards. This integration follows a specific pattern:

1. **Index Query**: Reads `.agent-os/standards/index.yml` to identify potentially relevant standards
2. **User Confirmation**: Uses `AskUserQuestion` to present suggestions and allow adjustments
3. **Content Retrieval**: Reads confirmed standard files for inclusion in the spec
4. **Embedding**: Writes full standard content into `standards.md` within the spec folder

**Code Reference**: The standards surfacing logic is defined in [commands/agent-os/shape-spec.md:93-109]().

### /plan-product Integration

If `.agent-os/product/` exists, `/shape-spec` reads product documentation to inform planning:

- `mission.md`: Product problem, target users, solution uniqueness
- `roadmap.md`: MVP features, post-launch plans
- `tech-stack.md`: Technology choices and constraints

The command summarizes relevant points and asks the user to confirm alignment via `AskUserQuestion`.

**Code Reference**: Product context checking is defined in [commands/agent-os/shape-spec.md:74-90]().

**Sources:** [commands/agent-os/shape-spec.md:74-109](), [commands/agent-os/inject-standards.md:1-292]()

---

## Output Structure

### Spec Folder Organization

Each execution of `/shape-spec` creates a unique timestamped folder in `.agent-os/specs/` with the following structure:

```
.agent-os/specs/YYYY-MM-DD-HHMM-feature-slug/
├── plan.md           # Complete plan with all tasks
├── shape.md          # Shaping decisions and context
├── standards.md      # Full content of applicable standards
├── references.md     # Pointers to similar code
└── visuals/          # Mockups, screenshots (if provided)
```

**Folder Naming Convention:**

| Component | Format | Example |
|-----------|--------|---------|
| Date | YYYY-MM-DD | 2026-01-15 |
| Time | HHMM | 1430 |
| Separator | - | - |
| Feature slug | lowercase-with-hyphens, max 40 chars | user-comment-system |
| Full path | Combined | `.agent-os/specs/2026-01-15-1430-user-comment-system/` |

**Sources:** [commands/agent-os/shape-spec.md:110-124](), [commands/agent-os/shape-spec.md:182-192]()

### File Specifications

#### plan.md Structure

The `plan.md` file contains the complete plan generated by Plan Mode, with Task 1 always being "Save spec documentation":

```markdown
# [Feature Name] Plan

## Task 1: Save Spec Documentation

Create `.agent-os/specs/{folder-name}/` with:
- plan.md — This full plan
- shape.md — Shaping notes
- standards.md — Relevant standards
- references.md — Reference implementations
- visuals/ — Mockups/screenshots

## Task 2: [First Implementation Task]

[Task description]

## Task 3: [Next Task]

[Task description]
```

**Sources:** [commands/agent-os/shape-spec.md:126-167]()

#### shape.md Structure

The `shape.md` file captures shaping decisions and context:

```markdown
# {Feature Name} — Shaping Notes

## Scope

[What we're building, from Step 1]

## Decisions

- [Key decisions made during shaping]
- [Constraints or requirements noted]

## Context

- **Visuals:** [List of visuals provided, or "None"]
- **References:** [Code references studied]
- **Product alignment:** [Notes from product context, or "N/A"]

## Standards Applied

- api/response-format — [why it applies]
- api/error-handling — [why it applies]
```

**Code Reference**: Template defined in [commands/agent-os/shape-spec.md:194-221]().

**Sources:** [commands/agent-os/shape-spec.md:194-221]()

#### standards.md Structure

The `standards.md` file embeds full content of relevant standards:

```markdown
# Standards for {Feature Name}

The following standards apply to this work.

---

## api/response-format

[Full content of agent-os/standards/api/response-format.md]

---

## api/error-handling

[Full content of agent-os/standards/api/error-handling.md]
```

**Code Reference**: Template defined in [commands/agent-os/shape-spec.md:223-242]().

**Sources:** [commands/agent-os/shape-spec.md:223-242]()

#### references.md Structure

The `references.md` file documents similar implementations studied:

```markdown
# References for {Feature Name}

## Similar Implementations

### {Reference 1 name}

- **Location:** `src/features/comments/`
- **Relevance:** [Why this is relevant]
- **Key patterns:** [What to borrow from this]

### {Reference 2 name}

- **Location:** `src/components/forms/`
- **Relevance:** [Why this is relevant]
- **Key patterns:** [What to borrow from this]
```

**Code Reference**: Template defined in [commands/agent-os/shape-spec.md:244-260]().

**Sources:** [commands/agent-os/shape-spec.md:244-260]()

---

## Data Flow and File Creation

### Data Flow Diagram

**Diagram: /shape-spec Data Collection and Output Generation**

```mermaid
flowchart LR
    subgraph "User Inputs (AskUserQuestion)"
        UserScope["Feature description<br/>(Step 1)"]
        UserVisuals["Visual references<br/>(Step 2)"]
        UserRefs["Code references<br/>(Step 3)"]
        UserStdConfirm["Standards selection<br/>(Step 5)"]
    end
    
    subgraph "File System Reads"
        ReadProduct[".agent-os/product/<br/>mission.md, etc."]
        ReadIndex[".agent-os/standards/<br/>index.yml"]
        ReadStandards[".agent-os/standards/<br/>selected .md files"]
        ReadCodeRefs["User-specified<br/>codebase files"]
    end
    
    subgraph "Processing"
        BuildScope["Compile scope<br/>and decisions"]
        BuildStdList["Compile standards<br/>with full content"]
        BuildRefList["Compile reference<br/>analysis"]
        GenFolderName["Generate folder name<br/>timestamp + slug"]
    end
    
    subgraph "Output Files"
        CreateFolder[".agent-os/specs/<br/>YYYY-MM-DD-HHMM-slug/"]
        WritePlan["plan.md"]
        WriteShape["shape.md"]
        WriteStandards["standards.md"]
        WriteRefs["references.md"]
        CopyVisuals["visuals/"]
    end
    
    UserScope --> BuildScope
    ReadProduct --> BuildScope
    UserVisuals --> CopyVisuals
    UserRefs --> ReadCodeRefs
    ReadCodeRefs --> BuildRefList
    
    ReadIndex --> UserStdConfirm
    UserStdConfirm --> ReadStandards
    ReadStandards --> BuildStdList
    
    BuildScope --> GenFolderName
    GenFolderName --> CreateFolder
    
    BuildScope --> WriteShape
    BuildStdList --> WriteStandards
    BuildRefList --> WriteRefs
    CreateFolder --> WritePlan
    CreateFolder --> WriteShape
    CreateFolder --> WriteStandards
    CreateFolder --> WriteRefs
```

**Sources:** [commands/agent-os/shape-spec.md:25-179](), [commands/agent-os/shape-spec.md:182-262]()

---

## Interactive Question Flow

### AskUserQuestion Tool Usage

The command uses the `AskUserQuestion` tool at specific points to gather information interactively:

| Step | Question Purpose | Expected Response Format |
|------|------------------|-------------------------|
| 1 | Feature description | Free text describing what's being built |
| 1 (follow-up) | Clarifying questions | Responses to 1-2 specific questions |
| 2 | Visual references | Image uploads, file paths, or "none" |
| 3 | Code references | File/folder paths or "no existing references" |
| 4 | Product alignment | Confirmation or adjustments to product context |
| 5 | Standards selection | "yes / just 1 and 3 / add: folder/file / none" |
| 7 | Plan structure | "yes / adjust" to confirm Task 1 |
| 9 | Execution approval | "approve / adjust" to begin execution |

**Sources:** [commands/agent-os/shape-spec.md:25-179]()

### Question Examples

**Step 1 Initial Question:**

```
What are we building? Please describe the feature or change.

(Be as specific as you like — I'll ask follow-up questions if needed)
```

**Step 1 Clarifying Questions (examples):**

```
Is this a new feature or a change to existing functionality?
```

```
What's the expected outcome when this is done?
```

```
Are there any constraints or requirements I should know about?
```

**Step 5 Standards Suggestion:**

```
Based on what we're building, these standards may apply:

1. **api/response-format** — API response envelope structure
2. **api/error-handling** — Error codes and exception handling
3. **database/migrations** — Migration patterns

Should I include these in the spec? (yes / just 1 and 3 / add: frontend/forms / none)
```

**Sources:** [commands/agent-os/shape-spec.md:28-43](), [commands/agent-os/shape-spec.md:93-109]()

---

## Task 1 Special Behavior

### Always-First Task Pattern

Task 1 in every plan generated by `/shape-spec` is always "Save spec documentation". This ensures all shaping context is preserved before implementation begins.

**Task 1 Template:**

```markdown
## Task 1: Save Spec Documentation

Create `agent-os/specs/{folder-name}/` with:

- **plan.md** — This full plan
- **shape.md** — Shaping notes (scope, decisions, context)
- **standards.md** — Relevant standards that apply
- **references.md** — Pointers to reference implementations
- **visuals/** — Any mockups or screenshots provided
```

**Execution Behavior:**

When the plan is approved and executed in Plan Mode:

1. Task 1 runs first, creating the spec folder and all documentation files
2. Implementation tasks (Task 2, Task 3, etc.) proceed only after Task 1 completes
3. If execution is interrupted, the spec folder exists as a record of what was planned

**Sources:** [commands/agent-os/shape-spec.md:126-149]()

---

## Usage Guidelines

### When to Use /shape-spec

| Scenario | Use /shape-spec | Rationale |
|----------|----------------|-----------|
| Building significant new feature | ✓ | Benefits from structured planning and standards |
| Making large architectural changes | ✓ | Needs context gathering and decision documentation |
| Quick bug fix or small tweak | ✗ | Overhead not justified |
| Exploratory spike or prototype | △ | Optional; useful if you want to document learnings |
| Adding simple CRUD endpoint | △ | Optional; depends on team practices |

### Best Practices

**Lightweight Shaping:**

- Keep answers concise; the command is designed for quick context gathering
- Skip visuals if not needed; mockups are optional
- Point to reference code broadly (e.g., "src/features/comments/") rather than listing every file
- Don't over-document; capture enough to start, refine during implementation

**Standards Application:**

- Accept suggested standards that clearly apply
- Add missing standards if you know specific patterns will be needed
- Remove suggested standards that don't apply to this specific work
- Standards guide implementation but aren't mandatory rules

**Code Reference**: Best practices guidance is provided in [commands/agent-os/shape-spec.md:263-268]().

**Sources:** [commands/agent-os/shape-spec.md:263-268]()

---

## File System Locations

### Input File Paths

| File/Folder | Purpose | Used in Step |
|-------------|---------|--------------|
| `.agent-os/product/mission.md` | Product problem and solution | 4 |
| `.agent-os/product/roadmap.md` | MVP and future features | 4 |
| `.agent-os/product/tech-stack.md` | Technology constraints | 4 |
| `.agent-os/standards/index.yml` | Standards catalog for matching | 5 |
| `.agent-os/standards/**/*.md` | Standard file content | 5 |

### Output File Paths

| File/Folder | Created By | Contains |
|-------------|-----------|----------|
| `.agent-os/specs/` | Task 1 (if doesn't exist) | All spec folders |
| `.agent-os/specs/YYYY-MM-DD-HHMM-slug/` | Task 1 | Single spec folder |
| `.agent-os/specs/{folder}/plan.md` | Task 1 | Complete plan with tasks |
| `.agent-os/specs/{folder}/shape.md` | Task 1 | Shaping notes and context |
| `.agent-os/specs/{folder}/standards.md` | Task 1 | Full standards content |
| `.agent-os/specs/{folder}/references.md` | Task 1 | Reference implementation notes |
| `.agent-os/specs/{folder}/visuals/` | Task 1 | User-provided images |

**Code Reference**: Spec folder structure is defined in [commands/agent-os/shape-spec.md:182-192]().

**Sources:** [commands/agent-os/shape-spec.md:74-109](), [commands/agent-os/shape-spec.md:182-192]()

---

## Error Handling

### Plan Mode Check Failure

If the command detects it is not running in Plan Mode:

**Error Message:**

```
Shape-spec must be run in plan mode. Please enter plan mode first, then run /shape-spec again.
```

**Resolution:**

1. Enter Plan Mode in Claude Code
2. Re-run `/shape-spec`

**Code Reference**: Plan Mode prerequisite check is defined in [commands/agent-os/shape-spec.md:11-23]().

### Missing Product Context

If `.agent-os/product/` does not exist:

**Behavior:**

- Step 4 is skipped
- No product alignment questions are asked
- `shape.md` notes "Product alignment: N/A"

**Resolution:**

- Run `/plan-product` first to create product documentation (optional)
- Or proceed without product context

### Missing Standards Index

If `.agent-os/standards/index.yml` does not exist or is empty:

**Behavior:**

- Step 5 cannot suggest standards
- Command may fail or skip standards selection

**Resolution:**

- Run `/discover-standards` to create standards
- Or run `/index-standards` if standards exist but aren't indexed

**Sources:** [commands/agent-os/shape-spec.md:74-90](), [commands/agent-os/shape-spec.md:93-109]()

---

## Example Execution Trace

### Complete Flow Example

This example shows a typical execution with all steps:

**Initial Command:**

```
/shape-spec
```

**Step 1 - Scope:**

```
[Command] What are we building? Please describe the feature or change.
[User] Add user comments to blog posts
[Command] Is this a new feature or a change to existing functionality?
[User] New feature
```

**Step 2 - Visuals:**

```
[Command] Do you have any visuals to reference?
[User] No visuals
```

**Step 3 - References:**

```
[Command] Is there similar code in this codebase I should reference?
[User] Look at src/features/reactions/ for similar real-time updates
```

**Step 4 - Product Context:**

```
[Command] I found product context. Should this align with specific goals?
         Key points: MVP focuses on core engagement features
[User] Yes, comments are part of engagement MVP
```

**Step 5 - Standards:**

```
[Command] These standards may apply:
         1. api/response-format — API response envelope
         2. api/websocket — WebSocket connection patterns
         3. database/migrations — Migration naming
[User] Yes, all of them
```

**Step 6-7 - Plan Structure:**

```
[Command] Here's the plan structure. Task 1 saves all our shaping work.
         
         ## Task 1: Save Spec Documentation
         Create agent-os/specs/2026-01-15-1430-user-comments/ with...
         
         Does this look right?
[User] Yes
```

**Step 8-9 - Complete:**

```
[Command] Plan complete. When you approve:
         1. Task 1 will save all spec documentation first
         2. Then implementation tasks will proceed
[User] Approve
```

**Result:**

```
.agent-os/specs/2026-01-15-1430-user-comments/
├── plan.md           (full plan with 5 tasks)
├── shape.md          (scope, decisions, references)
├── standards.md      (3 standards with full content)
└── references.md     (analysis of src/features/reactions/)
```

**Sources:** [commands/agent-os/shape-spec.md:25-179]()

---

# Page: /plan-product

# /plan-product

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The `/plan-product` command establishes foundational product documentation through an interactive conversation. It creates three core files (`mission.md`, `roadmap.md`, `tech-stack.md`) in `.agent-os/product/` that provide product context for spec-driven development workflows.

For information about using this product context during feature development, see [/shape-spec](#6.5). For broader workflow patterns, see [Development Workflow](#5).

**Sources:** [commands/agent-os/plan-product.md:1-10]()

---

## Command Overview

`/plan-product` is a Claude custom command that guides users through defining their product vision, roadmap, and technical stack. Unlike code-generating commands, this command focuses exclusively on creating product documentation that serves as reference material for AI-assisted development.

The command operates through a series of targeted questions, using the `AskUserQuestion` tool to gather information one question at a time. It detects existing product documentation and offers update options rather than blindly overwriting files.

**Sources:** [commands/agent-os/plan-product.md:1-10]()

---

## Command Invocation

```bash
/plan-product
```

No arguments required. The command runs interactively and guides the user through the necessary steps.

**Sources:** [commands/agent-os/plan-product.md:1-10]()

---

## Interactive Workflow

### Workflow Sequence Diagram

```mermaid
graph TD
    Start["User invokes /plan-product"] --> CheckExisting["Check for existing files in .agent-os/product/"]
    
    CheckExisting -->|"Files exist"| AskOverwrite["AskUserQuestion: Replace all, update specific, or cancel?"]
    CheckExisting -->|"No files"| GatherMission["Gather mission info"]
    
    AskOverwrite -->|"Replace all"| GatherMission
    AskOverwrite -->|"Update specific"| SelectFiles["User selects files to update"]
    AskOverwrite -->|"Cancel"| End["Exit"]
    
    SelectFiles --> GatherSelected["Gather info only for selected files"]
    
    GatherMission --> AskProblem["AskUserQuestion: What problem does product solve?"]
    AskProblem --> AskUsers["AskUserQuestion: Who is this for?"]
    AskUsers --> AskUnique["AskUserQuestion: What makes it unique?"]
    
    AskUnique --> GatherRoadmap["Gather roadmap info"]
    GatherRoadmap --> AskMVP["AskUserQuestion: Must-have features for MVP?"]
    AskMVP --> AskFuture["AskUserQuestion: Post-launch features?"]
    
    AskFuture --> CheckTechStandard["Check for agent-os/standards/global/tech-stack.md"]
    
    CheckTechStandard -->|"Standard exists"| AskUseSame["AskUserQuestion: Same as standard or different?"]
    CheckTechStandard -->|"No standard"| AskTechStack["AskUserQuestion: Specify tech stack"]
    
    AskUseSame -->|"Same"| UseStandard["Use standard content for tech-stack.md"]
    AskUseSame -->|"Different"| AskTechStack
    
    UseStandard --> GenerateFiles["Generate markdown files"]
    AskTechStack --> GenerateFiles
    GatherSelected --> GenerateFiles
    
    GenerateFiles --> CreateMission["Create .agent-os/product/mission.md"]
    CreateMission --> CreateRoadmap["Create .agent-os/product/roadmap.md"]
    CreateRoadmap --> CreateTechStack["Create .agent-os/product/tech-stack.md"]
    
    CreateTechStack --> ConfirmComplete["Output: Files created confirmation"]
    ConfirmComplete --> End
```

**Sources:** [commands/agent-os/plan-product.md:13-125]()

### Key Behavioral Characteristics

| Characteristic | Implementation |
|---|---|
| Question Strategy | One question at a time, never batching multiple questions [commands/agent-os/plan-product.md:9]() |
| Existing Files | Detects existing docs and offers replace/update/cancel options [commands/agent-os/plan-product.md:14-38]() |
| Tech Stack Intelligence | Checks for `global/tech-stack.md` standard and offers to reuse it [commands/agent-os/plan-product.md:90-109]() |
| Output Confirmation | Displays created file paths after completion [commands/agent-os/plan-product.md:187-198]() |

**Sources:** [commands/agent-os/plan-product.md:6-10, 14-125]()

---

## File System Architecture

### Directory Structure

```mermaid
graph TB
    subgraph Project[".agent-os/"]
        ProductDir["product/"]
        StandardsDir["standards/"]
    end
    
    subgraph ProductFiles["product/ files"]
        MissionMD["mission.md"]
        RoadmapMD["roadmap.md"]
        TechStackMD["tech-stack.md"]
    end
    
    subgraph StandardsFiles["standards/ files (optional reference)"]
        GlobalTechStack["global/tech-stack.md"]
    end
    
    PlanProductCmd["/plan-product command"] --> ProductDir
    ProductDir --> MissionMD
    ProductDir --> RoadmapMD
    ProductDir --> TechStackMD
    
    GlobalTechStack -.->|"Referenced if exists"| PlanProductCmd
    
    ProductFiles -.->|"Read by"| ShapeSpecCmd["/shape-spec command"]
```

**Sources:** [commands/agent-os/plan-product.md:4, 90-109, 127-198]()

### File Creation Logic

The command creates files in `.agent-os/product/` directory:

1. **Directory Creation**: If `.agent-os/product/` doesn't exist, it's created [commands/agent-os/plan-product.md:125]()
2. **File Generation**: Three markdown files are generated based on gathered information [commands/agent-os/plan-product.md:127-184]()
3. **Standard Reference**: Optionally references `agent-os/standards/global/tech-stack.md` if it exists [commands/agent-os/plan-product.md:90-109]()

**Sources:** [commands/agent-os/plan-product.md:125-184]()

---

## Output File Formats

### mission.md Structure

```markdown
# Product Mission

## Problem

[User's description of the core problem being solved]

## Target Users

[User's description of target audience]

## Solution

[User's description of unique approach/differentiator]
```

The mission file captures three essential elements gathered from Steps 2-3 of the process [commands/agent-os/plan-product.md:42-67, 129-145]().

**Sources:** [commands/agent-os/plan-product.md:129-145]()

### roadmap.md Structure

```markdown
# Product Roadmap

## Phase 1: MVP

[User's list of must-have features for launch]

## Phase 2: Post-Launch

[User's planned future features, or "To be determined"]
```

The roadmap organizes features into MVP and post-launch phases [commands/agent-os/plan-product.md:70-87, 147-159]().

**Sources:** [commands/agent-os/plan-product.md:147-159]()

### tech-stack.md Structure

```markdown
# Tech Stack

## Frontend

[Frontend technologies, or "N/A"]

## Backend

[Backend technologies, or "N/A"]

## Database

[Database choice, or "N/A"]

## Other

[Additional tools, hosting, services - optional section]
```

The tech stack file organizes technologies into logical categories. Each section can be "N/A" if not applicable to the project [commands/agent-os/plan-product.md:161-183]().

**Sources:** [commands/agent-os/plan-product.md:161-183]()

---

## Integration with Other Commands

### Integration Flow Diagram

```mermaid
graph LR
    PlanProduct["/plan-product"] -->|"Creates"| ProductDir[".agent-os/product/"]
    
    ProductDir --> MissionMD["mission.md"]
    ProductDir --> RoadmapMD["roadmap.md"]
    ProductDir --> TechStackMD["tech-stack.md"]
    
    ShapeSpec["/shape-spec"] -->|"Reads"| ProductDir
    ShapeSpec -->|"Step 4: Check Product Context"| SummarizeContext["Summarize relevant points for feature"]
    
    SummarizeContext -->|"Informs"| SpecFolder[".agent-os/specs/YYYY-MM-DD-HHMM-feature/"]
    SpecFolder --> ShapeMD["shape.md - includes product alignment notes"]
    
    GlobalStandard["agent-os/standards/global/tech-stack.md"] -.->|"Optional reference"| PlanProduct
```

**Sources:** [commands/agent-os/plan-product.md:90-109, 200-205](), [commands/agent-os/shape-spec.md:76-90]()

### Usage in /shape-spec

When `/shape-spec` runs, it performs Step 4: Check Product Context [commands/agent-os/shape-spec.md:76-90]():

1. Checks if `.agent-os/product/` exists and contains files
2. Reads `mission.md`, `roadmap.md`, `tech-stack.md`
3. Uses `AskUserQuestion` to confirm product alignment:
   ```
   I found product context in agent-os/product/. Should this feature 
   align with any specific product goals or constraints?
   ```
4. Summarizes relevant points from product docs for the current feature
5. Includes product alignment notes in the generated `shape.md` file

**Sources:** [commands/agent-os/shape-spec.md:76-90, 194-220]()

### Tech Stack Standard Relationship

If `agent-os/standards/global/tech-stack.md` exists, `/plan-product` offers to reuse it [commands/agent-os/plan-product.md:90-109]():

```
I found a tech stack standard in your standards:

[Summarizes key technologies from global/tech-stack.md]

Does this project use the same tech stack, or does it differ?

1. Same as standard (use as-is)
2. Different (I'll specify)
```

This enables consistency across projects that share a common tech stack while allowing project-specific variations.

**Sources:** [commands/agent-os/plan-product.md:90-109]()

---

## Use Cases and Best Practices

### When to Run /plan-product

| Scenario | Timing | Rationale |
|---|---|---|
| New Project | Before first feature spec | Establishes product context for all future development |
| Existing Project (no docs) | Before adopting Agent OS workflow | Creates reference material for AI-assisted development |
| Product Pivot | When mission/roadmap changes | Updates product context to guide new direction |
| Tech Stack Change | When migrating technologies | Keeps tech-stack.md accurate for `/shape-spec` |

**Sources:** [commands/agent-os/plan-product.md:200-205]()

### Lightweight Documentation Philosophy

The command follows Agent OS's principle of gathering "enough to create useful docs without over-documenting" [commands/agent-os/plan-product.md:8]():

- **Brief answers acceptable**: If user provides short responses, that's fine—docs can be expanded later [commands/agent-os/plan-product.md:202]()
- **Placeholders allowed**: If user wants to skip a section, create file with "To be defined" [commands/agent-os/plan-product.md:203]()
- **No forced completeness**: The goal is useful context, not comprehensive documentation

**Sources:** [commands/agent-os/plan-product.md:8, 200-205]()

### Updating Existing Documentation

When product docs already exist, the command provides three options [commands/agent-os/plan-product.md:20-34]():

1. **Replace all**: Starts fresh conversation, overwrites all three files
2. **Update specific**: User selects which files to update (mission, roadmap, or tech-stack)
3. **Cancel**: Exits without changes

This prevents accidental overwrites while enabling targeted updates.

**Sources:** [commands/agent-os/plan-product.md:20-38]()

---

## Implementation Details

### Core Technologies Used

| Technology | Usage | Location |
|---|---|---|
| `AskUserQuestion` tool | Interactive question prompts | All steps in [commands/agent-os/plan-product.md:7, 22-123]() |
| Markdown generation | Creates .md files | [commands/agent-os/plan-product.md:129-183]() |
| File system operations | Directory/file creation | [commands/agent-os/plan-product.md:125]() |

**Sources:** [commands/agent-os/plan-product.md:7, 125-183]()

### Question Sequence

The command asks questions in a specific order:

**Mission Questions** [commands/agent-os/plan-product.md:42-67]():
1. What problem does this product solve?
2. Who is this product for?
3. What makes your solution unique?

**Roadmap Questions** [commands/agent-os/plan-product.md:70-87]():
1. What are must-have features for launch (MVP)?
2. What features are planned after launch?

**Tech Stack Questions** [commands/agent-os/plan-product.md:90-121]():
1. Same as standard or different? (if standard exists)
2. What technologies does this project use? (if no standard or different)

Each question waits for user response before proceeding to the next.

**Sources:** [commands/agent-os/plan-product.md:42-121]()

---

## Command File Reference

The command is defined in:
- **Path**: `commands/agent-os/plan-product.md`
- **Type**: Claude custom command (markdown format)
- **Lines**: 205 total lines

Key sections in the file:
- Lines 1-10: Header and guidelines
- Lines 13-38: Step 1 - Check existing files
- Lines 42-67: Step 2 - Gather mission
- Lines 70-87: Step 3 - Gather roadmap
- Lines 90-121: Step 4 - Establish tech stack
- Lines 125-184: Step 5 - Generate files
- Lines 187-198: Step 6 - Confirm completion
- Lines 200-205: Tips

**Sources:** [commands/agent-os/plan-product.md:1-205]()

---

## Example Execution Flow

### Complete Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant Command as /plan-product
    participant FS as File System
    
    User->>Command: Invoke /plan-product
    Command->>FS: Check .agent-os/product/
    FS-->>Command: No files exist
    
    Command->>User: What problem does product solve?
    User-->>Command: "Email overload management"
    
    Command->>User: Who is this for?
    User-->>Command: "Remote workers drowning in email"
    
    Command->>User: What makes it unique?
    User-->>Command: "AI-powered prioritization + focus time blocking"
    
    Command->>User: Must-have features for MVP?
    User-->>Command: "Smart inbox, priority scoring, focus mode"
    
    Command->>User: Post-launch features?
    User-->>Command: "Team dashboards, integrations"
    
    Command->>FS: Check agent-os/standards/global/tech-stack.md
    FS-->>Command: Not found
    
    Command->>User: Specify tech stack
    User-->>Command: "React + Rails + PostgreSQL + Heroku"
    
    Command->>FS: Create .agent-os/product/mission.md
    Command->>FS: Create .agent-os/product/roadmap.md
    Command->>FS: Create .agent-os/product/tech-stack.md
    
    Command->>User: ✓ Files created confirmation
```

**Sources:** [commands/agent-os/plan-product.md:13-198]()

---

## Relationship to Agent OS v3.0 Architecture

In the v3.0 workflow, `/plan-product` serves as the foundation step that precedes spec-driven development:

```mermaid
graph LR
    PlanProduct["/plan-product<br/>Define product vision"] --> ShapeSpec["/shape-spec<br/>Enhanced by Plan Mode"]
    
    ShapeSpec -->|"Reads product context"| ProductFiles[".agent-os/product/"]
    ShapeSpec -->|"Calls"| InjectStandards["/inject-standards<br/>Context-aware injection"]
    
    InjectStandards -->|"Queries"| IndexYML["standards/index.yml"]
    
    ShapeSpec -->|"Creates"| SpecFiles[".agent-os/specs/<br/>feature specifications"]
```

The product documentation created by `/plan-product` provides strategic context that informs tactical feature decisions during `/shape-spec` execution.

**Sources:** [commands/agent-os/plan-product.md:200-205](), [commands/agent-os/shape-spec.md:76-90]()

---

# Page: Architecture and Implementation

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



This document describes the high-level system architecture of Agent OS. It covers the major architectural decisions, design patterns, and structural organization that define how Agent OS operates as a spec-driven agentic development framework. The focus is on the relationships between installation layers, operational modes, configuration, profiles, templates, and the agent orchestration model.

For details on the specific dual-mode execution model, see [Dual-Mode Architecture](#2.1). For installation procedures, see [Installation and Setup](#3). For the template and profile system, see [Profile and Template System](#2.3). For the agent and role system, see [Agent and Role System](#2.4).

---

## Purpose and Scope

This page explains:

- The overall system structure and installation hierarchy
- The dual-mode operational architecture (multi-agent and single-agent)
- The configuration, profile, and template compilation systems
- The agent orchestration and verification chain
- How these systems are represented in the codebase

It does **not** cover step-by-step installation instructions, detailed workflow usage, or the specifics of individual agent commands.

---

## 1. High-Level System Structure

Agent OS is organized as a layered system with a clear separation between the source repository, base installation, project installations, and integration with AI coding tools. The architecture is designed to support both multi-agent and single-agent operational modes, with a strong emphasis on reproducibility, customization, and tool-agnostic workflows.

### Diagram: "Agent OS System Structure and Installation Hierarchy"

```mermaid
graph TB
    "GitHubRepo"["buildermethods/agent-os (GitHub Repository)"]
    "BaseInstall"["~/.agent-os/ (Base Installation)"]
    "BaseConfig"["~/.agent-os/config.yml"]
    "BaseProfiles"["~/.agent-os/profiles/"]
    "BaseScripts"["~/.agent-os/scripts/"]
    "ProjectInstallA"["ProjectA/.agent-os/"]
    "ProjectInstallB"["ProjectB/.agent-os/"]
    "AICodingToolClaude"["Claude Code"]
    "AICodingToolCursor"["Cursor"]
    "AICodingToolOther"["Other Tools"]

    "GitHubRepo" -->|"base-install.sh"| "BaseInstall"
    "BaseInstall" -->|"project-install.sh"| "ProjectInstallA"
    "BaseInstall" -->|"project-install.sh"| "ProjectInstallB"
    "BaseConfig" -.->|"provides defaults"| "ProjectInstallA"
    "BaseConfig" -.->|"provides defaults"| "ProjectInstallB"
    "BaseProfiles" -.->|"templates copied"| "ProjectInstallA"
    "BaseProfiles" -.->|"templates copied"| "ProjectInstallB"
    "BaseScripts" -->|"project-update.sh"| "ProjectInstallA"
    "BaseScripts" -->|"project-update.sh"| "ProjectInstallB"
    "ProjectInstallA" -->|"integrates with"| "AICodingToolClaude"
    "ProjectInstallA" -->|"integrates with"| "AICodingToolCursor"
    "ProjectInstallB" -->|"integrates with"| "AICodingToolOther"
```

**Sources:**  
- [CHANGELOG.md:101-140]()
- [config.yml:1-45]()

---

## 2. Dual-Mode Operational Architecture

Agent OS supports two primary operational paradigms, determined by configuration: **multi-agent mode** (for tools like Claude Code) and **single-agent mode** (for tools like Cursor or generic LLMs). The system adapts its execution model and agent orchestration based on the selected mode.

### Diagram: "Dual-Mode Execution Model and Configuration Entities"

```mermaid
graph TB
    "ConfigYml"["config.yml"]
    "MultiAgentMain"["main agent (multi-agent)"]
    "SubagentSpecWriter"["spec-writer subagent"]
    "SubagentTaskList"["tasks-list-creator subagent"]
    "SubagentVerifier"["implementation-verifier subagent"]
    "SingleAgentMain"["main agent (single-agent)"]
    "CmdCreateSpec"["create-spec command"]
    "CmdCreateTasks"["create-tasks-list command"]
    "CmdVerifySpec"["verify-spec command"]
    "WorkflowsDir"["workflows/"]
    "StandardsDir"["standards/"]
    "RolesDir"["roles/"]

    "ConfigYml" -->|"multi_agent_mode: true"| "MultiAgentMain"
    "ConfigYml" -->|"single_agent_mode: true"| "SingleAgentMain"
    "MultiAgentMain" -->|"delegates"| "SubagentSpecWriter"
    "MultiAgentMain" -->|"delegates"| "SubagentTaskList"
    "MultiAgentMain" -->|"delegates"| "SubagentVerifier"
    "SingleAgentMain" -->|"executes"| "CmdCreateSpec"
    "CmdCreateSpec" -->|"then"| "CmdCreateTasks"
    "CmdCreateTasks" -->|"then"| "CmdVerifySpec"
    "SubagentSpecWriter" -.->|"uses"| "WorkflowsDir"
    "CmdCreateSpec" -.->|"uses"| "WorkflowsDir"
    "SubagentSpecWriter" -.->|"complies with"| "StandardsDir"
    "CmdCreateSpec" -.->|"complies with"| "StandardsDir"
    "SubagentSpecWriter" -.->|"defined by"| "RolesDir"
```

**Sources:**  
- [config.yml:1-45]()
- [CHANGELOG.md:45-56]()

For a detailed breakdown of the dual-mode system, see [Dual-Mode Architecture](#2.1).

---

## 3. Configuration, Profile, and Template System

Agent OS uses a hierarchical configuration system and a profile-based template compilation pipeline. This enables flexible customization, project-type inheritance, and dynamic agent/command generation.

### Diagram: "Configuration and Profile Inheritance with Code Entities"

```mermaid
graph TB
    "CLIArgs"["Command-Line Arguments"]
    "BaseConfigYml"["~/.agent-os/config.yml"]
    "ProjectConfigYml"[".agent-os/config.yml"]
    "ProfilesDefault"["profiles/default/"]
    "ProfilesCustom"["profiles/custom/"]
    "StandardsDir"["standards/"]
    "RolesDir"["roles/"]
    "WorkflowsDir"["workflows/"]
    "CommandsDir"["commands/"]
    "AgentsDir"["agents/"]
    "TemplateCompiler"["template compilation pipeline"]

    "CLIArgs" -->|"overrides"| "BaseConfigYml"
    "BaseConfigYml" -->|"provides defaults"| "ProjectConfigYml"
    "ProjectConfigYml" -->|"selects profile"| "ProfilesDefault"
    "ProjectConfigYml" -->|"selects profile"| "ProfilesCustom"
    "ProfilesDefault" -->|"contains"| "StandardsDir"
    "ProfilesDefault" -->|"contains"| "RolesDir"
    "ProfilesDefault" -->|"contains"| "WorkflowsDir"
    "ProfilesDefault" -->|"contains"| "CommandsDir"
    "ProfilesDefault" -->|"contains"| "AgentsDir"
    "ProfilesCustom" -->|"inherits_from"| "ProfilesDefault"
    "TemplateCompiler" -->|"compiles"| "AgentsDir"
    "TemplateCompiler" -->|"compiles"| "CommandsDir"
```

**Sources:**  
- [config.yml:1-45]()
- [CHANGELOG.md:141-160]()

For more on the template and profile system, see [Profile and Template System](#2.3).

---

## 4. File System Organization and Artifact Flow

Agent OS installations and project artifacts are organized to maximize reproducibility, version control, and tool integration. The base installation acts as a template source, while each project installation is self-contained.

### Diagram: "File System Structure and Artifact Generation"

```mermaid
graph LR
    "BaseProfiles"["~/.agent-os/profiles/default/"]
    "BaseScripts"["~/.agent-os/scripts/"]
    "BaseConfig"["~/.agent-os/config.yml"]
    "ProjectConfig"[".agent-os/config.yml"]
    "ProjectStandards"[".agent-os/standards/"]
    "ProjectRoles"[".agent-os/roles/"]
    "ProjectCommands"[".agent-os/commands/"]
    "ProjectWorkflows"[".agent-os/workflows/"]
    "ArtifactsProduct"["agent-os/product/"]
    "ArtifactsSpecs"["agent-os/specs/"]
    "ClaudeAgents"[".claude/agents/agent-os/"]
    "ClaudeCommands"[".claude/commands/agent-os/"]

    "BaseProfiles" -->|"templates"| "ProjectStandards"
    "BaseProfiles" -->|"templates"| "ProjectRoles"
    "BaseProfiles" -->|"templates"| "ProjectCommands"
    "BaseProfiles" -->|"templates"| "ProjectWorkflows"
    "BaseConfig" -->|"defaults"| "ProjectConfig"
    "ProjectStandards" -.->|"governs"| "ArtifactsProduct"
    "ProjectStandards" -.->|"governs"| "ArtifactsSpecs"
    "ProjectRoles" -.->|"defines agents for"| "ArtifactsSpecs"
    "ProjectCommands" -->|"compiled to"| "ClaudeCommands"
    "ProjectRoles" -->|"compiled to"| "ClaudeAgents"
```

**Sources:**  
- [CHANGELOG.md:101-140]()
- [config.yml:1-45]()

---

## 5. Agent Orchestration and Verification Chain

Agent OS enforces a role-based agent architecture, where the main agent delegates work to specialist implementers and verifiers. Verification chains are defined in the role configuration, ensuring that all work is reviewed by the appropriate domain expert before final validation.

### Diagram: "Agent Delegation and Verification Chain (Code Entities)"

```mermaid
graph TB
    "User"["User"]
    "MainAgent"["main agent"]
    "BackendDev"["backend-developer (roles/implementers.yml)"]
    "FrontendDev"["frontend-developer (roles/implementers.yml)"]
    "TestEngineer"["test-engineer (roles/implementers.yml)"]
    "DevOpsEngineer"["devops-engineer (roles/implementers.yml)"]
    "BackendVerifier"["backend-verifier (roles/verifiers.yml)"]
    "FrontendVerifier"["frontend-verifier (roles/verifiers.yml)"]
    "TestVerifier"["test-verifier (roles/verifiers.yml)"]
    "ImplVerifier"["implementation-verifier (roles/verifiers.yml)"]
    "TasksMd"["tasks.md"]
    "ImplDocs"["implementation/"]
    "VerifDocs"["verification/"]
    "RoadmapMd"["product/roadmap.md"]

    "User" -->|"issues command"| "MainAgent"
    "MainAgent" -->|"delegates to"| "BackendDev"
    "MainAgent" -->|"delegates to"| "FrontendDev"
    "MainAgent" -->|"delegates to"| "TestEngineer"
    "MainAgent" -->|"delegates to"| "DevOpsEngineer"
    "BackendDev" -->|"verified by"| "BackendVerifier"
    "FrontendDev" -->|"verified by"| "FrontendVerifier"
    "TestEngineer" -->|"verified by"| "TestVerifier"
    "BackendDev" -->|"updates"| "TasksMd"
    "FrontendDev" -->|"updates"| "TasksMd"
    "BackendDev" -->|"creates"| "ImplDocs"
    "BackendVerifier" -->|"creates"| "VerifDocs"
    "BackendVerifier" -->|"reports to"| "ImplVerifier"
    "FrontendVerifier" -->|"reports to"| "ImplVerifier"
    "TestVerifier" -->|"reports to"| "ImplVerifier"
    "ImplVerifier" -->|"validates"| "TasksMd"
    "ImplVerifier" -->|"validates"| "ImplDocs"
    "ImplVerifier" -->|"updates"| "RoadmapMd"
```

**Sources:**  
- [CHANGELOG.md:77-94]()
- [config.yml:1-45]()

For more on the agent and role system, see [Agent and Role System](#2.4).

---

## 6. Template Compilation Pipeline

Agent OS uses a template compilation pipeline to generate agent definitions and commands dynamically. This process injects role data, workflows, and standards into templates, producing the final files used by agents and commands.

### Diagram: "Template Compilation Pipeline (Code Entities)"

```mermaid
graph TB
    "AgentTemplates"["agents/agent-name.md"]
    "CommandTemplates"["commands/command-name.md"]
    "WorkflowTemplates"["workflows/workflow-name.md"]
    "RolesData"["roles/implementers.yml, verifiers.yml"]
    "StandardsData"["standards/*.md"]
    "ParseTemplates"["parse templates"]
    "ReplaceRoles"["replace role data"]
    "ProcessWorkflows"["process workflows"]
    "ProcessStandards"["process standards"]
    "Compile"["generate final file"]
    "CompiledAgents"[".agent-os/agents/"]
    "CompiledCommands"[".agent-os/commands/"]
    "ClaudeAgents"[".claude/agents/agent-os/"]
    "ClaudeCommands"[".claude/commands/agent-os/"]

    "AgentTemplates" --> "ParseTemplates"
    "CommandTemplates" --> "ParseTemplates"
    "RolesData" --> "ReplaceRoles"
    "WorkflowTemplates" --> "ProcessWorkflows"
    "StandardsData" --> "ProcessStandards"
    "ParseTemplates" --> "ReplaceRoles"
    "ReplaceRoles" --> "ProcessWorkflows"
    "ProcessWorkflows" --> "ProcessStandards"
    "ProcessStandards" --> "Compile"
    "Compile" --> "CompiledAgents"
    "Compile" --> "CompiledCommands"
    "Compile" --> "ClaudeAgents"
    "Compile" --> "ClaudeCommands"
```

**Sources:**  
- [CHANGELOG.md:141-160]()

For more on the template system, see [Profile and Template System](#2.3).

---

## 7. Summary Table: Key Architectural Entities

| System Layer         | Code Entity / File Path                | Description                                      |
|----------------------|----------------------------------------|--------------------------------------------------|
| Source Repository    | `buildermethods/agent-os` (GitHub)     | Upstream source of all Agent OS files            |
| Base Installation    | `~/.agent-os/`                         | User's local template and config store           |
| Project Installation | `project/.agent-os/`                   | Self-contained, project-specific Agent OS files  |
| Configuration        | `config.yml`                           | Controls mode, profile, and tool selection       |
| Profiles             | `profiles/`                            | Defines standards, roles, workflows, commands    |
| Template Compiler    | (internal pipeline)                    | Generates agents/commands from templates         |
| Agents & Roles       | `roles/`, `agents/`                    | Implements role-based delegation and verification|
| Workflows            | `workflows/`                           | Reusable logic for agents and commands           |
| Standards            | `standards/`                           | Enforces code quality and best practices         |
| AI Tool Integration  | `.claude/`, `.agent-os/commands/`      | Deploys agents/commands to AI coding tools       |

**Sources:**  
- [config.yml:1-45]()
- [CHANGELOG.md:101-160]()

---

## 8. Architectural Change Log

For a detailed history of architectural changes, see [Version History](#9.1).

**Sources:**  
- [CHANGELOG.md:1-333]()

---

**End of document.**

---

# Page: Two-Tier Installation Model

# Two-Tier Installation Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



## Purpose and Scope

This document describes Agent OS's two-tier installation architecture, which separates the base installation (source of truth) from project-specific installations (self-contained deployments). This model enables centralized standards management while allowing each project to maintain its own independent configuration that can be committed to version control.

For information about profile inheritance and how standards are merged across profiles, see [Profile Inheritance System](#7.2). For details about the installation process itself, see [Base Installation](#3.1) and [Project Installation](#3.2).

## Overview

The two-tier installation model, introduced in Agent OS v1.4.0, consists of two distinct installation layers:

1. **Base Installation**: A centralized template repository located at `~/agent-os/` (or another user-specified location)
2. **Project Installation**: Self-contained copies installed into individual project codebases at `.agent-os/`

### Architecture Diagram

```mermaid
graph TB
    subgraph Base["Base Installation ~/agent-os/"]
        ConfigYML["config.yml<br/>version: 3.0<br/>default_profile: default"]
        ProfilesDir["profiles/"]
        DefaultProfile["profiles/default/standards/"]
        CustomProfile["profiles/rails/standards/"]
        CommandsBase["commands/agent-os/*.md"]
        ScriptsDir["scripts/"]
    end
    
    subgraph Project["Project Installation .agent-os/"]
        ProjStandards["standards/*.md"]
        IndexYML["standards/index.yml"]
        ClaudeCommands[".claude/commands/agent-os/*.md"]
        ProductDocs["product/mission.md, roadmap.md"]
        SpecDocs["specs/feature-name/"]
    end
    
    subgraph Scripts["Installation Scripts"]
        ProjectInstall["project-install.sh"]
        CommonFuncs["common-functions.sh"]
        ChainResolver["get_profile_inheritance_chain()"]
    end
    
    ConfigYML -->|"defines"| DefaultProfile
    ConfigYML -->|"defines"| CustomProfile
    ProjectInstall -->|"reads"| ConfigYML
    ProjectInstall -->|"uses"| CommonFuncs
    CommonFuncs -->|"contains"| ChainResolver
    ChainResolver -->|"resolves chain"| ProfilesDir
    ProjectInstall -->|"copies merged standards"| ProjStandards
    ProjectInstall -->|"copies"| ClaudeCommands
    ProjectInstall -->|"generates"| IndexYML
    CommandsBase -.->|"source for"| ClaudeCommands
    
    Developer["Developer"] -->|"git commit"| ProjStandards
    Developer -->|"git commit"| ProductDocs
    Developer -->|"git commit"| SpecDocs
```

**Sources:** [CHANGELOG.md:247-295](), [scripts/project-install.sh:1-478]()

## Base Installation Architecture

The base installation serves as the source of truth for Agent OS configuration, profiles, and installation scripts. It resides outside of any project codebase and is maintained separately.

### Directory Structure

| Path | Purpose |
|------|---------|
| `config.yml` | Version tracking and profile definitions |
| `profiles/` | Named profile directories containing standards |
| `profiles/*/standards/` | Profile-specific standards files |
| `commands/agent-os/` | Command definitions for Claude Code |
| `scripts/` | Installation and management scripts |

### Key Files

The base installation includes several critical files:

**`config.yml`** - Central configuration file that defines:
- Agent OS version number
- Profile definitions and inheritance relationships
- Default profile selection

**`scripts/project-install.sh`** - Main installation script that:
- Resolves profile inheritance chains
- Merges standards from multiple profiles
- Copies files to project installations

**`scripts/common-functions.sh`** - Shared utility library containing:
- `get_profile_inheritance_chain()` - Profile chain resolution
- `get_yaml_value()` - YAML parsing utilities
- Output formatting functions

### Base Installation Data Flow

```mermaid
graph LR
    ConfigFile["config.yml"]
    GetYAMLValue["get_yaml_value()"]
    GetChain["get_profile_inheritance_chain()"]
    ProfilesDir["profiles/ directory"]
    ValidationLogic["Circular dependency<br/>and existence checks"]
    
    ConfigFile -->|"parsed by"| GetYAMLValue
    GetYAMLValue -->|"returns default_profile"| GetChain
    GetChain -->|"reads profiles section"| ConfigFile
    GetChain -->|"validates existence"| ProfilesDir
    GetChain -->|"checks for cycles"| ValidationLogic
    ValidationLogic -->|"CIRCULAR: path"| Error["Installation error"]
    ValidationLogic -->|"NOTFOUND: profile"| Error
    ValidationLogic -->|"valid chain"| ChainResult["newline-separated<br/>profile list"]
```

**Sources:** [scripts/project-install.sh:112-158](), [CHANGELOG.md:253-275]()

## Project Installation Architecture

The project installation creates a self-contained Agent OS environment within a project's codebase. All files are copied from the base installation, with profiles merged according to inheritance rules.

### Directory Structure

```
project-root/
├── .agent-os/
│   ├── standards/          # Merged standards from profile chain
│   │   ├── *.md           # Root-level standards
│   │   ├── domain/        # Domain-specific standards
│   │   └── index.yml      # Auto-generated catalog
│   ├── product/           # Product documentation
│   │   ├── mission.md
│   │   ├── roadmap.md
│   │   └── tech-stack.md
│   └── specs/             # Feature specifications
└── .claude/
    └── commands/
        └── agent-os/      # Copied command files
            ├── discover-standards.md
            ├── inject-standards.md
            └── ...
```

### Installation Process Flow

```mermaid
flowchart TD
    Start["project-install.sh executed"]
    ParseArgs["parse_arguments()"]
    ValidateBase["validate_base_installation()"]
    ValidateNotIn["validate_not_in_base()"]
    LoadConfig["load_configuration()"]
    
    Start --> ParseArgs
    ParseArgs --> ValidateBase
    ValidateBase --> ValidateNotIn
    ValidateNotIn --> LoadConfig
    
    LoadConfig --> GetDefaultProfile["Get default_profile from config.yml"]
    GetDefaultProfile --> UseProfile{"--profile flag?"}
    UseProfile -->|"Yes"| OverrideProfile["EFFECTIVE_PROFILE = flag value"]
    UseProfile -->|"No"| UseDefault["EFFECTIVE_PROFILE = default_profile"]
    OverrideProfile --> BuildChain
    UseDefault --> BuildChain["get_profile_inheritance_chain()"]
    
    BuildChain --> CheckCircular{"Circular<br/>dependency?"}
    CheckCircular -->|"CIRCULAR:"| ErrorCircular["Exit with error"]
    CheckCircular -->|"NOTFOUND:"| ErrorMissing["Exit with error"]
    CheckCircular -->|"Valid"| StoreChain["INHERITANCE_CHAIN stored"]
    
    StoreChain --> CheckCommandsOnly{"--commands-only?"}
    CheckCommandsOnly -->|"No"| ConfirmOverwrite["confirm_standards_overwrite()"]
    CheckCommandsOnly -->|"Yes"| SkipStandards
    
    ConfirmOverwrite --> CheckExists{"Standards exist?"}
    CheckExists -->|"Yes"| PromptUser["Prompt user for confirmation"]
    CheckExists -->|"No"| InstallAll
    PromptUser -->|"Declined"| Exit["Exit"]
    PromptUser -->|"Confirmed"| InstallAll
    
    InstallAll["create_project_structure()"]
    InstallAll --> InstallStandards["install_standards()"]
    InstallStandards --> CreateIndex["create_index()"]
    CreateIndex --> InstallCommands["install_commands()"]
    InstallCommands --> Complete["Installation complete"]
    
    SkipStandards --> InstallCommandsOnly["install_commands()"]
    InstallCommandsOnly --> Complete
```

**Sources:** [scripts/project-install.sh:417-477]()

## Standards Installation and Merging

The `install_standards()` function implements the core profile merging logic. Standards are copied from the base installation to the project, with later profiles in the inheritance chain overriding earlier ones.

### Merging Algorithm

```mermaid
graph TB
    InheritanceChain["INHERITANCE_CHAIN<br/>newline-separated list"]
    Loop["For each profile in chain<br/>(base first)"]
    FindFiles["find $profile_standards<br/>-name '*.md'"]
    CopyFile["cp $file $dest_file"]
    TrackSource["Update sources_file<br/>relative_path|profile_name"]
    
    InheritanceChain --> Loop
    Loop --> CheckProfileDir{"Profile standards/<br/>exists?"}
    CheckProfileDir -->|"No"| NextProfile["Continue to next"]
    CheckProfileDir -->|"Yes"| FindFiles
    FindFiles --> FileLoop["For each .md file"]
    FileLoop --> ComputePath["relative_path = file - profile_standards/"]
    ComputePath --> EnsureDir["ensure_dir for dest parent"]
    EnsureDir --> CopyFile
    CopyFile --> TrackSource
    TrackSource --> NextFile{"More files?"}
    NextFile -->|"Yes"| FileLoop
    NextFile -->|"No"| NextProfile
    NextProfile --> MoreProfiles{"More profiles?"}
    MoreProfiles -->|"Yes"| Loop
    MoreProfiles -->|"No"| DisplayResults["Display installed files<br/>with source attribution"]
```

### Key Implementation Details

The merging process follows these rules:

1. **Base-first ordering**: Profiles are processed in the order returned by `get_profile_inheritance_chain()`, with the base profile first [scripts/project-install.sh:220-250]()

2. **File-level override**: If multiple profiles contain the same relative path (e.g., `api/rest-conventions.md`), the last profile in the chain wins [scripts/project-install.sh:233-244]()

3. **Source tracking**: A temporary file tracks which profile each file came from, enabling attribution in output [scripts/project-install.sh:217-218](), [scripts/project-install.sh:240-244]()

4. **Backup exclusion**: The `find` command explicitly excludes `.backups/` directories [scripts/project-install.sh:245]()

**Example**: For inheritance chain `[default, rails]`:
- Copy all files from `profiles/default/standards/`
- Copy all files from `profiles/rails/standards/`, overwriting duplicates
- Result: Project has merged standards with Rails-specific overrides

**Sources:** [scripts/project-install.sh:204-276]()

## Index Generation

After standards are installed, the `create_index()` function generates `standards/index.yml`, which catalogs all standards files and preserves existing descriptions.

### Index Generation Flow

```mermaid
flowchart TD
    Start["create_index()"]
    SaveOld["Save existing index.yml content"]
    InitTemp["Create .index_temp.yml"]
    
    Start --> CheckExists{"index.yml<br/>exists?"}
    CheckExists -->|"Yes"| SaveOld
    CheckExists -->|"No"| InitTemp
    SaveOld --> InitTemp
    
    InitTemp --> WriteHeader["Write header to temp file"]
    WriteHeader --> FindRoot["find -maxdepth 1 -name '*.md'"]
    
    FindRoot --> HasRoot{"Root files<br/>found?"}
    HasRoot -->|"Yes"| WriteRootSection["Write 'root:' section"]
    HasRoot -->|"No"| FindFolders
    
    WriteRootSection --> ProcessRoot["For each root file"]
    ProcessRoot --> GetDescRoot["get_existing_description('root', filename)"]
    GetDescRoot --> HasDescRoot{"Description<br/>exists?"}
    HasDescRoot -->|"Yes"| UseOldRoot["Use existing description"]
    HasDescRoot -->|"No"| UseNewRoot["Use 'Needs description'<br/>Increment new_count"]
    UseOldRoot --> WriteEntryRoot
    UseNewRoot --> WriteEntryRoot["Write file entry to temp"]
    WriteEntryRoot --> MoreRoot{"More root<br/>files?"}
    MoreRoot -->|"Yes"| ProcessRoot
    MoreRoot -->|"No"| FindFolders
    
    FindFolders["find -mindepth 1 -maxdepth 1 -type d"]
    FindFolders --> ProcessFolder["For each folder"]
    ProcessFolder --> FindFolderMD["find folder -name '*.md'"]
    FindFolderMD --> HasFiles{"Files<br/>found?"}
    HasFiles -->|"No"| NextFolder
    HasFiles -->|"Yes"| WriteFolderSection["Write 'folder:' section"]
    
    WriteFolderSection --> ProcessFile["For each file in folder"]
    ProcessFile --> GetDesc["get_existing_description(folder, filename)"]
    GetDesc --> HasDesc{"Description<br/>exists?"}
    HasDesc -->|"Yes"| UseOld["Use existing description"]
    HasDesc -->|"No"| UseNew["Use 'Needs description'<br/>Increment new_count"]
    UseOld --> WriteEntry
    UseNew --> WriteEntry["Write file entry to temp"]
    WriteEntry --> MoreFiles{"More files?"}
    MoreFiles -->|"Yes"| ProcessFile
    MoreFiles -->|"No"| NextFolder
    
    NextFolder --> MoreFolders{"More folders?"}
    MoreFolders -->|"Yes"| ProcessFolder
    MoreFolders -->|"No"| MoveTemp["mv .index_temp.yml index.yml"]
    MoveTemp --> DisplayCount["Display entry_count and new_count"]
```

### Description Preservation Logic

The `get_existing_description()` helper function uses `awk` to parse the previous `index.yml` and extract descriptions for specific folder/file combinations [scripts/project-install.sh:301-327](). This ensures that manually-written descriptions (added via `/index-standards`) are preserved across project installations.

**Lookup pattern**:
```
folder:
  filename:
    description: <value>
```

The function returns:
- The existing description if found and not a placeholder
- Empty string (status 1) if not found or is "Needs description - run /index-standards"

**Sources:** [scripts/project-install.sh:278-382]()

## Self-Contained Deployments

A key design goal of the two-tier model is making project installations self-contained and independent of the base installation after initial setup.

### Self-Containment Characteristics

| Aspect | Implementation |
|--------|----------------|
| **No external references** | All standards files are copied, not symlinked |
| **Version control friendly** | All files in `.agent-os/` are committable |
| **Team collaboration** | Team members don't need the base installation |
| **Project customization** | Standards can be modified per-project |
| **Runtime independence** | Commands read from project's `.agent-os/`, not base |

### File Copying vs. Symlinking

The installation deliberately uses `cp` rather than symbolic links [scripts/project-install.sh:238]():

```bash
cp "$file" "$dest_file"
```

**Rationale**:
- Symlinks would create dependencies on the base installation location
- Copying enables project-specific modifications
- Committed files work identically across different development environments
- No risk of broken links if base installation moves or is deleted

**Sources:** [scripts/project-install.sh:233-244](), [CHANGELOG.md:276-287]()

## Version Control Integration

The two-tier model enables effective version control practices for standards and development workflows.

### Committable Files

The following files are designed to be committed to the project repository:

```
.agent-os/
├── standards/              # ✓ Commit
│   ├── *.md               # ✓ Commit
│   └── index.yml          # ✓ Commit
├── product/               # ✓ Commit
│   ├── mission.md
│   ├── roadmap.md
│   └── tech-stack.md
└── specs/                 # ✓ Commit

.claude/
└── commands/
    └── agent-os/          # ✓ Commit
```

### Gitignore Considerations

Files that should **not** be committed:

- Temporary files created during index generation (`.index_temp.yml`) [scripts/project-install.sh:284]()
- Source tracking temporary files (created via `mktemp`) [scripts/project-install.sh:218]()

### Team Workflow Benefits

```mermaid
graph LR
    Dev1["Developer 1"]
    Dev2["Developer 2"]
    Dev3["Developer 3"]
    GitRepo["Git Repository"]
    
    Dev1 -->|"git commit .agent-os/"| GitRepo
    GitRepo -->|"git pull"| Dev2
    GitRepo -->|"git pull"| Dev3
    
    Dev2 -.->|"No base install needed"| Dev2Work["Works with committed<br/>standards immediately"]
    Dev3 -.->|"No base install needed"| Dev3Work["Works with committed<br/>standards immediately"]
```

**Key advantages**:
1. New team members get standards via `git clone` without separate setup
2. Standards changes are tracked in version control history
3. Different branches can have different standards (e.g., experimental patterns)
4. Standards evolve with the codebase they document

**Sources:** [CHANGELOG.md:280-286](), [scripts/project-install.sh:195-202]()

## Commands-Only Mode

The `--commands-only` flag enables updating commands without touching standards, useful when standards have been customized per-project.

### Usage Pattern

```bash
./scripts/project-install.sh --commands-only
```

### Behavior Differences

| Aspect | Normal Mode | Commands-Only Mode |
|--------|-------------|-------------------|
| Standards installation | Copies and merges profiles | Skipped entirely |
| Index generation | Rebuilds `index.yml` | Updates `index.yml` if standards exist |
| Commands installation | Copies `.md` files | Copies `.md` files |
| Confirmation prompt | Shows if standards exist | Never prompts |

### Implementation

The flag is checked at multiple points:

1. **Argument parsing** - Sets `COMMANDS_ONLY="true"` [scripts/project-install.sh:62-64]()
2. **Confirmation bypass** - Returns immediately from `confirm_standards_overwrite()` [scripts/project-install.sh:165-167]()
3. **Installation skip** - Early return from `install_standards()` [scripts/project-install.sh:205-208]()

```bash
if [[ "$COMMANDS_ONLY" == "true" ]]; then
    print_status "Skipping standards (--commands-only)"
    return
fi
```

**Use cases**:
- Updating to new Agent OS command versions
- Synchronizing command definitions across projects
- Preserving project-specific standards customizations

**Sources:** [scripts/project-install.sh:22-24](), [scripts/project-install.sh:165-167](), [scripts/project-install.sh:205-208]()

## Validation and Error Handling

The installation process includes several validation checks to prevent common errors.

### Validation Functions

```mermaid
graph TD
    Start["main()"]
    Parse["parse_arguments()"]
    ValNotIn["validate_not_in_base()"]
    ValBase["validate_base_installation()"]
    LoadConf["load_configuration()"]
    
    Start --> Parse
    Parse --> ValNotIn
    ValNotIn --> CheckPWD{"PROJECT_DIR ==<br/>BASE_DIR?"}
    CheckPWD -->|"Yes"| ErrInBase["Error: Cannot install<br/>in base directory"]
    CheckPWD -->|"No"| ValBase
    
    ValBase --> CheckBaseDir{"BASE_DIR<br/>exists?"}
    CheckBaseDir -->|"No"| ErrNoBase["Error: Base installation<br/>not found"]
    CheckBaseDir -->|"Yes"| CheckConfig{"config.yml<br/>exists?"}
    CheckConfig -->|"No"| ErrNoConfig["Error: config.yml<br/>not found"]
    CheckConfig -->|"Yes"| LoadConf
    
    LoadConf --> GetChain["get_profile_inheritance_chain()"]
    GetChain --> CheckResult{"Result type?"}
    CheckResult -->|"CIRCULAR:"| ErrCircular["Error: Circular dependency<br/>in profile chain"]
    CheckResult -->|"NOTFOUND:"| ErrMissing["Error: Profile not found<br/>in inheritance chain"]
    CheckResult -->|"Valid chain"| Continue["Continue installation"]
```

### Error Messages

The script provides detailed error messages with remediation steps:

**Circular dependency** [scripts/project-install.sh:131-141]():
```
Circular dependency detected in profile inheritance chain:
  rails → advanced-rails → rails

Please fix the inheritance configuration in:
  ~/agent-os/config.yml

The 'profiles' section contains a circular reference that must be resolved.
```

**Missing profile** [scripts/project-install.sh:144-150]():
```
Profile not found: advanced-rails

This profile is referenced in the inheritance chain but doesn't exist.
Check the 'profiles' section in: ~/agent-os/config.yml
```

**Installing in base directory** [scripts/project-install.sh:98-105]():
```
Cannot install Agent OS in the base installation directory

Navigate to your project directory first:
  cd /path/to/your/project
```

**Sources:** [scripts/project-install.sh:85-106](), [scripts/project-install.sh:131-151]()

## Implementation Reference

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `main()` | [scripts/project-install.sh:417-477]() | Entry point, orchestrates installation |
| `parse_arguments()` | [scripts/project-install.sh:55-79]() | Parses command-line flags |
| `validate_base_installation()` | [scripts/project-install.sh:85-95]() | Checks base installation exists |
| `validate_not_in_base()` | [scripts/project-install.sh:97-106]() | Prevents installing in base directory |
| `load_configuration()` | [scripts/project-install.sh:112-158]() | Loads config, resolves profile chain |
| `confirm_standards_overwrite()` | [scripts/project-install.sh:164-189]() | Prompts if standards exist |
| `create_project_structure()` | [scripts/project-install.sh:195-202]() | Creates `.agent-os/` directories |
| `install_standards()` | [scripts/project-install.sh:204-276]() | Copies and merges standards |
| `create_index()` | [scripts/project-install.sh:278-382]() | Generates `index.yml` |
| `install_commands()` | [scripts/project-install.sh:384-411]() | Copies command files |

### Global Variables

| Variable | Set In | Purpose |
|----------|--------|---------|
| `SCRIPT_DIR` | [scripts/project-install.sh:11]() | Directory containing the script |
| `BASE_DIR` | [scripts/project-install.sh:12]() | Parent directory (base installation) |
| `PROJECT_DIR` | [scripts/project-install.sh:13]() | Current working directory (project) |
| `VERBOSE` | [scripts/project-install.sh:22]() | Enable detailed output |
| `PROFILE` | [scripts/project-install.sh:23]() | User-specified profile (from --profile) |
| `COMMANDS_ONLY` | [scripts/project-install.sh:24]() | Skip standards installation flag |
| `EFFECTIVE_PROFILE` | [scripts/project-install.sh:119]() | Resolved profile name to use |
| `INHERITANCE_CHAIN` | [scripts/project-install.sh:154]() | Newline-separated profile list |

**Sources:** [scripts/project-install.sh:10-24](), [scripts/project-install.sh:119](), [scripts/project-install.sh:154]()

## Historical Context

The two-tier model was introduced in Agent OS v1.4.0 as a major architectural change from the previous single-location installation approach.

### Pre-v1.4.0 Architecture

- Single installation location (typically `~/.agent-os/`)
- Projects referenced files via external paths
- Standards and instructions existed only in one location
- Team collaboration required shared base installation

### v1.4.0 Changes

Key improvements introduced [CHANGELOG.md:247-295]():

1. **Base installation** becomes optional but recommended template
2. **Project installations** become self-contained and committable
3. **Profile system** introduced for organizing different standard sets
4. **Inheritance chains** enable profile composition
5. **No external references** eliminates dependency fragility

### Migration Path

Projects on versions prior to v1.4.0 required manual migration to adopt the two-tier model. The process involved:

1. Installing base installation in desired location
2. Running new project installation script for each project
3. Committing the new `.agent-os/` directory structure
4. Removing references to old `~/.agent-os/` location

**Sources:** [CHANGELOG.md:247-336]()

---

# Page: Profile Inheritance System

# Profile Inheritance System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yml](config.yml)
- [scripts/common-functions.sh](scripts/common-functions.sh)

</details>



## Purpose and Scope

This document provides technical details of Agent OS's profile inheritance mechanism, including chain resolution algorithms, standards merging, and error detection. For conceptual understanding of profiles and use cases, see [Profile System and Inheritance](#2.4). For instructions on creating custom profiles, see [Managing Profiles](#3.4).

The profile inheritance system enables profiles to extend other profiles, creating reusable layers of standards that can be composed and overridden. The system enforces acyclic inheritance graphs and deterministic merging order.

---

## Inheritance Configuration Format

Profile inheritance relationships are defined in the `config.yml` file at the base installation root. Profiles can declare a single parent using the `inherits_from` key.

### Configuration Structure

```yaml
version: 3.0
default_profile: default

profiles:
  rails:
    inherits_from: default
  rails-api:
    inherits_from: rails
  custom-frontend:
    inherits_from: default
```

**Sources:** [config.yml:1-10]()

### Configuration Rules

| Rule | Description |
|------|-------------|
| **Single Inheritance** | Each profile may inherit from at most one parent profile |
| **Optional Declaration** | Profiles without `inherits_from` are valid and have no parent |
| **Acyclic Graph Required** | Circular dependencies are detected and rejected |
| **Existence Validation** | All referenced profiles must exist as directories in `profiles/` |

---

## Inheritance Chain Resolution

The `get_profile_inheritance_chain` function builds the complete inheritance path from the base profile to the requested profile.

### Chain Resolution Algorithm

**Title:** Profile Inheritance Chain Resolution Flow

```mermaid
flowchart TD
    Start["get_profile_inheritance_chain(config, profile, profiles_dir)"] --> Init["Initialize:<br/>chain = empty<br/>visited = empty<br/>current = profile"]
    Init --> CheckVisited{"current in visited?"}
    
    CheckVisited -->|Yes| BuildCycle["Build cycle path<br/>for error message"]
    BuildCycle --> ReturnCircular["Return CIRCULAR:path<br/>Exit code 1"]
    
    CheckVisited -->|No| CheckExists{"profiles_dir/current<br/>exists?"}
    CheckExists -->|No| ReturnNotFound["Return NOTFOUND:current<br/>Exit code 1"]
    
    CheckExists -->|Yes| AddToVisited["visited += current"]
    AddToVisited --> PrependChain["Prepend current to chain<br/>(base ends up first)"]
    PrependChain --> GetParent["parent = get_profile_inherits_from(config, current)"]
    GetParent --> CheckParent{"parent exists?"}
    
    CheckParent -->|No| ReturnChain["Return chain<br/>(newline-separated)"]
    CheckParent -->|Yes| SetCurrent["current = parent"]
    SetCurrent --> CheckVisited
```

**Sources:** [scripts/common-functions.sh:117-178]()

### Chain Building Logic

The algorithm walks the inheritance graph backwards (child to parent), accumulating profiles in the `visited` list and prepending them to the `chain` string. This ensures the final chain has the base profile first and the requested profile last.

```
Example: rails-api inherits from rails, rails inherits from default

Iteration 1: current=rails-api, visited=[rails-api], chain=[rails-api]
Iteration 2: current=rails, visited=[rails-api, rails], chain=[rails, rails-api]
Iteration 3: current=default, visited=[rails-api, rails, default], chain=[default, rails, rails-api]
Iteration 4: current=empty, return chain
```

**Sources:** [scripts/common-functions.sh:125-178]()

---

## Error Detection and Validation

The inheritance system performs comprehensive validation during chain resolution to ensure configuration correctness.

### Circular Dependency Detection

**Title:** Circular Dependency Detection Mechanism

```mermaid
flowchart LR
    subgraph "Detection"
        Visited["visited list<br/>(all profiles seen)"]
        Current["current profile"]
        Check["Check if current in visited"]
    end
    
    subgraph "Error Path Construction"
        BuildPath["Trace back from<br/>profile_name to current"]
        FormatError["Format as:<br/>profile → parent → ... → profile"]
    end
    
    subgraph "Output"
        ErrorReturn["Return 'CIRCULAR:path'<br/>with exit code 1"]
    end
    
    Current --> Check
    Visited --> Check
    Check -->|Found| BuildPath
    BuildPath --> FormatError
    FormatError --> ErrorReturn
```

**Sources:** [scripts/common-functions.sh:131-151]()

### Error Types and Messages

| Error Type | Detection Point | Error Format | Example |
|------------|-----------------|--------------|---------|
| **Circular Dependency** | Profile already in `visited` list | `CIRCULAR:profile→parent→...→profile` | `CIRCULAR:a→b→c→a` |
| **Profile Not Found** | Profile directory does not exist | `NOTFOUND:profile_name` | `NOTFOUND:custom-rails` |

The calling script must parse these error prefixes and handle them appropriately:

```bash
chain=$(get_profile_inheritance_chain "$config" "$profile" "$profiles_dir")
if [[ "$chain" == CIRCULAR:* ]]; then
    path="${chain#CIRCULAR:}"
    print_error "Circular dependency detected: $path"
    exit 1
elif [[ "$chain" == NOTFOUND:* ]]; then
    profile="${chain#NOTFOUND:}"
    print_error "Profile not found: $profile"
    exit 1
fi
```

**Sources:** [scripts/common-functions.sh:132-156]()

---

## Standards Merging Process

Once the inheritance chain is resolved, standards files are merged from base to specific, with child profiles overriding parent standards.

### Merging Order and Override Behavior

**Title:** Standards Merging with Profile Inheritance

```mermaid
flowchart LR
    subgraph "Inheritance Chain"
        Base["default/<br/>standards/"]
        Parent["rails/<br/>standards/"]
        Child["rails-api/<br/>standards/"]
    end
    
    subgraph "Merged Output"
        Output[".agent-os/<br/>standards/"]
    end
    
    subgraph "Merge Logic"
        CopyBase["Copy all from default"]
        OverrideParent["Override with rails<br/>(same filenames)"]
        OverrideChild["Override with rails-api<br/>(same filenames)"]
    end
    
    Base --> CopyBase
    CopyBase --> OverrideParent
    Parent --> OverrideParent
    OverrideParent --> OverrideChild
    Child --> OverrideChild
    OverrideChild --> Output
```

**Sources:** [scripts/common-functions.sh:203-226]()

### Copy Standards Function

The `copy_standards` function handles the physical file copying operation:

```bash
copy_standards "$source_dir" "$dest_dir"
```

**Behavior:**
- Recursively finds all `.md` files in `$source_dir`
- Excludes `.backups/` directories
- Preserves subdirectory structure in `$dest_dir`
- Creates destination directories as needed
- Returns count of files copied

When merging multiple profiles, this function is called once per profile in the chain, allowing later calls to overwrite files from earlier calls.

**Sources:** [scripts/common-functions.sh:203-226]()

### Override Resolution Example

Given this inheritance: `rails-api` → `rails` → `default`

| File Path | Profile Ownership | Final Source |
|-----------|------------------|--------------|
| `api/rest-conventions.md` | `rails-api` only | `rails-api/standards/api/rest-conventions.md` |
| `backend/models.md` | All three profiles | `rails-api/standards/backend/models.md` |
| `testing/rspec.md` | `rails` and `default` | `rails/standards/testing/rspec.md` |
| `general/naming.md` | `default` only | `default/standards/general/naming.md` |

The merging process copies files in order: first `default/`, then `rails/` (overriding matching files), then `rails-api/` (overriding again).

---

## Implementation Components

### Key Functions in common-functions.sh

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `get_profile_inherits_from` | Extract `inherits_from` value for a profile | Parent profile name or empty string |
| `get_profile_inheritance_chain` | Build complete chain from base to target | Newline-separated profile list or error |
| `copy_standards` | Copy `.md` files from source to destination | Count of files copied |

**Sources:** [scripts/common-functions.sh:85-226]()

### Integration with Installation Scripts

**Title:** Profile Resolution in Installation Flow

```mermaid
flowchart TD
    Install["project-install.sh"] --> ReadConfig["Read config.yml<br/>get_yaml_value()"]
    ReadConfig --> GetDefault["Extract default_profile"]
    GetDefault --> ResolveChain["get_profile_inheritance_chain()"]
    
    ResolveChain --> CheckError{"Error detected?"}
    CheckError -->|"CIRCULAR:"| ErrorCircular["Print error and exit"]
    CheckError -->|"NOTFOUND:"| ErrorNotFound["Print error and exit"]
    
    CheckError -->|"Valid chain"| IterateProfiles["For each profile in chain<br/>(base to specific)"]
    IterateProfiles --> CopyEach["copy_standards(profile/standards,<br/>.agent-os/standards)"]
    CopyEach --> NextProfile{"More profiles?"}
    NextProfile -->|Yes| IterateProfiles
    NextProfile -->|No| Complete["Installation complete"]
```

**Sources:** [scripts/common-functions.sh:120-178](), [scripts/common-functions.sh:203-226]()

---

## Validation Requirements

The inheritance system enforces these invariants:

### Configuration File Validation

- `config.yml` must exist in base installation root
- `version` field must be present
- Profile names must match directory names in `profiles/`
- `inherits_from` values must reference existing profiles

### Runtime Validation

- Profile inheritance graphs must be acyclic
- All profiles in a chain must have existing directories
- The `standards/` subdirectory is optional but recommended

### Validation Timing

| Stage | Validation | Implementation |
|-------|-----------|----------------|
| **Base Installation** | Config file parsing | `get_yaml_value` |
| **Project Installation** | Chain resolution | `get_profile_inheritance_chain` |
| **Chain Building** | Circular dependency check | Loop detection in visited list |
| **Chain Building** | Directory existence check | Test for `profiles_dir/$profile` |

**Sources:** [scripts/common-functions.sh:66-178]()

---

## Performance Characteristics

### Time Complexity

- **Chain Resolution:** O(d) where d is the depth of inheritance
- **Circular Detection:** O(d²) worst case for cycle path construction
- **Standards Merging:** O(n × f) where n is chain length and f is files per profile

### Typical Performance

| Operation | Typical Time | Profile Count |
|-----------|--------------|---------------|
| Single inheritance (1 parent) | < 10ms | 2 profiles |
| Three-level hierarchy | < 20ms | 3 profiles |
| Complex hierarchy (5 levels) | < 50ms | 5 profiles |

Performance is dominated by file I/O during the standards copying phase, not by chain resolution.

---

## Example Configurations

### Linear Inheritance

```yaml
profiles:
  rails:
    inherits_from: default
  rails-api:
    inherits_from: rails
```

**Chain:** `default → rails → rails-api`

### Multiple Independent Branches

```yaml
profiles:
  rails:
    inherits_from: default
  react:
    inherits_from: default
  fullstack:
    inherits_from: rails  # Could also inherit from react
```

**Chains:**
- `rails`: `default → rails`
- `react`: `default → react`
- `fullstack`: `default → rails → fullstack`

### No Inheritance

```yaml
profiles:
  standalone:
    # No inherits_from key
```

**Chain:** `standalone` (single profile, no parents)

**Sources:** [config.yml:1-10]()

---

## Error Handling and Debugging

### Common Error Scenarios

| Scenario | Detection | Error Message | Resolution |
|----------|-----------|---------------|------------|
| Typo in parent name | Directory existence check | `Profile not found: raails` | Correct spelling in `config.yml` |
| Circular reference | Visited list check | `Circular dependency: a→b→a` | Break cycle in configuration |
| Missing config | File existence check | Config file not found | Run `base-install.sh` |
| Deleted profile directory | Directory existence check | `Profile not found: custom` | Restore directory or remove reference |

### Debugging Chain Resolution

To debug inheritance issues, enable verbose mode in installation scripts:

```bash
VERBOSE=true ./scripts/project-install.sh
```

This outputs chain resolution steps via `print_verbose` calls throughout the merging process.

**Sources:** [scripts/common-functions.sh:54-59](), [scripts/common-functions.sh:189-201]()

---

# Page: Common Functions Library

# Common Functions Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/common-functions.sh](scripts/common-functions.sh)

</details>



The Common Functions Library (`common-functions.sh`) provides shared utilities used by all Agent OS installation and management scripts. This library handles three primary categories of functionality: colored output formatting for terminal display, YAML file parsing for configuration management, and file operations for standards copying. The library enables consistent behavior across the base installation, project installation, and update scripts.

For information about how these functions are used during installation, see [Two-Tier Installation Model](#7.1). For details on how profile inheritance leverages the YAML parsing utilities, see [Profile Inheritance System](#7.2).

---

## Library Structure

The `common-functions.sh` file is organized into three functional sections, each providing a specific category of utilities:

| Section | Purpose | Key Functions |
|---------|---------|---------------|
| Output Functions | Terminal output with ANSI color codes | `print_color`, `print_status`, `print_success`, `print_warning`, `print_error`, `print_verbose` |
| YAML Parsing | Configuration file parsing without external dependencies | `get_yaml_value`, `get_profile_inherits_from`, `get_profile_inheritance_chain` |
| File Operations | Directory and file management utilities | `ensure_dir`, `copy_file`, `copy_standards` |

**Function Call Flow**

```mermaid
graph TD
    InstallScripts["Installation Scripts<br/>(base-install.sh, project-install.sh)"]
    CommonFuncs["common-functions.sh"]
    
    subgraph "Output Layer"
        print_section["print_section()"]
        print_status["print_status()"]
        print_success["print_success()"]
        print_error["print_error()"]
        print_color["print_color()"]
    end
    
    subgraph "Config Layer"
        get_yaml_value["get_yaml_value()"]
        get_profile_inherits_from["get_profile_inherits_from()"]
        get_profile_inheritance_chain["get_profile_inheritance_chain()"]
    end
    
    subgraph "File Layer"
        ensure_dir["ensure_dir()"]
        copy_file["copy_file()"]
        copy_standards["copy_standards()"]
    end
    
    InstallScripts -->|"source"| CommonFuncs
    InstallScripts -->|"visual feedback"| print_section
    InstallScripts -->|"parse config.yml"| get_yaml_value
    InstallScripts -->|"resolve profiles"| get_profile_inheritance_chain
    InstallScripts -->|"copy standards"| copy_standards
    
    print_section --> print_color
    print_status --> print_color
    print_success --> print_color
    print_error --> print_color
    
    get_profile_inheritance_chain --> get_profile_inherits_from
    
    copy_file --> ensure_dir
    copy_standards --> ensure_dir
```

Sources: [scripts/common-functions.sh:1-227]()

---

## Output Functions

The output functions provide consistent, color-coded terminal messages across all Agent OS scripts. Each function uses ANSI escape codes defined at the top of the file to render text in specific colors.

### Color Definitions

The library defines five primary colors using RGB ANSI codes:

| Variable | Color | RGB Value | Usage |
|----------|-------|-----------|-------|
| `RED` | Red | `255,32,86` | Error messages |
| `GREEN` | Green | `0,234,179` | Success messages |
| `YELLOW` | Yellow | `255,185,0` | Warning messages |
| `BLUE` | Blue | `0,208,255` | Status and section headers |
| `PURPLE` | Purple | `142,81,255` | Reserved for future use |
| `NC` | No Color | Reset | Terminates color codes |

Sources: [scripts/common-functions.sh:8-14]()

### Core Output Functions

**print_color(color, message)**

Base function that all other output functions use internally. Wraps text in ANSI color codes.

[scripts/common-functions.sh:21-25]()

**print_section(header_text)**

Displays a section header with blank lines above and below, formatted in blue. Used to visually separate installation phases.

[scripts/common-functions.sh:28-32]()

**print_status(message)**

Displays informational status messages in blue during script execution.

[scripts/common-functions.sh:35-37]()

**print_success(message)**

Displays success messages in green with a checkmark prefix (`✓`).

[scripts/common-functions.sh:40-42]()

**print_warning(message)**

Displays warning messages in yellow with a warning emoji prefix (`⚠️`).

[scripts/common-functions.sh:45-47]()

**print_error(message)**

Displays error messages in red with an X prefix (`✗`).

[scripts/common-functions.sh:50-52]()

**print_verbose(message)**

Conditionally displays debug messages when the `VERBOSE` environment variable is set to `"true"`. Messages are prefixed with `[VERBOSE]` and written to stderr.

[scripts/common-functions.sh:55-59]()

**Output Function Hierarchy**

```mermaid
graph LR
    subgraph "High-Level Functions"
        print_section["print_section()"]
        print_status["print_status()"]
        print_success["print_success()"]
        print_warning["print_warning()"]
        print_error["print_error()"]
        print_verbose["print_verbose()"]
    end
    
    subgraph "Base Function"
        print_color["print_color(color, msg)"]
    end
    
    subgraph "Color Constants"
        BLUE["$BLUE"]
        GREEN["$GREEN"]
        YELLOW["$YELLOW"]
        RED["$RED"]
        NC["$NC"]
    end
    
    print_section --> print_color
    print_status --> print_color
    print_success --> print_color
    print_warning --> print_color
    print_error --> print_color
    
    print_color -->|"uses"| BLUE
    print_color -->|"uses"| GREEN
    print_color -->|"uses"| YELLOW
    print_color -->|"uses"| RED
    print_color -->|"resets with"| NC
    
    print_verbose -->|"conditional output"| VERBOSE["$VERBOSE env var"]
```

Sources: [scripts/common-functions.sh:16-59]()

---

## YAML Parsing Functions

The YAML parsing functions enable configuration file parsing without requiring external tools like `yq` or Python YAML libraries. The implementation uses shell utilities (`grep`, `sed`, `awk`) to extract values from `config.yml`.

### Simple Key-Value Parsing

**get_yaml_value(file, key, default)**

Extracts a single value from a simple `key: value` line in a YAML file. Returns the default value if the file doesn't exist or the key isn't found.

**Parameters:**
- `file`: Path to YAML file
- `key`: YAML key to search for (must be at root level)
- `default`: Fallback value if key not found

**Implementation:**
- Uses `grep` to find lines starting with `key:`
- Uses `sed` to strip the key prefix and trailing whitespace
- Returns the trimmed value or default

[scripts/common-functions.sh:66-83]()

**Example Usage:**
```bash
version=$(get_yaml_value "~/agent-os/config.yml" "version" "3.0")
default_profile=$(get_yaml_value "~/agent-os/config.yml" "default_profile" "default")
```

### Profile Inheritance Parsing

**get_profile_inherits_from(config_file, profile_name)**

Extracts the `inherits_from` value for a specific profile from the `profiles:` section of `config.yml`. Returns an empty string if the profile has no inheritance defined.

**Parameters:**
- `config_file`: Path to `config.yml`
- `profile_name`: Profile to query

**Implementation:**
Uses `awk` to parse the nested YAML structure:
1. Detect the `profiles:` section start
2. Find the specific profile by name (indented 2 spaces)
3. Extract the `inherits_from:` value from that profile's block
4. Exit when value found or another profile starts

[scripts/common-functions.sh:87-115]()

**YAML Structure Expected:**
```yaml
profiles:
  rails:
    inherits_from: default
  nextjs:
    inherits_from: default
```

### Inheritance Chain Resolution

**get_profile_inheritance_chain(config_file, profile_name, profiles_dir)**

Builds the complete inheritance chain from base profile to requested profile by recursively following `inherits_from` links. Returns a newline-separated list of profiles ordered from base to specific.

**Parameters:**
- `config_file`: Path to `config.yml`
- `profile_name`: Target profile
- `profiles_dir`: Path to profiles directory (for existence validation)

**Return Values:**
- Success: Newline-separated profile names (base first)
- Error: `CIRCULAR:cycle_path` if circular dependency detected
- Error: `NOTFOUND:profile_name` if profile directory doesn't exist

**Algorithm:**
1. Initialize `current` to requested profile
2. While `current` is not empty:
   - Check if `current` is in `visited` list (circular dependency detection)
   - Verify profile directory exists
   - Add `current` to front of chain (prepend)
   - Get parent using `get_profile_inherits_from()`
   - Set `current` to parent
3. Return assembled chain

[scripts/common-functions.sh:120-178]()

**Inheritance Chain Resolution Flow**

```mermaid
graph TD
    Start["get_profile_inheritance_chain()<br/>(config.yml, 'rails', profiles/)"]
    Init["current = 'rails'<br/>chain = ''<br/>visited = ''"]
    
    LoopCheck{"current != ''"}
    CircularCheck{"current in visited?"}
    CircularError["return 'CIRCULAR:rails → default → rails'"]
    
    ExistsCheck{"profiles/current exists?"}
    NotFoundError["return 'NOTFOUND:current'"]
    
    AddVisited["visited += current"]
    PrependChain["chain = current + '\\n' + chain"]
    GetParent["current = get_profile_inherits_from(config.yml, current)"]
    
    ReturnChain["return chain<br/>(newline-separated)"]
    
    Start --> Init
    Init --> LoopCheck
    
    LoopCheck -->|"yes"| CircularCheck
    LoopCheck -->|"no"| ReturnChain
    
    CircularCheck -->|"yes"| CircularError
    CircularCheck -->|"no"| ExistsCheck
    
    ExistsCheck -->|"no"| NotFoundError
    ExistsCheck -->|"yes"| AddVisited
    
    AddVisited --> PrependChain
    PrependChain --> GetParent
    GetParent --> LoopCheck
```

Sources: [scripts/common-functions.sh:87-178]()

**Example Chain Resolution:**

For profile `rails` with `inherits_from: default`:

| Step | Current | Chain (front to back) | Visited |
|------|---------|----------------------|---------|
| 1 | `rails` | `rails` | `rails` |
| 2 | `default` | `default, rails` | `default, rails` |
| 3 | `` (empty) | `default, rails` | `default, rails` |

Result: `"default\nrails"`

---

## File Operations

The file operations section provides utilities for creating directories and copying files, with special handling for standards directory structures.

### Directory Management

**ensure_dir(dir)**

Creates a directory and all parent directories if they don't exist. Equivalent to `mkdir -p` but with verbose logging when `VERBOSE=true`.

**Parameters:**
- `dir`: Path to directory to create

[scripts/common-functions.sh:185-191]()

### Single File Copying

**copy_file(source, dest)**

Copies a single file, ensuring the destination directory exists first. Logs the operation in verbose mode.

**Parameters:**
- `source`: Source file path
- `dest`: Destination file path

**Implementation:**
1. Call `ensure_dir()` on `dirname "$dest"`
2. Execute `cp "$source" "$dest"`
3. Log via `print_verbose()`

[scripts/common-functions.sh:194-201]()

### Standards Directory Copying

**copy_standards(source_dir, dest_dir)**

Recursively copies all `.md` files from source to destination, excluding `.backups/` directories. Returns the count of files copied.

**Parameters:**
- `source_dir`: Source standards directory
- `dest_dir`: Destination standards directory

**Return Value:**
- Integer count of files copied

**Implementation:**
1. Verify source directory exists (return 0 if not)
2. Create destination directory
3. Use `find` to locate all `.md` files, excluding `.backups/` paths:
   - `-name "*.md"`: Match markdown files
   - `-type f`: Only regular files
   - `! -path "*/.backups/*"`: Exclude backups
   - `-print0`: Null-terminated for safe filename handling
4. For each file:
   - Calculate relative path from source
   - Create destination subdirectories
   - Copy file
   - Increment counter
5. Return count

[scripts/common-functions.sh:204-226]()

**Standards Copying Flow**

```mermaid
graph TD
    CopyStart["copy_standards(source_dir, dest_dir)"]
    CheckSource{"source_dir exists?"}
    ReturnZero["return 0"]
    
    EnsureDest["ensure_dir(dest_dir)"]
    FindFiles["find source_dir -name '*.md' -type f<br/>! -path '*/.backups/*' -print0"]
    
    LoopStart{"more files?"}
    CalcRelative["relative_path = file - source_dir"]
    CalcDest["dest_file = dest_dir + relative_path"]
    EnsureSubdir["ensure_dir(dirname(dest_file))"]
    CopyFile["cp file dest_file"]
    Increment["count++"]
    
    ReturnCount["return count"]
    
    CopyStart --> CheckSource
    CheckSource -->|"no"| ReturnZero
    CheckSource -->|"yes"| EnsureDest
    
    EnsureDest --> FindFiles
    FindFiles --> LoopStart
    
    LoopStart -->|"yes"| CalcRelative
    LoopStart -->|"no"| ReturnCount
    
    CalcRelative --> CalcDest
    CalcDest --> EnsureSubdir
    EnsureSubdir --> CopyFile
    CopyFile --> Increment
    Increment --> LoopStart
```

Sources: [scripts/common-functions.sh:204-226]()

**Example Directory Structure Handling:**

Source:
```
profiles/rails/standards/
├── api/
│   └── rest-conventions.md
├── backend/
│   └── active-record-patterns.md
└── .backups/
    └── old-standard.md  (excluded)
```

After `copy_standards()`:
```
.agent-os/standards/
├── api/
│   └── rest-conventions.md
└── backend/
    └── active-record-patterns.md
```

---

## Integration with Installation Scripts

The common functions library is sourced by multiple Agent OS scripts to provide consistent functionality:

**Script Integration Map**

```mermaid
graph TD
    CommonFuncs["scripts/common-functions.sh"]
    
    subgraph "Installation Scripts"
        BaseInstall["scripts/base-install.sh"]
        ProjectInstall["scripts/project-install.sh"]
        ProjectUpdate["scripts/project-update.sh"]
    end
    
    subgraph "Profile Scripts"
        CreateProfile["scripts/create-profile.sh"]
    end
    
    subgraph "Functions Used"
        Output["Output Functions<br/>print_section, print_success, etc."]
        YAML["YAML Parsing<br/>get_yaml_value, get_profile_inheritance_chain"]
        Files["File Operations<br/>ensure_dir, copy_standards"]
    end
    
    BaseInstall -->|"source"| CommonFuncs
    ProjectInstall -->|"source"| CommonFuncs
    ProjectUpdate -->|"source"| CommonFuncs
    CreateProfile -->|"source"| CommonFuncs
    
    CommonFuncs --> Output
    CommonFuncs --> YAML
    CommonFuncs --> Files
    
    BaseInstall -->|"uses"| Output
    ProjectInstall -->|"uses all"| Output
    ProjectInstall -->|"uses all"| YAML
    ProjectInstall -->|"uses all"| Files
    ProjectUpdate -->|"uses"| Output
    ProjectUpdate -->|"uses"| Files
    CreateProfile -->|"uses"| Output
    CreateProfile -->|"uses"| Files
```

Sources: [scripts/common-functions.sh:1-227]()

### Typical Usage Pattern

Installation scripts follow this pattern:

1. **Source the library:**
   ```bash
   SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
   source "$SCRIPT_DIR/common-functions.sh"
   ```

2. **Use output functions for user feedback:**
   ```bash
   print_section "Installing Agent OS"
   print_status "Reading configuration..."
   print_success "Installation complete"
   ```

3. **Parse configuration:**
   ```bash
   VERSION=$(get_yaml_value "$CONFIG_FILE" "version" "3.0")
   PROFILE=$(get_yaml_value "$CONFIG_FILE" "default_profile" "default")
   CHAIN=$(get_profile_inheritance_chain "$CONFIG_FILE" "$PROFILE" "$PROFILES_DIR")
   ```

4. **Copy files with proper error handling:**
   ```bash
   count=$(copy_standards "$SOURCE_STANDARDS" "$DEST_STANDARDS")
   print_success "Copied $count standards files"
   ```

---

## Error Handling and Edge Cases

The common functions library handles several edge cases to ensure robust operation:

### YAML Parsing Edge Cases

| Scenario | Behavior |
|----------|----------|
| File doesn't exist | Returns default value |
| Key not found | Returns default value |
| Profile has no `inherits_from` | Returns empty string |
| Circular inheritance detected | Returns `"CIRCULAR:cycle_path"` with error code 1 |
| Profile directory doesn't exist | Returns `"NOTFOUND:profile"` with error code 1 |

### File Operations Edge Cases

| Scenario | Behavior |
|----------|----------|
| Source directory doesn't exist | Returns 0 (no files copied) |
| Destination directory doesn't exist | Created automatically via `ensure_dir()` |
| File already exists at destination | Silently overwritten by `cp` |
| `.backups/` directory in source | Excluded from copy operation |
| Non-`.md` files in standards | Ignored (not copied) |

Sources: [scripts/common-functions.sh:66-226]()

---

## Verbose Mode

All functions in the library respect the `VERBOSE` environment variable. When set to `"true"`, the library emits detailed debug information to stderr.

**Functions with Verbose Output:**
- `ensure_dir()`: Reports directory creation
- `copy_file()`: Reports each file copied
- `print_verbose()`: Displays custom debug messages

**Enabling Verbose Mode:**
```bash
export VERBOSE=true
./scripts/project-install.sh
```

**Example Verbose Output:**
```
[VERBOSE] Created directory: .agent-os/standards/api
[VERBOSE] Copied: profiles/default/standards/api/rest.md -> .agent-os/standards/api/rest.md
[VERBOSE] Created directory: .agent-os/standards/backend
[VERBOSE] Copied: profiles/rails/standards/backend/active-record.md -> .agent-os/standards/backend/active-record.md
```

Sources: [scripts/common-functions.sh:55-59](), [scripts/common-functions.sh:189-190](), [scripts/common-functions.sh:200]()

---

## Function Reference Summary

### Output Functions

| Function | Parameters | Purpose |
|----------|-----------|---------|
| `print_color` | `color`, `message` | Base color printing function |
| `print_section` | `header_text` | Display section header in blue |
| `print_status` | `message` | Display status message in blue |
| `print_success` | `message` | Display success message in green with ✓ |
| `print_warning` | `message` | Display warning message in yellow with ⚠️ |
| `print_error` | `message` | Display error message in red with ✗ |
| `print_verbose` | `message` | Display debug message if `VERBOSE=true` |

### YAML Functions

| Function | Parameters | Return Value | Purpose |
|----------|-----------|--------------|---------|
| `get_yaml_value` | `file`, `key`, `default` | String value or default | Extract simple key-value from YAML |
| `get_profile_inherits_from` | `config_file`, `profile_name` | Parent profile name or empty | Get parent profile for inheritance |
| `get_profile_inheritance_chain` | `config_file`, `profile_name`, `profiles_dir` | Newline-separated profile list or error | Build full inheritance chain |

### File Functions

| Function | Parameters | Return Value | Purpose |
|----------|-----------|--------------|---------|
| `ensure_dir` | `dir` | None | Create directory and parents if needed |
| `copy_file` | `source`, `dest` | None | Copy single file with directory creation |
| `copy_standards` | `source_dir`, `dest_dir` | Integer count | Copy all .md files, excluding .backups/ |

Sources: [scripts/common-functions.sh:1-227]()

---

# Page: Directory Structure

# Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



This document provides a complete reference for Agent OS directory structures in both base installations and project installations. It details the purpose of each directory, file organization conventions, and how the two-tier installation model maps between base and project layouts.

For information about how directories are created and populated during installation, see [Installation and Setup](#3). For details on profile inheritance and how standards are merged across directories, see [Profile Inheritance System](#7.2).

---

## Directory Structure Overview

Agent OS uses a two-tier directory model: a **base installation** that serves as a template and source of truth, and **project installations** that create self-contained, committable directory structures in individual codebases.

### Base vs Project Directory Mapping

```mermaid
graph LR
    subgraph Base["Base Installation ~/agent-os/"]
        BC["config.yml"]
        BP["profiles/"]
        BPD["profiles/default/standards/"]
        BPR["profiles/rails/standards/"]
        BCM["commands/agent-os/"]
        BS["scripts/"]
    end
    
    subgraph Project["Project Installation"]
        PS["agent-os/standards/"]
        PI["agent-os/standards/index.yml"]
        PP["agent-os/product/"]
        PSP["agent-os/specs/"]
        CC[".claude/commands/agent-os/"]
    end
    
    BC -->|"read by<br/>project-install.sh"| PS
    BP -->|"merged via<br/>inheritance chain"| PS
    BPD -->|"base layer"| PS
    BPR -->|"override layer"| PS
    BCM -->|"copied verbatim"| CC
    
    PS -->|"cataloged by<br/>create_index()"| PI
```

**Purpose:** Base installation stores reusable profiles and commands. Project installation creates a self-contained snapshot that can be committed to version control and modified independently.

**Sources:** [scripts/project-install.sh:1-477](), [scripts/common-functions.sh]()

---

## Base Installation Directory Structure

The base installation resides at `~/agent-os/` (or the location where `base-install.sh` was executed). This structure is created by [scripts/base-install.sh]().

### Complete Base Directory Tree

```
~/agent-os/
├── config.yml                          # Version and profile configuration
├── profiles/                           # Profile-based standards library
│   ├── default/                        # Base profile (always present)
│   │   └── standards/                  # Default standards
│   │       ├── api/
│   │       ├── database/
│   │       ├── global/
│   │       └── *.md                    # Root-level standards
│   ├── rails/                          # Example custom profile
│   │   └── standards/
│   │       ├── api/                    # Rails-specific API standards
│   │       └── backend/                # Rails-specific backend standards
│   └── [custom-profile]/               # Additional custom profiles
│       └── standards/
├── commands/                           # Command definitions
│   └── agent-os/                       # Namespaced commands
│       ├── discover-standards.md
│       ├── inject-standards.md
│       ├── index-standards.md
│       ├── shape-spec.md
│       └── plan-product.md
└── scripts/                            # Installation and management scripts
    ├── base-install.sh
    ├── project-install.sh
    ├── project-update.sh
    ├── create-profile.sh
    └── common-functions.sh
```

### Base Directory Descriptions

| Path | Purpose | Modified By |
|------|---------|-------------|
| `config.yml` | Defines Agent OS version, default profile, and profile inheritance relationships | Manual editing or `create-profile.sh` |
| `profiles/` | Contains all profile definitions with their standards libraries | `create-profile.sh` adds new profiles |
| `profiles/{name}/standards/` | Standards specific to a profile, organized by domain folders | Manual editing or syncing from projects |
| `commands/agent-os/` | Command markdown files that define AI tool behaviors | Manual editing or updates from Agent OS releases |
| `scripts/` | Shell scripts for installation, updates, and profile management | Agent OS releases |

**Sources:** [scripts/project-install.sh:11-13]()

---

## Project Installation Directory Structure

Project installations are created by running [scripts/project-install.sh]() from within a project directory. The installation creates two main directory trees: `agent-os/` for standards and documentation, and `.claude/commands/` for AI tool integration.

### Complete Project Directory Tree

```
project-root/
├── agent-os/                           # Standards and documentation (committable)
│   ├── standards/                      # Merged standards from profile chain
│   │   ├── index.yml                   # Standards catalog for inject-standards
│   │   ├── api/
│   │   │   ├── response-format.md
│   │   │   ├── error-handling.md
│   │   │   └── authentication.md
│   │   ├── database/
│   │   │   ├── migrations.md
│   │   │   └── queries.md
│   │   ├── backend/
│   │   ├── frontend/
│   │   ├── global/
│   │   │   ├── naming.md
│   │   │   └── tech-stack.md
│   │   └── coding-style.md             # Root-level standards (no subfolder)
│   ├── product/                        # Product documentation (optional)
│   │   ├── mission.md
│   │   ├── roadmap.md
│   │   └── tech-stack.md
│   └── specs/                          # Feature specifications (optional)
│       └── YYYY-MM-DD-HHMM-feature-slug/
│           ├── plan.md
│           ├── shape.md
│           ├── standards.md
│           ├── references.md
│           └── visuals/
└── .claude/                            # Claude-specific integration
    └── commands/
        └── agent-os/                   # Agent OS command files
            ├── discover-standards.md
            ├── inject-standards.md
            ├── index-standards.md
            ├── shape-spec.md
            └── plan-product.md
```

### Project Directory Creation Flow

```mermaid
graph TD
    Start["project-install.sh invoked"]
    
    Start --> CreateBase["create_project_structure()<br/>ensures agent-os/<br/>ensures agent-os/standards/"]
    
    CreateBase --> InstallStd["install_standards()<br/>processes INHERITANCE_CHAIN"]
    
    InstallStd --> Profile1["Copy from<br/>profiles/default/standards/<br/>to agent-os/standards/"]
    
    Profile1 --> Profile2["Copy from<br/>profiles/rails/standards/<br/>overwriting duplicates"]
    
    Profile2 --> CreateIdx["create_index()<br/>scans agent-os/standards/<br/>generates index.yml"]
    
    CreateIdx --> InstallCmd["install_commands()<br/>copies commands/agent-os/<br/>to .claude/commands/agent-os/"]
    
    style CreateBase fill:#e8f4f8
    style InstallStd fill:#e8f4f8
    style CreateIdx fill:#e8f4f8
    style InstallCmd fill:#e8f4f8
```

**Sources:** [scripts/project-install.sh:195-202](), [scripts/project-install.sh:204-276](), [scripts/project-install.sh:278-382](), [scripts/project-install.sh:384-411]()

---

## Standards Directory Organization

The `agent-os/standards/` directory uses a domain-based folder structure. Files can exist either at the root level or within domain-specific subfolders.

### Directory Organization Pattern

```mermaid
graph TD
    Root["agent-os/standards/"]
    
    Root --> RootFiles["Root-level .md files<br/>indexed as 'root' folder"]
    Root --> Subfolders["Domain subfolders"]
    
    Subfolders --> API["api/<br/>API-related standards"]
    Subfolders --> DB["database/<br/>Database standards"]
    Subfolders --> BE["backend/<br/>Backend standards"]
    Subfolders --> FE["frontend/<br/>Frontend standards"]
    Subfolders --> Global["global/<br/>Cross-cutting standards"]
    Subfolders --> Custom["[custom]/<br/>Project-specific domains"]
    
    API --> APIFiles["response-format.md<br/>error-handling.md<br/>authentication.md"]
    DB --> DBFiles["migrations.md<br/>queries.md"]
    Global --> GlobalFiles["naming.md<br/>tech-stack.md"]
    
    style RootFiles fill:#fff9e6
    style API fill:#e8f4f8
    style DB fill:#e8f4f8
    style BE fill:#e8f4f8
    style FE fill:#e8f4f8
    style Global fill:#e8f4f8
```

**Sources:** [commands/agent-os/discover-standards.md:92-94](), [commands/agent-os/index-standards.md:11-24]()

### Standard Folder Conventions

| Folder Name | Purpose | Typical Standards |
|-------------|---------|-------------------|
| `root` (no subfolder) | General standards not specific to a domain | `coding-style.md`, `naming.md` |
| `api/` | API design, request/response formats, endpoints | `response-format.md`, `error-handling.md`, `authentication.md` |
| `database/` | Database schemas, queries, migrations | `migrations.md`, `queries.md`, `models.md` |
| `backend/` | Backend-specific patterns (e.g., Rails, Node) | `controllers.md`, `services.md`, `background-jobs.md` |
| `frontend/` | Frontend patterns and component standards | `components.md`, `state-management.md`, `forms.md` |
| `global/` | Cross-cutting concerns that span multiple domains | `naming.md`, `tech-stack.md`, `error-logging.md` |
| `testing/` | Testing patterns and conventions | `unit-tests.md`, `integration-tests.md` |
| `css/` | Styling and CSS patterns | `styling.md`, `responsive-design.md` |

**Note:** The `root` folder is a reserved keyword in `index.yml` that refers to `.md` files located directly in `agent-os/standards/` without a subfolder. This is handled specially by [scripts/project-install.sh:330-345]().

**Sources:** [scripts/project-install.sh:330-368](), [commands/agent-os/index-standards.md:11-24]()

---

## Index File Structure

The `agent-os/standards/index.yml` file is automatically generated by [scripts/project-install.sh:278-382]() and updated by the `/index-standards` command.

### Index.yml Format

```yaml
# Agent OS Standards Index

root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  authentication:
    description: API authentication patterns, token handling
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
  queries:
    description: Query optimization patterns, N+1 prevention

global:
  naming:
    description: File naming, variable naming, class naming conventions
  tech-stack:
    description: Technologies used in this project
```

### Index Generation Logic

```mermaid
graph TD
    Start["create_index() or<br/>/index-standards"]
    
    Start --> ScanRoot["find $standards_dir<br/>-maxdepth 1 -name '*.md'"]
    
    ScanRoot --> AddRoot["Add to index under 'root:'<br/>with preserved or new descriptions"]
    
    AddRoot --> ScanFolders["find $standards_dir<br/>-mindepth 1 -maxdepth 1 -type d"]
    
    ScanFolders --> LoopFolders["For each folder:<br/>find *.md files"]
    
    LoopFolders --> AddFolder["Add to index under<br/>'folder_name:'"]
    
    AddFolder --> CheckOld["get_existing_description()<br/>preserves old descriptions"]
    
    CheckOld --> Write["Write sorted index.yml<br/>folders alphabetized<br/>files alphabetized"]
    
    style ScanRoot fill:#e8f4f8
    style AddRoot fill:#e8f4f8
    style ScanFolders fill:#e8f4f8
    style CheckOld fill:#fff9e6
    style Write fill:#d4edda
```

**Key Function:** The `get_existing_description()` function [scripts/project-install.sh:301-327]() uses `awk` to extract existing descriptions from the old index, preserving human-written descriptions across index rebuilds.

**Sources:** [scripts/project-install.sh:278-382](), [commands/agent-os/index-standards.md:68-99]()

---

## Product Directory Structure

The `agent-os/product/` directory is created by the `/plan-product` command and contains foundational product documentation.

### Product File Purposes

| File | Purpose | Created By | Read By |
|------|---------|------------|---------|
| `mission.md` | Problem statement, target users, unique solution | `/plan-product` | `/shape-spec` |
| `roadmap.md` | MVP features and post-launch plans | `/plan-product` | `/shape-spec` |
| `tech-stack.md` | Technologies used in the project | `/plan-product` | `/shape-spec` |

**Workflow:** The `/shape-spec` command checks for the existence of `agent-os/product/` [commands/agent-os/shape-spec.md:76-90]() and incorporates product context into feature planning when available.

**Sources:** [commands/agent-os/plan-product.md:4](), [commands/agent-os/shape-spec.md:76-90]()

---

## Specs Directory Structure

The `agent-os/specs/` directory stores timestamped feature specifications created by the `/shape-spec` command. Each specification is a self-contained folder with all relevant context.

### Spec Folder Naming Convention

```
agent-os/specs/YYYY-MM-DD-HHMM-{feature-slug}/
```

**Format Components:**
- `YYYY-MM-DD`: Date (e.g., `2026-01-15`)
- `HHMM`: 24-hour time (e.g., `1430` for 2:30 PM)
- `{feature-slug}`: Lowercase, hyphen-separated, max 40 characters (e.g., `user-comment-system`)

**Example:** `2026-01-15-1430-user-comment-system/`

### Spec Folder Contents

```
agent-os/specs/YYYY-MM-DD-HHMM-feature-slug/
├── plan.md              # Full plan with tasks from Plan Mode
├── shape.md             # Shaping notes: scope, decisions, context
├── standards.md         # Full content of relevant standards
├── references.md        # Pointers to similar code in the codebase
└── visuals/             # Mockups, screenshots, wireframes (optional)
    ├── mockup-1.png
    └── flow-diagram.png
```

**File Purposes:**

| File | Content | Generated By |
|------|---------|--------------|
| `plan.md` | Complete plan including Task 1 (save spec) and implementation tasks | Plan Mode with `/shape-spec` |
| `shape.md` | Scope, decisions, context captured during shaping conversation | `/shape-spec` Step 7-8 |
| `standards.md` | Full text of standards files that apply to this feature | `/shape-spec` Step 5 + `/inject-standards` |
| `references.md` | File paths and descriptions of similar implementations studied | `/shape-spec` Step 3 |
| `visuals/` | Images, diagrams, mockups provided during shaping | User-supplied during `/shape-spec` Step 2 |

**Sources:** [commands/agent-os/shape-spec.md:111-124](), [commands/agent-os/shape-spec.md:182-261]()

---

## Commands Directory Structure

Commands are stored in `.claude/commands/agent-os/` and define behaviors for AI tools. These files are copied from the base installation's `commands/agent-os/` directory.

### Command File Mapping

```mermaid
graph LR
    Base["~/agent-os/commands/agent-os/"]
    Project[".claude/commands/agent-os/"]
    
    Base --> D["discover-standards.md"]
    Base --> I["inject-standards.md"]
    Base --> Idx["index-standards.md"]
    Base --> S["shape-spec.md"]
    Base --> P["plan-product.md"]
    
    D --> D2["discover-standards.md"]
    I --> I2["inject-standards.md"]
    Idx --> Idx2["index-standards.md"]
    S --> S2["shape-spec.md"]
    P --> P2["plan-product.md"]
    
    D2 --> Project
    I2 --> Project
    Idx2 --> Project
    S2 --> Project
    P2 --> Project
    
    Note["install_commands()<br/>cp $commands_source/*.md<br/>$commands_dest/"] -.-> Project
```

**Installation Code:** Commands are copied verbatim by [scripts/project-install.sh:384-411]():

```bash
local commands_source="$BASE_DIR/commands/agent-os"
local commands_dest="$PROJECT_DIR/.claude/commands/agent-os"
# ...
for file in "$commands_source"/*.md; do
    if [[ -f "$file" ]]; then
        cp "$file" "$commands_dest/"
        ((count++))
    fi
done
```

**Sources:** [scripts/project-install.sh:384-411]()

---

## Directory Creation and Validation

Agent OS uses the `ensure_dir()` function from [scripts/common-functions.sh]() to safely create directories. This function is called throughout the installation process.

### Directory Creation Sequence

```mermaid
sequenceDiagram
    participant PI as project-install.sh
    participant CPS as create_project_structure()
    participant IS as install_standards()
    participant CI as create_index()
    participant IC as install_commands()
    
    PI->>CPS: Create base directories
    CPS->>CPS: ensure_dir agent-os/
    CPS->>CPS: ensure_dir agent-os/standards/
    
    PI->>IS: Install standards files
    IS->>IS: Loop through inheritance chain
    IS->>IS: ensure_dir for each subfolder
    IS->>IS: cp standard files
    
    PI->>CI: Generate index
    CI->>CI: Scan for .md files
    CI->>CI: Write index.yml
    
    PI->>IC: Install commands
    IC->>IC: ensure_dir .claude/commands/agent-os/
    IC->>IC: cp command files
```

**Key Functions:**
- `create_project_structure()` [scripts/project-install.sh:195-202]()
- `install_standards()` [scripts/project-install.sh:204-276]()
- `create_index()` [scripts/project-install.sh:278-382]()
- `install_commands()` [scripts/project-install.sh:384-411]()

**Sources:** [scripts/project-install.sh:195-411]()

---

## Directory Path Variables in Scripts

The installation scripts use consistent variable naming for directory paths:

### Path Variable Conventions

| Variable | Meaning | Example Value | Defined In |
|----------|---------|---------------|------------|
| `SCRIPT_DIR` | Directory containing the script | `~/agent-os/scripts` | [scripts/project-install.sh:11]() |
| `BASE_DIR` | Base installation root | `~/agent-os` | [scripts/project-install.sh:12]() |
| `PROJECT_DIR` | Current project root | `/path/to/project` | [scripts/project-install.sh:13]() |
| `EFFECTIVE_PROFILE` | Profile to use (command line or default) | `rails` or `default` | [scripts/project-install.sh:119]() |
| `INHERITANCE_CHAIN` | Newline-separated profile list (base first) | `default\nrails\n` | [scripts/project-install.sh:154]() |

### Path Resolution Example

```bash
# From project-install.sh
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"  # ~/agent-os/scripts
BASE_DIR="$(dirname "$SCRIPT_DIR")"                              # ~/agent-os
PROJECT_DIR="$(pwd)"                                              # /current/working/directory

# Standards source (base installation)
profile_standards="$BASE_DIR/profiles/$profile_name/standards"

# Standards destination (project installation)
project_standards="$PROJECT_DIR/agent-os/standards"

# Commands destination
commands_dest="$PROJECT_DIR/.claude/commands/agent-os"
```

**Sources:** [scripts/project-install.sh:11-13](), [scripts/project-install.sh:119](), [scripts/project-install.sh:154](), [scripts/project-install.sh:213-214](), [scripts/project-install.sh:389]()

---

## File Discovery and Iteration Patterns

Agent OS scripts use consistent patterns for discovering and iterating over files within directories.

### Finding Standards Files

```bash
# Find all .md files recursively, excluding .backups
find "$profile_standards" -name "*.md" -type f ! -path "*/.backups/*" -print0

# Find root-level .md files only
find "$standards_dir" -maxdepth 1 -name "*.md" -type f

# Find subdirectories (one level deep)
find "$standards_dir" -mindepth 1 -maxdepth 1 -type d
```

### Iteration Pattern for Standards

```mermaid
graph TD
    Start["Process inheritance chain"]
    
    Start --> ReadChain["while IFS= read -r profile_name<br/>from INHERITANCE_CHAIN"]
    
    ReadChain --> CheckExists["if profile_standards exists"]
    
    CheckExists --> FindFiles["find -name '*.md' -print0"]
    
    FindFiles --> LoopFiles["while IFS= read -r -d '' file"]
    
    LoopFiles --> GetRel["relative_path = file - profile_standards"]
    
    GetRel --> CalcDest["dest_file = project_standards + relative_path"]
    
    CalcDest --> EnsureDir["ensure_dir dirname dest_file"]
    
    EnsureDir --> Copy["cp file dest_file"]
    
    Copy --> Track["Track source in temp file"]
    
    Track --> LoopFiles
```

**Sources:** [scripts/project-install.sh:220-250](), [scripts/project-install.sh:330-368]()

---

## Summary: Key Directory Paths

### Base Installation Paths

```
~/agent-os/config.yml                           # Version and profile config
~/agent-os/profiles/{profile}/standards/        # Profile-specific standards
~/agent-os/commands/agent-os/                   # Command definitions
~/agent-os/scripts/                             # Management scripts
```

### Project Installation Paths

```
agent-os/standards/                             # Merged standards library
agent-os/standards/index.yml                    # Standards catalog
agent-os/standards/{folder}/{file}.md           # Individual standard files
agent-os/product/                               # Product documentation
agent-os/specs/{timestamp-feature}/             # Feature specifications
.claude/commands/agent-os/                      # AI tool commands
```

### Reserved Keywords and Special Cases

- **`root`**: Refers to `.md` files directly in `agent-os/standards/` (not in a subfolder)
- **`.backups/`**: Excluded from file discovery via `! -path "*/.backups/*"` patterns
- **`index.yml`**: Generated file, should not be manually created in profiles

**Sources:** [scripts/project-install.sh:1-477](), [commands/agent-os/index-standards.md:23-24](), [scripts/project-install.sh:245]()

---

# Page: Evolution and Migration

# Evolution and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page documents the architectural evolution of Agent OS from its initial v1.0 release through the v3.0 standards-centric redesign. It covers the major philosophical shifts, structural changes to the codebase, and the rationale behind each version's design decisions. For practical migration steps, see [Migration Guide](#8.2). For a chronological list of changes, see [Version History](#8.3).

---

## Historical Timeline

Agent OS has undergone three major architectural phases since its July 2025 release. Each phase represents a strategic response to the evolving AI coding tool landscape.

### Version Progression Diagram

```mermaid
timeline
    title Agent OS Version History
    section v1.x Era
        2025-07-21 : v1.0 Initial Release
                   : Full scaffolding workflow
                   : Core instructions for plan/spec/execute
        2025-07-29 : v1.1 Context Optimization
                   : Lite files for efficiency
                   : Language-specific code styles
        2025-07-29 : v1.2 Claude Code Subagents
                   : Specialized subagents (test-runner, git-workflow)
                   : Agent detection pattern
        2025-08-01 : v1.3 Pre-flight System
                   : Centralized agent detection
                   : Restructured instructions/core/ and instructions/meta/
        2025-08-17 : v1.4 Two-Tier Installation
                   : Base + Project installations
                   : Profile inheritance system
                   : config.yml introduction
    section v2.x Era
        2025-10-07 : v2.0 Dual Mode Architecture
                   : Multi-agent and single-agent modes
                   : Roles system introduced
                   : Verification workflows
        2025-10-21 : v2.1 Skills and Config Refactor
                   : Claude Code Skills support
                   : Retired roles system
                   : 6-phase development workflow
    section v3.x Era
        2026-01-20 : v3.0 Standards-Centric Redesign
                   : Retired implementation phases
                   : New commands (discover-standards, inject-standards)
                   : Simplified profile inheritance in config.yml
                   : Focus on standards management core strength
```

Sources: [CHANGELOG.md:1-485]()

---

## Architectural Evolution

### Installation Model Changes

The installation architecture evolved significantly across versions to support different use cases and team collaboration patterns.

```mermaid
graph TB
    subgraph "v1.0-v1.3: Single Installation"
        V1Home["~/.agent-os/"]
        V1Inst["instructions/"]
        V1Std["standards/"]
        V1Setup["setup.sh"]
        
        V1Home --> V1Inst
        V1Home --> V1Std
        V1Setup -->|creates| V1Home
    end
    
    subgraph "v1.4-v2.x: Two-Tier Model"
        V2Base["~/agent-os/<br/>(Base Installation)"]
        V2BaseInst["instructions/"]
        V2BaseStd["standards/"]
        V2BaseProf["profiles/"]
        V2BaseConf["config.yml"]
        V2BaseSetup["setup/base.sh"]
        
        V2Proj[".agent-os/<br/>(Project Installation)"]
        V2ProjInst[".agent-os/instructions/"]
        V2ProjStd[".agent-os/standards/"]
        V2ProjSetup["setup/project.sh"]
        
        V2Base --> V2BaseInst
        V2Base --> V2BaseStd
        V2Base --> V2BaseProf
        V2Base --> V2BaseConf
        V2BaseSetup -->|creates| V2Base
        
        V2ProjSetup -->|copies from| V2Base
        V2ProjSetup -->|creates| V2Proj
        V2Proj --> V2ProjInst
        V2Proj --> V2ProjStd
    end
    
    subgraph "v3.0: Standards-Focused Model"
        V3Base["~/agent-os/<br/>(Base Installation)"]
        V3BaseProf["profiles/"]
        V3BaseCmd["commands/"]
        V3BaseConf["config.yml<br/>(inheritance in config)"]
        V3BaseScripts["scripts/"]
        
        V3Proj[".agent-os/<br/>(Project Installation)"]
        V3ProjStd[".agent-os/standards/"]
        V3ProjIdx[".agent-os/standards/index.yml"]
        V3ProjProd[".agent-os/product/"]
        V3ProjSpecs[".agent-os/specs/"]
        V3ClaudeCmd[".claude/commands/agent-os/"]
        
        V3Base --> V3BaseProf
        V3Base --> V3BaseCmd
        V3Base --> V3BaseConf
        V3Base --> V3BaseScripts
        
        V3BaseScripts -->|project-install.sh| V3Proj
        V3Proj --> V3ProjStd
        V3Proj --> V3ProjIdx
        V3Proj --> V3ProjProd
        V3Proj --> V3ProjSpecs
        V3BaseCmd -.->|copied to| V3ClaudeCmd
    end
    
    style V1Home fill:#f9f9f9
    style V2Base fill:#f9f9f9
    style V2Proj fill:#e8f4f8
    style V3Base fill:#f9f9f9
    style V3Proj fill:#e8f4f8
```

**Key Changes:**

| Version | Installation Script | Base Location | Project Structure | Committable |
|---------|-------------------|---------------|-------------------|-------------|
| v1.0-v1.3 | `setup.sh` | `~/.agent-os/` | External references | No |
| v1.4-v2.x | `setup/base.sh`, `setup/project.sh` | `~/agent-os/` | `.agent-os/` self-contained | Yes |
| v3.0 | `scripts/base-install.sh`, `scripts/project-install.sh` | `~/agent-os/` | `.agent-os/` with `index.yml` | Yes |

Sources: [CHANGELOG.md:247-293](), [CHANGELOG.md:6-44]()

---

### Command Structure Evolution

The command structure reflects the strategic refocusing from full scaffolding to standards management.

```mermaid
graph LR
    subgraph "v1.x Commands (instruction files)"
        V1PlanProd["plan-product.md"]
        V1CreateSpec["create-spec.md"]
        V1ExecTasks["execute-tasks.md"]
        V1ExecTask["execute-task.md"]
        V1Analyze["analyze-product.md"]
    end
    
    subgraph "v2.x Commands (6 phases)"
        V2PlanProd["plan-product"]
        V2ShapeSpec["shape-spec"]
        V2WriteSpec["write-spec"]
        V2CreateTasks["create-tasks"]
        V2ImplTasks["implement-tasks"]
        V2OrchTasks["orchestrate-tasks"]
    end
    
    subgraph "v3.0 Commands (standards-focused)"
        V3PlanProd["/plan-product"]
        V3Discover["/discover-standards"]
        V3Index["/index-standards"]
        V3Inject["/inject-standards"]
        V3Shape["/shape-spec"]
    end
    
    V1CreateSpec -->|split into phases| V2ShapeSpec
    V1CreateSpec -->|split into phases| V2WriteSpec
    V1CreateSpec -->|split into phases| V2CreateTasks
    V1ExecTasks -->|split into phases| V2ImplTasks
    V1ExecTasks -->|split into phases| V2OrchTasks
    
    V2WriteSpec -.->|retired in v3.0| V3Shape
    V2CreateTasks -.->|retired in v3.0| Claude["Claude Plan Mode"]
    V2ImplTasks -.->|retired in v3.0| Models["Frontier Models"]
    V2OrchTasks -.->|retired in v3.0| Thinking["Extended Thinking"]
    
    V2PlanProd --> V3PlanProd
    V2ShapeSpec --> V3Shape
    
    style V2WriteSpec fill:#ffcccc
    style V2CreateTasks fill:#ffcccc
    style V2ImplTasks fill:#ffcccc
    style V2OrchTasks fill:#ffcccc
    style V3Discover fill:#ccffcc
    style V3Index fill:#ccffcc
    style V3Inject fill:#ccffcc
```

**Command File Locations:**

| Version | Command Files Location | Format | Integration |
|---------|----------------------|--------|-------------|
| v1.x | `instructions/*.md` | Instruction markdown | Direct file references |
| v2.x | `commands/` | Agent OS commands | `.claude/commands/agent-os/` |
| v3.0 | `commands/*.md` | Agent OS commands | `.claude/commands/agent-os/` |

Sources: [CHANGELOG.md:130-150](), [CHANGELOG.md:22-36]()

---

### Configuration Format Evolution

The `config.yml` structure changed significantly to support new architectural patterns.

```mermaid
graph TD
    subgraph "v1.4-v2.0: Initial Config"
        C1["config.yml"]
        C1V["version: 1.4.0"]
        C1Mode["claude_code_commands: true<br/>agent_os_commands: true"]
        C1Default["default_project_type: default"]
        C1Types["project_types:<br/>  rails: path/to/rails"]
        
        C1 --> C1V
        C1 --> C1Mode
        C1 --> C1Default
        C1 --> C1Types
    end
    
    subgraph "v2.1: Config Expansion"
        C2["config.yml"]
        C2V["version: 2.1.0"]
        C2Mode["claude_code_commands: true<br/>use_claude_code_subagents: true<br/>agent_os_commands: true"]
        C2Skills["standards_as_claude_code_skills: false"]
        C2Default["default_project_type: default"]
        C2Types["project_types:<br/>  rails: path/to/rails"]
        
        C2 --> C2V
        C2 --> C2Mode
        C2 --> C2Skills
        C2 --> C2Default
        C2 --> C2Types
    end
    
    subgraph "v3.0: Simplified Config"
        C3["config.yml"]
        C3V["version: 3.0"]
        C3Default["default_profile: default"]
        C3Profiles["profiles/<br/>  default/<br/>  rails/"]
        C3Inherit["Profile inheritance<br/>defined in config.yml<br/>not separate files"]
        
        C3 --> C3V
        C3 --> C3Default
        C3 --> C3Profiles
        C3 --> C3Inherit
    end
    
    C1Types -.->|renamed| C3Profiles
    C2Skills -.->|retired| C3Inject["/inject-standards<br/>replaces Skills"]
```

**v1.4-v2.x config.yml:**
```yaml
version: 2.1.0
claude_code_commands: true
use_claude_code_subagents: true
agent_os_commands: true
standards_as_claude_code_skills: false
default_project_type: default
project_types:
  rails: ~/agent-os/project-types/rails
```

**v3.0 config.yml:**
```yaml
version: 3.0
default_profile: default
profiles:
  default:
    path: profiles/default
  rails:
    path: profiles/rails
    inherits_from: default
```

Sources: [CHANGELOG.md:34-35](), [CHANGELOG.md:96-111]()

---

## Major Version Transitions

### v1.x Era: Full Scaffolding (July-August 2025)

The v1.x series provided complete end-to-end workflows from product planning through implementation.

#### Core Philosophy
Agent OS v1.x attempted to scaffold every phase of development, including spec writing, task breakdown, and implementation orchestration. This approach was valid when AI tools lacked built-in planning and execution capabilities.

#### Key Files and Structures

```mermaid
graph TD
    subgraph "v1.x File Structure"
        Instructions["instructions/"]
        InstructCore["instructions/core/"]
        InstructMeta["instructions/meta/"]
        
        Standards["standards/"]
        StdCodeStyle["standards/code-style.md"]
        StdBestPrac["standards/best-practices.md"]
        StdTechStack["standards/tech-stack.md"]
        
        Product[".agent-os/product/"]
        ProdMission["mission.md / mission-lite.md"]
        ProdRoadmap["roadmap.md"]
        ProdDecisions["decisions.md"]
        
        Specs[".agent-os/specs/"]
        SpecFolder["spec-001-feature-name/"]
        SpecReq["requirements.md"]
        SpecMd["spec.md / spec-lite.md"]
        SpecTasks["tasks.md"]
        
        Instructions --> InstructCore
        Instructions --> InstructMeta
        InstructCore --> PlanProd["plan-product.md"]
        InstructCore --> CreateSpec["create-spec.md"]
        InstructCore --> ExecTasks["execute-tasks.md"]
        InstructCore --> ExecTask["execute-task.md"]
        InstructMeta --> PreFlight["pre-flight.md"]
        
        Standards --> StdCodeStyle
        Standards --> StdBestPrac
        Standards --> StdTechStack
        
        Product --> ProdMission
        Product --> ProdRoadmap
        Product --> ProdDecisions
        
        Specs --> SpecFolder
        SpecFolder --> SpecReq
        SpecFolder --> SpecMd
        SpecFolder --> SpecTasks
    end
```

#### Notable v1.x Features

**Context Optimization (v1.1):**
- Introduced `-lite.md` files to reduce token usage
- Added conditional loading blocks in instructions
- [CHANGELOG.md:419-452]()

**Claude Code Subagents (v1.2):**
- `test-runner.md` agent for test execution
- `git-workflow.md` agent for git operations
- `context-fetcher.md` agent for file loading
- `file-creator.md` agent for file creation
- [CHANGELOG.md:382-413]()

**Pre-flight System (v1.3):**
- Centralized agent detection in `instructions/meta/pre-flight.md`
- Eliminated redundant agent checks across instruction files
- [CHANGELOG.md:356-380]()

**Two-Tier Installation (v1.4):**
- Split into base installation (`~/agent-os/`) and project installation (`.agent-os/`)
- Introduced `config.yml` for version tracking
- Project types system for different standards sets
- Self-contained project installations committable to version control
- [CHANGELOG.md:247-335]()

Sources: [CHANGELOG.md:454-484](), [CHANGELOG.md:356-452]()

---

### v2.x Era: Dual Mode Architecture (October 2025)

Version 2.x introduced dual mode support to accommodate both multi-agent tools (Claude Code) and single-agent tools (Cursor, other IDEs).

#### Architectural Shift

```mermaid
graph TB
    subgraph "v2.0 Dual Mode System"
        Config["config.yml"]
        
        MultiAgent["Multi-Agent Mode"]
        SingleAgent["Single-Agent Mode"]
        
        ClaudeCode["Claude Code<br/>(with subagents)"]
        Cursor["Cursor"]
        Other["Other AI Tools"]
        
        Roles["roles/<br/>implementers.yml<br/>verifiers.yml"]
        
        Verification["Verification Workflows"]
        SpecVerify["Spec verification"]
        TaskVerify["Task verification"]
        PostVerify["Post-execution verification"]
        
        Config -->|claude_code_commands: true| MultiAgent
        Config -->|agent_os_commands: true| SingleAgent
        
        MultiAgent --> ClaudeCode
        MultiAgent --> Roles
        
        SingleAgent --> Cursor
        SingleAgent --> Other
        
        MultiAgent --> Verification
        Verification --> SpecVerify
        Verification --> TaskVerify
        Verification --> PostVerify
    end
    
    subgraph "v2.1 Refinements"
        Config21["config.yml"]
        
        NoModes["No mode subfolders"]
        Skills["Claude Code Skills"]
        SkillsOpt["standards_as_claude_code_skills: true"]
        SubagentOpt["use_claude_code_subagents: true/false"]
        
        SixPhases["6 Development Phases"]
        Phase1["plan-product"]
        Phase2["shape-spec"]
        Phase3["write-spec"]
        Phase4["create-tasks"]
        Phase5["implement-tasks"]
        Phase6["orchestrate-tasks"]
        
        Config21 --> NoModes
        Config21 --> SkillsOpt
        Config21 --> SubagentOpt
        Config21 --> Skills
        
        NoModes --> SixPhases
        SixPhases --> Phase1
        SixPhases --> Phase2
        SixPhases --> Phase3
        SixPhases --> Phase4
        SixPhases --> Phase5
        SixPhases --> Phase6
    end
    
    Roles -.->|retired in v2.1| Phase6
```

#### Key v2.x Changes

**v2.0 Dual Mode (October 7, 2025):**
- Introduced multi-agent and single-agent modes
- Added roles system (`roles/implementers.yml`, `roles/verifiers.yml`)
- Comprehensive verification workflows at spec, task, and completion levels
- [CHANGELOG.md:195-208]()

**v2.1 Refinements (October 21, 2025):**
- Replaced mode-based folder structure with flexible config options
- Added Claude Code Skills support via `standards_as_claude_code_skills` config
- Introduced `improve-skills` command for optimizing skill descriptions
- Retired roles system in favor of orchestrate-tasks phase
- Removed verification bloat (spec verification, task documentation, specialized verifiers)
- Expanded from 4 to 6 development phases for granular workflow control
- [CHANGELOG.md:46-158]()

**Configuration Evolution:**

| Config Option | Purpose | Version |
|--------------|---------|---------|
| `claude_code_commands` | Enable Claude Code command installation | v2.0+ |
| `agent_os_commands` | Enable Agent OS command installation | v2.0+ |
| `use_claude_code_subagents` | Enable/disable subagent delegation | v2.1+ |
| `standards_as_claude_code_skills` | Convert standards to Claude Skills | v2.1+ |

Sources: [CHANGELOG.md:54-158]()

---

### v3.0: Standards-Centric Focus (January 2026)

Version 3.0 represents a fundamental strategic pivot, retiring implementation phases and refocusing entirely on standards management.

#### Philosophical Shift

By early 2026, AI coding tools had evolved significantly:
- **Claude Code Plan Mode** handles spec writing better than scaffolded workflows
- **Extended thinking** enables agents to break down complex tasks autonomously  
- **Frontier models** manage implementation and orchestration without external frameworks

Agent OS v3.0 acknowledges these improvements and focuses on what the framework does uniquely well: discovering, managing, and intelligently injecting project standards.

#### New Standards-Centric Commands

```mermaid
graph LR
    subgraph "v3.0 Command Set"
        Discover["/discover-standards"]
        Index["/index-standards"]
        Inject["/inject-standards"]
        Shape["/shape-spec"]
        Plan["/plan-product"]
        
        Codebase["Existing Codebase"]
        IndexYml["index.yml"]
        Standards["standards/*.md"]
        PlanMode["Claude Plan Mode"]
        Context["Any AI Context"]
        
        Codebase -->|analyzes| Discover
        Discover -->|creates| Standards
        Standards -->|catalogs| Index
        Index -->|generates| IndexYml
        
        IndexYml -->|queries| Inject
        Standards -->|reads| Inject
        Inject -->|enhances| PlanMode
        Inject -->|injects into| Context
        
        Shape -->|uses| Inject
        Shape -->|enhances| PlanMode
    end
    
    style Discover fill:#e8f4e8
    style Index fill:#e8f4e8
    style Inject fill:#e8f4e8
```

**File Locations:**

| Command | File Path | Purpose |
|---------|-----------|---------|
| `/discover-standards` | `commands/discover-standards.md` | Extract patterns from codebase |
| `/index-standards` | `commands/index-standards.md` | Rebuild `standards/index.yml` catalog |
| `/inject-standards` | `commands/inject-standards.md` | Inject standards into any context |
| `/shape-spec` | `commands/shape-spec.md` | Enhance Plan Mode with standards |
| `/plan-product` | `commands/plan-product.md` | Create product documentation |

#### Retired Components

**Removed in v3.0:**

| Component | v2.x Location | Reason for Removal |
|-----------|--------------|-------------------|
| `/write-spec` | `commands/write-spec.md` | Plan Mode handles spec writing |
| `/create-tasks` | `commands/create-tasks.md` | Plan Mode automatically creates todos |
| `/implement-tasks` | `commands/implement-tasks.md` | Frontier models handle implementation |
| `/orchestrate-tasks` | `commands/orchestrate-tasks.md` | Extended thinking manages orchestration |
| Roles system | `roles/*.yml` | Unnecessary with modern AI capabilities |
| Claude Code Skills config | `config.yml` | Replaced by `/inject-standards` |
| Multi-agent mode configs | `config.yml` | Simplified to profile-based system |

#### Profile Inheritance Simplification

**v2.x Profile Structure:**
```
profiles/
  default/
    standards/
    profile.yml (inherits_from: ...)
  rails/
    standards/
    profile.yml (inherits_from: default)
```

**v3.0 Profile Structure:**
```
profiles/
  default/
    standards/
  rails/
    standards/

config.yml:
  profiles:
    rails:
      inherits_from: default
```

Profile inheritance moved from individual `profile.yml` files into the main `config.yml`, reducing file count and centralizing configuration.

Sources: [CHANGELOG.md:6-44]()

---

## Breaking Changes Across Versions

### Installation Script Changes

```mermaid
graph TD
    subgraph "v1.x Installation"
        V1Setup["setup.sh"]
        V1CC["setup-claude-code.sh"]
        V1Cursor["setup-cursor.sh"]
        V1Home["~/.agent-os/"]
        
        V1Setup -->|creates| V1Home
        V1CC -->|adds Claude Code commands| V1Home
        V1Cursor -->|adds Cursor rules| V1Home
    end
    
    subgraph "v1.4-v2.x Installation"
        V2Base["setup/base.sh"]
        V2Proj["setup/project.sh"]
        V2Common["common-functions.sh"]
        V2BaseDir["~/agent-os/"]
        V2ProjDir[".agent-os/"]
        
        V2Base -->|creates| V2BaseDir
        V2Base -->|uses| V2Common
        V2Proj -->|creates| V2ProjDir
        V2Proj -->|uses| V2Common
        V2Proj -->|copies from| V2BaseDir
    end
    
    subgraph "v3.0 Installation"
        V3BaseInstall["scripts/base-install.sh"]
        V3ProjInstall["scripts/project-install.sh"]
        V3Common["scripts/common-functions.sh"]
        V3BaseDir["~/agent-os/"]
        V3ProjDir[".agent-os/"]
        
        V3BaseInstall -->|creates| V3BaseDir
        V3BaseInstall -->|uses| V3Common
        V3ProjInstall -->|creates| V3ProjDir
        V3ProjInstall -->|uses| V3Common
        V3ProjInstall -->|resolves profiles| V3Common
    end
    
    V1Setup -.->|replaced by| V2Base
    V1CC -.->|replaced by| V2Base
    V1Cursor -.->|replaced by| V2Base
    
    V2Base -.->|renamed to| V3BaseInstall
    V2Proj -.->|renamed to| V3ProjInstall
```

**Installation Command Evolution:**

| Version | Base Install | Project Install |
|---------|-------------|-----------------|
| v1.0-v1.3 | `curl ... \| bash` → `~/.agent-os/` | N/A (external references) |
| v1.4-v2.x | `curl ... setup/base.sh` → `~/agent-os/` | `~/agent-os/setup/project.sh` |
| v3.0 | `curl ... scripts/base-install.sh` → `~/agent-os/` | `~/agent-os/scripts/project-install.sh` |

Sources: [CHANGELOG.md:313-320](), [CHANGELOG.md:265-293]()

---

### Command Name Changes

Breaking changes in command naming and invocation across versions.

| v1.x Instruction | v2.x Command | v3.0 Command | Status |
|-----------------|-------------|--------------|--------|
| `plan-product.md` | `/plan-product` | `/plan-product` | Maintained |
| `create-spec.md` | `/shape-spec` + `/write-spec` + `/create-tasks` | `/shape-spec` | Simplified |
| `execute-tasks.md` | `/implement-tasks` + `/orchestrate-tasks` | N/A | Retired |
| `execute-task.md` | N/A | N/A | Retired |
| `analyze-product.md` | N/A | N/A | Retired |
| N/A | N/A | `/discover-standards` | New |
| N/A | N/A | `/index-standards` | New |
| N/A | N/A | `/inject-standards` | New |
| N/A | `/improve-skills` | N/A | Retired |

Sources: [CHANGELOG.md:67-73](), [CHANGELOG.md:24-26]()

---

### Directory Structure Changes

The project directory structure evolved to support new features and eliminate unused components.

```mermaid
graph TD
    subgraph "v1.x Structure"
        V1AOS[".agent-os/"]
        V1Prod["product/<br/>mission.md<br/>mission-lite.md<br/>roadmap.md<br/>decisions.md<br/>tech-stack.md"]
        V1Specs["specs/<br/>spec-NNN-name/<br/>  requirements.md<br/>  spec.md<br/>  spec-lite.md<br/>  tasks.md"]
        
        V1AOS --> V1Prod
        V1AOS --> V1Specs
    end
    
    subgraph "v2.x Structure"
        V2AOS[".agent-os/"]
        V2Inst["instructions/<br/>(copied from base)"]
        V2Std["standards/<br/>(copied from base)"]
        V2Prod["product/<br/>mission.md<br/>roadmap.md<br/>decisions.md<br/>tech-stack.md"]
        V2Specs["specs/<br/>spec-NNN-name/<br/>  requirements.md<br/>  spec.md<br/>  tasks.md<br/>  verification/"]
        V2Roles["roles/<br/>implementers.yml<br/>verifiers.yml"]
        V2Cmd["commands/<br/>(Agent OS commands)"]
        
        V2AOS --> V2Inst
        V2AOS --> V2Std
        V2AOS --> V2Prod
        V2AOS --> V2Specs
        V2AOS --> V2Roles
        V2AOS --> V2Cmd
    end
    
    subgraph "v3.0 Structure"
        V3AOS[".agent-os/"]
        V3Std["standards/<br/>*.md<br/>subdirs/*.md<br/>index.yml"]
        V3Prod["product/<br/>mission.md<br/>roadmap.md<br/>tech-stack.md"]
        V3Specs["specs/<br/>spec-NNN-name/<br/>  (Plan Mode output)"]
        
        V3AOS --> V3Std
        V3AOS --> V3Prod
        V3AOS --> V3Specs
    end
    
    V1Prod -.->|decisions.md removed| V2Prod
    V2Inst -.->|removed (no instructions)| V3AOS
    V2Roles -.->|removed| V3AOS
    V2Cmd -.->|moved to .claude/commands| V3Claude[".claude/commands/agent-os/"]
    V2Std -.->|added index.yml| V3Std
```

**Removed Directories:**

| Directory | Version Removed | Reason |
|-----------|----------------|--------|
| `.agent-os/instructions/` | v3.0 | Commands moved to `.claude/commands/agent-os/` |
| `.agent-os/roles/` | v2.1 → v3.0 | Roles system retired |
| `.agent-os/specs/*/verification/` | v2.1 | Verification bloat removed |
| `.agent-os/product/decisions.md` | v1.4.1 | Replaced with recaps |

**Added Files:**

| File | Version Added | Purpose |
|------|--------------|---------|
| `.agent-os/standards/index.yml` | v3.0 | Automatic detection rules for standards |
| `.agent-os/product/recaps.md` | v1.4.1 | Implementation summaries |

Sources: [CHANGELOG.md:222-228](), [CHANGELOG.md:120-127]()

---

## Configuration Migration Patterns

### config.yml Schema Evolution

The configuration file structure changed significantly to support new features while simplifying others.

**v1.4 Schema:**
```yaml
version: 1.4.0
claude_code: true
cursor: true
default_project_type: default
project_types:
  rails:
    path: ~/agent-os/project-types/rails
    inherits_from: default
```

**v2.1 Schema:**
```yaml
version: 2.1.0
claude_code_commands: true
use_claude_code_subagents: true
agent_os_commands: true
standards_as_claude_code_skills: false
default_project_type: default
project_types:
  default:
    path: ~/agent-os/profiles/default
  rails:
    path: ~/agent-os/profiles/rails
    inherits_from: default
```

**v3.0 Schema:**
```yaml
version: 3.0
default_profile: default
```

Note: Profile inheritance in v3.0 is defined in the main `config.yml` rather than in individual profile files.

### Common Migration Tasks

When migrating between major versions, certain file operations are consistently required:

1. **Backup custom standards:** Always preserve `.agent-os/standards/` customizations
2. **Backup product docs:** Preserve `.agent-os/product/` content (format stays compatible)
3. **Remove deprecated files:** Clean up old command files and directory structures
4. **Regenerate index:** Run `/index-standards` after migration to rebuild `index.yml`
5. **Update base installation:** Pull latest from repository or re-run base install script

Sources: [CHANGELOG.md:296-335](), [CHANGELOG.md:34-35]()

---

This page provides the technical foundation for understanding Agent OS's evolution. For step-by-step migration instructions, see [Migration Guide](#8.2). For a complete chronological changelog, see [Version History](#8.3).

---

# Page: v3.0 Philosophical Shift

# v3.0 Philosophical Shift

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



## Purpose and Scope

This document explains the strategic reasoning behind Agent OS v3.0's major architectural pivot from a full-feature scaffolding framework to a focused standards management system. It covers what was retired, why those decisions were made, and how v3.0 repositions Agent OS to complement modern AI coding tools rather than replace their capabilities.

For practical migration instructions, see [Migration Guide](#8.2). For details on the new commands and workflow, see [Development Workflow](#5) and [Command Reference](#6).

---

## The Evolution of AI Coding Capabilities

Agent OS was originally released in mid-2025 when AI coding tools had significant limitations. By early 2026, the landscape had fundamentally changed.

### Timeline: AI Tool Capabilities

```mermaid
gantt
    title "AI Coding Tool Evolution vs Agent OS Feature Set"
    dateFormat YYYY-MM
    section AI Tools
    "Basic code generation"           :2025-01, 2025-07
    "Claude Code Plan Mode released"  :milestone, 2025-10, 0d
    "Extended thinking available"     :2025-11, 2026-01
    "Frontier models improve"         :2025-12, 2026-02
    section Agent OS v1-v2
    "Full scaffolding approach"       :2025-07, 2025-12
    "Spec writing workflow"           :2025-07, 2025-12
    "Task orchestration"              :2025-08, 2025-12
    "Implementation delegation"       :2025-09, 2025-12
    section Agent OS v3
    "Standards-focused pivot"         :2026-01, 2026-03
```

**Sources:** [CHANGELOG.md:6-20]()

### Capability Comparison

| Capability | Mid-2025 State | Early 2026 State | Agent OS Response |
|------------|----------------|------------------|-------------------|
| **Specification Writing** | Required structured templates and guidance | Claude Code Plan Mode handles natively | Retired `/write-spec`, kept `/shape-spec` for enhancement |
| **Task Breakdown** | Needed explicit scaffolding and grouping | Tools automatically create todo lists | Retired `/create-tasks` command |
| **Implementation Orchestration** | Required manual subagent delegation | Frontier models delegate autonomously | Retired `/implement-tasks` and `/orchestrate-tasks` |
| **Standards Management** | No native pattern discovery | Still requires human extraction | Enhanced with `/discover-standards` and `/inject-standards` |
| **Context Injection** | Manual copy-paste of conventions | No intelligent suggestion system | New auto-suggest mode in `/inject-standards` |

**Sources:** [CHANGELOG.md:14-20]()

---

## What Agent OS v1-v2 Attempted

Agent OS v1.x through v2.1.x provided a complete development workflow spanning six distinct phases.

### The Full Scaffolding Architecture

```mermaid
graph TB
    subgraph "Phase 1: Product Planning"
        PlanProd["plan-product<br/>instructions/core/plan-product.md"]
    end
    
    subgraph "Phase 2-3: Specification (Retired in v3)"
        ShapeSpec["shape-spec<br/>requirements gathering"]
        WriteSpec["write-spec<br/>spec.md generation<br/>(RETIRED)"]
    end
    
    subgraph "Phase 4: Task Management (Retired in v3)"
        CreateTasks["create-tasks<br/>tasks.md breakdown<br/>(RETIRED)"]
    end
    
    subgraph "Phase 5-6: Implementation (Retired in v3)"
        ImplTasks["implement-tasks<br/>single-agent execution<br/>(RETIRED)"]
        OrchTasks["orchestrate-tasks<br/>multi-agent delegation<br/>(RETIRED)"]
    end
    
    PlanProd --> ShapeSpec
    ShapeSpec --> WriteSpec
    WriteSpec --> CreateTasks
    CreateTasks --> ImplTasks
    CreateTasks --> OrchTasks
    
    style WriteSpec fill:#fee
    style CreateTasks fill:#fee
    style ImplTasks fill:#fee
    style OrchTasks fill:#fee
```

**Sources:** [CHANGELOG.md:69-76](), [CHANGELOG.md:130-150]()

### Version 2.1's Six-Phase Workflow

The most mature pre-v3 architecture divided development into:

1. **`plan-product`** - Mission, roadmap, tech stack establishment
2. **`shape-spec`** - Requirements gathering via interactive questions
3. **`write-spec`** - Formal specification document creation
4. **`create-tasks`** - Task breakdown with grouping and prioritization
5. **`implement-tasks`** - Single-agent task execution
6. **`orchestrate-tasks`** - Multi-agent task delegation with fine-grain control

**Sources:** [CHANGELOG.md:136-149]()

---

## Why Full Scaffolding Became Redundant

By January 2026, three major AI tool capabilities made Agent OS's full scaffolding approach obsolete.

### 1. Plan Mode Renders Spec Writing Redundant

```mermaid
graph LR
    subgraph "Agent OS v2 Approach"
        V2Shape["shape-spec<br/>Ask questions"]
        V2Write["write-spec<br/>Generate spec.md"]
        V2Output["specs/feature-name/spec.md"]
        V2Shape --> V2Write
        V2Write --> V2Output
    end
    
    subgraph "Claude Code Plan Mode (2025-10+)"
        PlanMode["Plan Mode<br/>Native planning interface"]
        PlanOutput["Automatically tracked plan"]
        PlanMode --> PlanOutput
    end
    
    Developer["Developer"] --> V2Shape
    Developer --> PlanMode
    
    V2Write -.->|"Duplicates<br/>functionality"| PlanMode
```

Claude Code's Plan Mode, released in October 2025, provided:
- Native planning interface with automatic versioning
- Built-in todo list tracking and completion
- Context-aware plan refinement
- No need for external spec.md files

Agent OS's `write-spec` command became a redundant reimplementation of what Plan Mode already handled better.

**Sources:** [CHANGELOG.md:16-17](), [CHANGELOG.md:30-31]()

### 2. Extended Thinking Handles Task Breakdown

```mermaid
graph TB
    V2Approach["Agent OS v2:<br/>create-tasks command<br/>Explicit task breakdown<br/>Manual grouping<br/>Priority assignment"]
    
    ExtThinking["Extended Thinking:<br/>Natural task decomposition<br/>Context-aware sequencing<br/>Automatic dependency handling"]
    
    V2Approach -.->|"Now handled natively by"| ExtThinking
```

Extended thinking capabilities enabled AI models to:
- Naturally break down complex features into tasks
- Understand task dependencies without explicit instruction
- Sequence work appropriately based on context
- Track progress without external task management files

The `create-tasks` command's explicit scaffolding became unnecessary overhead.

**Sources:** [CHANGELOG.md:17-18]()

### 3. Frontier Models Orchestrate Implementation

```mermaid
graph LR
    subgraph "Agent OS v2: Manual Orchestration"
        RolesYML["roles/implementers.yml<br/>Agent definitions"]
        OrchCmd["orchestrate-tasks<br/>Delegation logic"]
        SubAgents["Manually invoked<br/>subagents"]
        RolesYML --> OrchCmd
        OrchCmd --> SubAgents
    end
    
    subgraph "Frontier Models (2026): Autonomous Delegation"
        Model["GPT-4/Claude 3.5"]
        AutoDelegate["Automatic subagent<br/>creation and delegation"]
        Model --> AutoDelegate
    end
    
    OrchCmd -.->|"Obsoleted by"| AutoDelegate
```

Improved frontier models (GPT-4, Claude 3.5) could:
- Create specialized subagents on-the-fly
- Delegate tasks based on natural understanding
- Manage multi-agent coordination without explicit orchestration
- Handle implementation complexity autonomously

Agent OS's manual orchestration system added little value over what models could do natively.

**Sources:** [CHANGELOG.md:18-19](), [CHANGELOG.md:113-119]()

---

## Identifying Agent OS's Core Strengths

With implementation, orchestration, and spec writing handled better by AI tools themselves, v3.0 refocused on what Agent OS uniquely provides.

### What AI Tools Still Cannot Do (2026)

```mermaid
graph TB
    subgraph "AI Tool Limitations"
        L1["Cannot automatically discover<br/>codebase patterns"]
        L2["No context-aware<br/>standards injection"]
        L3["No centralized pattern<br/>management across projects"]
        L4["Cannot intelligently suggest<br/>relevant conventions"]
    end
    
    subgraph "Agent OS v3 Core Capabilities"
        C1["/discover-standards<br/>Pattern extraction"]
        C2["/inject-standards<br/>Smart injection"]
        C3["Profile inheritance<br/>Cross-project standards"]
        C4["index.yml<br/>Detection rules"]
    end
    
    L1 --> C1
    L2 --> C2
    L3 --> C3
    L4 --> C4
```

**Sources:** [CHANGELOG.md:20-27]()

### The Standards Management Gap

AI coding tools excel at code generation but struggle with:

1. **Pattern Discovery** - Automatically surfacing implicit conventions from existing codebases
2. **Contextual Injection** - Knowing which standards to include for a given task
3. **Cross-Project Learning** - Applying standards discovered in one project to others
4. **Intelligent Cataloging** - Building queryable indexes of when to use which patterns

These capabilities form the foundation of v3.0's focused approach.

**Sources:** [CHANGELOG.md:24-27]()

---

## The v3.0 Refocus: Core Commands

Version 3.0 retired six commands and introduced three new ones focused exclusively on standards management.

### Retired Commands and Their Replacements

```mermaid
graph TB
    subgraph "Retired in v3.0"
        R1["/write-spec"]
        R2["/create-tasks"]
        R3["/implement-tasks"]
        R4["/orchestrate-tasks"]
    end
    
    subgraph "Native AI Tool Capabilities"
        N1["Plan Mode<br/>(Claude Code, Cursor)"]
        N2["Extended Thinking<br/>(Frontier models)"]
        N3["Autonomous Delegation<br/>(GPT-4, Claude 3.5)"]
    end
    
    subgraph "Enhanced Commands"
        E1["/shape-spec<br/>Now enhances Plan Mode"]
        E2["/plan-product<br/>Unchanged"]
    end
    
    subgraph "New v3.0 Commands"
        N4["/discover-standards"]
        N5["/inject-standards"]
        N6["/index-standards"]
    end
    
    R1 -.->|"Replaced by"| N1
    R2 -.->|"Replaced by"| N2
    R3 -.->|"Replaced by"| N3
    R4 -.->|"Replaced by"| N3
    
    E1 -.->|"Enhances"| N1
    
    style R1 fill:#fee
    style R2 fill:#fee
    style R3 fill:#fee
    style R4 fill:#fee
```

**Sources:** [CHANGELOG.md:16-19](), [CHANGELOG.md:24-32]()

### New Standards-Focused Commands

| Command | File | Purpose |
|---------|------|---------|
| **`/discover-standards`** | `commands/discover-standards.md` | AI-powered codebase analysis to surface and document patterns |
| **`/inject-standards`** | `commands/inject-standards.md` | Context-aware standards injection using `index.yml` detection rules |
| **`/index-standards`** | `commands/index-standards.md` | Catalog management and automatic index rebuilding |

These three commands form the core of v3.0's value proposition.

**Sources:** [CHANGELOG.md:24-27]()

---

## Architectural Simplifications

The v3.0 refocus enabled significant architectural simplifications.

### Profile Inheritance Consolidation

```mermaid
graph TB
    subgraph "v2.x: Distributed Profile Definitions"
        V2Config["config.yml<br/>Profile list only"]
        V2Profile1["profiles/rails/profile.yml<br/>inherits_from: default"]
        V2Profile2["profiles/react/profile.yml<br/>inherits_from: default"]
        V2Profile3["profiles/django/profile.yml<br/>inherits_from: default"]
    end
    
    subgraph "v3.0: Centralized Configuration"
        V3Config["config.yml<br/>All inheritance defined here"]
        V3Rails["profiles/rails/standards/<br/>No profile.yml needed"]
        V3React["profiles/react/standards/<br/>No profile.yml needed"]
    end
    
    V2Config --> V2Profile1
    V2Config --> V2Profile2
    V2Config --> V2Profile3
    
    V3Config --> V3Rails
    V3Config --> V3React
```

**Before (v2.x):**
- Each profile directory contained `profile.yml` with inheritance definitions
- Circular dependency checking required traversing multiple files
- Profile configuration scattered across filesystem

**After (v3.0):**
- All profile inheritance defined in central `config.yml`
- Single source of truth for profile relationships
- Easier validation and maintenance

**Sources:** [CHANGELOG.md:34-35]()

### Removed Complexity

Version 3.0 eliminated several complex subsystems:

| Removed System | File Paths | Reason |
|----------------|------------|--------|
| **Roles System** | `roles/implementers.yml`, `roles/verifiers.yml` | Tools like Claude Code provide better subagent creation |
| **Implementation Scaffolding** | `instructions/core/implement-tasks.md` | Frontier models handle autonomously |
| **Orchestration Logic** | `instructions/core/orchestrate-tasks.md` | Extended thinking manages task delegation |
| **Task Breakdown Templates** | `instructions/core/create-tasks.md` | Plan Mode tracks tasks natively |
| **Spec Writing Templates** | `instructions/core/write-spec.md` | Plan Mode creates specifications better |

**Sources:** [CHANGELOG.md:113-119](), [CHANGELOG.md:120-128]()

---

## The New Philosophy: Enhance, Don't Replace

Version 3.0 establishes a clear philosophical principle: Agent OS should enhance AI tools, not duplicate their capabilities.

### Complementary System Architecture

```mermaid
graph TB
    subgraph "AI Coding Tools (Core Capabilities)"
        Tools["Claude Code<br/>Cursor<br/>Other AI Assistants"]
        PlanMode["Plan Mode:<br/>Native spec creation"]
        Thinking["Extended Thinking:<br/>Task decomposition"]
        Models["Frontier Models:<br/>Implementation"]
    end
    
    subgraph "Agent OS v3.0 (Enhancement Layer)"
        Discover["/discover-standards<br/>Extract patterns"]
        Index["/index-standards<br/>Catalog conventions"]
        Inject["/inject-standards<br/>Smart context injection"]
        Shape["/shape-spec<br/>Enhance Plan Mode"]
    end
    
    subgraph "Developer Workflow"
        Dev["Developer<br/>using AI tools"]
    end
    
    Dev --> Tools
    Tools --> PlanMode
    Tools --> Thinking
    Tools --> Models
    
    Discover -.->|"Provides"| Index
    Index -.->|"Powers"| Inject
    Inject -.->|"Enhances"| PlanMode
    Inject -.->|"Enhances"| Models
    Shape -.->|"Enhances"| PlanMode
```

### Integration Points

Agent OS v3.0 integrates with AI tools at specific enhancement points:

1. **Before Specification** - `/discover-standards` extracts patterns that will inform specs
2. **During Specification** - `/shape-spec` gathers context and calls `/inject-standards` to enhance Plan Mode
3. **During Implementation** - `/inject-standards` provides relevant conventions to any AI conversation
4. **After Implementation** - Sync script pushes new patterns back to base profiles

**Sources:** [CHANGELOG.md:20-27](), [CHANGELOG.md:29-31]()

---

## Standards as the Core Abstraction

The v3.0 philosophy treats standards (documented patterns and conventions) as the fundamental abstraction that bridges projects and tools.

### Standards Lifecycle

```mermaid
graph TB
    Codebase["Existing Codebase<br/>Implicit patterns"]
    
    Discover["/discover-standards<br/>commands/discover-standards.md"]
    
    Standards[".agent-os/standards/*.md<br/>Documented patterns"]
    
    IndexCmd["/index-standards<br/>commands/index-standards.md"]
    
    IndexFile["standards/index.yml<br/>Detection rules"]
    
    InjectCmd["/inject-standards<br/>commands/inject-standards.md"]
    
    Contexts["AI Tool Contexts:<br/>Conversations<br/>Plan Mode<br/>Skills<br/>Custom Prompts"]
    
    Sync["sync-standards.sh<br/>scripts/sync-standards.sh"]
    
    BaseProfiles["~/agent-os/profiles/<br/>Shared standards"]
    
    Codebase -->|"Analyze"| Discover
    Discover -->|"Create"| Standards
    Standards -->|"Catalog"| IndexCmd
    IndexCmd -->|"Generate"| IndexFile
    IndexFile -->|"Query"| InjectCmd
    Standards -->|"Read"| InjectCmd
    InjectCmd -->|"Inject into"| Contexts
    Standards -->|"Push updates"| Sync
    Sync -->|"Update"| BaseProfiles
    BaseProfiles -.->|"Copy to"| Standards
```

**Key Principle:** Standards flow bidirectionally:
- **Discovery** - Projects surface new patterns
- **Injection** - Patterns inform development
- **Sync** - Projects push patterns to base installation
- **Inheritance** - New projects inherit accumulated wisdom

**Sources:** [CHANGELOG.md:24-27]()

### Standards vs Implementation

```mermaid
graph LR
    subgraph "What Agent OS Manages"
        M1["Pattern documentation<br/>.agent-os/standards/"]
        M2["Detection rules<br/>standards/index.yml"]
        M3["Profile inheritance<br/>config.yml"]
        M4["Context injection<br/>/inject-standards"]
    end
    
    subgraph "What AI Tools Manage"
        T1["Actual implementation<br/>Generated code"]
        T2["Task tracking<br/>Plan Mode todos"]
        T3["Test execution<br/>Native capabilities"]
        T4["Code organization<br/>Autonomous decisions"]
    end
    
    M4 -.->|"Informs"| T1
    M1 -.->|"Guides"| T4
```

Agent OS focuses on **what to build** (patterns, conventions, standards) while AI tools focus on **how to build it** (implementation, testing, organization).

**Sources:** [CHANGELOG.md:8-20]()

---

## Impact on User Workflow

The v3.0 shift changes how developers use Agent OS from a full-lifecycle framework to a standards enhancement tool.

### Workflow Comparison

| Stage | v2.x Workflow | v3.0 Workflow |
|-------|---------------|---------------|
| **Product Planning** | `/plan-product` creates mission/roadmap | Same - `/plan-product` unchanged |
| **Feature Specification** | `/shape-spec` → `/write-spec` → `spec.md` | `/shape-spec` enhances Plan Mode, no separate `spec.md` needed |
| **Task Breakdown** | `/create-tasks` creates `tasks.md` | Plan Mode creates native todo list |
| **Implementation** | `/implement-tasks` or `/orchestrate-tasks` | AI tool implements autonomously with injected standards |
| **Standards Management** | Manual standards editing | `/discover-standards` surfaces patterns, `/inject-standards` applies them |

**Sources:** [CHANGELOG.md:29-31](), [CHANGELOG.md:34-36]()

### Example: Feature Development in v3.0

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Shape as /shape-spec
    participant Inject as /inject-standards
    participant Plan as Plan Mode
    participant AI as AI Tool
    
    Dev->>Shape: Shape new feature
    Shape->>Inject: Get relevant standards
    Inject-->>Shape: Standards context
    Shape->>Plan: Launch with context
    Plan-->>Dev: Interactive planning
    Dev->>AI: Implement with Plan
    AI->>Inject: Request standards
    Inject-->>AI: Pattern guidance
    AI-->>Dev: Implementation complete
```

The developer uses Agent OS to enhance their AI tool's capabilities, not replace them.

**Sources:** [CHANGELOG.md:29-31]()

---

## Backward Compatibility Strategy

Version 3.0 maintains content compatibility while changing the command layer.

### What Transfers Unchanged

```mermaid
graph TB
    subgraph "v2.x Content (Preserved)"
        V2Standards[".agent-os/standards/*.md<br/>Pattern documentation"]
        V2Product[".agent-os/product/<br/>mission.md, roadmap.md"]
        V2Specs[".agent-os/specs/<br/>Feature specifications"]
    end
    
    subgraph "v3.0 Content (Same Format)"
        V3Standards[".agent-os/standards/*.md<br/>Enhanced with index.yml"]
        V3Product[".agent-os/product/<br/>Unchanged structure"]
        V3Specs[".agent-os/specs/<br/>Generated by Plan Mode"]
    end
    
    V2Standards -.->|"Direct transfer"| V3Standards
    V2Product -.->|"Direct transfer"| V3Product
    V2Specs -.->|"Compatible format"| V3Specs
```

**Preserved Content:**
- Standards markdown files (`.agent-os/standards/*.md`)
- Product documentation (`mission.md`, `roadmap.md`, `tech-stack.md`)
- Specification documents (content format remains compatible)

**New Files:**
- `standards/index.yml` (auto-generated by `/index-standards`)
- Simplified `config.yml` structure

**Sources:** [CHANGELOG.md:39-44]()

### What Requires Migration

| System | v2.x Implementation | v3.0 Implementation | Migration Path |
|--------|---------------------|---------------------|----------------|
| **Commands** | Multiple phase commands | Standards-focused commands | Learn new command set |
| **Configuration** | Profile inheritance in multiple files | Centralized in `config.yml` | Consolidate inheritance definitions |
| **Workflows** | Full scaffolding approach | Enhancement-focused approach | Adopt AI tool native capabilities |

**Sources:** [CHANGELOG.md:39-44]()

---

## Strategic Positioning

Version 3.0 positions Agent OS as a complementary tool in the AI coding ecosystem rather than a standalone framework.

### Market Position

```mermaid
graph TB
    subgraph "Full-Stack AI Development Tools"
        Claude["Claude Code<br/>Complete IDE integration"]
        Cursor["Cursor<br/>VS Code fork with AI"]
        Other["Other AI IDEs<br/>Emerging tools"]
    end
    
    subgraph "Agent OS v3.0: Enhancement Layer"
        Core["Standards Management<br/>Pattern Discovery<br/>Context Injection"]
    end
    
    subgraph "Developer"
        Dev["Developers using<br/>any AI coding tool"]
    end
    
    Dev --> Claude
    Dev --> Cursor
    Dev --> Other
    
    Core -.->|"Enhances"| Claude
    Core -.->|"Enhances"| Cursor
    Core -.->|"Enhances"| Other
```

**Key Positioning Statement:** Agent OS is tool-agnostic standards infrastructure that works with any AI coding assistant, enhancing their capabilities rather than competing with them.

**Sources:** [CHANGELOG.md:8-20]()

### Future-Proofing

By focusing on standards management, v3.0 remains relevant as AI tools continue evolving:

- **Tool-Independent** - Works with Claude Code, Cursor, or any future AI assistant
- **Focused Value** - Solves problems AI tools don't address (pattern discovery, contextual injection)
- **Modular Integration** - Each command provides standalone value
- **Learning System** - Standards improve over time through discovery and sync

**Sources:** [CHANGELOG.md:20-27]()

---

## Conclusion

The v3.0 philosophical shift represents a strategic maturation of Agent OS from attempting to provide complete development workflows to focusing on its unique value: intelligent standards management and contextual injection.

**Core Principle:** Enhance what AI tools do well; provide what they cannot.

This philosophy positions Agent OS as sustainable long-term infrastructure that grows more valuable as AI coding tools continue advancing, rather than competing with capabilities they handle better.

**Sources:** [CHANGELOG.md:6-44]()

---

# Page: Migration Guide

# Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This guide provides practical instructions for migrating from Agent OS v2.x to v3.0. It covers what changed, why it changed, what stays the same, and step-by-step migration procedures. For understanding the philosophical rationale behind v3.0's changes, see [v3.0 Philosophical Shift](#8.1). For a complete version history, see [Version History](#8.3).

---

## Overview of Changes

Agent OS v3.0 represents a fundamental shift in focus. While v1.x-v2.x provided complete scaffolding from product planning through implementation orchestration, v3.0 concentrates exclusively on what Agent OS does uniquely well: discovering patterns, managing standards, and injecting them intelligently into AI-driven development workflows.

### What Changed

**Removed functionality:**
- `/write-spec` command (replaced by AI tool Plan Mode)
- `/create-tasks` command (handled by AI tools)
- `/implement-tasks` command (handled by frontier models)
- `/orchestrate-tasks` command (handled by extended thinking/agent systems)
- Roles system (`roles/implementers.yml`, `roles/verifiers.yml`)
- Verification workflows (spec-verifier, backend-verifier, frontend-verifier)
- Task documentation generation
- Claude Code Skills integration (replaced by universal injection)

**Added functionality:**
- `/discover-standards` command
- `/inject-standards` command (replaces Skills approach)
- `standards/index.yml` automatic detection rules
- Sync script for standards management
- Enhanced `/shape-spec` that integrates with Plan Mode

**Architectural changes:**
- Profile inheritance now defined in `config.yml` instead of separate profile files
- Simplified installation process
- Commands work across all AI tools, not just Claude Code

### What Stayed the Same

Your existing content migrates directly to v3.0 without modification:
- Standards files (`standards/*.md`)
- Product documentation (`product/mission.md`, `product/roadmap.md`, `product/tech-stack.md`)
- Feature specifications (`specs/*/spec.md`)
- Directory structure (`.agent-os/`, `standards/`, `product/`, `specs/`)

Sources: [CHANGELOG.md:6-44]()

---

## Migration Decision Tree

**Diagram: Should You Migrate to v3.0?**

```mermaid
flowchart TD
    Start([Migration Decision]) --> Using{Currently using<br/>Agent OS v2.x?}
    
    Using -->|Yes| Satisfied{Satisfied with<br/>current workflow?}
    Using -->|No| NewProject[Start fresh with v3.0<br/>See Installation Guide]
    
    Satisfied -->|Yes| StayV2[Stay on v2.x<br/>Documentation remains available]
    Satisfied -->|No| CheckTools{Using modern<br/>AI tools?}
    
    CheckTools -->|Claude Code<br/>Plan Mode| Migrate[Migrate to v3.0<br/>Strong fit]
    CheckTools -->|Cursor with<br/>Composer| Migrate
    CheckTools -->|Other tools<br/>with planning| Migrate
    CheckTools -->|Basic AI chat<br/>only| Consider[Consider v3.0<br/>for standards management]
    
    Migrate --> BackupFirst[1. Backup existing setup<br/>2. Follow migration steps<br/>3. Test workflow]
    Consider --> BackupFirst
    
    StayV2 --> Monitor[Monitor for features<br/>you might need later]
```

Sources: [CHANGELOG.md:6-44]()

---

## Step-by-Step Migration Process

### Phase 1: Preparation

#### 1.1 Backup Your Current Installation

Before migrating, preserve your v2.x setup:

```bash
# Backup base installation
cp -r ~/agent-os ~/agent-os-v2-backup

# Backup project installation
cd /path/to/your/project
cp -r .agent-os .agent-os-v2-backup
```

#### 1.2 Document Current Workflow

Make notes about:
- Which commands you actively use
- Custom profiles or standards you've created
- Any scripts or integrations you've built
- Configuration in `~/agent-os/config.yml`

**Important configurations to note:**

| v2.x Config Field | Status in v3.0 | Action Required |
|-------------------|----------------|-----------------|
| `version` | Still used | Will be updated to `3.0` |
| `default_profile` | Still used | No change needed |
| `claude_code_commands` | Removed | Delete field |
| `use_claude_code_subagents` | Removed | Delete field |
| `standards_as_claude_code_skills` | Removed | Replace with `/inject-standards` |
| Profile inheritance fields | Moved to `config.yml` | See Phase 2 |

Sources: [CHANGELOG.md:33-36](), [CHANGELOG.md:78-111]()

### Phase 2: Base Installation Update

#### 2.1 Install v3.0 Base

Navigate to your home directory and run:

```bash
cd ~
curl -sSL https://raw.githubusercontent.com/buildermethods/agent-os/main/scripts/base-install.sh | bash
```

This will:
- Create new `~/agent-os/` directory structure
- Generate v3.0 `config.yml`
- Set up default profile with v3.0 standards
- Install new command files
- Install sync script

#### 2.2 Migrate Your Custom Standards

Copy your customized standards from the backup:

```bash
# Review differences first
diff -r ~/agent-os-v2-backup/standards/ ~/agent-os/profiles/default/standards/

# Selectively copy your custom standards
cp ~/agent-os-v2-backup/standards/custom-standard.md ~/agent-os/profiles/default/standards/
```

#### 2.3 Migrate Custom Profiles

If you had custom profiles in v2.x, they need restructuring:

**v2.x Structure:**
```
~/agent-os/profiles/rails/
├── profile.yml           # contained inherits_from
└── standards/
    └── rails-routing.md
```

**v3.0 Structure:**
```
~/agent-os/profiles/rails/
└── standards/
    └── rails-routing.md

# Inheritance now in ~/agent-os/config.yml:
# profiles:
#   rails:
#     inherits_from: default
```

**Migration script for profile configuration:**

```bash
# Extract inheritance info from old profile.yml
OLD_PROFILE_DIR=~/agent-os-v2-backup/profiles/rails
if [ -f "$OLD_PROFILE_DIR/profile.yml" ]; then
    # Note the inherits_from value, you'll add it to config.yml manually
    grep "inherits_from:" "$OLD_PROFILE_DIR/profile.yml"
fi

# Copy standards
cp -r "$OLD_PROFILE_DIR/standards/" ~/agent-os/profiles/rails/standards/
```

Then manually edit `~/agent-os/config.yml`:

```yaml
version: 3.0
default_profile: rails

profiles:
  rails:
    inherits_from: default
    description: "Rails-specific conventions"
```

Sources: [CHANGELOG.md:33-36]()

### Phase 3: Project Migration

#### 3.1 Install v3.0 in Project

Navigate to your project and run the project installation:

```bash
cd /path/to/your/project
~/agent-os/scripts/project-install.sh
```

This will:
- Detect existing `.agent-os/` directory
- Offer to preserve or replace contents
- Copy v3.0 commands to `.claude/commands/agent-os/`
- Generate new `standards/index.yml`

#### 3.2 Preserve Your Content

The installer preserves:
- `.agent-os/product/` (mission, roadmap, tech-stack)
- `.agent-os/specs/` (all feature specifications)
- `.agent-os/standards/` (if you choose to keep existing)

Verify nothing was lost:

```bash
# Check product documentation
ls -la .agent-os/product/

# Check specs
ls -la .agent-os/specs/

# Check standards
ls -la .agent-os/standards/
```

#### 3.3 Generate Standards Index

Run the new indexing command:

```bash
# In Claude Code, Cursor, or your AI tool
/index-standards
```

This creates `.agent-os/standards/index.yml` with automatic detection rules for your standards.

Sources: [CHANGELOG.md:24-28]()

### Phase 4: Workflow Migration

#### 4.1 Command Mapping

**Diagram: v2.x to v3.0 Command Migration**

```mermaid
graph LR
    subgraph "v2.x Commands"
        V2Plan["/plan-product"]
        V2Shape["/shape-spec"]
        V2Write["/write-spec"]
        V2Create["/create-tasks"]
        V2Impl["/implement-tasks"]
        V2Orch["/orchestrate-tasks"]
    end
    
    subgraph "v3.0 Commands"
        V3Plan["/plan-product"]
        V3Discover["/discover-standards"]
        V3Shape["/shape-spec<br/>(enhanced)"]
        V3Inject["/inject-standards"]
        V3Index["/index-standards"]
    end
    
    subgraph "AI Tool Features"
        PlanMode["Plan Mode<br/>(Claude/Cursor)"]
        ExtThink["Extended Thinking<br/>Task Breakdown"]
        FrontierImpl["Frontier Models<br/>Implementation"]
    end
    
    V2Plan -->|"Kept, no changes"| V3Plan
    V2Shape -->|"Enhanced version"| V3Shape
    V2Write -.->|"Replaced by"| PlanMode
    V2Create -.->|"Replaced by"| ExtThink
    V2Impl -.->|"Replaced by"| FrontierImpl
    V2Orch -.->|"Replaced by"| FrontierImpl
    
    V3Shape -->|"Calls internally"| V3Inject
    V3Discover -->|"Creates"| Standards["standards/*.md"]
    Standards -->|"Indexed by"| V3Index
    V3Index -->|"Creates"| IndexYML["standards/index.yml"]
    IndexYML -->|"Used by"| V3Inject
```

Sources: [CHANGELOG.md:14-20]()

#### 4.2 Workflow Translation Table

| v2.x Workflow | v3.0 Equivalent | Notes |
|---------------|-----------------|-------|
| `/plan-product` | `/plan-product` | No changes |
| `/shape-spec` → `/write-spec` | `/shape-spec` → Plan Mode | Shape gathers context, then use Plan Mode directly |
| `/create-tasks` on spec | Plan Mode auto-generates tasks | Most AI tools now do this automatically |
| `/implement-tasks` | Direct AI tool implementation | Use Cursor Composer, Claude Code, etc. |
| `/orchestrate-tasks` with subagents | Extended Thinking / Multi-agent tools | Modern AI tools handle orchestration |
| Inspect Skills in Claude Code | `/inject-standards --mode=explicit` | Inject into any context |
| Enable Skills mode | Use `/inject-standards` in any tool | Works with any AI tool, not just Claude Code |

#### 4.3 Updated Development Flow

**Before (v2.x):**
```
/plan-product → /shape-spec → /write-spec → /create-tasks → /implement-tasks
```

**After (v3.0):**
```
/plan-product → /shape-spec → [Use Plan Mode] → [Implement with /inject-standards]
```

**Detailed new flow:**

1. **Product Planning** (unchanged)
   ```
   /plan-product
   # Creates mission.md, roadmap.md, tech-stack.md
   ```

2. **Standards Discovery** (new)
   ```
   /discover-standards
   # Analyzes codebase, creates standards/*.md
   
   /index-standards
   # Generates standards/index.yml for smart injection
   ```

3. **Spec Shaping** (enhanced)
   ```
   /shape-spec
   # Gathers context, asks questions, prepares requirements
   # Internally calls /inject-standards for relevant patterns
   ```

4. **Spec Writing** (now external)
   ```
   # Use Plan Mode in Claude Code, Cursor, or your AI tool
   # Reference the requirements.md from /shape-spec
   ```

5. **Implementation** (now external with standards injection)
   ```
   # When implementing, inject relevant standards:
   /inject-standards
   
   # Or use auto-suggest mode in any conversation:
   /inject-standards --mode=auto
   ```

Sources: [CHANGELOG.md:29-32]()

### Phase 5: Skills to Injection Migration

If you were using Claude Code Skills in v2.x, you need to change your approach:

#### 5.1 Old Skills Approach (v2.x)

```yaml
# config.yml (v2.x)
standards_as_claude_code_skills: true
```

This would:
- Convert each standard to a Claude Code Skill
- Claude Code would auto-inject based on its detection
- Only worked in Claude Code

#### 5.2 New Injection Approach (v3.0)

```bash
# Explicit injection for specific contexts
/inject-standards --standards="api-design, error-handling"

# Auto-suggest based on current context
/inject-standards --mode=auto

# For Claude Code Skills specifically
/inject-standards --mode=explicit --standards="backend-patterns" --format=skill
```

**Key differences:**

| Aspect | v2.x Skills | v3.0 Injection |
|--------|------------|----------------|
| Tool support | Claude Code only | Any AI tool |
| Context | Claude Skills | Any prompt/conversation |
| Selection | Automatic by Claude | Auto-suggest or explicit |
| Format | Skill reference | Full content or reference |
| Customization | Limited | Highly flexible |

#### 5.3 Converting Existing Skills Usage

**Example migration:**

```bash
# v2.x: Skills were automatically available
# You would just reference them by name in Claude Code

# v3.0: Explicitly inject when needed
/inject-standards --mode=auto
# This analyzes context and suggests relevant standards

# Or for a specific task:
/inject-standards --standards="testing-practices, code-style"
```

Sources: [CHANGELOG.md:78-85]()

### Phase 6: Verification

#### 6.1 Test New Commands

Verify each command works:

```bash
# Test discovery
/discover-standards
# Should analyze codebase and offer to create standards

# Test indexing
/index-standards
# Should rebuild standards/index.yml

# Test injection in auto mode
/inject-standards --mode=auto
# Should suggest relevant standards based on context

# Test injection in explicit mode
/inject-standards --standards="api-design"
# Should inject the specified standard

# Test spec shaping
/shape-spec
# Should gather context and prepare for Plan Mode
```

#### 6.2 Verify File Structure

```bash
# Check base installation
ls -la ~/agent-os/
# Should see: config.yml, profiles/, commands/, scripts/

# Check project installation
ls -la .agent-os/
# Should see: standards/, product/, specs/, standards/index.yml

# Check commands
ls -la .claude/commands/agent-os/
# Should see: discover-standards.md, inject-standards.md, etc.
```

#### 6.3 Test with Real Feature

Try implementing a small feature using the new workflow:

1. Run `/shape-spec` for a simple feature
2. Use Plan Mode to write the specification
3. Use `/inject-standards --mode=auto` during implementation
4. Verify standards are properly suggested and injected

Sources: [CHANGELOG.md:6-44]()

---

## Breaking Changes and Compatibility

### Removed Configuration Fields

These `config.yml` fields are no longer recognized:

| Field | Replacement | Migration Action |
|-------|-------------|------------------|
| `claude_code_commands` | Always installed | Remove from config |
| `use_claude_code_subagents` | N/A (AI tool handles) | Remove from config |
| `agent_os_commands` | Always installed | Remove from config |
| `standards_as_claude_code_skills` | `/inject-standards` | Remove, use command instead |

**Automated cleanup:**

```bash
# Run this in your base installation
cd ~/agent-os
sed -i.bak '/claude_code_commands:/d' config.yml
sed -i.bak '/use_claude_code_subagents:/d' config.yml
sed -i.bak '/agent_os_commands:/d' config.yml
sed -i.bak '/standards_as_claude_code_skills:/d' config.yml
```

### Removed Commands

These commands no longer exist:

```bash
# v2.x commands that are gone in v3.0
/write-spec          # Use Plan Mode instead
/create-tasks        # AI tools handle this
/implement-tasks     # Implement directly with AI tool
/orchestrate-tasks   # Extended thinking handles this
/improve-skills      # Skills system removed
```

### Removed Directory Structures

```bash
# These no longer exist:
.agent-os/roles/                    # Roles system removed
.agent-os/roles/implementers.yml    # No longer needed
.agent-os/roles/verifiers.yml       # No longer needed

# These command subdirectories are gone:
.claude/commands/agent-os/multi-agent/   # Unified into single command set
.claude/commands/agent-os/single-agent/  # Unified into single command set
```

### Removed Subagents

If you had custom Claude Code subagents from v2.x, they may no longer be needed:

| v2.x Subagent | v3.0 Status | Alternative |
|---------------|-------------|-------------|
| `spec-writer` | Removed | Use Plan Mode |
| `spec-verifier` | Removed | Manual review or AI tool verification |
| `task-creator` | Removed | AI tool task generation |
| `implementer-*` | Removed | Direct AI tool implementation |
| `verifier-*` | Removed | Test suites + manual review |
| `project-manager` | Removed | AI tool task tracking |

Sources: [CHANGELOG.md:112-150]()

---

## Common Migration Issues

### Issue 1: Missing Commands

**Symptom:** Running old commands like `/write-spec` produces "command not found."

**Solution:**
```bash
# Verify you ran project installation
~/agent-os/scripts/project-install.sh

# Check commands directory
ls -la .claude/commands/agent-os/
```

### Issue 2: Standards Not Found

**Symptom:** `/inject-standards` reports "No standards found."

**Solution:**
```bash
# Verify standards directory exists
ls -la .agent-os/standards/

# Rebuild index
/index-standards

# Verify index was created
cat .agent-os/standards/index.yml
```

### Issue 3: Profile Inheritance Not Working

**Symptom:** Project installation doesn't include parent profile standards.

**Solution:**
```bash
# Check base config.yml structure
cat ~/agent-os/config.yml

# Should look like:
# profiles:
#   your-profile:
#     inherits_from: default

# Re-run project installation
~/agent-os/scripts/project-install.sh
```

### Issue 4: Old Config Fields Cause Warnings

**Symptom:** Installation scripts show warnings about unknown config fields.

**Solution:**
```bash
# Clean up old fields (backup first)
cp ~/agent-os/config.yml ~/agent-os/config.yml.backup

# Edit config.yml and remove:
# - claude_code_commands
# - use_claude_code_subagents
# - agent_os_commands
# - standards_as_claude_code_skills
```

Sources: [CHANGELOG.md:33-36](), [CHANGELOG.md:94-111]()

---

## Rollback Procedure

If you need to revert to v2.x:

### 1. Restore Base Installation

```bash
# Remove v3.0 installation
rm -rf ~/agent-os

# Restore v2.x backup
cp -r ~/agent-os-v2-backup ~/agent-os
```

### 2. Restore Project Installation

```bash
cd /path/to/your/project

# Remove v3.0 installation
rm -rf .agent-os
rm -rf .claude/commands/agent-os

# Restore v2.x backup
cp -r .agent-os-v2-backup .agent-os
cp -r .claude-v2-backup/.claude .
```

### 3. Verify Restoration

```bash
# Check version
cat ~/agent-os/config.yml | grep version
# Should show: version: 2.1.1 (or your v2.x version)

# Test v2.x commands
/write-spec --help
```

---

## Migration Checklist

Use this checklist to track your migration:

**Pre-Migration:**
- [ ] Backup base installation (`~/agent-os` → `~/agent-os-v2-backup`)
- [ ] Backup project installation (`.agent-os` → `.agent-os-v2-backup`)
- [ ] Document current workflow and commands you use
- [ ] Note custom profiles and their inheritance
- [ ] Save custom standards list

**Base Installation:**
- [ ] Install v3.0 base (`base-install.sh`)
- [ ] Copy custom standards to new location
- [ ] Migrate profile definitions to `config.yml`
- [ ] Verify `config.yml` structure
- [ ] Test base installation integrity

**Project Installation:**
- [ ] Run project installation (`project-install.sh`)
- [ ] Verify `.agent-os/product/` preserved
- [ ] Verify `.agent-os/specs/` preserved
- [ ] Verify `.agent-os/standards/` present
- [ ] Generate `standards/index.yml` with `/index-standards`
- [ ] Verify `.claude/commands/agent-os/` has new commands

**Workflow Updates:**
- [ ] Replace `/write-spec` usage with Plan Mode
- [ ] Replace Skills mode with `/inject-standards`
- [ ] Update any custom scripts referencing old commands
- [ ] Test `/discover-standards` on codebase
- [ ] Test `/inject-standards --mode=auto`
- [ ] Test `/shape-spec` with Plan Mode integration

**Verification:**
- [ ] All commands execute without errors
- [ ] Standards inject correctly
- [ ] Index file contains all standards
- [ ] Profile inheritance resolves correctly
- [ ] Product documentation accessible
- [ ] Existing specs readable
- [ ] Test full workflow on small feature

**Cleanup:**
- [ ] Remove backup directories (after confirming success)
- [ ] Remove old config fields
- [ ] Archive v2.x documentation (if desired)
- [ ] Update team documentation with v3.0 workflow

Sources: [CHANGELOG.md:6-44]()

---

## Post-Migration Best Practices

### 1. Leverage Standards Discovery

Unlike v2.x, v3.0 emphasizes discovering patterns from your codebase:

```bash
# Periodically analyze your codebase
/discover-standards

# Review and refine the suggested standards
# Add them to your standards/ directory

# Rebuild index to make them injectable
/index-standards
```

### 2. Use Context-Aware Injection

Instead of loading all standards upfront:

```bash
# Let Agent OS suggest relevant standards
/inject-standards --mode=auto

# This analyzes your current context (file, conversation, etc.)
# and suggests only relevant standards
```

### 3. Integrate with Plan Mode

When creating specifications:

```bash
# First, gather context with Agent OS
/shape-spec

# Then use your AI tool's Plan Mode
# Reference the requirements.md that /shape-spec created

# During planning, inject standards as needed
/inject-standards --mode=auto
```

### 4. Sync Standards Back to Base

New standards discovered in projects can be shared:

```bash
# From project directory, sync new standards to base
~/agent-os/scripts/sync-standards.sh

# This makes them available for future projects
```

### 5. Customize Per Project

Projects can have unique standards:

```bash
# Add project-specific standards
echo "# Project-Specific Pattern" > .agent-os/standards/custom-pattern.md

# Rebuild index
/index-standards

# These standards are project-specific and won't affect base installation
```

Sources: [CHANGELOG.md:24-32]()

---

## Getting Help

If you encounter issues during migration:

1. **Check the v3.0 documentation:** https://buildermethods.com/agent-os
2. **Review Version History:** See [Version History](#8.3) for detailed changes
3. **Understand the philosophy:** See [v3.0 Philosophical Shift](#8.1)
4. **Reference command documentation:** See [Command Reference](#6)
5. **Join the community:** See [Getting Involved](#10.1)

**Common resources:**
- [Installation and Setup](#3) - Installation procedures
- [Standards System](#4) - How standards work in v3.0
- [Development Workflow](#5) - Using v3.0 in practice
- [Configuration Reference](#9.1) - Complete config.yml documentation

Sources: [CHANGELOG.md:1-485]()

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



## Purpose and Scope

This page provides a complete chronological history of Agent OS releases, documenting key changes, architectural shifts, and feature additions from version 1.0.0 (July 2025) through version 3.0 (January 2026). Each version entry includes the release date, major changes, and references to affected components.

For understanding the strategic reasoning behind the v3.0 changes, see [v3.0 Philosophical Shift](#8.1). For practical upgrade instructions between versions, see [Migration Guide](#8.2).

## Version Timeline Overview

```mermaid
timeline
    title Agent OS Version Timeline (2025-2026)
    section 2025 Q3
        Jul 21 : v1.0.0 : Initial Release
        Jul 29 : v1.1.0 : Context Optimization
        Jul 29 : v1.2.0 : Claude Code Subagents
        Aug 01 : v1.3.0 : Pre-flight System
        Aug 02 : v1.3.1 : Date-Checker Subagent
    section 2025 Q3-Q4
        Aug 17 : v1.4.0 : Two-Tier Installation
        Aug 18 : v1.4.1 : Recap System
        Aug 24 : v1.4.2 : Three-Phase Execution
    section 2025 Q4
        Oct 07 : v2.0.0 : Dual-Mode Architecture
        Oct 08 : v2.0.1 : Installation Fixes
        Oct 09 : v2.0.2 : Agent Improvements
        Oct 10 : v2.0.3 : Test Optimization
        Oct 14 : v2.0.4 : Multi-Agent Fixes
        Oct 16 : v2.0.5 : Base Update Options
    section 2025 Q4
        Oct 21 : v2.1.0 : Skills & Config Overhaul
        Oct 29 : v2.1.1 : Documentation Cleanup
    section 2026 Q1
        Jan 20 : v3.0 : Standards-Focused Architecture
```

**Sources:** [CHANGELOG.md:1-485]()

## Version 3.x Series

### Version 3.0 (2026-01-20)

Version 3.0 represents a major architectural shift, refocusing Agent OS on standards management while deferring spec writing, task breakdown, and implementation orchestration to modern AI tools.

#### Key Architectural Changes

| Component | v2.x Approach | v3.0 Approach |
|-----------|---------------|---------------|
| Spec Writing | `/write-spec` command | Plan Mode (Claude Code, Cursor) |
| Task Breakdown | `/create-tasks` command | AI tools handle automatically |
| Implementation | `/implement-tasks`, `/orchestrate-tasks` | Frontier models delegate on their own |
| Standards Management | Basic injection | **Core focus**: discover, index, inject |
| Profile Configuration | Separate inheritance files | Centralized in `config.yml` |

#### New Commands and Files

**New commands:**
- `/discover-standards` - Analyzes codebase to surface and create standards
- `/inject-standards` - Context-aware standards injection using `index.yml`
- `/index-standards` - Catalogs standards with automatic detection rules
- `/shape-spec` - Enhances Plan Mode with targeted questions and standards

**New file structures:**
- `.agent-os/standards/index.yml` - Standards catalog with detection rules
- `.agent-os/product/` - Mission, roadmap, tech stack documentation
- `.agent-os/specs/` - Specifications created via Plan Mode

**Configuration changes:**
- Profile inheritance defined in [config.yml]() instead of separate files
- Product planning uses `AskUserQuestion` tool integration

```mermaid
graph TD
    subgraph "v3.0 Command Flow"
        DiscoverCmd["/discover-standards"]
        IndexCmd["/index-standards"]
        InjectCmd["/inject-standards"]
        ShapeCmd["/shape-spec"]
        PlanCmd["/plan-product"]
    end
    
    subgraph "File System Changes"
        IndexYML[".agent-os/standards/index.yml"]
        StdMD[".agent-os/standards/*.md"]
        ProductDir[".agent-os/product/"]
        SpecsDir[".agent-os/specs/"]
    end
    
    subgraph "Removed in v3.0"
        WriteSpec["/write-spec"]
        CreateTasks["/create-tasks"]
        ImplTasks["/implement-tasks"]
        OrchTasks["/orchestrate-tasks"]
    end
    
    DiscoverCmd -->|creates| StdMD
    IndexCmd -->|generates| IndexYML
    InjectCmd -->|reads| IndexYML
    InjectCmd -->|reads| StdMD
    ShapeCmd -->|uses| InjectCmd
    ShapeCmd -->|creates| SpecsDir
    PlanCmd -->|creates| ProductDir
    
    WriteSpec -.->|deprecated| ShapeCmd
    CreateTasks -.->|deprecated| ShapeCmd
    ImplTasks -.->|removed| External["AI Tools Handle"]
    OrchTasks -.->|removed| External
```

**Sources:** [CHANGELOG.md:6-44]()

## Version 2.x Series

### Version 2.1.1 (2025-10-29)

Minor documentation and naming cleanup release.

**Changes:**
- Replaced 'spec-researcher' references with 'spec-shaper'
- Clarified `--dry-run` output messaging
- Tightened `spec.md` template for brevity
- Tweaked `create-task-list` workflow
- Removed 12-item limit on roadmap planning

**Sources:** [CHANGELOG.md:46-52]()

### Version 2.1.0 (2025-10-21)

Major restructuring of configuration system and workflow phases.

#### Claude Code Skills Support

New configuration option `standards_as_claude_code_skills` converts standards into Claude Skills format instead of injecting references. Includes new `improve-skills` command for optimizing skill descriptions.

#### Configuration Overhaul

Replaced "single-agent mode" and "multi-agent mode" with flexible boolean options:

```yaml
# config.yml structure (v2.1.0)
claude_code_commands: true/false
use_claude_code_subagents: true/false
agent_os_commands: true/false
standards_as_claude_code_skills: true/false
```

#### Six-Phase Development Model

Expanded from 4 to 6 distinct phases:

| Phase | Command | Purpose |
|-------|---------|---------|
| 1 | `plan-product` | Product mission & roadmap |
| 2 | `shape-spec` | Requirements shaping with clarifying questions |
| 3 | `write-spec` | Formalize spec.md from requirements |
| 4 | `create-tasks` | Break spec into task list |
| 5 | `implement-tasks` | Single-agent implementation |
| 6 | `orchestrate-tasks` | Multi-agent orchestration with fine-grain control |

#### Removed Features

- "Roles" system (`roles/implementers.yml`, `roles/verifiers.yml`)
- Spec verification bloat
- Per-task documentation requirements
- Specialized verifier agents (backend-verifier, frontend-verifier)

```mermaid
graph LR
    subgraph "v2.1.0 Config Structure"
        ConfigYML["config.yml"]
        CCCommands["claude_code_commands"]
        CCSubagents["use_claude_code_subagents"]
        AOCommands["agent_os_commands"]
        CCSkills["standards_as_claude_code_skills"]
    end
    
    subgraph "Removed in v2.1.0"
        RolesDir["roles/"]
        Implementers["roles/implementers.yml"]
        Verifiers["roles/verifiers.yml"]
        ModeSubdirs["commands/multi-agent/<br>commands/single-agent/"]
    end
    
    ConfigYML --> CCCommands
    ConfigYML --> CCSubagents
    ConfigYML --> AOCommands
    ConfigYML --> CCSkills
    
    RolesDir -.->|deprecated| ConfigYML
    ModeSubdirs -.->|simplified| ConfigYML
```

**Sources:** [CHANGELOG.md:54-158]()

### Version 2.0.5 (2025-10-16)

Added "Full update" option to base installation updates for easier version upgrades without losing custom profiles. Updates `config.yml` version number dynamically.

**Sources:** [CHANGELOG.md:160-164]()

### Version 2.0.4 (2025-10-14)

Bug fixes for multi-agent mode installation and instruction clarifications.

**Sources:** [CHANGELOG.md:166-170]()

### Version 2.0.3 (2025-10-10)

Optimized test writing and execution to improve speed and token usage. Updated Claude Code agents to use 'inherit' model setting instead of hard-coded 'opus'.

**Sources:** [CHANGELOG.md:172-177]()

### Version 2.0.2 (2025-10-09)

Multiple workflow and file location fixes for Claude Code integration.

**Sources:** [CHANGELOG.md:179-186]()

### Version 2.0.1 (2025-10-08)

Fixed bash compatibility issues in installation scripts for stricter bash environments with `set -e` enabled.

**Affected files:**
- [scripts/project-install.sh]()
- [scripts/project-update.sh]()
- [scripts/common-functions.sh]()

**Sources:** [CHANGELOG.md:188-194]()

### Version 2.0.0 (2025-10-07)

First major version introducing dual-mode architecture supporting both multi-agent tools (Claude Code) and single-agent tools (Cursor, etc.).

#### Dual-Mode Architecture

```mermaid
graph TB
    subgraph "v2.0.0 Dual-Mode System"
        BaseInstall["base-install.sh"]
        ProjectInstall["project-install.sh"]
        ConfigYML["config.yml"]
    end
    
    subgraph "Multi-Agent Mode"
        CCCommands[".claude/commands/"]
        CCAgents[".claude/agents/"]
        MultiAgentFlow["Delegate to subagents"]
    end
    
    subgraph "Single-Agent Mode"
        CursorCommands[".cursorrules"]
        SingleAgentFlow["Main agent execution"]
    end
    
    ConfigYML -->|claude_code: true| MultiAgentFlow
    ConfigYML -->|cursor: true| SingleAgentFlow
    ProjectInstall -->|installs| CCCommands
    ProjectInstall -->|installs| CCAgents
    ProjectInstall -->|installs| CursorCommands
    
    BaseInstall -->|creates| ConfigYML
    BaseInstall -->|runs| ProjectInstall
```

**Sources:** [CHANGELOG.md:196-208]()

## Version 1.x Series

### Version 1.4.2 (2025-08-24)

Enforced full three-phase task execution pattern (pre-execution, execution loop, post-execution).

**Changed files:**
- [instructions/core/execute-tasks.md]() - Strict three-phase requirement
- [instructions/core/complete-tasks.md]() → [instructions/core/post-execution-tasks.md]() - Renamed and improved

**Sources:** [CHANGELOG.md:210-219]()

### Version 1.4.1 (2025-08-18)

Introduced "Recaps" system to replace `decisions.md`, providing changelog-like summaries of completed features.

**New components:**
- Project-manager subagent for Claude Code
- Recap generation in [instructions/core/complete-tasks.md]()
- Enhanced task completion validation

**Removed:**
- [.agent-os/product/decisions.md]()

**Sources:** [CHANGELOG.md:221-245]()

### Version 1.4.0 (2025-08-17)

**Major architectural milestone** introducing the two-tier installation model that persists through v3.0.

#### Two-Tier Installation Architecture

```mermaid
graph TD
    subgraph "Base Installation ~/agent-os/"
        BaseSetup["setup/base.sh"]
        BaseConfig["config.yml"]
        BaseProfiles["profiles/"]
        BaseStandards["standards/"]
        BaseInstructions["instructions/"]
    end
    
    subgraph "Project Installation .agent-os/"
        ProjSetup["setup/project.sh"]
        ProjStandards[".agent-os/standards/"]
        ProjInstructions[".agent-os/instructions/"]
        ProjCommands[".claude/commands/"]
        ProjAgents[".claude/agents/"]
    end
    
    subgraph "Installation Modes"
        WithBase["With base install"]
        NoBase["--no-base flag"]
    end
    
    BaseSetup -->|creates| BaseConfig
    BaseSetup -->|creates| BaseProfiles
    BaseSetup -->|creates| BaseStandards
    
    WithBase -->|copies from| BaseProfiles
    WithBase -->|copies from| BaseStandards
    NoBase -->|downloads from| GitHub["github.com/buildermethods/agent-os"]
    
    ProjSetup -->|creates| ProjStandards
    ProjSetup -->|creates| ProjInstructions
    ProjSetup -->|creates| ProjCommands
```

#### Project Types System

New profile inheritance mechanism allowing different standards per project type:

**Configuration structure:**
```yaml
# ~/agent-os/config.yml (v1.4.0)
version: "1.4.0"
default_project_type: "default"
project_types:
  ruby-on-rails:
    path: "~/agent-os/.agent-os/profiles/rails"
  python-django:
    path: "~/agent-os/.agent-os/profiles/django"
```

**Installation with project type:**
```bash
~/.agent-os/setup/project.sh --project-type=ruby-on-rails
```

#### Self-Contained Project Installations

Key benefits:
- All files in `.agent-os/` (no external references)
- Committable to version control for team access
- Per-project customization of standards
- Reliable command execution without system dependencies

**Sources:** [CHANGELOG.md:247-335]()

### Version 1.3.1 (2025-08-02)

Added specialized `date-checker` subagent for accurate date determination using file system timestamps.

**New subagent:**
- [.claude/agents/date-checker.md]()

**Updated:**
- [instructions/core/create-spec.md]() - Simplified date determination logic by delegating to subagent

**Sources:** [CHANGELOG.md:337-355]()

### Version 1.3.0 (2025-08-01)

Introduced pre-flight check system and reorganized instruction file structure.

#### New Directory Structure

```
instructions/
├── core/
│   ├── plan-product.md
│   ├── create-spec.md
│   ├── execute-tasks.md
│   ├── execute-task.md
│   └── analyze-product.md
└── meta/
    └── pre-flight.md
```

#### Pre-flight Check Pattern

Centralized agent detection in [instructions/meta/pre-flight.md]() replacing manual checks throughout instruction files.

**Removed:**
- [CLAUDE.md]() - Configuration moved to pre-flight system
- Verbose `<ai_meta>` and `<step_metadata>` XML blocks

**Sources:** [CHANGELOG.md:357-381]()

### Version 1.2.0 (2025-07-29)

First introduction of Claude Code specialized subagents for improved context efficiency.

#### New Subagents

| Subagent | File | Purpose | Minimal Toolset |
|----------|------|---------|-----------------|
| test-runner | `.claude/agents/test-runner.md` | Test execution and failure analysis | Bash, Read, Grep, Glob |
| context-fetcher | `.claude/agents/context-fetcher.md` | File retrieval with duplication checking | Read, Grep |
| git-workflow | `.claude/agents/git-workflow.md` | Git operations, branches, commits, PRs | Bash, Git |
| file-creator | `.claude/agents/file-creator.md` | File/directory creation with templates | Write, Bash |

#### Agent Detection Pattern

```markdown
# At process start
IF claude_code_available:
  SET has_test_runner = true
  SET has_context_fetcher = true
  SET has_git_workflow = true
  SET has_file_creator = true
ELSE:
  SET has_test_runner = false
  # ... etc
END
```

**Setup script changes:**
- [setup/setup-claude-code.sh]() - Downloads agents to `~/.claude/agents/`

**Sources:** [CHANGELOG.md:383-415]()

### Version 1.1.0 (2025-07-29)

Major context optimization release introducing "lite" file versions and conditional loading.

#### New File Types

- `mission-lite.md` - Condensed product mission for efficient context usage
- `spec-lite.md` - Condensed spec summaries
- Language-specific code style guides:
  - [standards/code-style/css-style.md]()
  - [standards/code-style/html-style.md]()
  - [standards/code-style/javascript-style.md]()

#### Task Execution Refactoring

New file structure:
- [instructions/core/execute-task.md]() - Individual task execution with TDD workflow
- [instructions/core/execute-tasks.md]() - Loop calling `execute-task.md` for each parent task

#### Context Efficiency Improvements

- Conditional loading blocks to prevent duplicate context
- Context-aware file loading throughout all instruction files
- 60-80% reduction in context usage
- Selective reading of relevant documentation sections

**Sources:** [CHANGELOG.md:417-453]()

### Version 1.0.0 (2025-07-21)

Initial release of Agent OS framework.

#### Core Instruction Files

```mermaid
graph LR
    subgraph "v1.0.0 Core Instructions"
        PlanProduct["instructions/plan-product.md"]
        CreateSpec["instructions/create-spec.md"]
        ExecuteTasks["instructions/execute-tasks.md"]
        AnalyzeProduct["instructions/analyze-product.md"]
    end
    
    subgraph "Standards Files"
        TechStack["standards/tech-stack.md"]
        CodeStyle["standards/code-style.md"]
        BestPractices["standards/best-practices.md"]
    end
    
    subgraph "Product Documentation"
        Mission[".agent-os/product/mission.md"]
        Roadmap[".agent-os/product/roadmap.md"]
        Decisions[".agent-os/product/decisions.md"]
        TechStackDoc[".agent-os/product/tech-stack.md"]
    end
    
    PlanProduct -->|creates| Mission
    PlanProduct -->|creates| Roadmap
    PlanProduct -->|creates| TechStackDoc
    CreateSpec -->|uses| Standards
    ExecuteTasks -->|follows| CodeStyle
    ExecuteTasks -->|follows| BestPractices
```

#### Initial Feature Set

**Core workflows:**
- Product initialization with mission and roadmap
- Feature specification creation
- Task execution with TDD workflow
- Existing codebase analysis

**Integration support:**
- Claude Code
- Cursor

**Setup scripts:**
- Basic installation script
- Integration-specific setup scripts

**Sources:** [CHANGELOG.md:455-484]()

## Feature Evolution Across Versions

```mermaid
graph TD
    subgraph "Installation Model Evolution"
        V1_0["v1.0.0: Single install"]
        V1_4["v1.4.0: Two-tier model"]
        V2_0["v2.0.0: Dual-mode support"]
        V3_0["v3.0: Simplified config"]
    end
    
    subgraph "Standards System Evolution"
        V1_Basic["v1.0.0: Basic standards files"]
        V1_Lite["v1.1.0: Lite versions"]
        V2_Skills["v2.1.0: Claude Skills option"]
        V3_Discovery["v3.0: Discovery & injection"]
    end
    
    subgraph "Workflow Phases Evolution"
        V1_4Phases["v1.0.0: 4 phases"]
        V2_6Phases["v2.1.0: 6 phases"]
        V3_Core["v3.0: 4 core commands"]
    end
    
    subgraph "Context Efficiency Evolution"
        V1_Full["v1.0.0: Full context"]
        V1_Conditional["v1.1.0: Conditional loading"]
        V1_Subagents["v1.2.0: Specialized subagents"]
        V3_Index["v3.0: index.yml rules"]
    end
    
    V1_0 --> V1_4 --> V2_0 --> V3_0
    V1_Basic --> V1_Lite --> V2_Skills --> V3_Discovery
    V1_4Phases --> V2_6Phases --> V3_Core
    V1_Full --> V1_Conditional --> V1_Subagents --> V3_Index
```

**Sources:** [CHANGELOG.md:1-485]()

## Version-to-File System Mapping

| Version | Key Files Introduced | Key Files Removed |
|---------|---------------------|-------------------|
| v1.0.0 | `instructions/*.md`, `standards/*.md`, `.agent-os/product/*.md` | - |
| v1.1.0 | `mission-lite.md`, `spec-lite.md`, `execute-task.md` | - |
| v1.2.0 | `.claude/agents/*.md` (test-runner, context-fetcher, git-workflow, file-creator) | - |
| v1.3.0 | `instructions/core/*.md`, `instructions/meta/pre-flight.md` | `CLAUDE.md` |
| v1.3.1 | `.claude/agents/date-checker.md` | - |
| v1.4.0 | `config.yml`, `setup/base.sh`, `setup/project.sh`, `profiles/*/` | `setup.sh`, `setup-claude-code.sh` |
| v1.4.1 | Recap system in `complete-tasks.md` | `.agent-os/product/decisions.md` |
| v1.4.2 | `post-execution-tasks.md` | `complete-tasks.md` (renamed) |
| v2.0.0 | Dual-mode command structure | - |
| v2.1.0 | `improve-skills` command, 6-phase workflow | `roles/*.yml` |
| v3.0 | `discover-standards`, `inject-standards`, `index-standards`, `shape-spec`, `.agent-os/standards/index.yml` | `write-spec`, `create-tasks`, `implement-tasks`, `orchestrate-tasks` |

**Sources:** [CHANGELOG.md:1-485]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yml](config.yml)
- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



## Purpose and Scope

This section provides reference documentation for Agent OS, including version history, licensing information, and configuration file specifications. Use this section to understand:

- The versioning scheme and how Agent OS evolves over time
- Major changes between versions and upgrade considerations
- License terms for using and distributing Agent OS
- Configuration file structure and options

For detailed version history and changelog, see [Version History](#8.1). For complete license terms, see [License](#8.2).

---

## Versioning Scheme

Agent OS follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) and maintains its changelog according to [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

### Version Number Format

Version numbers follow the pattern `MAJOR.MINOR.PATCH`:

| Component | Increments When | Example |
|-----------|----------------|---------|
| **MAJOR** | Incompatible API changes or architectural overhauls | 1.x.x → 2.0.0 |
| **MINOR** | New functionality added in a backwards-compatible manner | 1.3.x → 1.4.0 |
| **PATCH** | Backwards-compatible bug fixes and minor improvements | 1.4.1 → 1.4.2 |

### Changelog Categories

Changes are categorized using standard Keep a Changelog sections:

- **Added**: New features and capabilities
- **Changed**: Modifications to existing functionality
- **Improved**: Enhancements to performance, clarity, or usability
- **Removed**: Deprecated or deleted features
- **Fixed**: Bug fixes and corrections

**Sources:** [CHANGELOG.md:1-6]()

---

## Major Version Timeline

The following diagram shows the evolution of Agent OS through its major versions:

**Agent OS Version Evolution Timeline**

```mermaid
graph LR
    v1_0["v1.0.0<br/>2025-07-21<br/>Initial Release"] --> v1_1["v1.1.0<br/>2025-07-29<br/>Context Optimization"]
    v1_1 --> v1_2["v1.2.0<br/>2025-07-29<br/>Subagent System"]
    v1_2 --> v1_3["v1.3.0<br/>2025-08-01<br/>Pre-flight & Structure"]
    v1_3 --> v1_3_1["v1.3.1<br/>2025-08-02<br/>Date Checker"]
    v1_3_1 --> v1_4["v1.4.0<br/>2025-08-17<br/>Dual Installation"]
    v1_4 --> v1_4_1["v1.4.1<br/>2025-08-18<br/>Recaps System"]
    v1_4_1 --> v1_4_2["v1.4.2<br/>2025-08-24<br/>Three-Phase Enforcement"]
    v1_4_2 --> v2_0["v2.0.0<br/>2025-10-07<br/>Dual-Mode Architecture"]
```

**Sources:** [CHANGELOG.md:8-297]()

---

## Version Feature Matrix

This table summarizes the major features introduced in each significant version:

| Version | Release Date | Major Features | Breaking Changes |
|---------|-------------|----------------|------------------|
| **2.0.0** | 2025-10-07 | Dual-mode architecture (multi-agent/single-agent), conditional delegation, tool-specific optimizations | Complete architectural overhaul, migration required |
| **1.4.0** | 2025-08-17 | Base + project installation system, `config.yml`, project types, self-contained installations | Installation process changed, manual migration needed |
| **1.3.0** | 2025-08-01 | Pre-flight check system, instruction reorganization (`core/`, `meta/`), simplified XML | File paths changed, requires reinstallation |
| **1.2.0** | 2025-07-29 | Specialized subagents (test-runner, context-fetcher, git-workflow, file-creator) | None, automatic fallback for non-Claude Code |
| **1.1.0** | 2025-07-29 | Lite file generation, context optimization (60-80% reduction), language-specific code styles | None, additive features only |
| **1.0.0** | 2025-07-21 | Initial framework, core instructions, standards system, basic workflows | N/A - initial release |

**Sources:** [CHANGELOG.md:8-297]()

---

## Configuration File Reference

Agent OS uses a `config.yml` file to manage system configuration. This file resides in the base installation directory (typically `~/.agent-os/config.yml`).

### Configuration Structure

**Configuration File Schema**

```mermaid
graph TB
    CONFIG["config.yml"]
    
    subgraph "Version Information"
        VERSION["version<br/>Agent OS version number"]
    end
    
    subgraph "Mode Configuration"
        MULTI_MODE["multi_agent_mode<br/>boolean: true/false"]
        MULTI_TOOL["multi_agent_tool<br/>claude-code (default)"]
        SINGLE_MODE["single_agent_mode<br/>boolean: true/false"]
        SINGLE_TOOL["single_agent_tool<br/>generic, cursor"]
    end
    
    subgraph "Project Types"
        DEFAULT_TYPE["default_project_type<br/>default template"]
        CUSTOM_TYPES["project_types<br/>name → path mappings"]
    end
    
    CONFIG --> VERSION
    CONFIG --> MULTI_MODE
    CONFIG --> MULTI_TOOL
    CONFIG --> SINGLE_MODE
    CONFIG --> SINGLE_TOOL
    CONFIG --> DEFAULT_TYPE
    CONFIG --> CUSTOM_TYPES
```

**Sources:** [CHANGELOG.md:107-125]()

### Configuration Options

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `version` | string | Installed Agent OS version | Set during installation |
| `multi_agent_mode` | boolean | Enable multi-agent mode with subagents | `true` |
| `multi_agent_tool` | string | Tool to use in multi-agent mode | `"claude-code"` |
| `single_agent_mode` | boolean | Enable single-agent mode without subagents | `false` |
| `single_agent_tool` | string | Tool to use in single-agent mode | `"generic"` or `"cursor"` |
| `default_project_type` | string | Default project type for new installations | `null` |
| `project_types` | map | Named project types with custom instruction/standard paths | `{}` |

### CLI Argument Overrides

The `config.yml` settings can be overridden via command-line arguments during project installation:

```bash
# Override mode settings
--multi-agent-mode
--single-agent-mode

# Override tool selection
--multi-agent-tool=claude-code
--single-agent-tool=cursor

# Override project type
--project-type=ruby-on-rails

# Specify custom profile
--profile=custom-profile-name
```

**Sources:** [CHANGELOG.md:107-125]()

---

## Installation Location Mapping

Agent OS files are distributed across different locations depending on installation type:

**File Distribution Map**

```mermaid
graph TB
    subgraph "Base Installation"
        BASE["~/.agent-os/"]
        BASE_CONFIG["config.yml"]
        BASE_INSTRUCTIONS["instructions/"]
        BASE_STANDARDS["standards/"]
        BASE_COMMANDS["commands/"]
        BASE_AGENTS["agents/"]
        BASE_SETUP["setup/"]
        
        BASE --> BASE_CONFIG
        BASE --> BASE_INSTRUCTIONS
        BASE --> BASE_STANDARDS
        BASE --> BASE_COMMANDS
        BASE --> BASE_AGENTS
        BASE --> BASE_SETUP
    end
    
    subgraph "Project Installation"
        PROJ["project/.agent-os/"]
        PROJ_INSTRUCTIONS["instructions/"]
        PROJ_STANDARDS["standards/"]
        
        PROJ --> PROJ_INSTRUCTIONS
        PROJ --> PROJ_STANDARDS
        
        CLAUDE["project/.claude/"]
        CLAUDE_COMMANDS["commands/"]
        CLAUDE_AGENTS["agents/"]
        
        CLAUDE --> CLAUDE_COMMANDS
        CLAUDE --> CLAUDE_AGENTS
    end
    
    BASE_INSTRUCTIONS -.copies to.-> PROJ_INSTRUCTIONS
    BASE_STANDARDS -.copies to.-> PROJ_STANDARDS
    BASE_COMMANDS -.copies to.-> CLAUDE_COMMANDS
    BASE_AGENTS -.copies to.-> CLAUDE_AGENTS
```

**Sources:** [CHANGELOG.md:66-106]()

### Directory Purposes

| Directory | Purpose | Version Control |
|-----------|---------|-----------------|
| `~/.agent-os/` | Base installation, source of truth for all Agent OS files | Not committed to project repos |
| `~/.agent-os/config.yml` | System-wide configuration | Not committed |
| `~/.agent-os/setup/` | Installation scripts (`base.sh`, `project.sh`) | Not committed |
| `project/.agent-os/` | Project-specific installation, self-contained | Committed to project repos |
| `project/.agent-os/instructions/` | Copied workflow instructions | Committed, can be customized per-project |
| `project/.agent-os/standards/` | Copied development standards | Committed, can be customized per-project |
| `project/.claude/commands/` | Claude Code custom commands | Committed (Claude Code only) |
| `project/.claude/agents/` | Claude Code subagent definitions | Committed (Claude Code only) |

**Sources:** [CHANGELOG.md:92-106]()

---

## Related Pages

- **[Version History](#8.1)**: Complete changelog with detailed version information, upgrade guides, and technical changes
- **[License](#8.2)**: Full MIT License text, copyright information, and usage terms

For information about installation procedures, see [Installation and Setup](#3). For configuration system details, see [Configuration System](#3.3).

**Sources:** [CHANGELOG.md:1-297](), [LICENSE:1-22]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [config.yml](config.yml)

</details>



This page provides a detailed reference for Agent OS v3.0 configuration options, file structure, and the configuration hierarchy. Agent OS v3.0 uses a significantly simplified configuration system compared to v2.x, focusing on profile selection and inheritance rather than execution modes.

The `config.yml` file defines:
- The Agent OS version
- The default profile for new projects
- Optional profile inheritance relationships

For information about installing and updating configurations, see [Installation and Setup](#3). For profile-specific configuration options, see [Managing Profiles](#3.4).

## Configuration File Locations

Agent OS uses a single `config.yml` file in the base installation. Project installations copy standards and commands but do not maintain their own configuration file.

| Location | File Path | Purpose | Version |
|----------|-----------|---------|---------|
| Base Installation | `~/agent-os/config.yml` | Defines version, default profile, and optional profile inheritance | v3.0 |
| Project Installation | `<project>/.agent-os/` | Contains copied standards and commands; no config file | N/A |

**Base and Project Installation Structure**

```mermaid
graph TB
    subgraph BASE["Base Installation: ~/agent-os/"]
        BASE_CFG["config.yml<br/>version: 3.0<br/>default_profile: default"]
        BASE_PROFILES["profiles/<br/>default/<br/>rails/<br/>custom/"]
        BASE_SCRIPTS["scripts/<br/>base-install.sh<br/>project-install.sh<br/>common-functions.sh"]
        BASE_COMMANDS["commands/<br/>discover-standards.md<br/>inject-standards.md<br/>shape-spec.md"]
    end
    
    subgraph PROJ["Project Installation: .agent-os/"]
        PROJ_STD["standards/<br/>copied from profiles"]
        PROJ_INDEX["standards/index.yml<br/>automatic catalog"]
        PROJ_SPECS["specs/<br/>feature specifications"]
        PROJ_PRODUCT["product/<br/>mission, roadmap, tech-stack"]
        PROJ_COMMANDS[".claude/commands/agent-os/<br/>copied commands"]
    end
    
    BASE_CFG -->|"defines default_profile"| BASE_PROFILES
    BASE_PROFILES -->|"copied during install"| PROJ_STD
    BASE_COMMANDS -->|"copied during install"| PROJ_COMMANDS
    PROJ_STD -->|"indexed by"| PROJ_INDEX
```

Sources: [config.yml:1-11](), [scripts/base-install.sh:1-50](), [scripts/project-install.sh:1-100]()

## Configuration Usage

In v3.0, configuration is read only from the base installation and used during project installation. Command-line arguments can override the default profile selection.

**Configuration Flow**

```mermaid
graph LR
    BASE_CFG["config.yml<br/>version: 3.0<br/>default_profile: default"]
    CLI["CLI Arguments<br/>--profile rails"]
    PROFILE_SELECT["Selected Profile"]
    INSTALL["Project Installation<br/>Copy standards + commands"]
    
    BASE_CFG -->|"provides default"| PROFILE_SELECT
    CLI -->|"overrides default"| PROFILE_SELECT
    PROFILE_SELECT -->|"determines source"| INSTALL
    
    BASE_CFG -.->|"read during install"| NOTE1["No runtime config loading"]
    INSTALL -.->|"self-contained"| NOTE2["Standards in .agent-os/"]
```

### Configuration Access Functions

Configuration is accessed through utility functions in `common-functions.sh`:

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_yaml_value(file, key, default)` | Extracts single value from YAML file | Value string or default |
| `get_config_version()` | Reads version from config.yml | Version string (e.g., "3.0") |
| `get_default_profile()` | Reads default_profile from config.yml | Profile name string |
| `get_profile_inheritance_chain(profile)` | Resolves profile inheritance hierarchy | Array of profile names |

Sources: [scripts/common-functions.sh:96-138](), [config.yml:1-2]()

## Core Configuration Options

### Version

```yaml
version: 3.0
```

The `version` field tracks the Agent OS version of the base installation.

- **Type**: String (semantic version format: `MAJOR.MINOR`)
- **Required**: Yes
- **Location**: Base config only
- **Valid Values**: `3.0` (current version)
- **Purpose**: Version identification for compatibility checking and updates

Sources: [config.yml:1]()

### Default Profile

```yaml
default_profile: default
```

The `default_profile` specifies which profile to use when installing Agent OS into a project without explicitly specifying a profile.

- **Type**: String
- **Required**: Yes
- **Default**: `default`
- **Valid Values**: Any directory name in `~/agent-os/profiles/`
- **Purpose**: Determines which standards and commands are copied during project installation

**Profile Selection Priority**

```mermaid
graph LR
    CLI_FLAG["--profile <name><br/>CLI argument"]
    DEFAULT["default_profile<br/>in config.yml"]
    SELECTED["Selected Profile"]
    COPY["Copy standards<br/>to .agent-os/"]
    
    CLI_FLAG -->|"if provided"| SELECTED
    DEFAULT -->|"if no CLI flag"| SELECTED
    SELECTED --> COPY
```

**Override Example**:
```bash
~/agent-os/scripts/project-install.sh --profile rails
```

Sources: [config.yml:2](), [scripts/project-install.sh:50-80]()

### Profile Inheritance (Optional)

```yaml
profiles:
  profile-a:
    inherits_from: default
  profile-b:
    inherits_from: profile-a
```

The optional `profiles` section defines inheritance relationships between profiles. Profiles not listed here still work but have no inheritance chain.

- **Type**: Nested YAML object
- **Required**: No
- **Purpose**: Defines which profiles inherit standards from other profiles
- **Inheritance Behavior**: Child profiles override parent standards when files have the same name

**Profile Inheritance Chain Resolution**

```mermaid
graph TB
    CONFIG["config.yml<br/>profiles section"]
    FUNC["get_profile_inheritance_chain()"]
    RESOLVE["Resolve inheritance<br/>from child to parent"]
    CHECK_CIRCULAR["Check for<br/>circular dependencies"]
    CHECK_EXISTS["Verify all profiles<br/>exist in profiles/"]
    CHAIN["Return ordered array<br/>[child, parent, grandparent]"]
    ERROR["Error: Invalid chain"]
    
    CONFIG --> FUNC
    FUNC --> RESOLVE
    RESOLVE --> CHECK_CIRCULAR
    CHECK_CIRCULAR -->|"Circular found"| ERROR
    CHECK_CIRCULAR -->|"Valid"| CHECK_EXISTS
    CHECK_EXISTS -->|"Missing profile"| ERROR
    CHECK_EXISTS -->|"All exist"| CHAIN
```

**Example Inheritance Configuration**:

```yaml
# ~/agent-os/config.yml
version: 3.0
default_profile: default

profiles:
  rails:
    inherits_from: default
  rails-api:
    inherits_from: rails
  nextjs:
    inherits_from: default
```

With this configuration:
- `rails` inherits from `default`
- `rails-api` inherits from `rails` (which inherits from `default`)
- `nextjs` inherits from `default`
- `default` has no parent

When installing with `--profile rails-api`, the system:
1. Resolves the chain: `[rails-api, rails, default]`
2. Copies standards from `default` first
3. Overlays standards from `rails` (overriding duplicates)
4. Overlays standards from `rails-api` (final overrides)

Sources: [config.yml:4-10](), [scripts/common-functions.sh:200-250]()

## Profile Inheritance Chain Resolution

The profile inheritance system resolves chains of inheritance relationships defined in `config.yml`. The `get_profile_inheritance_chain()` function builds an ordered list of profiles from child to ancestor.

**Chain Resolution Algorithm**

```mermaid
graph TB
    START["get_profile_inheritance_chain(profile)"]
    INIT["chain = [profile]<br/>visited = {profile}"]
    READ_CONFIG["Read config.yml<br/>profiles section"]
    CHECK_PARENT["Does profile have<br/>inherits_from?"]
    CHECK_CIRCULAR["Is parent already<br/>in visited set?"]
    CHECK_EXISTS["Does parent profile<br/>directory exist?"]
    ADD_PARENT["Add parent to chain<br/>Add parent to visited"]
    CONTINUE["current = parent<br/>Repeat"]
    RETURN["Return chain array"]
    ERROR_CIRCULAR["Error: Circular<br/>dependency detected"]
    ERROR_MISSING["Error: Parent profile<br/>not found"]
    
    START --> INIT
    INIT --> READ_CONFIG
    READ_CONFIG --> CHECK_PARENT
    CHECK_PARENT -->|"Yes"| CHECK_CIRCULAR
    CHECK_PARENT -->|"No"| RETURN
    CHECK_CIRCULAR -->|"Yes"| ERROR_CIRCULAR
    CHECK_CIRCULAR -->|"No"| CHECK_EXISTS
    CHECK_EXISTS -->|"No"| ERROR_MISSING
    CHECK_EXISTS -->|"Yes"| ADD_PARENT
    ADD_PARENT --> CONTINUE
    CONTINUE --> CHECK_PARENT
```

**Example Chain Resolution**:

Given this configuration:
```yaml
profiles:
  rails-api:
    inherits_from: rails
  rails:
    inherits_from: default
```

Calling `get_profile_inheritance_chain("rails-api")` returns:
```
["rails-api", "rails", "default"]
```

The system then merges standards in this order:
1. Copy all standards from `profiles/default/standards/`
2. Overlay standards from `profiles/rails/standards/` (override duplicates)
3. Overlay standards from `profiles/rails-api/standards/` (final overrides)

Sources: [scripts/common-functions.sh:200-250](), [config.yml:4-10]()

## YAML Parsing System

Agent OS uses bash-based YAML parsing functions that handle various formatting styles without external dependencies.

**YAML Value Extraction**

```mermaid
graph TB
    FILE["YAML File"]
    PARSE["get_yaml_value(file, key, default)"]
    NORMALIZE["Normalize tabs to spaces<br/>Trim whitespace"]
    MATCH["Pattern match:<br/>^key[[:space:]]*:"]
    EXTRACT["Extract value after colon"]
    CLEAN["Remove quotes<br/>Handle empty values"]
    RETURN["Return value or default"]
    
    FILE --> PARSE
    PARSE --> NORMALIZE
    NORMALIZE --> MATCH
    MATCH -->|"Found"| EXTRACT
    MATCH -->|"Not found"| RETURN
    EXTRACT --> CLEAN
    CLEAN --> RETURN
```

### YAML Parsing Functions

| Function | Purpose | Usage Example |
|----------|---------|---------------|
| `get_yaml_value(file, key, default)` | Extract single key-value pair | `get_yaml_value "config.yml" "version" "3.0"` |
| `get_config_version()` | Read version from config.yml | `get_config_version` |
| `get_default_profile()` | Read default_profile from config.yml | `get_default_profile` |
| `get_profile_parent(profile)` | Get inherits_from value for a profile | `get_profile_parent "rails"` |

**Implementation Details**:

The parsing functions handle:
- Tab normalization to spaces
- Flexible whitespace around colons
- Single and double quotes
- Empty values
- Nested structures (for `profiles:` section)
- Comments (lines starting with `#`)

**Example Usage in Scripts**:

```bash
# Read version from base config
VERSION=$(get_yaml_value "$BASE_DIR/config.yml" "version" "3.0")

# Read default profile
DEFAULT_PROFILE=$(get_yaml_value "$BASE_DIR/config.yml" "default_profile" "default")

# Get profile inheritance
PARENT=$(get_yaml_value "$BASE_DIR/config.yml" "profiles.$PROFILE.inherits_from" "")
```

Sources: [scripts/common-functions.sh:96-138](), [scripts/common-functions.sh:200-250]()

## Validation Rules

Configuration validation ensures the base installation is properly configured and requested profiles exist.

**Validation Process**

```mermaid
graph TB
    INPUT["Configuration Input<br/>version, default_profile, profiles"]
    CHECK_BASE["Check: Base installation<br/>exists at ~/agent-os/"]
    CHECK_VERSION["Check: Version format<br/>is valid"]
    CHECK_DEFAULT["Check: default_profile<br/>directory exists"]
    CHECK_INHERITANCE["Check: Inheritance chain<br/>valid and non-circular"]
    CHECK_PROFILE_DIRS["Check: All profiles in<br/>chain have directories"]
    SUCCESS["Configuration Valid"]
    ERROR["Exit with error message"]
    
    INPUT --> CHECK_BASE
    CHECK_BASE -->|"Pass"| CHECK_VERSION
    CHECK_BASE -->|"Fail"| ERROR
    CHECK_VERSION -->|"Pass"| CHECK_DEFAULT
    CHECK_VERSION -->|"Fail"| ERROR
    CHECK_DEFAULT -->|"Pass"| CHECK_INHERITANCE
    CHECK_DEFAULT -->|"Fail"| ERROR
    CHECK_INHERITANCE -->|"Pass"| CHECK_PROFILE_DIRS
    CHECK_INHERITANCE -->|"Fail"| ERROR
    CHECK_PROFILE_DIRS -->|"Pass"| SUCCESS
    CHECK_PROFILE_DIRS -->|"Fail"| ERROR
```

### Validation Checks

| Check | Purpose | Error Message |
|-------|---------|---------------|
| Base Installation Exists | Ensure base installation at `~/agent-os/` | "Agent OS base installation not found at ~/agent-os/" |
| Version Format | Validate semantic version format | "Invalid version format in config.yml" |
| Default Profile Exists | Profile directory must exist at `~/agent-os/profiles/{default_profile}` | "Default profile not found: {profile}" |
| Profile Directory Exists | Selected profile must exist | "Profile not found: {profile}" |
| No Circular Dependencies | Inheritance chain must not loop | "Circular dependency detected in profile inheritance" |
| Parent Profiles Exist | All profiles in inheritance chain must exist | "Parent profile not found: {parent}" |

**Validation Functions**:

| Function | Purpose |
|----------|---------|
| `validate_base_installation()` | Checks base installation exists and is valid |
| `validate_profile_exists(profile)` | Verifies profile directory exists |
| `get_profile_inheritance_chain(profile)` | Validates inheritance chain (checks circular deps) |

Sources: [scripts/common-functions.sh:150-200](), [scripts/common-functions.sh:200-250](), [scripts/project-install.sh:50-100]()

## Command-Line Overrides

Installation and update scripts accept command-line arguments that override the default profile from `config.yml`.

**Available CLI Arguments**

| Argument | Type | Overrides | Example |
|----------|------|-----------|---------|
| `--profile <name>` | String | `default_profile` | `--profile rails` |
| `--commands-only` | Boolean | Installation scope | `--commands-only` |

**Profile Override Priority**

```mermaid
graph LR
    CLI["--profile rails<br/>command line"]
    CONFIG["default_profile: default<br/>config.yml"]
    EFFECTIVE["Effective Profile:<br/>rails"]
    
    CLI -->|"Highest Priority"| EFFECTIVE
    CONFIG -->|"Fallback"| EFFECTIVE
    
    CLI -.->|"If provided"| NOTE1["CLI overrides config"]
    CONFIG -.->|"If no CLI flag"| NOTE2["Uses default_profile"]
```

**Installation Examples**:

```bash
# Use default_profile from config.yml
~/agent-os/scripts/project-install.sh

# Override with specific profile
~/agent-os/scripts/project-install.sh --profile rails

# Install only commands (no standards)
~/agent-os/scripts/project-install.sh --commands-only

# Combine flags
~/agent-os/scripts/project-install.sh --profile rails --commands-only
```

Sources: [scripts/project-install.sh:50-100](), [config.yml:2]()

## Configuration Usage in Scripts

Scripts read configuration from the base installation and use it during project installation.

**Project Installation Flow**

```mermaid
graph TB
    START["project-install.sh"]
    VALIDATE_BASE["validate_base_installation()<br/>Check ~/agent-os/ exists"]
    READ_CONFIG["Read config.yml<br/>version, default_profile"]
    PARSE_CLI["Parse CLI arguments<br/>--profile overrides"]
    SELECT_PROFILE["Determine profile<br/>CLI > default_profile"]
    RESOLVE_CHAIN["get_profile_inheritance_chain()<br/>Build parent chain"]
    VALIDATE_CHAIN["Validate chain<br/>Check circular, existence"]
    MERGE_STANDARDS["Merge standards<br/>parent → child order"]
    COPY_STANDARDS["Copy to .agent-os/standards/"]
    COPY_COMMANDS["Copy to .claude/commands/"]
    INDEX["Run index-standards<br/>Generate index.yml"]
    COMPLETE["Installation Complete"]
    
    START --> VALIDATE_BASE
    VALIDATE_BASE --> READ_CONFIG
    READ_CONFIG --> PARSE_CLI
    PARSE_CLI --> SELECT_PROFILE
    SELECT_PROFILE --> RESOLVE_CHAIN
    RESOLVE_CHAIN --> VALIDATE_CHAIN
    VALIDATE_CHAIN --> MERGE_STANDARDS
    MERGE_STANDARDS --> COPY_STANDARDS
    COPY_STANDARDS --> COPY_COMMANDS
    COPY_COMMANDS --> INDEX
    INDEX --> COMPLETE
```

**Update Script Flow**

```mermaid
graph TB
    START["project-update.sh"]
    CHECK_PROJECT["Check .agent-os/<br/>directory exists"]
    VALIDATE_BASE["validate_base_installation()"]
    READ_CONFIG["Read base config.yml"]
    PARSE_CLI["Parse CLI arguments"]
    SELECT_PROFILE["Determine profile<br/>CLI > existing > default"]
    CONFIRM["Show changes<br/>Ask user confirmation"]
    BACKUP["Backup existing<br/>standards (optional)"]
    UPDATE_STANDARDS["Update standards/<br/>from profile chain"]
    UPDATE_COMMANDS["Update commands/"]
    REINDEX["Rebuild index.yml"]
    COMPLETE["Update Complete"]
    
    START --> CHECK_PROJECT
    CHECK_PROJECT --> VALIDATE_BASE
    VALIDATE_BASE --> READ_CONFIG
    READ_CONFIG --> PARSE_CLI
    PARSE_CLI --> SELECT_PROFILE
    SELECT_PROFILE --> CONFIRM
    CONFIRM --> BACKUP
    BACKUP --> UPDATE_STANDARDS
    UPDATE_STANDARDS --> UPDATE_COMMANDS
    UPDATE_COMMANDS --> REINDEX
    REINDEX --> COMPLETE
```

Sources: [scripts/project-install.sh:1-200](), [scripts/project-update.sh:1-200](), [scripts/common-functions.sh:150-200]()

## Configuration and Profile Integration

Configuration and profiles work together to determine which standards are installed into projects.

**Profile Selection and Standards Merging**

```mermaid
graph TB
    CONFIG["config.yml<br/>default_profile: default<br/>profiles:<br/>  rails:<br/>    inherits_from: default"]
    CLI["CLI:<br/>--profile rails"]
    SELECT["Selected: rails"]
    CHAIN["get_profile_inheritance_chain()<br/>Returns: [rails, default]"]
    
    DEFAULT_STD["profiles/default/standards/<br/>tech-stack.md<br/>best-practices.md<br/>api-design.md"]
    RAILS_STD["profiles/rails/standards/<br/>tech-stack.md (override)<br/>rails-conventions.md"]
    
    MERGE["Merge Standards<br/>Layer 1: default<br/>Layer 2: rails (overrides)"]
    PROJECT_STD[".agent-os/standards/<br/>tech-stack.md (rails version)<br/>best-practices.md (default)<br/>api-design.md (default)<br/>rails-conventions.md (rails)"]
    
    CONFIG --> CLI
    CLI --> SELECT
    SELECT --> CHAIN
    CHAIN --> DEFAULT_STD
    CHAIN --> RAILS_STD
    DEFAULT_STD --> MERGE
    RAILS_STD --> MERGE
    MERGE --> PROJECT_STD
```

**Standards Resolution Functions**:

The system uses several functions to resolve and merge standards from profile chains:

```bash
# Get inheritance chain for a profile
chain=$(get_profile_inheritance_chain "rails")
# Returns: ["rails", "default"]

# Copy standards from all profiles in chain
for profile in "${chain[@]}"; do
    copy_profile_standards "$profile" "$PROJECT_DIR/.agent-os/standards"
done
```

The copying process:
1. Iterates through the chain from parent to child
2. Copies each profile's standards/ directory
3. Child profile files override parent profile files with same name
4. Results in merged set of standards in `.agent-os/standards/`

Sources: [scripts/common-functions.sh:200-250](), [scripts/project-install.sh:100-150](), [config.yml:4-10]()

## Environment Variables

While not stored in `config.yml`, these environment variables are set by scripts and affect behavior:

| Variable | Purpose | Set By | Example |
|----------|---------|--------|---------|
| `BASE_DIR` | Base installation path | Script initialization | `~/agent-os` |
| `PROJECT_DIR` | Project installation path | Script initialization | `/path/to/project` |
| `AGENT_OS_VERSION` | Version from config.yml | Read during install | `3.0` |
| `SELECTED_PROFILE` | Active profile name | CLI or default_profile | `rails` |

These variables are set at script startup and used throughout the installation process.

Sources: [scripts/common-functions.sh:1-50](), [scripts/project-install.sh:1-50]()

## Configuration Examples

### Example 1: Basic Configuration with Default Profile

**Base Config** (`~/agent-os/config.yml`):
```yaml
version: 3.0
default_profile: default
```

**Project Installation** (uses default):
```bash
~/agent-os/scripts/project-install.sh
```

**Result**: Standards and commands copied from `~/agent-os/profiles/default/` to `.agent-os/`

### Example 2: Profile Inheritance

**Base Config** (`~/agent-os/config.yml`):
```yaml
version: 3.0
default_profile: default

profiles:
  rails:
    inherits_from: default
  rails-api:
    inherits_from: rails
```

**Project Installation** (override default):
```bash
~/agent-os/scripts/project-install.sh --profile rails-api
```

**Result**: Standards merged from inheritance chain `[rails-api, rails, default]`

### Example 3: Multiple Independent Profiles

**Base Config** (`~/agent-os/config.yml`):
```yaml
version: 3.0
default_profile: default

profiles:
  rails:
    inherits_from: default
  nextjs:
    inherits_from: default
  django:
    inherits_from: default
```

Each profile inherits from `default` but they don't inherit from each other. Installing with `--profile nextjs` only merges `[nextjs, default]`.

### Example 4: No Inheritance Defined

**Base Config** (`~/agent-os/config.yml`):
```yaml
version: 3.0
default_profile: custom-profile
```

**Project Installation**:
```bash
~/agent-os/scripts/project-install.sh --profile custom-profile
```

**Result**: Standards copied only from `~/agent-os/profiles/custom-profile/` (no inheritance chain)

Sources: [config.yml:1-11](), [scripts/project-install.sh:50-150]()

## Configuration Troubleshooting

Common configuration issues and their resolutions:

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Version mismatch | Update fails with compatibility error | Ensure base installation is updated first, then update projects |
| Profile not found | Installation fails: "Profile not found: X" | Check profile exists in `~/.agent-os/profiles/X/` |
| No modes enabled | Installation fails: "At least one mode..." | Enable either `multi_agent_mode` or `single_agent_mode` |
| Installing in base directory | Error: "Cannot install Agent OS in base installation directory" | Navigate to project directory before running installation |
| Base installation missing | Error: "Agent OS base installation not found" | Run `base-install.sh` first |

Sources: [scripts/common-functions.sh:1089-1105](), [scripts/common-functions.sh:1007-1023](), [scripts/common-functions.sh:1026-1044]()

---

# Page: Script Reference

# Script Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/common-functions.sh](scripts/common-functions.sh)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



This page provides technical reference documentation for the core scripts that manage Agent OS installation, updates, and configuration. These scripts are located in the `scripts/` directory and handle all installation workflows, template compilation, and role management.

For information about configuration options and settings, see [Configuration Reference](#9.2). For information about version compatibility and release history, see [Version History](#9.1).

---

## Overview

Agent OS includes five core scripts that manage the complete lifecycle of base and project installations:

| Script | Purpose | Location |
|--------|---------|----------|
| `base-install.sh` | Downloads and installs Agent OS to `~/agent-os` from GitHub | `scripts/base-install.sh` |
| `project-install.sh` | Installs Agent OS into a project directory | `scripts/project-install.sh` |
| `project-update.sh` | Updates an existing project installation | `scripts/project-update.sh` |
| `create-role.sh` | Interactive utility for creating custom implementer/verifier roles | `scripts/create-role.sh` |
| `common-functions.sh` | Shared utility functions used by all scripts | `scripts/common-functions.sh` |

All scripts support dry-run mode (`--dry-run`) and verbose output (`--verbose`). The installation and update scripts share common configuration loading, validation, and file processing logic through `common-functions.sh`.

Sources: [scripts/base-install.sh:1-702](), [scripts/project-install.sh:1-641](), [scripts/project-update.sh:1-972](), [scripts/create-role.sh:1-694](), [scripts/common-functions.sh:1-1140]()

---

## Script Execution Flow

### Installation and Update Script Relationships

```mermaid
graph TB
    User["User"]
    
    BaseInstall["base-install.sh<br/>main()"]
    ProjectInstall["project-install.sh<br/>main()"]
    ProjectUpdate["project-update.sh<br/>main()"]
    
    CommonFunctions["common-functions.sh<br/>Shared utilities"]
    
    GitHub["GitHub Repository<br/>buildermethods/agent-os"]
    BaseDir["~/agent-os/<br/>Base Installation"]
    ProjectDir["project/.agent-os/<br/>Project Installation"]
    
    User -->|"curl ... | bash"| BaseInstall
    User -->|"~/agent-os/scripts/<br/>project-install.sh"| ProjectInstall
    User -->|"~/agent-os/scripts/<br/>project-update.sh"| ProjectUpdate
    
    BaseInstall -->|"download_all_files()"| GitHub
    BaseInstall -->|writes to| BaseDir
    
    ProjectInstall -->|"is_agent_os_installed()"| ProjectDir
    ProjectInstall -->|"if exists: exec"| ProjectUpdate
    ProjectInstall -->|"load_base_config()"| BaseDir
    ProjectInstall -->|"perform_installation()"| ProjectDir
    
    ProjectUpdate -->|"load_base_config()"| BaseDir
    ProjectUpdate -->|"load_project_config()"| ProjectDir
    ProjectUpdate -->|"perform_update()"| ProjectDir
    
    BaseInstall -.->|sources| CommonFunctions
    ProjectInstall -.->|sources| CommonFunctions
    ProjectUpdate -.->|sources| CommonFunctions
```

Sources: [scripts/base-install.sh:664-698](), [scripts/project-install.sh:609-640](), [scripts/project-update.sh:924-972]()

---

## Base Installation Script

### Purpose

The `base-install.sh` script performs the initial installation of Agent OS to `~/agent-os` by downloading all files from the GitHub repository. It handles both fresh installations and updates to existing base installations.

### Execution Entry Point

The script executes via the `main()` function at [scripts/base-install.sh:664-701](). Before sourcing `common-functions.sh`, it uses bootstrap functions defined at [scripts/base-install.sh:16-47]() to download the common functions file first.

### Command-Line Options

| Option | Description |
|--------|-------------|
| `-v, --verbose` | Show detailed output during installation |
| `-h, --help` | Display help message |

### Key Functions

**Version Management**

- `get_latest_version()` [scripts/base-install.sh:71-74]() - Fetches the latest version number from `config.yml` in the GitHub repository
- `check_existing_installation()` [scripts/base-install.sh:634-651]() - Detects existing installations and prompts for update strategy

**File Download**

- `download_file(relative_path, dest_path)` [scripts/base-install.sh:81-93]() - Downloads a single file from GitHub using curl
- `get_all_repo_files()` [scripts/base-install.sh:125-193]() - Queries GitHub API to get complete file list, with exclusion patterns
- `download_all_files(dest_base)` [scripts/base-install.sh:196-229]() - Downloads all repository files, returns count

**Exclusion Patterns**

The script excludes certain files from installation, defined at [scripts/base-install.sh:96-101]():

```yaml
EXCLUSIONS:
  - scripts/base-install.sh    # The installer itself
  - old-versions/*             # Archived versions
  - .git*                      # Git metadata
  - .github/*                  # GitHub workflows
```

**Update Strategies**

When an existing installation is detected, `prompt_overwrite_choice()` [scripts/base-install.sh:306-419]() offers six update options:

1. **Full update** [scripts/base-install.sh:433-500]() - Updates profiles, scripts, CHANGELOG.md, and version number
2. **Update default profile only** [scripts/base-install.sh:517-545]() - Overwrites `profiles/default/*`
3. **Update scripts only** [scripts/base-install.sh:548-579]() - Overwrites `scripts/*`
4. **Update config.yml only** [scripts/base-install.sh:582-591]() - Overwrites base configuration
5. **Delete & reinstall fresh** [scripts/base-install.sh:503-514]() - Backs up and performs clean install
6. **Cancel and abort** - Exits without changes

Sources: [scripts/base-install.sh:1-702]()

---

## Project Installation Script

### Purpose

The `project-install.sh` script installs Agent OS into a specific project directory, creating the `agent-os/` folder structure and compiling templates based on the selected profile and mode configuration.

### Installation Detection and Delegation

The script checks if Agent OS is already installed using `is_agent_os_installed()` [scripts/common-functions.sh:984-992](). If an installation exists and `--re-install` is not specified, execution is delegated to `project-update.sh` via `exec` at [scripts/project-install.sh:631]():

```bash
exec "$BASE_DIR/scripts/project-update.sh" "$@"
```

### Command-Line Options

| Option | Description |
|--------|-------------|
| `--profile PROFILE` | Use specified profile (default: from base config.yml) |
| `--multi-agent-mode [BOOL]` | Enable/disable multi-agent mode |
| `--multi-agent-tool TOOL` | Specify multi-agent tool (e.g., claude-code) |
| `--single-agent-mode [BOOL]` | Enable/disable single-agent mode |
| `--single-agent-tool TOOL` | Specify single-agent tool (e.g., generic, cursor) |
| `--re-install` | Delete existing installation and reinstall from scratch |
| `--overwrite-all` | Overwrite all existing files during installation |
| `--overwrite-standards` | Overwrite existing standards files |
| `--overwrite-commands` | Overwrite existing command files |
| `--overwrite-agents` | Overwrite existing agent files |
| `--dry-run` | Show what would be done without creating files |
| `--verbose` | Show detailed output |
| `-h, --help` | Display help message |

### Installation Process Flow

```mermaid
graph TB
    Main["main()"]
    ParseArgs["parse_arguments()"]
    CheckBase["validate_base_installation()"]
    LoadConfig["load_configuration()"]
    CheckInstalled["is_agent_os_installed()"]
    
    PerformInstall["perform_installation()"]
    CreateFolder["create_agent_os_folder()"]
    InstallStandards["install_standards()"]
    InstallRoles["install_roles()"]
    InstallSingleCommands["install_single_agent_commands()"]
    InstallClaudeCode["install_claude_code_files()"]
    
    HandleReinstall["handle_reinstallation()"]
    DelegateUpdate["exec project-update.sh"]
    
    Main --> ParseArgs
    ParseArgs --> CheckBase
    CheckBase --> LoadConfig
    LoadConfig --> CheckInstalled
    
    CheckInstalled -->|"not installed"| PerformInstall
    CheckInstalled -->|"installed && --re-install"| HandleReinstall
    CheckInstalled -->|"installed && !--re-install"| DelegateUpdate
    
    PerformInstall --> CreateFolder
    CreateFolder --> InstallStandards
    InstallStandards --> InstallRoles
    InstallRoles --> InstallSingleCommands
    InstallSingleCommands --> InstallClaudeCode
    
    HandleReinstall --> PerformInstall
```

Sources: [scripts/project-install.sh:609-640](), [scripts/project-install.sh:491-569]()

### Configuration Loading

Configuration is loaded through `load_configuration()` [scripts/project-install.sh:141-160](), which:

1. Calls `load_base_config()` [scripts/common-functions.sh:1069-1076]() to read `~/agent-os/config.yml`
2. Merges command-line arguments with base configuration
3. Validates using `validate_config()` [scripts/common-functions.sh:1089-1105]()

Configuration hierarchy (highest to lowest precedence):
1. Command-line arguments
2. Base configuration (`~/agent-os/config.yml`)

### Installation Functions

**Directory Structure Creation**

`create_agent_os_folder()` [scripts/project-install.sh:468-488]() creates the `agent-os/` directory and writes `config.yml` using `write_project_config()` [scripts/common-functions.sh:1108-1139]().

**Standards Installation**

`install_standards()` [scripts/project-install.sh:167-194]() copies standards files from the profile using `get_profile_files()` [scripts/common-functions.sh:568-662](), which respects profile inheritance and exclusion patterns.

**Roles Installation**

`install_roles()` [scripts/project-install.sh:197-224]() copies `roles/implementers.yml` and `roles/verifiers.yml` from the profile.

**Single-Agent Commands**

`install_single_agent_commands()` [scripts/project-install.sh:227-282]() processes command templates:
- Filters for `commands/*/single-agent/*` files
- If both modes enabled: preserves `single-agent/` subfolder structure
- If only single-agent mode: strips `single-agent/` from path
- Compiles using `compile_command()` [scripts/common-functions.sh:950-957]()

**Claude Code Files**

`install_claude_code_files()` [scripts/project-install.sh:285-464]() generates and compiles multi-agent files:

1. **Commands** - Compiled to `.claude/commands/agent-os/[command-name].md`
2. **Static Agents** - Agents in `agents/*.md` (excluding templates)
3. **Specification Agents** - Agents in `agents/specification/*.md`
4. **Implementer Agents** - Generated from `roles/implementers.yml` + `agents/templates/implementer.md`
5. **Verifier Agents** - Generated from `roles/verifiers.yml` + `agents/templates/verifier.md`

Dynamic agent generation at [scripts/project-install.sh:352-403]() uses role data extraction:
- `parse_role_yaml()` [scripts/common-functions.sh:206-327]() - Extracts role fields
- `get_role_standards()` [scripts/common-functions.sh:330-422]() - Collects standards patterns
- `process_standards()` [scripts/common-functions.sh:772-804]() - Resolves patterns to file paths
- `compile_agent()` [scripts/common-functions.sh:807-947]() - Performs template substitution

Sources: [scripts/project-install.sh:1-641](), [scripts/common-functions.sh:1-1140]()

---

## Project Update Script

### Purpose

The `project-update.sh` script updates an existing Agent OS project installation, selectively updating files based on configuration changes and user-specified overwrite flags.

### Command-Line Options

| Option | Description |
|--------|-------------|
| `--profile PROFILE` | Change to specified profile |
| `--multi-agent-mode [BOOL]` | Change multi-agent mode setting |
| `--multi-agent-tool TOOL` | Change multi-agent tool |
| `--single-agent-mode [BOOL]` | Change single-agent mode setting |
| `--single-agent-tool TOOL` | Change single-agent tool |
| `--re-install` | Delete and reinstall Agent OS |
| `--overwrite-all` | Overwrite all existing files |
| `--overwrite-agents` | Overwrite existing agent files |
| `--overwrite-commands` | Overwrite existing command files |
| `--overwrite-standards` | Overwrite existing standards files |
| `--dry-run` | Show what would be done without modifying files |
| `--verbose` | Show detailed output |
| `-h, --help` | Display help message |

### Configuration Resolution

The update script loads both base and project configurations, creating an effective configuration hierarchy:

```mermaid
graph LR
    CLI["Command-line<br/>Arguments"]
    ProjectConfig["Project Config<br/>agent-os/config.yml"]
    BaseConfig["Base Config<br/>~/agent-os/config.yml"]
    
    Effective["Effective<br/>Configuration"]
    
    CLI -->|"highest precedence"| Effective
    ProjectConfig -->|"medium precedence"| Effective
    BaseConfig -->|"lowest precedence"| Effective
    
    style Effective fill:#fff
```

Configuration loading at [scripts/project-update.sh:162-192]() calls:
- `load_base_config()` [scripts/common-functions.sh:1069-1076]()
- `load_project_config()` [scripts/common-functions.sh:1079-1086]()
- Resolves using pattern: `EFFECTIVE_VALUE="${CLI:-${PROJECT:-$BASE}}"`

Sources: [scripts/project-update.sh:162-192]()

### Configuration Mismatch Detection

When command-line arguments don't match the project configuration, `check_config_match()` [scripts/project-update.sh:219-252]() detects the mismatch. The script then invokes `prompt_config_mismatch()` [scripts/project-update.sh:258-322]() to offer two choices:

1. **Delete and re-install** with new settings
2. **Update** using existing project settings

This prevents accidental configuration changes during routine updates.

Sources: [scripts/project-update.sh:219-322]()

### Update Functions

**Standards Update**

`update_standards()` [scripts/project-update.sh:329-375]() processes standards files:
- Iterates through profile's standards files
- Uses `should_skip_file()` [scripts/common-functions.sh:474-502]() to check overwrite flags
- Tracks files in three arrays: `SKIPPED_FILES`, `UPDATED_FILES`, `NEW_FILES`
- Reports counts with optional warning about skipped files

**Roles Update**

`update_roles()` [scripts/project-update.sh:378-424]() updates role definitions, always respecting existing files unless `--overwrite-all` is specified.

**Command Update**

`update_single_agent_commands()` [scripts/project-update.sh:427-513]() handles single-agent command updates with folder structure logic:
- If both modes enabled: preserves `single-agent/` and `multi-agent/` subfolders
- If only single-agent: strips `single-agent/` from destination path (lines 445-446)
- Compiles commands using `compile_command()` [scripts/common-functions.sh:950-957]()

**Claude Code Update**

`update_claude_code_files()` [scripts/project-update.sh:516-795]() updates multi-agent files:

1. **Commands** at [scripts/project-update.sh:527-554]()
2. **Static Agents** at [scripts/project-update.sh:557-581]()
3. **Specification Agents** at [scripts/project-update.sh:584-608]()
4. **Implementer Agents** at [scripts/project-update.sh:611-672]() - generated dynamically
5. **Verifier Agents** at [scripts/project-update.sh:675-736]() - generated dynamically

The function maintains separate counters for commands and agents, reporting them independently at [scripts/project-update.sh:738-794]().

### Re-installation Handling

When `--re-install` is specified, `handle_reinstallation()` [scripts/project-update.sh:895-918]() prompts for confirmation, then delegates to `project-install.sh` via `exec`:

```bash
exec "$BASE_DIR/scripts/project-install.sh" --re-install "$@"
```

This ensures consistent installation logic by reusing the installation script.

Sources: [scripts/project-update.sh:1-972]()

---

## Create Role Script

### Purpose

The `create-role.sh` script provides an interactive terminal UI for creating custom implementer or verifier roles. It guides users through role configuration and writes properly formatted YAML to `roles/implementers.yml` or `roles/verifiers.yml`.

### Execution Flow

```mermaid
graph TB
    Main["main()"]
    ValidateInstall["validate_installation()"]
    SelectProfile["select_profile()"]
    SelectType["select_role_type()"]
    
    GetID["get_role_id()"]
    GetDesc["get_role_description()"]
    GetText["get_role_text()"]
    ConfigTools["configure_tools()"]
    SelectModel["select_model()"]
    SelectColor["select_color()"]
    
    GetAreas["get_areas_of_responsibility()"]
    GetOutOfScope["get_out_of_scope_areas()"]
    SelectStandards["select_standards()"]
    SelectVerifiers["select_verifiers()"]
    
    WriteYAML["write_role_to_yaml()"]
    
    Main --> ValidateInstall
    ValidateInstall --> SelectProfile
    SelectProfile --> SelectType
    SelectType --> GetID
    GetID --> GetDesc
    GetDesc --> GetText
    GetText --> ConfigTools
    ConfigTools --> SelectModel
    SelectModel --> SelectColor
    SelectColor --> GetAreas
    GetAreas --> GetOutOfScope
    GetOutOfScope --> SelectStandards
    SelectStandards --> SelectVerifiers
    SelectVerifiers --> WriteYAML
```

Sources: [scripts/create-role.sh:631-693]()

### Profile Selection

`select_profile()` [scripts/create-role.sh:78-116]() discovers available profiles using `get_available_profiles()` [scripts/create-role.sh:53-64]() and displays inheritance information from `profile-config.yml`:

```
1) default
2) rails - inherits from 'default'
3) react - inherits from 'default'
```

For single-profile installations, the profile is selected automatically.

### Role Configuration Prompts

**Basic Information**

- `get_role_id()` [scripts/create-role.sh:157-176]() - Prompts for role ID, normalizes using `normalize_name()` [scripts/common-functions.sh:72-75]()
- `get_role_description()` [scripts/create-role.sh:178-192]() - Short description of the role
- `get_role_text()` [scripts/create-role.sh:194-208]() - Detailed role instructions for the agent

**Tools Configuration**

`configure_tools()` [scripts/create-role.sh:214-254]() builds a tools list:
- Starts with standard tools: `Glob, Grep, Write, Read, Bash, WebFetch`
- Optionally adds `Playwright` for browser automation
- Allows custom tool additions
- Normalizes and formats the final list

**Model and Color**

- `select_model()` [scripts/create-role.sh:260-291]() - Offers Sonnet, Opus, or Inherit
- `select_color()` [scripts/create-role.sh:293-327]() - Offers 8 color choices for Claude Code UI

**Responsibility Areas**

- `get_areas_of_responsibility()` [scripts/create-role.sh:333-356]() - Multi-line input for areas this role handles
- `get_out_of_scope_areas()` [scripts/create-role.sh:358-381]() - Multi-line input for areas explicitly outside this role's scope

### Standards Selection

`select_standards()` [scripts/create-role.sh:388-483]() provides flexible standards selection:

1. Discovers all directories and files in `standards/` using `find`
2. Presents directories as wildcard patterns (e.g., `backend/*`)
3. Presents individual files
4. Supports multi-select by numbers or "all" keyword
5. Stores patterns in `ROLE_STANDARDS` array

Example standards structure presented to user:
```
1) backend/*
2) frontend/*
3) backend/api-design.md
4) backend/database-patterns.md
5) frontend/component-architecture.md
```

Sources: [scripts/create-role.sh:388-483]()

### Verifier Selection

For implementer roles only, `select_verifiers()` [scripts/create-role.sh:489-542]() extracts verifier IDs from `roles/verifiers.yml` and allows multi-select. These populate the `verified_by` field in the implementer YAML.

### YAML Generation

`write_role_to_yaml()` [scripts/create-role.sh:548-625]() constructs and appends YAML:

```yaml
  - id: backend-developer
    description: Specializes in backend API development
    your_role: You are a backend specialist...
    tools: Glob, Grep, Write, Read, Bash, WebFetch
    model: sonnet
    color: blue
    areas_of_responsibility:
      - API endpoint development
      - Database schema design
    example_areas_outside_of_responsibility:
      - Frontend UI components
    standards:
      - backend/*
      - testing/unit-tests.md
    verified_by:
      - backend-verifier
```

The function handles file creation if needed, adds appropriate headers, and appends the new role entry with proper YAML indentation.

Sources: [scripts/create-role.sh:548-625]()

---

## Common Functions Library

### Purpose

The `common-functions.sh` file provides shared utilities used by all scripts, including YAML parsing, file operations, template compilation, profile management, and configuration loading.

### Output Functions

Color-coded output functions defined at [scripts/common-functions.sh:8-65]():

| Function | Color | Usage |
|----------|-------|-------|
| `print_section(text)` | Blue | Section headers |
| `print_status(text)` | Blue | Status messages |
| `print_success(text)` | Green | Success messages with ✓ |
| `print_warning(text)` | Yellow | Warnings with ⚠️ |
| `print_error(text)` | Red | Error messages with ✗ |
| `print_verbose(text)` | None | Verbose output (controlled by `$VERBOSE`) |

Colors defined using RGB escape codes at [scripts/common-functions.sh:8-14]().

### YAML Parsing Functions

**Basic Value Extraction**

`get_yaml_value(file, key, default)` [scripts/common-functions.sh:96-138]() uses AWK to extract simple key-value pairs:
- Normalizes tabs to spaces
- Handles quoted and unquoted values
- Returns default if key not found
- Used for configuration file parsing

**Array Extraction**

`get_yaml_array(file, key)` [scripts/common-functions.sh:142-203]() extracts array items under a key:
- Tracks indentation levels to determine scope
- Processes `- item` list format
- Handles variable indentation
- Returns one item per line

**Role Data Parsing**

`parse_role_yaml(yaml_file, role_type, role_id, field)` [scripts/common-functions.sh:206-327]() parses nested role structures:
- Finds specific role by ID within implementers/verifiers section
- Extracts single-line values or multi-line arrays
- Adds bullet formatting for responsibility lists
- Handles complex nested YAML structures

**Standards Extraction**

`get_role_standards(yaml_file, role_type, role_id)` [scripts/common-functions.sh:330-422]() extracts standards list from a role:
- Returns flat list of standards patterns
- Each pattern is a file path or wildcard pattern
- Used by template compilation to resolve standards references

Sources: [scripts/common-functions.sh:79-422]()

### Profile Functions

**Profile Inheritance Resolution**

`get_profile_file(profile, file_path, base_dir)` [scripts/common-functions.sh:509-565]() resolves files through profile inheritance chain:

1. Checks if file exists in current profile
2. Reads `profile-config.yml` for `inherits_from` setting
3. Checks exclusion patterns from `exclude_inherited_files`
4. Recursively walks inheritance chain
5. Returns first matching file path or empty string

Prevents circular inheritance by tracking visited profiles at [scripts/common-functions.sh:515-524]().

**Profile File Collection**

`get_profile_files(profile, base_dir, subdir)` [scripts/common-functions.sh:568-662]() collects all files from a profile and its inheritance chain:

1. Builds inheritance chain from base to specific profile
2. Collects exclusion patterns from all profiles
3. Processes profiles from base to specific (allows overrides)
4. Filters out excluded files based on patterns
5. Returns sorted, unique list of relative file paths

Uses `match_pattern()` [scripts/common-functions.sh:665-677]() to evaluate wildcard patterns.

Sources: [scripts/common-functions.sh:509-677]()

### Template Compilation Functions

**Template Compilation Pipeline**

```mermaid
graph TB
    SourceTemplate["Source Template<br/>(command or agent .md)"]
    
    RoleData["Role Data<br/>(if agent from role)"]
    Workflows["Workflow Files<br/>({{workflows/...}})"]
    Standards["Standards Patterns<br/>({{standards/...}})"]
    
    CompileAgent["compile_agent()"]
    ProcessRole["Process role replacements<br/><<<key>>>...<<<END>>>"]
    ProcessWorkflows["process_workflows()<br/>Recursive expansion"]
    ProcessStandards["process_standards()<br/>Pattern resolution"]
    ReplacePlaywright["replace_playwright_tools()"]
    
    CompiledOutput["Compiled Output<br/>(.agent-os or .claude)"]
    
    SourceTemplate --> CompileAgent
    RoleData --> ProcessRole
    Workflows --> ProcessWorkflows
    Standards --> ProcessStandards
    
    CompileAgent --> ProcessRole
    ProcessRole --> ProcessWorkflows
    ProcessWorkflows --> ProcessStandards
    ProcessStandards --> ReplacePlaywright
    ReplacePlaywright --> CompiledOutput
```

Sources: [scripts/common-functions.sh:680-957]()

**Role Replacement Processing**

`compile_agent()` [scripts/common-functions.sh:807-947]() processes role data using delimiter-based format:

```
<<<key>>>
multi-line
value
<<<END>>>
```

The function:
1. Parses delimiter blocks from role data
2. Uses Perl to perform safe multi-line replacements
3. Replaces `{{key}}` placeholders in template
4. Creates temporary files for safe string handling

Role data is built at installation time (e.g., [scripts/project-install.sh:363-392]()) with keys like:
- `<<<id>>>` - Role identifier
- `<<<description>>>` - Role description
- `<<<your_role>>>` - Role instructions
- `<<<tools>>>` - Tool list
- `<<<areas_of_responsibility>>>` - Formatted list
- `<<<implementer_standards>>>` or `<<<verifier_standards>>>` - Standards file references

**Workflow Processing**

`process_workflows(content, base_dir, profile, processed_files)` [scripts/common-functions.sh:693-769]() recursively expands workflow references:

1. Finds all `{{workflows/...}}` references
2. Tracks processed files to prevent infinite recursion
3. Recursively processes nested workflow references
4. Uses Perl for safe multi-line replacement
5. Inserts warning message if workflow file not found

Example workflow reference in template:
```markdown
## Workflow

{{workflows/specification/create-spec-workflow}}
```

**Standards Processing**

`process_standards(content, base_dir, profile, standards_patterns)` [scripts/common-functions.sh:772-804]() resolves standards patterns to file paths:

1. Takes pattern list (e.g., `backend/*`, `testing/unit-tests.md`)
2. For wildcard patterns: finds all matching files using `get_profile_files()`
3. For specific files: resolves through profile inheritance
4. Returns list of `@agent-os/standards/...` file references
5. Used to populate standards sections in agent definitions

Example standards reference expansion:
```
Input:  backend/*
Output: @agent-os/standards/backend/api-design.md
        @agent-os/standards/backend/database-patterns.md
        @agent-os/standards/backend/security.md
```

**Playwright Tool Expansion**

`replace_playwright_tools(tools)` [scripts/common-functions.sh:684-690]() expands the `Playwright` keyword into the full list of 20+ Playwright MCP tool names for Claude Code integration.

Sources: [scripts/common-functions.sh:684-947]()

### Configuration Management

**Configuration Loading**

- `load_base_config()` [scripts/common-functions.sh:1069-1076]() - Loads `~/agent-os/config.yml`
- `load_project_config()` [scripts/common-functions.sh:1079-1086]() - Loads `project/agent-os/config.yml`

Sets global variables:
- `BASE_VERSION`, `BASE_PROFILE`, `BASE_MULTI_AGENT_MODE`, etc.
- `PROJECT_VERSION`, `PROJECT_PROFILE`, `PROJECT_MULTI_AGENT_MODE`, etc.

**Configuration Validation**

`validate_config(multi_agent_mode, single_agent_mode, profile)` [scripts/common-functions.sh:1089-1105]():
- Ensures at least one mode is enabled
- Validates profile directory exists
- Exits with error if validation fails

**Configuration Writing**

`write_project_config(version, profile, ...)` [scripts/common-functions.sh:1108-1139]() generates `agent-os/config.yml`:

```yaml
version: 2.1.0
last_compiled: 2024-01-15 10:30:45
profile: default
multi_agent_mode: true
multi_agent_tool: claude-code
single_agent_mode: false
```

Conditionally includes tool settings based on enabled modes.

Sources: [scripts/common-functions.sh:1069-1139]()

### Version Functions

`check_version_compatibility(base_version, project_version)` [scripts/common-functions.sh:964-977]() compares major version numbers:
- Extracts major version with `cut -d'.' -f1`
- Returns 0 if compatible, 1 if incompatible
- Used by update script to warn about version mismatches

### Installation Check Functions

- `is_agent_os_installed(project_dir)` [scripts/common-functions.sh:984-992]() - Checks for `agent-os/config.yml`
- `validate_base_installation()` [scripts/common-functions.sh:1007-1023]() - Validates `~/agent-os` exists
- `check_not_base_installation()` [scripts/common-functions.sh:1026-1044]() - Prevents installing in home directory

### Argument Parsing Helpers

`parse_bool_flag(current_value, next_value)` [scripts/common-functions.sh:1052-1062]() handles boolean flag parsing:
- Returns `"true 1"` if flag present without value
- Returns `"value 2"` if explicit true/false provided
- Used for flags like `--multi-agent-mode [true|false]`

Sources: [scripts/common-functions.sh:964-1062]()

---

## Script Usage Examples

### Base Installation

```bash
# Fresh installation
curl -sSL https://raw.githubusercontent.com/buildermethods/agent-os/main/scripts/base-install.sh | bash

# With verbose output
curl -sSL https://raw.githubusercontent.com/buildermethods/agent-os/main/scripts/base-install.sh | bash -s -- --verbose
```

### Project Installation

```bash
# Basic installation (uses defaults from base config)
~/agent-os/scripts/project-install.sh

# Install with custom profile
~/agent-os/scripts/project-install.sh --profile rails

# Install with specific mode configuration
~/agent-os/scripts/project-install.sh --multi-agent-mode true --multi-agent-tool claude-code

# Both modes enabled
~/agent-os/scripts/project-install.sh --multi-agent-mode true --single-agent-mode true

# Dry run to preview files
~/agent-os/scripts/project-install.sh --dry-run

# Re-install (deletes existing installation)
~/agent-os/scripts/project-install.sh --re-install
```

### Project Update

```bash
# Update with existing configuration
~/agent-os/scripts/project-update.sh

# Update and overwrite all files
~/agent-os/scripts/project-update.sh --overwrite-all

# Update only specific file types
~/agent-os/scripts/project-update.sh --overwrite-agents
~/agent-os/scripts/project-update.sh --overwrite-commands
~/agent-os/scripts/project-update.sh --overwrite-standards

# Change configuration
~/agent-os/scripts/project-update.sh --profile rails
~/agent-os/scripts/project-update.sh --multi-agent-mode false --single-agent-mode true

# Dry run to preview changes
~/agent-os/scripts/project-update.sh --dry-run --verbose
```

### Create Role

```bash
# Interactive role creation
~/agent-os/scripts/create-role.sh
```

Sources: [scripts/base-install.sh:1-702](), [scripts/project-install.sh:40-68](), [scripts/project-update.sh:42-70]()

---

# Page: File Format Reference

# File Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)
- [scripts/project-install.sh](scripts/project-install.sh)

</details>



## Purpose and Scope

This document provides technical specifications for all file formats used in Agent OS, including the standards index (`index.yml`), standards markdown files, specification folders, and product documentation files. These formats define how Agent OS stores and structures development standards, specifications, and product context.

For configuration file (`config.yml`) specifications, see [Configuration Reference](#9.1). For script usage and arguments, see [Script Reference](#9.2).

---

## File Format Overview

Agent OS uses a combination of YAML and Markdown files organized in specific directory structures. The following diagram shows how these file formats relate to each other in the system:

### System File Format Relationships

```mermaid
graph TB
    subgraph "agent-os/standards/"
        IndexYML["index.yml<br/>YAML index file"]
        RootMD["*.md files<br/>(root level)"]
        FolderMD["folder/*.md<br/>(organized by domain)"]
    end
    
    subgraph "agent-os/specs/"
        SpecFolder["YYYY-MM-DD-HHMM-slug/<br/>spec folder"]
        PlanMD["plan.md"]
        ShapeMD["shape.md"]
        StandardsMD["standards.md"]
        RefMD["references.md"]
        VisualsDir["visuals/"]
    end
    
    subgraph "agent-os/product/"
        MissionMD["mission.md"]
        RoadmapMD["roadmap.md"]
        TechStackMD["tech-stack.md"]
    end
    
    RootMD -->|"indexed by"| IndexYML
    FolderMD -->|"indexed by"| IndexYML
    IndexYML -->|"queried by<br/>/inject-standards"| StandardsMD
    RootMD -->|"content injected into"| StandardsMD
    FolderMD -->|"content injected into"| StandardsMD
    
    SpecFolder --> PlanMD
    SpecFolder --> ShapeMD
    SpecFolder --> StandardsMD
    SpecFolder --> RefMD
    SpecFolder --> VisualsDir
    
    MissionMD -.->|"read by<br/>/shape-spec"| ShapeMD
    RoadmapMD -.->|"read by<br/>/shape-spec"| ShapeMD
    TechStackMD -.->|"read by<br/>/shape-spec"| ShapeMD
```

Sources: [scripts/project-install.sh:278-382](), [commands/agent-os/discover-standards.md:162-164](), [commands/agent-os/shape-spec.md:183-192](), [commands/agent-os/plan-product.md:129-184]()

---

## Standards Index Format (index.yml)

### File Location

```
agent-os/standards/index.yml
```

### Purpose

The index file maps all standards markdown files to brief descriptions, enabling `/inject-standards` to quickly match standards to context without reading all files. Generated by `/index-standards` and updated by `/discover-standards`.

### YAML Structure

```yaml
folder-name:
  file-name:
    description: Brief one-line description
  another-file:
    description: Another brief description

another-folder:
  file-name:
    description: Brief description
```

### Structural Rules

| Rule | Description |
|------|-------------|
| **Folder names** | Alphabetized, lowercase with hyphens |
| **File names** | Alphabetized within folders, no `.md` extension |
| **Descriptions** | Single sentence, optimized for context matching |
| **Root keyword** | Reserved for files in `standards/` root (not subfolders) |

### Complete Example

```yaml
# Agent OS Standards Index

root:
  coding-style:
    description: General coding style, formatting, linting rules
  naming:
    description: File naming, variable naming, class naming conventions

api:
  error-handling:
    description: Error codes, exception handling, error response format
  response-format:
    description: API response envelope structure, status codes, pagination

database:
  migrations:
    description: Migration file structure, naming conventions, rollback patterns
  queries:
    description: Query patterns, N+1 prevention, indexing strategies
```

### Generation Logic

The index is generated by scanning all `.md` files in `agent-os/standards/` and its subdirectories. The generation process:

```mermaid
graph TD
    Start["scan standards/"] --> Root["find *.md in root"]
    Start --> Folders["find subfolders"]
    
    Root --> RootEntry["create 'root:' section"]
    Folders --> FolderLoop["for each folder"]
    FolderLoop --> FindMD["find *.md files"]
    FindMD --> FolderEntry["create 'foldername:' section"]
    
    RootEntry --> CheckExist["load existing index.yml"]
    FolderEntry --> CheckExist
    
    CheckExist --> Preserve["preserve existing descriptions"]
    Preserve --> NewDesc["prompt for new file descriptions"]
    NewDesc --> Sort["alphabetize folders and files"]
    Sort --> Write["write index.yml"]
```

Sources: [scripts/project-install.sh:278-382](), [commands/agent-os/index-standards.md:66-100]()

### Index Entry Lifecycle

| Stage | Description | Source |
|-------|-------------|--------|
| **New file** | No index entry exists | User prompted for description |
| **Existing file** | Has index entry | Description preserved as-is |
| **Deleted file** | Index entry but no file | Entry removed automatically |
| **Updated file** | File changed but indexed | Description unchanged (manual update needed) |

Sources: [commands/agent-os/index-standards.md:28-61]()

---

## Standards Markdown Files

### File Location Pattern

```
agent-os/standards/[folder]/[standard].md
agent-os/standards/[standard].md  (root level)
```

### Purpose

Standards files document patterns, conventions, and tribal knowledge extracted from the codebase. They are designed to be injected into AI context windows, so brevity is critical.

### Content Structure

Standards markdown files follow this general pattern:

```markdown
# Standard Name

[Lead with the rule - state what to do first]

[Code example showing the pattern]

- Additional rule or constraint
- Exception cases
- Common mistakes to avoid

[Optional: Why section - brief rationale]
```

### Writing Conventions

| Convention | Rule | Rationale |
|------------|------|-----------|
| **Lead with rule** | State what to do before explaining why | Scannable by AI agents |
| **Code examples** | Show, don't tell | Concrete over abstract |
| **Brevity** | Minimal words, maximum meaning | Context window cost |
| **Bullet points** | Lists over paragraphs | Quick scanning |
| **One concept** | Single standard per file | Focused injection |

### Format Examples

#### Good Standard Example

```markdown
# API Response Format

All API responses use this envelope:

\`\`\`json
{ "success": true, "data": { ... } }
{ "success": false, "error": { "code": "...", "message": "..." } }
\`\`\`

- Never return raw data without the envelope
- Error responses must include both code and message
- Success responses omit the error field entirely

**Why:** Frontend always knows where to find data or errors.
```

#### Poor Standard Example (Too Verbose)

```markdown
# Error Handling Guidelines

When an error occurs in our application, we have established a consistent 
pattern for how errors should be formatted and returned to the client. 
This helps maintain consistency across our API and makes it easier for 
frontend developers to handle errors appropriately.

Our error handling system is based on several key principles...

[continues for multiple paragraphs]
```

Sources: [commands/agent-os/discover-standards.md:166-196]()

### Recommended Markdown Elements

| Element | Usage | Example |
|---------|-------|---------|
| **Headings** | `#` for title, `##` for sections | `# Response Format` |
| **Code blocks** | Triple backticks with language | ` ```json ` |
| **Bullets** | `-` for lists | `- Never return null` |
| **Bold** | `**text**` for emphasis | `**Important:**` |
| **Inline code** | Single backticks | `` `success` field `` |

Avoid: Tables, images, links (except code references), excessive formatting.

Sources: [commands/agent-os/discover-standards.md:176-196]()

---

## Spec Folder Structure

### Folder Naming Convention

```
agent-os/specs/YYYY-MM-DD-HHMM-{feature-slug}/
```

Where:
- `YYYY-MM-DD-HHMM`: Timestamp when spec was created
- `{feature-slug}`: Lowercase, hyphen-separated, max 40 characters

**Example:** `2026-01-15-1430-user-comment-system/`

### Folder Contents

```
agent-os/specs/YYYY-MM-DD-HHMM-feature-slug/
├── plan.md           # Full implementation plan from Plan Mode
├── shape.md          # Shaping decisions and context
├── standards.md      # Relevant standards that apply
├── references.md     # Pointers to similar code
└── visuals/          # Mockups, screenshots (optional)
```

### File Format: plan.md

The complete plan generated by Claude Code's Plan Mode:

```markdown
# {Feature Name} - Implementation Plan

## Overview

[Brief description of what's being built]

## Tasks

### Task 1: Save Spec Documentation

[Always first task - saves all spec files]

### Task 2: {Implementation Task}

[Specific, actionable task]

### Task 3: {Next Task}

[Continue for all tasks...]
```

Sources: [commands/agent-os/shape-spec.md:129-158]()

### File Format: shape.md

Captures shaping decisions and context:

```markdown
# {Feature Name} — Shaping Notes

## Scope

[What we're building - user's description from Step 1]

## Decisions

- [Key decision made during shaping]
- [Constraint or requirement noted]
- [Trade-off chosen]

## Context

- **Visuals:** [List of visuals provided, or "None"]
- **References:** [Code references studied]
- **Product alignment:** [Notes from product context, or "N/A"]

## Standards Applied

- {folder}/{standard} — [why it applies]
- {folder}/{standard} — [why it applies]
```

| Section | Required | Purpose |
|---------|----------|---------|
| **Scope** | Yes | What's being built |
| **Decisions** | Yes | Key choices made |
| **Context** | Yes | Supporting materials |
| **Standards Applied** | Yes | Which standards guide this work |

Sources: [commands/agent-os/shape-spec.md:195-220]()

### File Format: standards.md

Full content of all standards that apply to this feature:

```markdown
# Standards for {Feature Name}

The following standards apply to this work.

---

## {folder}/{standard-name}

[Full content of the standard file copied here]

---

## {folder}/{another-standard}

[Full content of the standard file copied here]

---
```

**Note:** This file contains either:
1. **Full content** (copy content mode): Complete standard text
2. **File references** (reference mode): `@agent-os/standards/{folder}/{file}.md` paths

Sources: [commands/agent-os/shape-spec.md:223-242](), [commands/agent-os/inject-standards.md:179-226]()

### File Format: references.md

```markdown
# References for {Feature Name}

## Similar Implementations

### {Reference 1 name}

- **Location:** `src/features/comments/`
- **Relevance:** [Why this is relevant]
- **Key patterns:** [What to borrow from this]

### {Reference 2 name}

- **Location:** `lib/services/notification_service.rb`
- **Relevance:** [Why this is relevant]
- **Key patterns:** [What to adopt]
```

Sources: [commands/agent-os/shape-spec.md:244-260]()

### Spec Folder Creation Process

```mermaid
graph LR
    ShapeSpec["/shape-spec command"] --> GatherCtx["gather context<br/>(Steps 1-5)"]
    GatherCtx --> GenSlug["generate slug from<br/>feature description"]
    GenSlug --> Timestamp["add timestamp<br/>YYYY-MM-DD-HHMM"]
    Timestamp --> CreateDir["create specs/ folder if needed"]
    CreateDir --> MakeFolder["mkdir YYYY-MM-DD-HHMM-slug"]
    MakeFolder --> Task1["Plan Task 1:<br/>Save spec docs"]
    Task1 --> WriteFiles["write plan.md<br/>shape.md<br/>standards.md<br/>references.md"]
    WriteFiles --> CopyVisuals["copy visuals/ if any"]
```

Sources: [commands/agent-os/shape-spec.md:111-124]()

---

## Product Documentation Files

### File Locations

```
agent-os/product/mission.md
agent-os/product/roadmap.md
agent-os/product/tech-stack.md
```

### Purpose

Product documentation provides context for `/shape-spec` when planning features. These files align development work with product vision and technical constraints.

### File Format: mission.md

```markdown
# Product Mission

## Problem

[Description of the core problem this product solves]

## Target Users

[Who this product is for - target audience]

## Solution

[What makes this solution unique - key differentiator]
```

| Section | Content |
|---------|---------|
| **Problem** | Pain point being addressed |
| **Target Users** | Primary audience or user personas |
| **Solution** | Unique approach or differentiator |

Sources: [commands/agent-os/plan-product.md:129-145]()

### File Format: roadmap.md

```markdown
# Product Roadmap

## Phase 1: MVP

[List of must-have features for first usable version]

- Core feature 1
- Core feature 2
- Core feature 3

## Phase 2: Post-Launch

[List of planned future features]

- Enhancement 1
- Enhancement 2
- New capability 1
```

| Phase | Purpose |
|-------|---------|
| **Phase 1: MVP** | Minimum viable product features |
| **Phase 2: Post-Launch** | Future enhancements (can be "To be determined") |

Additional phases can be added as needed.

Sources: [commands/agent-os/plan-product.md:147-159]()

### File Format: tech-stack.md

```markdown
# Tech Stack

## Frontend

[Frontend technologies: React, Vue, vanilla JS, etc., or "N/A"]

## Backend

[Backend technologies: Rails, Node, Django, etc., or "N/A"]

## Database

[Database choice: PostgreSQL, MongoDB, etc., or "N/A"]

## Other

[Other tools, hosting, services - optional section]
```

**Note:** If a `global/tech-stack.md` standard exists, `/plan-product` will offer to reuse it.

Sources: [commands/agent-os/plan-product.md:161-184](), [commands/agent-os/plan-product.md:90-122]()

---

## Complete File System Layout

### Project Directory Structure

```mermaid
graph TB
    subgraph "Project Root"
        AgentOS["agent-os/"]
        Claude[".claude/"]
    end
    
    subgraph "agent-os/"
        Standards["standards/"]
        Product["product/"]
        Specs["specs/"]
    end
    
    subgraph "standards/"
        IndexFile["index.yml"]
        RootFiles["*.md (root level)"]
        APIFolder["api/"]
        DBFolder["database/"]
        GlobalFolder["global/"]
        OtherFolders["...other folders/"]
    end
    
    subgraph "product/"
        Mission["mission.md"]
        Roadmap["roadmap.md"]
        TechStack["tech-stack.md"]
    end
    
    subgraph "specs/"
        Spec1["YYYY-MM-DD-HHMM-slug-1/"]
        Spec2["YYYY-MM-DD-HHMM-slug-2/"]
    end
    
    subgraph ".claude/"
        Commands["commands/agent-os/"]
    end
    
    AgentOS --> Standards
    AgentOS --> Product
    AgentOS --> Specs
    
    Standards --> IndexFile
    Standards --> RootFiles
    Standards --> APIFolder
    Standards --> DBFolder
    Standards --> GlobalFolder
    Standards --> OtherFolders
    
    Product --> Mission
    Product --> Roadmap
    Product --> TechStack
    
    Specs --> Spec1
    Specs --> Spec2
    
    Claude --> Commands
```

Sources: [scripts/project-install.sh:195-202](), [scripts/project-install.sh:384-411]()

### Directory and File Summary Table

| Path | Type | Format | Generated By | Purpose |
|------|------|--------|--------------|---------|
| `agent-os/standards/index.yml` | File | YAML | `/index-standards` | Maps standards to descriptions |
| `agent-os/standards/*.md` | Files | Markdown | `/discover-standards` | Root-level standards |
| `agent-os/standards/{folder}/*.md` | Files | Markdown | `/discover-standards` | Domain-organized standards |
| `agent-os/product/mission.md` | File | Markdown | `/plan-product` | Product mission statement |
| `agent-os/product/roadmap.md` | File | Markdown | `/plan-product` | Development roadmap |
| `agent-os/product/tech-stack.md` | File | Markdown | `/plan-product` | Technology choices |
| `agent-os/specs/{timestamp-slug}/` | Directory | N/A | `/shape-spec` | Feature specification container |
| `agent-os/specs/{timestamp-slug}/plan.md` | File | Markdown | `/shape-spec` | Full implementation plan |
| `agent-os/specs/{timestamp-slug}/shape.md` | File | Markdown | `/shape-spec` | Shaping notes and decisions |
| `agent-os/specs/{timestamp-slug}/standards.md` | File | Markdown | `/shape-spec` | Applicable standards |
| `agent-os/specs/{timestamp-slug}/references.md` | File | Markdown | `/shape-spec` | Code references |
| `agent-os/specs/{timestamp-slug}/visuals/` | Directory | N/A | `/shape-spec` | Mockups and screenshots |
| `.claude/commands/agent-os/*.md` | Files | Markdown | `project-install.sh` | Claude Code commands |

---

## File Format Code Mapping

This diagram shows how code functions generate and consume different file formats:

```mermaid
graph TB
    subgraph "Generation Functions"
        CreateIndex["create_index()<br/>project-install.sh:278-382"]
        DiscoverStd["/discover-standards<br/>discover-standards.md:89-124"]
        IndexStd["/index-standards<br/>index-standards.md:66-100"]
        ShapeSpec["/shape-spec<br/>shape-spec.md:111-180"]
        PlanProduct["/plan-product<br/>plan-product.md:129-184"]
    end
    
    subgraph "File Formats"
        IndexYML["index.yml"]
        StandardsMD["standards/*.md"]
        SpecFolder["specs/YYYY-MM-DD-HHMM-slug/"]
        ProductMD["product/*.md"]
    end
    
    subgraph "Consumption Functions"
        InjectStd["/inject-standards<br/>inject-standards.md:59-67"]
        ShapeRead["/shape-spec Step 4<br/>shape-spec.md:77-90"]
        ShapeInject["/shape-spec Step 5<br/>shape-spec.md:93-109"]
    end
    
    CreateIndex -->|"writes"| IndexYML
    DiscoverStd -->|"creates"| StandardsMD
    DiscoverStd -->|"updates"| IndexYML
    IndexStd -->|"rebuilds"| IndexYML
    ShapeSpec -->|"creates"| SpecFolder
    PlanProduct -->|"creates"| ProductMD
    
    IndexYML -->|"queried by"| InjectStd
    StandardsMD -->|"read by"| InjectStd
    ProductMD -->|"read by"| ShapeRead
    IndexYML -->|"queried by"| ShapeInject
    StandardsMD -->|"read by"| ShapeInject
```

Sources: [scripts/project-install.sh:278-382](), [commands/agent-os/discover-standards.md:89-147](), [commands/agent-os/index-standards.md:10-125](), [commands/agent-os/shape-spec.md:1-262](), [commands/agent-os/plan-product.md:1-205](), [commands/agent-os/inject-standards.md:59-292]()

---

## File Format Validation Rules

### index.yml Validation

| Rule | Check | Error Handling |
|------|-------|----------------|
| **Valid YAML** | Syntax must parse | Exit with parse error |
| **Required sections** | At least one folder key | Warning if empty |
| **Description format** | Single line string | Prompt for correction |
| **File existence** | Referenced .md files exist | Remove stale entries |
| **Alphabetization** | Folders and files sorted | Auto-corrected on rebuild |

Sources: [scripts/project-install.sh:299-327](), [commands/agent-os/index-standards.md:55-61]()

### Standards Markdown Validation

| Rule | Check | Error Handling |
|------|-------|----------------|
| **File extension** | Must be `.md` | Ignored if wrong extension |
| **Non-empty** | Contains content | Warning if empty |
| **Heading** | Starts with `#` | Advisory (not enforced) |
| **No .backups** | Not in `.backups/` folder | Excluded from scanning |

Sources: [scripts/project-install.sh:232-245](), [commands/agent-os/index-standards.md:11-21]()

### Spec Folder Validation

| Rule | Check | Error Handling |
|------|-------|----------------|
| **Naming format** | `YYYY-MM-DD-HHMM-slug` pattern | Advisory warning |
| **Required files** | Contains plan.md | Task 1 creates all files |
| **Slug length** | Max 40 characters | Truncated if needed |

Sources: [commands/agent-os/shape-spec.md:111-124]()

---

## Reserved Keywords and Conventions

### Reserved Folder Names

| Keyword | Meaning | Usage |
|---------|---------|-------|
| `root` | Files in `standards/` directory root | Cannot create folder named "root" |

### File Naming Conventions

| Context | Pattern | Example |
|---------|---------|---------|
| **Standards files** | `{concept}.md` | `response-format.md` |
| **Standards folders** | `{domain}` | `api`, `database`, `frontend` |
| **Spec folders** | `YYYY-MM-DD-HHMM-{slug}` | `2026-01-15-1430-user-auth` |
| **Product files** | `{purpose}.md` | `mission.md`, `roadmap.md` |

### Common Folder Names

```
api/           - API routes, responses, authentication
database/      - Models, migrations, queries
frontend/      - UI components, state, routing
backend/       - Services, jobs, business logic
testing/       - Test patterns, fixtures, mocking
global/        - Cross-cutting concerns, naming, style
```

Sources: [commands/agent-os/discover-standards.md:92-93](), [commands/agent-os/index-standards.md:22-23](), [commands/agent-os/inject-standards.md:17-25]()

---

# Page: Community and Ecosystem

# Community and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



**Purpose:** This page provides an overview of the Agent OS community, the Builder Methods ecosystem it belongs to, and how to engage with the project. For specific contribution processes, see [Contributing Guidelines](#10.2). For detailed information about getting involved with development, see [Getting Involved](#10.1). For an overview of Builder Methods Pro and related resources, see [Builder Methods Ecosystem](#10.3).

Agent OS is an open-source project maintained by Brian Casel as part of the broader Builder Methods initiative. This document describes the project's community structure, available resources, and how it fits into the larger ecosystem of AI-driven development tools and practices.

---

## Agent OS Project Structure

Agent OS is hosted on GitHub and follows standard open-source practices for distribution, documentation, and community engagement.

### Repository Organization

The project is organized with the following key entry points:

| Resource | Location | Purpose |
|----------|----------|---------|
| GitHub Repository | `https://github.com/buildermethods/agent-os` | Source code, issues, releases |
| Main Documentation | `https://buildermethods.com/agent-os` | Installation, usage, best practices |
| README | [README.md:1-42]() | Quick start and overview |
| Change Log | `CHANGELOG.md` | Version history and release notes |

The [README.md:1-42]() file serves as the primary entry point, providing:
- Core capabilities overview [README.md:9-14]()
- Links to full documentation [README.md:18-20]()
- Update and release information [README.md:24-28]()
- Creator and community information [README.md:32-41]()

```mermaid
graph TD
    GitHubRepo["github.com/buildermethods/agent-os"]
    README["README.md"]
    CHANGELOG["CHANGELOG.md"]
    DocsWebsite["buildermethods.com/agent-os"]
    SourceCode["Source Code<br/>(scripts/, commands/, profiles/)"]
    
    GitHubRepo --> README
    GitHubRepo --> CHANGELOG
    GitHubRepo --> SourceCode
    GitHubRepo --> DocsWebsite
    
    README --> |"Links to"| DocsWebsite
    README --> |"Links to"| CHANGELOG
    
    DocsWebsite --> |"Installation guides"| Users["Users & Teams"]
    CHANGELOG --> |"Release notifications"| Users
    SourceCode --> |"Contributions"| Contributors["Contributors"]
    
    Users --> |"Issues & feedback"| GitHubRepo
    Contributors --> |"Pull requests"| GitHubRepo
```

**Diagram: Agent OS Project Structure**

Sources: [README.md:1-42]()

---

## The Builder Methods Ecosystem

Agent OS is created and maintained by Brian Casel as part of Builder Methods, an initiative focused on helping professional software developers and teams build with AI.

### Ecosystem Components

```mermaid
graph TB
    BrianCasel["Brian Casel<br/>(Creator)"]
    BuilderMethods["Builder Methods<br/>(buildermethods.com)"]
    
    subgraph "Open Source"
        AgentOS["Agent OS<br/>(github.com/buildermethods/agent-os)"]
    end
    
    subgraph "Free Resources"
        Newsletter["Builder Briefing Newsletter"]
        YouTube["YouTube Channel<br/>(@briancasel)"]
        FreeResources["Free AI Building Resources"]
    end
    
    subgraph "Premium Services"
        BMPro["Builder Methods Pro<br/>(Official Support & Community)"]
    end
    
    BrianCasel --> BuilderMethods
    BuilderMethods --> AgentOS
    BuilderMethods --> Newsletter
    BuilderMethods --> YouTube
    BuilderMethods --> FreeResources
    BuilderMethods --> BMPro
    
    AgentOS --> |"Enhances"| AITools["AI Coding Tools<br/>(Claude Code, Cursor, etc.)"]
    BMPro --> |"Support for"| AgentOS
```

**Diagram: Builder Methods Ecosystem Relationships**

The relationship between these components is documented in [README.md:32-41]():
- Brian Casel is the creator [README.md:34]()
- Builder Methods is the parent initiative [README.md:34]()
- Free resources are available to all [README.md:36-38]()
- Builder Methods Pro provides official support and community access [README.md:40]()

Sources: [README.md:32-41]()

---

## Staying Updated with Releases

Agent OS provides multiple channels for tracking project updates and new releases.

### Release Notification Channels

| Channel | Access | Update Frequency |
|---------|--------|------------------|
| GitHub Releases | `github.com/buildermethods/agent-os/releases` | Per release |
| CHANGELOG.md | Repository file | Per release |
| Release Subscription | Via buildermethods.com/agent-os | Major releases |

The [README.md:26]() file explicitly references the `CHANGELOG.md` file for tracking detailed version history. Users can subscribe for notifications of major new releases through the main documentation site [README.md:28]().

```mermaid
graph LR
    Release["New Version Released"]
    
    Release --> GitHubRelease["GitHub Release Page"]
    Release --> ChangeLog["CHANGELOG.md"]
    Release --> Subscribers["Subscribed Users"]
    
    GitHubRelease --> |"Detailed notes"| Developers["Developers"]
    ChangeLog --> |"Complete history"| Developers
    Subscribers --> |"Email notification<br/>(major releases)"| BuilderMethodsSite["buildermethods.com"]
    
    Developers --> |"Review changes"| DecisionPoint{"Action?"}
    DecisionPoint --> |"Update project"| UpdateCmd["project-update.sh"]
    DecisionPoint --> |"Learn more"| DocsWebsite["Documentation Site"]
```

**Diagram: Release Notification Flow**

For detailed version history and migration guidance, see [Version History](#8.3) and [Migration Guide](#8.2).

Sources: [README.md:24-28]()

---

## Community Resources and Engagement

Builder Methods provides multiple resources for learning about and engaging with AI-driven development practices, including Agent OS.

### Available Resources

The [README.md:36-41]() section outlines the following community resources:

| Resource | Type | Access | Purpose |
|----------|------|--------|---------|
| Builder Briefing | Newsletter | `buildermethods.com` | Free AI building resources |
| YouTube | Video content | `youtube.com/@briancasel` | Tutorials and updates |
| Builder Methods Pro | Premium community | `buildermethods.com/pro` | Official support and community |
| Documentation | Web docs | `buildermethods.com/agent-os` | Complete technical documentation |

```mermaid
graph TD
    User["Developer/Team"]
    
    subgraph "Learning Resources"
        Newsletter["Builder Briefing Newsletter<br/>(buildermethods.com)"]
        YouTube["YouTube Channel<br/>(@briancasel)"]
        Docs["Documentation Site<br/>(buildermethods.com/agent-os)"]
    end
    
    subgraph "Support & Community"
        BMPro["Builder Methods Pro<br/>(buildermethods.com/pro)"]
        GitHub["GitHub Issues<br/>(github.com/buildermethods/agent-os)"]
    end
    
    User --> |"Subscribe"| Newsletter
    User --> |"Watch"| YouTube
    User --> |"Read"| Docs
    User --> |"Join"| BMPro
    User --> |"Report issues<br/>Request features"| GitHub
    
    BMPro --> |"Official support"| User
    BMPro --> |"Community connection"| OtherBuilders["Other AI-First Builders"]
```

**Diagram: Community Resource Hub**

Sources: [README.md:36-41]()

---

## Official Support via Builder Methods Pro

For teams and professionals requiring official support, Builder Methods Pro provides dedicated resources.

### Builder Methods Pro Features

As described in [README.md:40](), Builder Methods Pro offers:

- **Official Support**: Direct assistance with Agent OS implementation and usage
- **Community Access**: Connect with other AI-first builders
- **Advanced Resources**: Additional materials and guidance for professional development

Builder Methods Pro is accessed through `buildermethods.com/pro` and represents the official support channel for Agent OS beyond community-driven support through GitHub issues.

```mermaid
graph LR
    BMPro["Builder Methods Pro<br/>(buildermethods.com/pro)"]
    
    BMPro --> Support["Official Support"]
    BMPro --> Community["AI-First Builder Community"]
    BMPro --> Resources["Advanced Resources"]
    
    Support --> AgentOSHelp["Agent OS<br/>Implementation Support"]
    Community --> Collaboration["Connect & Collaborate"]
    Resources --> ProContent["Professional Development<br/>Materials"]
    
    Teams["Professional Teams"] --> |"Subscribe"| BMPro
    IndividualDevs["Individual Developers"] --> |"Subscribe"| BMPro
```

**Diagram: Builder Methods Pro Support Structure**

For contributing code and documentation to Agent OS, see [Contributing Guidelines](#10.2). For specific ways to participate in development, see [Getting Involved](#10.1).

Sources: [README.md:40-41]()

---

## Integration with AI Tool Ecosystem

Agent OS is designed to work alongside popular AI coding tools rather than replace them.

### Supported AI Tools

As stated in [README.md:7](), Agent OS "works alongside Claude Code, Cursor, Antigravity, and other AI tools" and supports "any language, any framework."

| Tool Category | Integration Approach | Agent OS Role |
|---------------|---------------------|---------------|
| Claude Code | Plan Mode enhancement | Standards injection, spec shaping |
| Cursor | Context enrichment | Standards provision, pattern guidance |
| Antigravity | Workflow support | Pattern discovery, standard management |
| Other AI Tools | Standards-based | Universal standards format |

For detailed integration patterns, see [Integration with AI Tools](#5.3).

```mermaid
graph TD
    AgentOS["Agent OS<br/>(Standards Management)"]
    
    subgraph "AI Coding Tools"
        Claude["Claude Code<br/>(Plan Mode)"]
        Cursor["Cursor"]
        Antigravity["Antigravity"]
        OtherTools["Other AI Tools"]
    end
    
    AgentOS --> |"/inject-standards"| Claude
    AgentOS --> |"/inject-standards"| Cursor
    AgentOS --> |"/inject-standards"| Antigravity
    AgentOS --> |"Standards .md files"| OtherTools
    
    Claude --> |"Enhanced with standards"| BetterCode["Better Code Output"]
    Cursor --> |"Context-aware with patterns"| BetterCode
    Antigravity --> |"Aligned with conventions"| BetterCode
    OtherTools --> |"Standards-informed"| BetterCode
```

**Diagram: Agent OS Integration with AI Tool Ecosystem**

Sources: [README.md:7]()

---

## Project Maintenance and Roadmap

Agent OS follows a versioned release cycle with a clear maintenance model.

### Maintenance Structure

- **Creator**: Brian Casel [README.md:34]()
- **Organization**: Builder Methods [README.md:34]()
- **Release Documentation**: `CHANGELOG.md` [README.md:26]()
- **Version**: Current version defined in base installation `config.yml`

For understanding the evolution and strategic direction of Agent OS, see [v3.0 Philosophical Shift](#8.1) and [Version History](#8.3).

Sources: [README.md:32-34](), [README.md:26]()

---

# Page: Getting Involved

# Getting Involved

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Agent OS follows a **Discussions-first workflow** [.github/CONTRIBUTING.md:3]() to keep the project manageable while remaining open to community input. This approach ensures that maintainer time is protected while still allowing for community-driven improvements.

This page explains how to participate in the Agent OS community and contribute to the project, covering the Discussions-first workflow, contribution pathways, pull request guidelines, and feature proposal processes. For behavioral expectations, see [Code of Conduct (8.2)](#). For detailed contribution guidelines, see [Contributing Guidelines (8.3)](#). For paid support options, see [Builder Methods Ecosystem (8.4)](#).
</thinking>

**Sources:** [.github/CONTRIBUTING.md:3]()

---

## Discussions-First Workflow

All community interactions begin in GitHub Discussions, not in the Issues tab. This workflow prevents the Issues tab from becoming cluttered with questions, feature requests, or unconfirmed bugs.

**Decision Tree: Contribution Pathways**

```mermaid
graph TD
    START["I want to contribute<br/>to Agent OS"]
    
    START --> WHAT{"What type of<br/>contribution?"}
    
    WHAT -->|"Bug report"| CHECK_DOCS1["Check documentation<br/>buildermethods.com/agent-os"]
    WHAT -->|"Feature idea"| CHECK_DOCS2["Check documentation<br/>buildermethods.com/agent-os"]
    WHAT -->|"Question"| QA["Post in Discussions:<br/>Q&A category"]
    WHAT -->|"Bug fix code"| BUG_PR["Create Pull Request<br/>with [bug fix] in title"]
    WHAT -->|"Documentation fix"| DOCS_PR["Create Pull Request<br/>docs-only"]
    
    CHECK_DOCS1 -->|"Not documented"| BUG_DISC["Post in Discussions:<br/>Bugs category"]
    CHECK_DOCS1 -->|"Already documented"| QA
    
    CHECK_DOCS2 -->|"Not supported"| IDEAS_DISC["Post in Discussions:<br/>Ideas category"]
    CHECK_DOCS2 -->|"Already supported"| QA
    
    BUG_DISC --> MAINTAINER_REVIEW{"Maintainer<br/>confirms bug?"}
    MAINTAINER_REVIEW -->|"Yes"| ISSUE["Promoted to<br/>GitHub Issue"]
    MAINTAINER_REVIEW -->|"No"| CLOSED1["Discussion closed"]
    
    IDEAS_DISC --> COMMUNITY_FEEDBACK["Community feedback<br/>& discussion"]
    COMMUNITY_FEEDBACK --> APPROVED{"Maintainer labels<br/>'approved'?"}
    APPROVED -->|"Yes"| FEATURE_PR["Feature PR may<br/>be submitted"]
    APPROVED -->|"No (not now)"| CLOSED2["Discussion closed<br/>(may be revisited later)"]
    
    ISSUE --> BUG_PR
    FEATURE_PR --> CODE_REVIEW["Code review<br/>by maintainers"]
    BUG_PR --> CODE_REVIEW
    DOCS_PR --> CODE_REVIEW
    
    CODE_REVIEW --> MERGED{"Accepted?"}
    MERGED -->|"Yes"| RELEASE["Merged into repository"]
    MERGED -->|"No"| FEEDBACK["Revision requested<br/>or declined"]
    
    QA --> COMMUNITY_HELP["Community answers<br/>or maintainer responds"]
```

**Sources:** [.github/CONTRIBUTING.md:7-18]()

---

## Contribution Pathways

Agent OS accepts three primary types of community contributions through GitHub Discussions, plus direct pull requests for certain changes.

### Discussions Categories

| Category | Purpose | Outcome |
|----------|---------|---------|
| **Bugs** | Report suspected bugs or unexpected behavior | Maintainers may promote confirmed bugs to GitHub Issues |
| **Ideas** | Share feature proposals and enhancement suggestions | Maintainer may label as `approved`, allowing PR submission |
| **Q&A** | Ask questions and share knowledge with the community | Community members and maintainers provide answers |

**Requirements before posting:**
- Check the official documentation at `buildermethods.com/agent-os` [.github/CONTRIBUTING.md:10,13]()
- Search existing discussions to avoid duplicates
- Provide clear, reproducible examples for bugs

**Sources:** [.github/CONTRIBUTING.md:9-15]()

### Pull Request Types

Agent OS accepts three types of pull requests, each with different requirements:

**Pull Request Workflow**

```mermaid
graph TB
    subgraph "Bug-Fix PRs"
        BUG_PR["Pull Request"]
        BUG_TITLE["Title must include<br/>[bug fix]"]
        BUG_DESC["Description includes:<br/>• Steps to reproduce<br/>• Testing steps<br/>• Expected vs actual behavior"]
        
        BUG_PR --> BUG_TITLE
        BUG_PR --> BUG_DESC
    end
    
    subgraph "Feature PRs"
        FEATURE_START["Discussion in Ideas category"]
        FEATURE_FEEDBACK["Community feedback gathered"]
        FEATURE_APPROVED["Maintainer labels 'approved'"]
        FEATURE_PR["Pull Request submitted"]
        
        FEATURE_START --> FEATURE_FEEDBACK
        FEATURE_FEEDBACK --> FEATURE_APPROVED
        FEATURE_APPROVED --> FEATURE_PR
    end
    
    subgraph "Docs-Only PRs"
        DOCS_PR["Pull Request"]
        DOCS_TYPES["Types accepted:<br/>• Typo fixes<br/>• Clarifications<br/>• Documentation improvements"]
        
        DOCS_PR --> DOCS_TYPES
    end
    
    subgraph "Review Process"
        REVIEW["Maintainer code review"]
        TESTS["Tests pass"]
        STANDARDS["Follows code standards"]
        COMPAT["Compatibility checked"]
        
        REVIEW --> TESTS
        REVIEW --> STANDARDS
        REVIEW --> COMPAT
    end
    
    BUG_DESC --> REVIEW
    FEATURE_PR --> REVIEW
    DOCS_TYPES --> REVIEW
    
    TESTS --> DECISION{"Approved?"}
    STANDARDS --> DECISION
    COMPAT --> DECISION
    
    DECISION -->|"Yes"| MERGE["Merged to repository"]
    DECISION -->|"No"| REVISIONS["Revisions requested<br/>or PR declined"]
```

**Sources:** [.github/CONTRIBUTING.md:21-34]()

### Bug-Fix Pull Requests

Requirements for bug-fix PRs [.github/CONTRIBUTING.md:25-26]():
- Include `[bug fix]` in the PR title
- Clearly describe steps to reproduce the bug
- Explain how to test the fix
- Show the difference between expected and actual behavior

These PRs do not require prior discussion but must demonstrate a clear, reproducible bug.

### Feature Pull Requests

Feature PRs have the strictest requirements [.github/CONTRIBUTING.md:28-30]():

> Ideas are welcome, but new features are rarely accepted into core due to long-term roadmap, maintainability, and support implications. A declined PR doesn't mean "never"—it means "not now."

**Required process:**
1. Start with a Discussion in the **Ideas** category
2. Gather community feedback
3. Wait for maintainer to label as `approved`
4. Only then submit a PR

Submitting a feature PR without prior approval risks having the PR declined, wasting contributor effort.

**Sources:** [.github/CONTRIBUTING.md:28-30]()

### Documentation-Only Pull Requests

Docs-only PRs are always welcomed [.github/CONTRIBUTING.md:32-33]():
- Typo corrections
- Clarifications
- Documentation improvements
- No prior discussion required

---

## Feature Proposal Process

When proposing a new feature or integration, follow this structured approach to maximize chances of acceptance.

**Feature Proposal Template**

```mermaid
graph LR
    OPEN["Open Discussion<br/>in Ideas category"]
    
    subgraph "Required Content"
        PROBLEM["Problem & Motivation<br/>What issue does this solve?"]
        PROPOSED["Proposed Change<br/>How would it work?"]
        ALTERNATIVES["Alternatives Considered<br/>What other approaches exist?"]
        UX["User Experience Impact<br/>How does this affect users?"]
        COMPAT["Updating & Compatibility<br/>Breaking changes?<br/>Migration path?"]
    end
    
    OPEN --> PROBLEM
    OPEN --> PROPOSED
    OPEN --> ALTERNATIVES
    OPEN --> UX
    OPEN --> COMPAT
    
    PROBLEM --> FEEDBACK["Community feedback<br/>& discussion"]
    PROPOSED --> FEEDBACK
    ALTERNATIVES --> FEEDBACK
    UX --> FEEDBACK
    COMPAT --> FEEDBACK
    
    FEEDBACK --> MAINTAINER["Maintainer evaluation"]
    MAINTAINER --> DECISION{"Labeled<br/>'approved'?"}
    
    DECISION -->|"Yes"| PR_ALLOWED["PR may be submitted"]
    DECISION -->|"No"| DECLINED["Not aligned with roadmap<br/>(may be revisited later)"]
```

**Sources:** [.github/CONTRIBUTING.md:37-46]()

### Required Discussion Elements

A complete feature proposal includes [.github/CONTRIBUTING.md:40-43]():

1. **Problem & Motivation:** What specific issue does this feature solve? Why is it needed?

2. **Proposed Change:** How would the feature work? What changes to Agent OS are required?

3. **Alternatives:** What other approaches were considered? Why is this approach preferred?

4. **User Experience Impact:** How will this affect existing users? New users? Different AI tools?

5. **Updating & Compatibility Considerations:** Are there breaking changes? What's the migration path? How does it affect existing projects?

---

## Community Participation Guidelines

### Code of Conduct

All participants must follow the Code of Conduct [.github/CONTRIBUTING.md:49-51](). Key principles [.github/CODE_OF_CONDUCT.md:1-6]():
- Be respectful and constructive
- Assume good intent
- Keep discussions on-topic
- No harassment or discrimination

For full behavioral expectations and reporting mechanisms, see [Code of Conduct (8.2)](#).

### Paid Support Option

For guaranteed support responses, Builder Methods Pro membership is available [.github/ISSUE_TEMPLATE/config.yml:16-18]():
- Direct access to maintainers (Brian & team)
- Priority support responses
- Access to community chat, workshops, courses

See [Builder Methods Ecosystem (8.4)](#) for details.

**Sources:** [.github/CONTRIBUTING.md:49-51,17](), [.github/CODE_OF_CONDUCT.md:1-6](), [.github/ISSUE_TEMPLATE/config.yml:16-18]()

---

## Contributing Governance Files

The contributing workflow is defined by files in the `.github/` directory:

**GitHub Configuration Files**

```mermaid
graph TB
    subgraph "GitHub Repository Structure"
        CONTRIB[".github/CONTRIBUTING.md<br/>Main contributing guide<br/>Discussions-first workflow"]
        COC[".github/CODE_OF_CONDUCT.md<br/>Behavioral expectations<br/>Contact: buildermethods.com/contact"]
        ISSUE_CONFIG[".github/ISSUE_TEMPLATE/config.yml<br/>blank_issues_enabled: false<br/>Redirects to Discussions"]
    end
    
    subgraph "Discussion Categories"
        BUGS["Discussions/Bugs<br/>Bug reports & fixes"]
        IDEAS["Discussions/Ideas<br/>Feature requests"]
        QA["Discussions/Q&A<br/>Community support"]
    end
    
    subgraph "GitHub Features"
        ISSUES["GitHub Issues<br/>(Maintainer-created only)"]
        PRS["Pull Requests<br/>• Bug fixes<br/>• Features (approved)<br/>• Documentation"]
    end
    
    ISSUE_CONFIG -->|"contact_links"| BUGS
    ISSUE_CONFIG -->|"contact_links"| IDEAS
    ISSUE_CONFIG -->|"contact_links"| QA
    
    CONTRIB --> BUGS
    CONTRIB --> IDEAS
    CONTRIB --> QA
    COC --> BUGS
    COC --> IDEAS
    COC --> QA
    
    BUGS -->|"Maintainer confirms"| ISSUES
    IDEAS -->|"Labeled 'approved'"| PRS
    
    ISSUES --> PRS
```

**Sources:** [.github/CONTRIBUTING.md:1-52](), [.github/CODE_OF_CONDUCT.md:1-6](), [.github/ISSUE_TEMPLATE/config.yml:1-23]()

**Sources:** [.github/CONTRIBUTING.md:1-52]()

### GitHub Governance Files

The repository includes three key governance files in the `.github/` directory:

| File | Purpose | Key Configuration |
|------|---------|-------------------|
| `.github/CONTRIBUTING.md` | Main contributing guidelines | Defines Discussions-first workflow, PR requirements |
| `.github/CODE_OF_CONDUCT.md` | Behavioral standards | Defines respectful conduct, contact info |
| `.github/ISSUE_TEMPLATE/config.yml` | Issue redirect configuration | `blank_issues_enabled: false`, redirects to Discussions |

The `config.yml` file [.github/ISSUE_TEMPLATE/config.yml:1-23]() enforces the Discussions-first workflow by disabling direct issue creation and providing `contact_links` to:
- Discussions/Bugs category [.github/ISSUE_TEMPLATE/config.yml:4-6]()
- Discussions/Ideas category [.github/ISSUE_TEMPLATE/config.yml:8-10]()
- Discussions/Q&A category [.github/ISSUE_TEMPLATE/config.yml:12-14]()
- Builder Methods Pro membership [.github/ISSUE_TEMPLATE/config.yml:16-18]()
- Official documentation [.github/ISSUE_TEMPLATE/config.yml:20-22]()

This structure enforces the Discussions-first workflow at the GitHub configuration level, preventing bypasses of the community process.

**Sources:** [.github/CONTRIBUTING.md:1-52](), [.github/CODE_OF_CONDUCT.md:1-6](), [.github/ISSUE_TEMPLATE/config.yml:1-23]()

---

## Summary: Where to Go

| I want to... | Where to go | Requirements |
|-------------|-------------|--------------|
| Report a bug | Discussions → Bugs | Check docs first |
| Suggest a feature | Discussions → Ideas | Check docs first |
| Ask a question | Discussions → Q&A | Search existing threads |
| Fix a bug | Pull Request | Include `[bug fix]` in title |
| Implement a feature | Discussions → Ideas first | Wait for `approved` label |
| Fix documentation | Pull Request | Submit directly |
| Get guaranteed support | Builder Methods Pro | Paid membership |

**Sources:** [.github/CONTRIBUTING.md:7-18,21-34]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical guidelines for contributing to Agent OS. It covers code contributions, standards contributions, documentation improvements, and the development workflow for maintaining the project.

For information about getting involved with the Builder Methods community, see [Getting Involved](#10.1). For the broader Builder Methods ecosystem, see [Builder Methods Ecosystem](#10.3).

---

## Contribution Types

Agent OS accepts several types of contributions, each with specific workflows and requirements:

| Contribution Type | Primary Files | Review Process |
|------------------|---------------|----------------|
| Core Scripts | `scripts/*.sh` | Full code review + testing |
| Commands | `commands/*.sh` | Code review + documentation |
| Base Standards | `profiles/*/standards/*.md` | Standards review + indexing |
| Documentation | Wiki, README.md, CHANGELOG.md | Documentation review |
| Profile Templates | `profiles/*` | Architecture review |
| Common Functions | `scripts/common-functions.sh` | High scrutiny + backward compatibility |

Sources: [README.md:1-42]()

---

## Development Environment Setup

### Prerequisites

Before contributing, set up a development environment that includes both base and project installations:

```mermaid
graph TD
    Fork["Fork Repository<br/>github.com/buildermethods/agent-os"]
    Clone["Clone Fork<br/>git clone"]
    BaseInstall["Base Installation<br/>scripts/base-install.sh"]
    TestProj["Test Project Setup<br/>Create sample project"]
    ProjInstall["Project Installation<br/>scripts/project-install.sh"]
    Validate["Validate Setup<br/>Run all commands"]
    
    Fork --> Clone
    Clone --> BaseInstall
    BaseInstall --> TestProj
    TestProj --> ProjInstall
    ProjInstall --> Validate
```

**Setup Commands:**

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/agent-os.git
cd agent-os

# Install base system
./scripts/base-install.sh

# Create test project
mkdir -p ~/test-agent-os-project
cd ~/test-agent-os-project
git init

# Install into test project
~/agent-os/scripts/project-install.sh

# Verify installation
ls -la .agent-os/
ls -la .claude/commands/agent-os/
```

Sources: [README.md:18-20]()

---

## Code Contribution Workflow

### Script Architecture

Understanding the script architecture is essential for code contributions:

```mermaid
graph TB
    subgraph "Entry Points"
        BaseInstall["base-install.sh<br/>Base system setup"]
        ProjInstall["project-install.sh<br/>Project installation"]
        ProjUpdate["project-update.sh<br/>Update existing"]
        CreateProf["create-profile.sh<br/>Profile creation"]
    end
    
    subgraph "Shared Library"
        CommonFuncs["common-functions.sh"]
        Output["output_* functions<br/>Colored output"]
        YAML["parse_yaml<br/>extract_yaml_value"]
        Profile["get_profile_inheritance_chain<br/>merge_profile_standards"]
        Files["copy_commands_to_project<br/>generate_standards_index"]
    end
    
    subgraph "Commands"
        DiscoverStd["/discover-standards"]
        InjectStd["/inject-standards"]
        IndexStd["/index-standards"]
        ShapeSpec["/shape-spec"]
        PlanProduct["/plan-product"]
    end
    
    BaseInstall --> CommonFuncs
    ProjInstall --> CommonFuncs
    ProjUpdate --> CommonFuncs
    CreateProf --> CommonFuncs
    
    CommonFuncs --> Output
    CommonFuncs --> YAML
    CommonFuncs --> Profile
    CommonFuncs --> Files
    
    ProjInstall --> DiscoverStd
    ProjInstall --> InjectStd
    ProjInstall --> IndexStd
    ProjInstall --> ShapeSpec
    ProjInstall --> PlanProduct
```

Sources: High-level diagrams (Installation Architecture & Profile Inheritance)

### Code Style Guidelines

**Shell Scripts (`scripts/*.sh`, `commands/*.sh`):**

- Use bash shebangs: `#!/usr/bin/env bash`
- Set strict error handling: `set -euo pipefail`
- Source `common-functions.sh` for shared utilities
- Use descriptive variable names in `snake_case`
- Add comments for complex logic blocks
- Use `output_*` functions from common-functions.sh for consistent messaging

**Example Pattern:**

```bash
#!/usr/bin/env bash
set -euo pipefail

# Source common functions
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/common-functions.sh"

# Function pattern
function validate_installation() {
  local install_dir="${1:-}"
  
  if [[ -z "${install_dir}" ]]; then
    output_error "Installation directory required"
    return 1
  fi
  
  output_info "Validating installation at ${install_dir}"
  # Implementation...
}
```

Sources: High-level diagrams (Installation Architecture)

---

## Contributing to Core Scripts

### Modifying Installation Scripts

When modifying `base-install.sh` or `project-install.sh`:

```mermaid
graph LR
    Change["Identify Change"]
    CommonFunc["Check if common-functions.sh<br/>needs update"]
    Backward["Ensure backward<br/>compatibility"]
    Test["Test on fresh install"]
    Update["Update on existing"]
    Doc["Update documentation"]
    
    Change --> CommonFunc
    CommonFunc --> Backward
    Backward --> Test
    Test --> Update
    Update --> Doc
```

**Critical Requirements:**

1. **Backward Compatibility**: Existing installations must continue working
2. **Version Awareness**: Check `config.yml` version field for conditional behavior
3. **Error Handling**: All failure paths must output clear error messages
4. **Idempotency**: Scripts should be safe to run multiple times

**Testing Checklist:**

- [ ] Fresh base installation works
- [ ] Fresh project installation works  
- [ ] Update on existing project works
- [ ] Profile inheritance resolves correctly
- [ ] All commands copy successfully
- [ ] Index generation succeeds

Sources: High-level diagrams (Installation Architecture & Profile Inheritance)

### Modifying Common Functions

Changes to `scripts/common-functions.sh` require extra scrutiny:

| Function Category | Impact Level | Review Requirements |
|------------------|--------------|-------------------|
| `output_*` functions | High | Visual testing across all scripts |
| `parse_yaml`, `extract_yaml_value` | Critical | Test with all config.yml variants |
| Profile inheritance functions | Critical | Test complex inheritance chains |
| File operation helpers | Medium | Test on different file systems |

**Example: Adding a New Output Function**

If adding a new output function to `common-functions.sh`:

1. Follow existing patterns (`output_info`, `output_error`, etc.)
2. Use consistent color codes
3. Test with all terminal types
4. Update all scripts that could benefit
5. Document in code comments

Sources: High-level diagrams (Common Functions Library)

---

## Contributing Commands

### Command Structure

All commands follow a standard structure:

```mermaid
graph TD
    Entry["Command Entry Point<br/>commands/command-name.sh"]
    Context["Parse Context<br/>Current directory/conversation"]
    Standards["Load Standards<br/>.agent-os/standards/index.yml"]
    Process["Command Logic<br/>Core functionality"]
    Output["Format Output<br/>XML or markdown"]
    
    Entry --> Context
    Context --> Standards
    Standards --> Process
    Process --> Output
```

**Standard Command Template:**

```bash
#!/usr/bin/env bash
set -euo pipefail

# Command metadata
COMMAND_NAME="command-name"
COMMAND_VERSION="3.0"

# Find .agent-os directory
function find_agent_os_dir() {
  local current_dir="$(pwd)"
  while [[ "${current_dir}" != "/" ]]; do
    if [[ -d "${current_dir}/.agent-os" ]]; then
      echo "${current_dir}/.agent-os"
      return 0
    fi
    current_dir="$(dirname "${current_dir}")"
  done
  echo "Error: .agent-os directory not found" >&2
  return 1
}

# Main logic
function main() {
  local agent_os_dir
  agent_os_dir="$(find_agent_os_dir)" || exit 1
  
  # Command implementation
  # ...
}

main "$@"
```

### Adding a New Command

**Process:**

1. Create `commands/new-command.sh` following template
2. Implement core logic
3. Add to `project-install.sh` copy list
4. Test in `.claude/commands/agent-os/` context
5. Document in Command Reference (#6)
6. Update CHANGELOG.md

**Integration Points:**

- Commands read from `.agent-os/standards/`
- Commands output to `.agent-os/specs/` or `.agent-os/product/`
- Commands use `index.yml` for discovery
- Commands may call other commands internally

Sources: High-level diagrams (Standards Discovery & Injection System)

---

## Contributing Standards

### Standards Contribution Workflow

Contributing standards to base profiles follows a specific pattern:

```mermaid
graph LR
    Discover["Use /discover-standards<br/>in real project"]
    Refine["Refine standard markdown<br/>.agent-os/standards/"]
    Test["Test injection<br/>/inject-standards"]
    Copy["Copy to base profile<br/>~/agent-os/profiles/"]
    Index["Rebuild index<br/>/index-standards"]
    PR["Submit pull request"]
    
    Discover --> Refine
    Refine --> Test
    Test --> Copy
    Copy --> Index
    Index --> PR
```

### Standard File Format

Standards must follow the markdown format expected by the indexing system:

```markdown
# Standard Name

## Overview
Brief description of the pattern or convention.

## Context
When this standard applies (technologies, patterns, scenarios).

## Implementation
Detailed guidance on applying the standard.

## Examples
Code examples demonstrating the standard.

## Detection Rules (Optional)
Keywords or patterns for automatic detection.
```

**Metadata for `index.yml`:**

The `/index-standards` command automatically extracts:
- Title from `# ` heading
- Description from first paragraph
- Filename for reference
- Keywords from content

### Standards Organization

Base profile standards in `profiles/default/standards/` should be organized by domain:

```
profiles/default/standards/
├── api/              # API design patterns
├── backend/          # Backend architecture
├── frontend/         # Frontend patterns
├── testing/          # Testing practices
├── database/         # Data modeling
└── general/          # Cross-cutting concerns
```

**Profile-Specific Standards:**

Custom profiles (e.g., `profiles/rails/`) should:
1. Inherit from `default` in profile config
2. Only include standards specific to that profile
3. Override default standards when necessary
4. Document profile purpose in README

Sources: High-level diagrams (Standards Discovery & Injection System)

---

## Documentation Contributions

### Documentation Structure

Agent OS documentation spans multiple locations:

| Location | Purpose | Update Frequency |
|----------|---------|------------------|
| `README.md` | Project overview, quick start | Per release |
| `CHANGELOG.md` | Version history | Per release |
| Wiki pages | Comprehensive documentation | Ongoing |
| Code comments | Implementation details | With code changes |
| Standard files | Pattern documentation | With standards |

### Updating CHANGELOG.md

Follow Keep a Changelog format:

```markdown
## [3.1.0] - 2025-01-15

### Added
- New command: /validate-standards for standard quality checks
- Profile templates for Python and Django projects

### Changed  
- Improved index.yml generation performance
- Enhanced /inject-standards context detection

### Fixed
- Profile inheritance circular dependency detection
- Standards merging with special characters in filenames

### Deprecated
- Legacy /create-tasks command (use Plan Mode instead)
```

Sources: [README.md:26-27]()

---

## Testing and Validation

### Testing Strategy

```mermaid
graph TD
    subgraph "Manual Testing"
        Fresh["Fresh installation tests"]
        Update["Update scenario tests"]
        Profile["Profile inheritance tests"]
        Commands["Command execution tests"]
    end
    
    subgraph "Integration Testing"
        RealProj["Real project scenarios"]
        MultiProf["Multiple profile chains"]
        EdgeCase["Edge case handling"]
    end
    
    subgraph "Validation"
        Syntax["Shell script syntax"]
        Links["File path validation"]
        Index["Index generation validation"]
    end
    
    Fresh --> RealProj
    Update --> RealProj
    Profile --> MultiProf
    Commands --> RealProj
    
    RealProj --> Syntax
    MultiProf --> Links
    EdgeCase --> Index
```

### Manual Test Scenarios

Before submitting a pull request:

**Installation Tests:**

```bash
# Test 1: Fresh base installation
cd ~/
rm -rf agent-os
git clone YOUR_FORK agent-os
cd agent-os
./scripts/base-install.sh

# Test 2: Fresh project installation  
mkdir test-project && cd test-project
git init
~/agent-os/scripts/project-install.sh

# Test 3: Project update
~/agent-os/scripts/project-update.sh

# Test 4: Custom profile
cd ~/agent-os
./scripts/create-profile.sh custom-profile default
# Edit profile config and standards
cd ~/test-project
~/agent-os/scripts/project-install.sh custom-profile
```

**Command Tests:**

```bash
cd test-project

# Test each command
.claude/commands/agent-os/inject-standards.sh --help
.claude/commands/agent-os/discover-standards.sh
.claude/commands/agent-os/index-standards.sh
.claude/commands/agent-os/shape-spec.sh
.claude/commands/agent-os/plan-product.sh
```

Sources: High-level diagrams (Configuration & Execution Flow)

---

## Pull Request Guidelines

### PR Submission Process

```mermaid
graph TB
    Branch["Create feature branch<br/>git checkout -b feature/name"]
    Develop["Develop changes"]
    Test["Run test scenarios"]
    Commit["Commit with clear messages"]
    Push["Push to fork"]
    PR["Open pull request"]
    Review["Address review feedback"]
    Merge["Merge when approved"]
    
    Branch --> Develop
    Develop --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Test
    Review --> Merge
```

### PR Requirements

**Title Format:**

```
[Type] Brief description

Types: Feature, Fix, Docs, Refactor, Test, Profile
```

**Description Template:**

```markdown
## Changes
- Bullet list of what changed

## Motivation
Why this change is needed

## Testing
- [ ] Fresh base installation
- [ ] Fresh project installation
- [ ] Project update scenario
- [ ] Command execution
- [ ] Profile inheritance (if applicable)

## Breaking Changes
None / List any breaking changes

## Related Issues
Fixes #123
```

### Commit Message Guidelines

Follow conventional commits:

```
<type>: <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `test`: Test additions
- `chore`: Maintenance tasks

**Examples:**

```bash
git commit -m "feat: add profile validation to create-profile.sh"
git commit -m "fix: resolve circular dependency detection in profile inheritance"
git commit -m "docs: update standards contribution guidelines"
```

---

## Code Review Process

### Review Focus Areas

| Area | Reviewer Checks | Contributor Actions |
|------|----------------|-------------------|
| Functionality | Works as intended | Provide test evidence |
| Compatibility | No breaking changes | Document any impacts |
| Code Quality | Follows patterns | Run shellcheck |
| Documentation | Clear and complete | Update relevant docs |
| Testing | Adequate coverage | Demonstrate test runs |

### Common Review Feedback

**Scripts:**
- Missing error handling
- Hardcoded paths instead of variables
- Not using `common-functions.sh` utilities
- Insufficient output messages

**Commands:**
- Not finding `.agent-os` directory correctly
- Missing help text
- Poor error messages
- Not handling edge cases

**Standards:**
- Incomplete documentation
- Missing context section
- Poor examples
- Unclear detection rules

---

## Community Guidelines

### Communication Channels

Agent OS development coordination:

- **GitHub Issues**: Bug reports, feature requests
- **Pull Requests**: Code review, technical discussion
- **Builder Methods Pro**: Community support and collaboration
- **Builder Briefing**: Release announcements

### Contribution Recognition

Contributors are recognized in:
- CHANGELOG.md for significant contributions
- GitHub contributor statistics
- Release notes for major features
- Builder Methods community acknowledgments

Sources: [README.md:32-41]()

---

## Advanced Contribution Scenarios

### Contributing a New Profile Type

For framework-specific profiles (e.g., Django, Laravel, Phoenix):

```mermaid
graph TD
    Research["Research framework patterns"]
    Standards["Create framework standards"]
    Config["Create profile config<br/>profiles/framework/profile.yml"]
    Inherit["Set inherits_from: default"]
    Test["Test with real framework project"]
    Doc["Document profile purpose"]
    PR["Submit with examples"]
    
    Research --> Standards
    Standards --> Config
    Config --> Inherit
    Inherit --> Test
    Test --> Doc
    Doc --> PR
```

**Profile Configuration:**

```yaml
# profiles/django/profile.yml
version: "3.0"
inherits_from: "default"
description: "Django-specific patterns and conventions"
```

**Profile Structure:**

```
profiles/django/
├── profile.yml
├── standards/
│   ├── models/
│   ├── views/
│   ├── templates/
│   └── testing/
└── README.md
```

### Contributing to Common Functions

When adding utilities to `scripts/common-functions.sh`:

**Function Categories:**

1. **Output Functions**: Consistent messaging
2. **YAML Operations**: Configuration parsing  
3. **Profile Operations**: Inheritance resolution
4. **File Operations**: Safe copying and generation
5. **Validation Functions**: Input checking

**Adding a New Category:**

```bash
# Add to common-functions.sh

#------------------------------------------------------------------------------
# Validation Functions
#------------------------------------------------------------------------------

function validate_profile_name() {
  local profile_name="${1:-}"
  
  if [[ -z "${profile_name}" ]]; then
    output_error "Profile name cannot be empty"
    return 1
  fi
  
  if [[ ! "${profile_name}" =~ ^[a-z0-9_-]+$ ]]; then
    output_error "Profile name must contain only lowercase letters, numbers, hyphens, and underscores"
    return 1
  fi
  
  return 0
}
```

Sources: High-level diagrams (Common Functions Library)

---

## Contribution Checklist

Before submitting any contribution:

### Code Contributions

- [ ] Code follows bash style guidelines
- [ ] Used `common-functions.sh` utilities where applicable
- [ ] Added error handling for all failure paths
- [ ] Tested fresh installation scenario
- [ ] Tested update scenario
- [ ] No hardcoded paths or assumptions
- [ ] Clear output messages at all steps
- [ ] Updated relevant documentation
- [ ] Added entry to CHANGELOG.md

### Standards Contributions

- [ ] Standard follows markdown format
- [ ] Includes Overview, Context, Implementation sections
- [ ] Provides concrete examples
- [ ] Tested with `/inject-standards` detection
- [ ] Organized in appropriate directory
- [ ] Index regenerated successfully
- [ ] Standard description is clear and concise

### Documentation Contributions

- [ ] Grammar and spelling checked
- [ ] Technical accuracy verified
- [ ] Code examples tested
- [ ] Links work correctly
- [ ] Follows existing documentation style
- [ ] Diagrams render correctly
- [ ] File path citations included

### Profile Contributions

- [ ] Profile config valid YAML
- [ ] Inheritance chain resolves without errors
- [ ] Standards organized by domain
- [ ] README documents profile purpose
- [ ] Tested in real project of that type
- [ ] No circular dependencies
- [ ] Profile name follows conventions

---

## Getting Help

If you need assistance with contributions:

1. **Review Documentation**: Check relevant wiki pages first
2. **Search Issues**: Look for similar questions or problems
3. **Ask Questions**: Open a GitHub issue with `question` label
4. **Join Community**: Builder Methods Pro for direct support
5. **Contact Maintainer**: For sensitive or complex matters

Sources: [README.md:40-41]()

---

This contributing guide ensures consistency and quality across all Agent OS contributions while making the process accessible to new contributors. The focus on testing, documentation, and clear communication helps maintain the project's reliability and usability.

---

# Page: Builder Methods Ecosystem

# Builder Methods Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the broader Builder Methods ecosystem that supports Agent OS development, including the platform infrastructure, free educational resources, and commercial support options. Agent OS is an open-source product created and maintained by Builder Methods, which provides both community-driven development and professional support services.

For information about community participation and contribution workflows, see [Getting Involved](#7.1). For issue reporting processes, see [Issue Reporting and Discussions](#7.3).

---

## Builder Methods Platform Overview

Builder Methods is a platform dedicated to helping professional software developers and teams build products using AI coding agents. The platform provides education, tools, and community infrastructure centered around AI-first development workflows.

### Platform Components

```mermaid
graph TB
    Platform["Builder Methods Platform<br/>buildermethods.com"]
    
    subgraph "Free Resources"
        Newsletter["Builder Briefing<br/>Newsletter"]
        YouTube["YouTube Channel<br/>@briancasel"]
        Docs["Agent OS Documentation<br/>buildermethods.com/agent-os"]
    end
    
    subgraph "Open Source"
        Repo["Agent OS Repository<br/>github.com/buildermethods/agent-os"]
        Community["GitHub Discussions<br/>Community Support"]
    end
    
    subgraph "Commercial Services"
        Pro["Builder Methods Pro<br/>buildermethods.com/pro"]
    end
    
    Platform --> Newsletter
    Platform --> YouTube
    Platform --> Docs
    Platform --> Repo
    Platform --> Pro
    
    Repo --> Community
    Pro --> Community
```

**Diagram: Builder Methods Platform Structure**

The platform serves as the central hub connecting free educational resources, the open-source Agent OS repository, and commercial support services.

Sources: [README.md:25-33]()

---

## Creator and Maintainer

Agent OS is created and maintained by Brian Casel, who operates Builder Methods as a platform for AI-first software development. Brian provides ongoing development, documentation, and community management for Agent OS while also offering broader education on building with AI coding agents.

| Role | Responsibility |
|------|----------------|
| Creator | Original design and architecture of Agent OS |
| Maintainer | Ongoing development and releases |
| Platform Owner | Builder Methods platform and Pro membership |
| Content Creator | Newsletter and YouTube educational content |

Sources: [README.md:25-27]()

---

## Free Educational Resources

Builder Methods provides multiple free resources for developers learning to build with AI coding agents. These resources complement Agent OS usage and provide broader context on AI-first development workflows.

### Builder Briefing Newsletter

The Builder Briefing is a free newsletter covering AI coding agent techniques, workflows, and best practices. It provides regular updates on:

- Agent OS feature announcements
- AI coding tool comparisons and techniques  
- Workflow optimization strategies
- Case studies from AI-first development

**Access**: Subscribe at buildermethods.com

### YouTube Channel

The Builder Methods YouTube channel (@briancasel) provides video content on building with AI, including:

- Agent OS tutorials and walkthroughs
- Live coding sessions with AI agents
- Deep dives on specific workflows
- Tool reviews and comparisons

**Access**: youtube.com/@briancasel

### Agent OS Documentation

Comprehensive documentation for Agent OS is hosted at buildermethods.com/agent-os, covering:

- Installation and configuration
- Workflow guides
- Best practices
- Integration tutorials

**Access**: buildermethods.com/agent-os

```mermaid
graph LR
    User["Developer"]
    
    Newsletter["Builder Briefing<br/>buildermethods.com"]
    YouTube["YouTube<br/>@briancasel"]
    Docs["Documentation<br/>buildermethods.com/agent-os"]
    
    User -->|"Subscribes"| Newsletter
    User -->|"Watches"| YouTube  
    User -->|"Reads"| Docs
    
    Newsletter -.->|"Announces"| Docs
    YouTube -.->|"References"| Docs
```

**Diagram: Free Resource Access Pattern**

Sources: [README.md:28-31]()

---

## Builder Methods Pro

Builder Methods Pro is a paid membership providing official support and advanced resources for Agent OS users. It serves as the commercial support tier for teams and individuals requiring guaranteed response times and direct access to the maintainer.

### Pro Membership Features

| Feature | Description |
|---------|-------------|
| Official Support | Direct support from Brian Casel and Agent OS maintainers |
| Priority Responses | Guaranteed response times for questions and issues |
| Private Community | Access to Pro member community channels |
| Advanced Resources | Pro-exclusive tutorials and workflow templates |
| Early Access | Preview upcoming Agent OS features |

### Support Model

```mermaid
graph TB
    Question["Support Question"]
    
    Decision{"Pro Member?"}
    
    Community["GitHub Discussions<br/>Community Support<br/>Best-effort response"]
    ProChannel["Pro Support Channel<br/>Guaranteed Response<br/>Direct maintainer access"]
    
    Question --> Decision
    Decision -->|"No"| Community
    Decision -->|"Yes"| ProChannel
    
    Community -.->|"Can upgrade"| ProChannel
```

**Diagram: Support Routing by Membership Status**

Pro membership provides a clear escalation path for users who need reliable support beyond community best-effort assistance.

**Access**: buildermethods.com/pro

Sources: [README.md:33-33]()

---

## Ecosystem Integration with Agent OS

The Builder Methods ecosystem integrates with Agent OS development workflows at multiple touchpoints, providing both community and commercial support pathways.

### Support Decision Matrix

| Scenario | Recommended Resource |
|----------|---------------------|
| Learning Agent OS basics | Free Documentation + YouTube |
| General questions | GitHub Discussions (Q&A) |
| Bug reports | GitHub Discussions (Bugs) → Issues |
| Feature proposals | GitHub Discussions (Ideas) |
| Workflow optimization | Builder Briefing Newsletter |
| Guaranteed support needed | Builder Methods Pro |
| Team onboarding | Builder Methods Pro |
| Production deployment support | Builder Methods Pro |

### Integration Points

```mermaid
graph TB
    subgraph "Agent OS Repository"
        Code["agent-os codebase"]
        Issues["GitHub Issues"]
        Discussions["GitHub Discussions"]
        PRs["Pull Requests"]
    end
    
    subgraph "Free Ecosystem"
        Newsletter["Builder Briefing"]
        YouTube["YouTube Tutorials"]
        Docs["Documentation Site"]
    end
    
    subgraph "Pro Ecosystem"
        ProSupport["Pro Support Channel"]
        ProCommunity["Pro Community"]
        ProResources["Pro Resources"]
    end
    
    Code -->|"Documented in"| Docs
    Code -->|"Discussed in"| Discussions
    Code -->|"Announced via"| Newsletter
    Code -->|"Explained in"| YouTube
    
    Discussions -->|"Can escalate to"| ProSupport
    Discussions -->|"Creates"| Issues
    Issues -->|"Resolved via"| PRs
    
    ProSupport -.->|"May contribute"| Issues
    ProSupport -.->|"May contribute"| PRs
    ProCommunity -.->|"Shares in"| Discussions
```

**Diagram: Ecosystem Integration with Development Workflow**

Sources: [README.md:19-33]()

---

## Accessing Ecosystem Resources

### Free Resources Access

All free resources are publicly accessible without registration:

1. **Documentation**: Navigate to buildermethods.com/agent-os
2. **YouTube**: Search for "@briancasel" or visit youtube.com/@briancasel
3. **Newsletter**: Subscribe at buildermethods.com
4. **GitHub**: Access github.com/buildermethods/agent-os

### Pro Membership Access

Pro membership requires subscription:

1. Visit buildermethods.com/pro
2. Review membership tiers and pricing
3. Complete subscription process
4. Receive access credentials to Pro channels and resources

### Support Escalation Path

```mermaid
stateDiagram-v2
    [*] --> Documentation
    
    Documentation --> Resolved: Issue Resolved
    Documentation --> Community: Still Need Help
    
    Community --> Resolved: Community Answered
    Community --> ProDecision: Complex or Urgent
    
    ProDecision --> Pro: Subscribe to Pro
    ProDecision --> Issue: File GitHub Issue
    
    Pro --> Resolved: Pro Support Resolves
    Issue --> Resolved: Issue Resolved
    
    Resolved --> [*]
    
    note right of Documentation
        Start here:
        buildermethods.com/agent-os
    end note
    
    note right of Community
        GitHub Discussions
        Best-effort support
    end note
    
    note right of Pro
        Guaranteed response
        Direct maintainer access
    end note
```

**Diagram: Recommended Support Escalation Flow**

Sources: [README.md:19-33]()

---

## Ecosystem Governance

The Builder Methods ecosystem operates under a dual-licensing model:

| Component | License/Terms | Access |
|-----------|---------------|--------|
| Agent OS Codebase | MIT License (open source) | Public |
| Documentation | Public | Public |
| Free Resources | Terms of Service | Public |
| Pro Membership | Commercial License | Subscription |
| Pro Resources | Proprietary | Pro Members Only |

The open-source Agent OS codebase remains under MIT License regardless of Pro membership status, ensuring that all core functionality is freely available and modifiable. Pro membership provides additional services and resources but does not restrict access to the base system.

Sources: [README.md:1-33]()

---

## Summary

The Builder Methods ecosystem provides a comprehensive support structure for Agent OS users:

- **Free tier**: Documentation, newsletter, YouTube, and community discussions
- **Commercial tier**: Pro membership with guaranteed support and advanced resources
- **Open source**: MIT-licensed codebase with community contributions
- **Creator-maintained**: Active development and support by Brian Casel

This multi-tiered approach balances open-source accessibility with sustainable commercial support for teams requiring guaranteed response times and professional services.

Sources: [README.md:25-33]()