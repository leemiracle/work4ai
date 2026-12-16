<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 5 Development Workflow · fetched 2026-11-16 -->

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

