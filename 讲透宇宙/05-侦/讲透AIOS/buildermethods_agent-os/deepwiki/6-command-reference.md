<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 6 Command Reference · fetched 2026-11-16 -->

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

