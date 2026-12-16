<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 2 Core Concepts · fetched 2026-11-16 -->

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

