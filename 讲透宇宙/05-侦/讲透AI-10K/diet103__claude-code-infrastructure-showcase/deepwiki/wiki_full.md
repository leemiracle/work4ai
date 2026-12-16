# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Claude Code Infrastructure showcase repository. It explains what the repository contains, how components are organized, and the core architectural patterns that enable auto-activating skills and scalable Claude Code workflows.

This page covers the conceptual architecture and repository organization. For implementation details of specific components, see:
- Auto-activation mechanisms: [Auto-Activation Pipeline](#2.1)
- Hook system details: [Hooks System](#3)
- Skill structure: [Skills System](#4)
- Integration workflow: [Integration Guide](#7)

---

## What This Repository Is

The Claude Code Infrastructure showcase is a **reference library** of production-tested patterns and components, not a working application. It contains configurations, scripts, and documentation files extracted from 6 months of managing a real TypeScript microservices project.

**Key characteristics:**

| Attribute | Description |
|-----------|-------------|
| **Type** | Reference library, not executable application |
| **Origin** | Real production codebase with 6 microservices, 50,000+ lines of TypeScript |
| **Time to Build** | 6 months of iteration and refinement |
| **Time to Integrate** | 15-30 minutes for basic setup |
| **Primary Innovation** | Automatic skill activation via hook-based event system |
| **License** | MIT (free for commercial and personal use) |

**What to expect:**
- Configuration files with example patterns (adapt to your project structure)
- Shell scripts and TypeScript utilities (may require path customization)
- Markdown documentation files (skills, agents, commands)
- Example domain: generic blog system (Post, Comment, User entities)

**What NOT to expect:**
- A runnable application
- Database schemas or migrations
- Frontend UI code
- Backend API implementations

Sources: [README.md:1-23]()

---

## Repository Structure

The repository follows a strict organizational pattern where all Claude Code components live under `.claude/` and development artifacts live under `dev/`.

### Directory Layout Diagram

```mermaid
graph TD
    root["."]
    
    claude[".claude/"]
    skills[".claude/skills/"]
    hooks[".claude/hooks/"]
    agents[".claude/agents/"]
    commands[".claude/commands/"]
    
    skill1["backend-dev-guidelines/"]
    skill2["frontend-dev-guidelines/"]
    skill3["skill-developer/"]
    skill4["route-tester/"]
    skill5["error-tracking/"]
    skillrules["skill-rules.json"]
    
    hook1["skill-activation-prompt.sh"]
    hook1ts["skill-activation-prompt.ts"]
    hook2["post-tool-use-tracker.sh"]
    hook3["tsc-check.sh"]
    hook4["trigger-build-resolver.sh"]
    hooksettings["settings.json"]
    
    agent1["auto-error-resolver.md"]
    agent2["code-architecture-reviewer.md"]
    agent3["auth-route-tester.md"]
    
    cmd1["dev-docs.md"]
    cmd2["dev-docs-update.md"]
    
    dev["dev/"]
    devactive["dev/active/"]
    devexample["public-infrastructure-repo/"]
    
    root --> claude
    root --> dev
    root --> readme["README.md"]
    root --> integration["CLAUDE_INTEGRATION_GUIDE.md"]
    
    claude --> skills
    claude --> hooks
    claude --> agents
    claude --> commands
    
    skills --> skill1
    skills --> skill2
    skills --> skill3
    skills --> skill4
    skills --> skill5
    skills --> skillrules
    
    hooks --> hook1
    hooks --> hook1ts
    hooks --> hook2
    hooks --> hook3
    hooks --> hook4
    hooks --> hooksettings
    
    agents --> agent1
    agents --> agent2
    agents --> agent3
    
    commands --> cmd1
    commands --> cmd2
    
    dev --> devactive
    devactive --> devexample
```

### Component Counts

| Directory | Count | Description |
|-----------|-------|-------------|
| `.claude/skills/` | 5 skills | Modular knowledge sets with progressive disclosure |
| `.claude/hooks/` | 6 hooks | Event-driven automation scripts (2 essential, 4 optional) |
| `.claude/agents/` | 10 agents | Standalone specialized personas |
| `.claude/commands/` | 3 commands | User-invoked slash commands |
| `dev/active/` | Variable | Task-specific documentation (dev docs pattern) |

Sources: [README.md:110-138](), [README.md:144-199]()

---

## Component Type Architecture

The repository contains four distinct component types, each serving a different purpose in the Claude Code workflow.

### Component Types and Characteristics

```mermaid
graph TB
    subgraph Skills["Skills (5 total)"]
        skills_purpose["Progressive disclosure knowledge"]
        skills_structure["Main SKILL.md < 500 lines<br/>Resource files < 500 lines each"]
        skills_activation["Auto-activated via hooks"]
        skills_examples["backend-dev-guidelines<br/>frontend-dev-guidelines<br/>skill-developer<br/>route-tester<br/>error-tracking"]
    end
    
    subgraph Hooks["Hooks (6 total)"]
        hooks_purpose["Event-driven automation"]
        hooks_events["UserPromptSubmit<br/>PostToolUse<br/>Stop"]
        hooks_split["2 Essential<br/>4 Optional"]
        hooks_examples["skill-activation-prompt.sh/.ts<br/>post-tool-use-tracker.sh<br/>tsc-check.sh<br/>trigger-build-resolver.sh"]
    end
    
    subgraph Agents["Agents (10 total)"]
        agents_purpose["Standalone specialized tasks"]
        agents_independence["No hook system required"]
        agents_usage["Copy and invoke directly"]
        agents_examples["auto-error-resolver<br/>code-architecture-reviewer<br/>auth-route-tester"]
    end
    
    subgraph Commands["Commands (3 total)"]
        commands_purpose["User-invoked documentation"]
        commands_syntax["Slash command format"]
        commands_pattern["Dev docs pattern"]
        commands_examples["/dev-docs<br/>/dev-docs-update<br/>/route-research-for-testing"]
    end
    
    hooks_examples -.->|"suggests"| skills_examples
    hooks_examples -.->|"may invoke"| agents_examples
    skills_structure -.->|"loaded by"| hooks_examples
```

### Component Characteristics Table

| Component Type | Essential? | Requires Customization? | Activation Method | Dependencies |
|---------------|-----------|------------------------|-------------------|-------------|
| **Skills** | One skill recommended | Moderate (path patterns) | Auto via hooks or manual | Hook system |
| **Essential Hooks** | YES (2 files) | None | Claude Code events | TypeScript runtime |
| **Optional Hooks** | NO | Heavy (monorepo-specific) | Claude Code events | Project structure knowledge |
| **Agents** | NO | None | User invocation | None |
| **Commands** | NO | None | User `/command` | None |

Sources: [README.md:144-199](), [README.md:158-171]()

---

## Core Innovations

The repository introduces three breakthrough patterns that address common Claude Code pain points.

### 1. Auto-Activation System

**Problem Solved:** Skills don't activate automatically; users must remember to invoke them manually.

**Solution:** Hook-based event system that analyzes prompts and file changes, then suggests relevant skills automatically.

**Key Files:**
- `.claude/hooks/skill-activation-prompt.sh` - Shell wrapper
- `.claude/hooks/skill-activation-prompt.ts` - TypeScript analysis logic
- `.claude/hooks/post-tool-use-tracker.sh` - File change tracker
- `.claude/skills/skill-rules.json` - Pattern matching configuration

**Mechanism:**
1. `UserPromptSubmit` event → `skill-activation-prompt.ts` analyzes prompt + file context
2. `PostToolUse` event → `post-tool-use-tracker.sh` caches file paths
3. Pattern matching against `skill-rules.json` triggers skill suggestions
4. Skills load into context automatically

Sources: [README.md:70-81](), [README.md:204-213]()

### 2. Progressive Disclosure (500-Line Rule)

**Problem Solved:** Large skills exceed context limits, causing truncation and degraded performance.

**Solution:** Modular skill structure with main overview file and separate resource files.

**Pattern:**
```
skill-name/
  SKILL.md                  # <500 lines, overview + navigation
  resources/
    topic-1.md              # <500 lines, deep dive
    topic-2.md              # <500 lines, deep dive
    topic-3.md              # <500 lines, deep dive
```

**Example:** `backend-dev-guidelines/SKILL.md` is 304 lines with 12 resource files covering architecture, async patterns, database usage, middleware, configuration, monitoring, etc.

**Benefits:**
- Main file fits comfortably in context
- Resource files loaded only when needed
- Incremental knowledge delivery
- Scales to large codebases

Sources: [README.md:93-107](), [README.md:214-224]()

### 3. Dev Docs Pattern

**Problem Solved:** Context resets lose project knowledge and recent decisions.

**Solution:** Three-file structure persisted in filesystem that survives conversation resets.

**File Structure:**
- `[task-name]-plan.md` - Strategic plan (why and what)
- `[task-name]-context.md` - Key decisions and file locations (how and where)
- `[task-name]-tasks.md` - Checklist format (concrete steps)

**Commands:**
- `/dev-docs` - Generate initial structure
- `/dev-docs-update` - Update before context reset

**Location:** `dev/active/[task-name]/`

**Example:** The repository itself uses this pattern in `dev/active/public-infrastructure-repo/` for documenting the showcase project.

Sources: [README.md:226-235](), [README.md:135-138]()

---

## Integration Time Investment

The repository emphasizes phased adoption to minimize integration overhead.

### Time Breakdown

| Phase | Duration | Components | Essential? |
|-------|----------|-----------|-----------|
| **Phase 1: Essential Hooks** | 15 min | 2 hook files + settings.json | YES |
| **Phase 2: First Skill** | 10 min | 1 skill directory + skill-rules.json | YES |
| **Phase 3: Validation** | 5 min | Test file activation + prompt activation | YES |
| **Phase 4: Optional** | Variable | Additional skills, agents, commands | NO |

**Total for basic functionality:** 30 minutes

**Recommended first integrations:**
- If backend developer → `backend-dev-guidelines` skill
- If frontend developer → `frontend-dev-guidelines` skill
- If creating skills → `skill-developer` skill

Sources: [README.md:20-22](), [README.md:264-289]()

---

## Configuration Files

Two JSON files control the auto-activation system behavior.

### skill-rules.json

**Location:** `.claude/skills/skill-rules.json`

**Purpose:** Defines patterns that trigger skill activation based on file paths, keywords, and context.

**Structure:**
```
{
  "skills": [
    {
      "name": "skill-name",
      "pathPatterns": ["glob/pattern/**/*.ts"],
      "keywords": ["keyword1", "keyword2"],
      "description": "When to use this skill"
    }
  ]
}
```

### settings.json

**Location:** `.claude/hooks/settings.json` (example only)

**Purpose:** Maps Claude Code events to hook scripts.

**Event Types:**
- `UserPromptSubmit` → Essential for skill activation
- `PostToolUse` → Essential for file tracking
- `Stop` → Optional for validation hooks

**Warning:** The included `settings.json` contains monorepo-specific examples. Extract only the essential hook mappings and customize Stop hooks for your project structure.

Sources: [README.md:119-120](), [README.md:238-250]()

---

## Important Limitations

Understanding what will NOT work as-is prevents integration frustration.

### settings.json Limitations

**Issue:** The included `settings.json` references specific monorepo structure.

**Examples of non-portable configuration:**
- Service names: `blog-api`, `comment-service`, etc. (example domain)
- Directory structures: assumes monorepo workspace layout
- MCP servers: may not exist in your environment

**Solution:** Extract only `UserPromptSubmit` and `PostToolUse` mappings. Customize or skip Stop hooks unless you have a monorepo.

### Blog Domain Examples

**Issue:** Skills use generic blog entities (Post, Comment, User) as teaching examples.

**Reality:** These are illustration patterns, not requirements.

**Solution:** 
- Understand the architectural pattern (e.g., Repository pattern)
- Adapt to your domain (e.g., Product, Order, Customer)
- Replace framework-specific code if needed (Express → NestJS, React → Vue)

### Hook Directory Structures

**Issue:** Hooks like `tsc-check.sh` and `trigger-build-resolver.sh` expect specific directory layouts.

**Examples:**
- `tsc-check.sh` looks for service directories by name
- `trigger-build-resolver.sh` checks 10 hardcoded service paths

**Solution:** See [Integration Guide](#7) for path customization strategies.

Sources: [README.md:238-261]()

---

## Cross-Component Workflows

Components work together to create automated development workflows.

### Error Detection and Resolution Flow

```mermaid
sequenceDiagram
    participant Developer
    participant Claude
    participant PostToolUse["post-tool-use-tracker.sh"]
    participant Cache[".claude/tsc-cache/"]
    participant TscCheck["tsc-check.sh"]
    participant BuildResolver["trigger-build-resolver.sh"]
    participant AutoError["auto-error-resolver agent"]
    
    Developer->>Claude: "Edit TypeScript file"
    Claude->>PostToolUse: "PostToolUse event"
    PostToolUse->>PostToolUse: "Detect repository<br/>Get tsc command"
    PostToolUse->>Cache: "Write file path<br/>Write tsc command"
    
    Developer->>Claude: "Click Stop button"
    Claude->>TscCheck: "Stop event"
    TscCheck->>Cache: "Read tsc command"
    TscCheck->>TscCheck: "Run npx tsc --noEmit"
    
    alt TypeScript errors found
        TscCheck->>Cache: "Write error output"
        TscCheck->>Claude: "Block Stop event<br/>Show errors"
        Claude->>BuildResolver: "Continue Stop event"
        BuildResolver->>BuildResolver: "Check git status<br/>Detect changed services"
        BuildResolver->>AutoError: "Invoke agent"
        AutoError->>Cache: "Read errors"
        AutoError->>Claude: "Fix errors with MultiEdit"
    else No errors
        TscCheck->>Claude: "Allow Stop event"
    end
```

Sources: [README.md:158-171](), [README.md:175-189]()

### Skill Activation Flow

```mermaid
sequenceDiagram
    participant Developer
    participant Claude
    participant SkillPrompt["skill-activation-prompt.ts"]
    participant SkillRules["skill-rules.json"]
    participant Skill["backend-dev-guidelines/"]
    
    Developer->>Claude: "How should I structure my API endpoint?"
    Claude->>SkillPrompt: "UserPromptSubmit event"
    SkillPrompt->>SkillPrompt: "Parse prompt text<br/>Check file context"
    SkillPrompt->>SkillRules: "Match keyword patterns"
    SkillRules-->>SkillPrompt: "Match: 'API endpoint' keyword"
    SkillPrompt->>Claude: "Suggest backend-dev-guidelines"
    Claude->>Developer: "I can help with backend-dev-guidelines"
    Developer->>Claude: "Accept suggestion"
    Claude->>Skill: "Load SKILL.md"
    Skill-->>Claude: "304 lines + navigation to resources"
    Claude->>Developer: "Provide guidance with context"
```

Sources: [README.md:70-81](), [README.md:204-213]()

---

## Next Steps

To begin integration:

1. **Read the Integration Guide** - [Integration Guide](#7) provides step-by-step phased setup
2. **Understand Auto-Activation** - [Auto-Activation Pipeline](#2.1) explains the core mechanism
3. **Choose First Skill** - [Skills System](#4) catalogs available skills by domain
4. **Set Up Essential Hooks** - [Essential Hooks](#3.1) documents the two required hooks

For specific component types:
- Hooks implementation details: [Hooks System](#3)
- Skill structure and resources: [Skills System](#4)
- Standalone agent usage: [Agents System](#5)
- Slash command documentation: [Commands System](#6)

Sources: [README.md:352-361](), [README.md:292-306]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page explains the fundamental architectural patterns that enable automatic skill activation in Claude Code Infrastructure. The system solves the "skills don't activate automatically" problem through three core mechanisms:

1. **Auto-Activation Pipeline**: Event-driven hooks (`skill-activation-prompt.sh`, `post-tool-use-tracker.sh`) match file paths and prompts against `skill-rules.json` patterns
2. **Progressive Disclosure**: 500-line rule with `SKILL.md` + `resources/` structure prevents context overflow
3. **Component Type System**: Four component types (Skills, Hooks, Agents, Commands) with distinct integration paths
4. **Dev Docs Pattern**: Three-file structure (`plan.md`, `context.md`, `tasks.md`) for surviving context resets

Each concept has a dedicated sub-page for detailed implementation. This page provides high-level understanding.

---

## The Auto-Activation Breakthrough

Claude Code skills are passive markdown files in `.claude/skills/`. Without triggering logic, they remain unused until manually invoked. This infrastructure solves this through the auto-activation pipeline.

**System Architecture: Natural Language to Code Entities**

```mermaid
graph TB
    subgraph Events["Claude Code Events"]
        UPS["UserPromptSubmit<br/>(User types prompt)"]
        PTU["PostToolUse<br/>(File edited via Edit/Write)"]
    end
    
    subgraph Hooks["Hook Scripts"]
        SAP_SH[".claude/hooks/skill-activation-prompt.sh"]
        SAP_TS[".claude/hooks/skill-activation-prompt.ts"]
        PTUT[".claude/hooks/post-tool-use-tracker.sh"]
    end
    
    subgraph Config["Configuration"]
        SettingsJSON[".claude/settings.json<br/>(Event → Hook mapping)"]
        SkillRulesJSON[".claude/skills/skill-rules.json<br/>(Skill → Pattern mapping)"]
    end
    
    subgraph Skills["Skill Files"]
        Backend[".claude/skills/backend-dev-guidelines/SKILL.md"]
        Frontend[".claude/skills/frontend-dev-guidelines/SKILL.md"]
    end
    
    UPS --> SAP_SH
    PTU --> PTUT
    
    SettingsJSON --> |"Registers"| SAP_SH
    SettingsJSON --> |"Registers"| PTUT
    
    SAP_SH --> SAP_TS
    SAP_TS --> |"Reads patterns"| SkillRulesJSON
    PTUT --> |"Tracks changes"| CacheDir[".claude/tsc-cache/[session]/"]
    
    SkillRulesJSON --> |"pathPattern: backend/**/*.ts"| Backend
    SkillRulesJSON --> |"pathPattern: frontend/**/*.tsx"| Frontend
```

**Activation Mechanism**

| Component | File Path | Purpose | Trigger |
|-----------|-----------|---------|---------|
| Event binding | `.claude/settings.json` | Maps `UserPromptSubmit` to hook script | Claude Code internal |
| Shell wrapper | `.claude/hooks/skill-activation-prompt.sh` | Executes TypeScript logic | `UserPromptSubmit` event |
| Pattern matching | `.claude/hooks/skill-activation-prompt.ts` | Matches file paths + keywords to skills | Called by shell script |
| Pattern config | `.claude/skills/skill-rules.json` | Defines `pathPattern` and `triggers` per skill | Read by TypeScript |

**File Path → Skill Matching Example**

```json
{
  "skills": [
    {
      "name": "backend-dev-guidelines",
      "pathPattern": "backend/**/*.{ts,js}",
      "triggers": ["routing", "controller", "service"]
    }
  ]
}
```

When editing `backend/services/userService.ts`:
1. `PostToolUse` event fires
2. `post-tool-use-tracker.sh` caches file path
3. `skill-activation-prompt.sh` reads cache
4. `skill-activation-prompt.ts` matches `backend/**/*.ts` pattern
5. `backend-dev-guidelines/SKILL.md` injected into context

See [Auto-Activation Pipeline](#2.1) for implementation details including TypeScript matching logic and dual-trigger mechanism (file-based + prompt-based).

Sources: [README.md:70-80](), [.claude/hooks/README.md:21-66](), [.claude/hooks/skill-activation-prompt.sh:1-50](), Diagram 3

---

## Progressive Disclosure for Context Management

The 500-line rule prevents context overflow by loading skill content incrementally. Main `SKILL.md` files provide navigation; resource files provide deep content.

**Skill Directory Structure → Code Mapping**

```mermaid
graph TB
    subgraph SkillDir["Example: .claude/skills/backend-dev-guidelines/"]
        MainFile["SKILL.md<br/>(304 lines)<br/>Overview + links"]
        ResourcesDir["resources/"]
        
        R1["architecture-overview.md<br/>(Layered architecture)"]
        R2["async-and-errors.md<br/>(AppError classes)"]
        R3["database-patterns.md<br/>(PrismaService patterns)"]
        R4["middleware-guide.md<br/>(Middleware ordering)"]
        R5["configuration-management.md<br/>(UnifiedConfig pattern)"]
        R6["complete-examples.md<br/>(Full code examples)"]
    end
    
    MainFile --> ResourcesDir
    ResourcesDir --> R1
    ResourcesDir --> R2
    ResourcesDir --> R3
    ResourcesDir --> R4
    ResourcesDir --> R5
    ResourcesDir --> R6
    
    subgraph Loading["Incremental Loading"]
        Q1["Question: 'How structure backend?'"]
        Q2["Question: 'Show error handling'"]
        Q3["Question: 'Prisma patterns?'"]
    end
    
    Q1 --> |"Loads"| MainFile
    Q2 --> |"Loads"| R2
    Q3 --> |"Loads"| R3
```

**Line Count Enforcement**

| Skill | Main File | Resource Count | Total Guidance | Max Per File |
|-------|-----------|----------------|----------------|--------------|
| `backend-dev-guidelines` | 304 lines | 12 files | ~3500 lines | <500 |
| `frontend-dev-guidelines` | 398 lines | 11 files | ~3200 lines | <500 |
| `skill-developer` | 426 lines | 7 files | ~2100 lines | <500 |

The innovation: Skills can contain thousands of lines of guidance without exceeding Claude's context limits. Navigation pattern in `SKILL.md`:

```markdown
## Error Handling
See `resources/async-and-errors.md` for AppError classes and asyncErrorWrapper.

## Database
See `resources/database-patterns.md` for PrismaService usage and Repository pattern.
```

See [Progressive Disclosure Pattern](#2.2) for detailed modular structure design and loading strategies.

Sources: [README.md:93-107](), [README.md:214-224](), [.claude/skills/backend-dev-guidelines/SKILL.md:1-304]()

---

## Progressive Disclosure Pattern

Progressive disclosure prevents context overflow by loading skill content incrementally. The system enforces a 500-line limit per file and uses a hierarchical structure where the main skill file provides navigation to detailed resource files.

**Skill Directory Structure**

```mermaid
graph TB
    subgraph SkillDir["Skill Directory Structure"]
        Main["SKILL.md<br/>&lt;500 lines<br/>Overview + Navigation"]
        Resources["resources/ directory"]
        
        Main --> |"Links to"| R1["architecture-overview.md<br/>&lt;500 lines"]
        Main --> |"Links to"| R2["async-and-errors.md<br/>&lt;500 lines"]
        Main --> |"Links to"| R3["database-patterns.md<br/>&lt;500 lines"]
        Main --> |"Links to"| R4["middleware-guide.md<br/>&lt;500 lines"]
        
        Resources --> R1
        Resources --> R2
        Resources --> R3
        Resources --> R4
    end
    
    subgraph Loading["Loading Sequence"]
        Q1["User question:<br/>'How do I structure backend?'"]
        Q1 --> Load1["Claude loads SKILL.md"]
        Load1 --> Response1["Response with high-level guidance<br/>+ links to resources"]
        
        Q2["Follow-up:<br/>'Show layered architecture'"]
        Q2 --> Load2["Claude loads architecture-overview.md"]
        Load2 --> Response2["Detailed architecture patterns"]
    end
    
    Main -.-> |"Prevents"| Overflow["Context overflow"]
    Loading -.-> |"Incremental"| Loading
```

**Example: backend-dev-guidelines Structure**

```
.claude/skills/backend-dev-guidelines/
├── SKILL.md                           # 304 lines - main navigation
└── resources/
    ├── architecture-overview.md       # Layered architecture pattern
    ├── async-and-errors.md           # Error handling patterns
    ├── database-patterns.md          # Prisma and repository patterns
    ├── middleware-guide.md           # Middleware ordering and usage
    ├── configuration-management.md   # Config patterns
    ├── validation-patterns.md        # Input validation
    ├── testing-guide.md              # Testing strategies
    ├── complete-examples.md          # End-to-end examples
    ├── security-guidelines.md        # Security patterns
    ├── performance-optimization.md   # Performance patterns
    ├── deployment-guide.md           # Deployment considerations
    └── troubleshooting.md            # Common issues
```

**Progressive Loading Mechanism**

| Stage | File Loaded | Content Type | Line Count |
|-------|------------|--------------|------------|
| Initial | `SKILL.md` | Overview, navigation links | <500 |
| On-demand | `resources/[topic].md` | Detailed topic guide | <500 each |
| Multiple topics | Multiple resource files | Specific patterns | <500 each |

The key innovation is that `SKILL.md` acts as a table of contents with high-level concepts, while resource files provide deep dives. This allows a skill to contain thousands of lines of guidance (backend-dev-guidelines has 12 resource files) while never loading more than necessary.

**SKILL.md Navigation Pattern**

The main skill file includes explicit navigation instructions:

```markdown
## Error Handling
See `resources/async-and-errors.md` for detailed error handling patterns.

## Database Patterns  
See `resources/database-patterns.md` for Prisma and repository patterns.
```

Claude uses these links to know which resource file to load when asked specific questions.

Sources: [README.md:93-107](), [README.md:214-224](), Diagram 5

---

## Component Type System

Four component types with distinct purposes and integration requirements.

**Component Type Classification**

```mermaid
graph TB
    subgraph Essential["ESSENTIAL - Work Out-of-Box"]
        SAP[".claude/hooks/skill-activation-prompt.sh<br/>.claude/hooks/skill-activation-prompt.ts"]
        PTUT[".claude/hooks/post-tool-use-tracker.sh"]
    end
    
    subgraph Optional["OPTIONAL - Heavy Customization"]
        TSC[".claude/hooks/tsc-check.sh<br/>(Monorepo-specific)"]
        TBR[".claude/hooks/trigger-build-resolver.sh<br/>(Launches agents)"]
    end
    
    subgraph SkillsGroup["SKILLS - Modular Knowledge"]
        BackendSkill[".claude/skills/backend-dev-guidelines/<br/>SKILL.md + 12 resources"]
        FrontendSkill[".claude/skills/frontend-dev-guidelines/<br/>SKILL.md + 11 resources"]
        DevSkill[".claude/skills/skill-developer/<br/>SKILL.md + 7 resources"]
    end
    
    subgraph AgentsGroup["AGENTS - Standalone Executors"]
        AutoError[".claude/agents/auto-error-resolver.md"]
        Reviewer[".claude/agents/code-architecture-reviewer.md"]
        Refactor[".claude/agents/refactor-planner.md"]
    end
    
    subgraph CommandsGroup["COMMANDS - Workflow Helpers"]
        DevDocs[".claude/commands/dev-docs.md"]
        DevDocsUpdate[".claude/commands/dev-docs-update.md"]
        RouteResearch[".claude/commands/route-research-for-testing.md"]
    end
    
    SAP --> |"Activates"| BackendSkill
    PTUT --> |"Tracks changes for"| TSC
    TBR --> |"Launches"| AutoError
```

**Integration Requirements Table**

| Component Type | Count | Event Trigger | Config Required | Customization | Standalone |
|----------------|-------|---------------|-----------------|---------------|------------|
| Essential Hooks | 2 | `UserPromptSubmit`, `PostToolUse` | `settings.json` | None | No |
| Optional Hooks | 4 | `Stop` | `settings.json` | Heavy (paths, commands) | No |
| Skills | 5 | Via hooks | `skill-rules.json` | Path patterns only | No |
| Agents | 10 | Manual or hook-triggered | None | Hardcoded paths | Yes |
| Commands | 3 | User invokes `/command` | None | Minimal | Yes |

**Essential Hooks (15-minute setup)**

These enable auto-activation with zero customization:

- `.claude/hooks/skill-activation-prompt.sh` + `.ts`: Matches file paths and prompts to skills
- `.claude/hooks/post-tool-use-tracker.sh`: Tracks file changes, caches build commands

**Optional Hooks (monorepo only)**

Require heavy customization for specific project structures:

- `.claude/hooks/tsc-check.sh`: Runs TypeScript validation, reads from cache
- `.claude/hooks/trigger-build-resolver.sh`: Checks service changes, launches agents

**Skills (10-minute setup per skill)**

Development guidance with progressive disclosure:

| Skill | Main File Lines | Resources | Tech Stack |
|-------|----------------|-----------|------------|
| `backend-dev-guidelines` | 304 | 12 | Express, Prisma, TypeScript |
| `frontend-dev-guidelines` | 398 | 11 | React, MUI v7, TypeScript |
| `skill-developer` | 426 | 7 | Meta-development |
| `route-tester` | 389 | 4 | API testing |
| `error-tracking` | ~250 | 3 | Sentry |

**Agents (copy-and-use)**

Standalone markdown files that Claude launches with `--agent` flag:

- `.claude/agents/auto-error-resolver.md`: Iterative TypeScript error fixing
- `.claude/agents/code-architecture-reviewer.md`: Architecture consistency review
- `.claude/agents/refactor-planner.md`: Large refactoring planning

**Commands (copy-and-use)**

User-invoked workflow helpers:

- `.claude/commands/dev-docs.md`: Generate `plan.md`, `context.md`, `tasks.md`
- `.claude/commands/dev-docs-update.md`: Update before context reset
- `.claude/commands/route-research-for-testing.md`: Research API routes

See [Component Types Overview](#2.3) for detailed integration instructions per component type.

Sources: [README.md:142-199](), [.claude/hooks/README.md:13-20](), Diagram 2

---

## Component Types

The system provides four component types, each serving distinct purposes with different integration requirements.

**Component Type Comparison**

| Component | Purpose | Count | Integration | Customization | Event Trigger |
|-----------|---------|-------|-------------|---------------|---------------|
| **Hooks** | Event-driven automation | 6 | Required in `settings.json` | Essential: None<br/>Optional: Heavy | UserPromptSubmit, PostToolUse, Stop |
| **Skills** | Development guidelines | 5 | Required in `skill-rules.json` | Path patterns only | Via hooks |
| **Agents** | Specialized task execution | 10 | Standalone | Hardcoded paths | Manual or hook-triggered |
| **Commands** | Workflow helpers | 3 | Copy to `.claude/commands/` | Minimal | Manual invocation |

**Essential vs Optional Hooks**

```mermaid
graph TB
    subgraph Essential["Essential Hooks - No Customization"]
        SAP["skill-activation-prompt<br/>TypeScript + Shell<br/>Works out of box"]
        PTUT["post-tool-use-tracker<br/>Shell script<br/>Auto-detects structure"]
    end
    
    subgraph Optional["Optional Hooks - Heavy Customization"]
        TSC["tsc-check<br/>Requires service names<br/>Monorepo-specific"]
        TBR["trigger-build-resolver<br/>Depends on tsc-check<br/>Auto-launches agents"]
    end
    
    subgraph Integration["Integration Path"]
        Start["Phase 1: Essential Hooks<br/>15 minutes"]
        Skills["Phase 2: Skills<br/>10 minutes"]
        Verify["Phase 3: Verification<br/>5 minutes"]
        Advanced["Phase 4: Optional Components<br/>Variable time"]
    end
    
    SAP --> Start
    PTUT --> Start
    Start --> Skills
    Skills --> Verify
    Verify --> Advanced
    
    TSC -.-> |"Only if monorepo"| Advanced
    TBR -.-> |"Only if monorepo"| Advanced
    
    style Essential fill:#f5f5f5
    style Optional fill:#f5f5f5
```

**Skills System Overview**

| Skill | Resource Files | Tech Stack | Purpose |
|-------|---------------|------------|---------|
| `backend-dev-guidelines` | 12 | Node.js, Express, Prisma | API development patterns |
| `frontend-dev-guidelines` | 11 | React, TypeScript, MUI v7 | Frontend component patterns |
| `skill-developer` | 7 | Meta | Creating new skills |
| `route-tester` | 4 | Testing | Authenticated route testing |
| `error-tracking` | 3 | Sentry | Error monitoring integration |

**Agents System Overview**

Agents are standalone markdown files in `.claude/agents/` that Claude launches with the `--agent` flag. They read from the cache and execute specialized tasks.

**Key Agent Files**

- `auto-error-resolver.md` - Iteratively fixes TypeScript errors
- `code-architecture-reviewer.md` - Reviews code against architectural patterns  
- `refactor-planner.md` - Plans large refactoring efforts
- `frontend-error-fixer.md` - Debugs React/TypeScript frontend errors
- `auth-route-tester.md` - Tests authenticated API endpoints
- `auth-route-debugger.md` - Debugs authentication issues

Sources: [README.md:142-199](), [.claude/hooks/README.md:19-148](), Diagram 1

---

## Dev Docs Pattern for Context Survival

Context resets erase Claude's conversation history. The dev docs pattern preserves project knowledge across resets via filesystem persistence.

**Three-File Structure**

```mermaid
graph TB
    subgraph DevDir["dev/active/[task-name]/"]
        Plan["[task-name]-plan.md<br/>Strategic direction:<br/>- Why this work?<br/>- What's the goal?<br/>- Architecture decisions"]
        
        Context["[task-name]-context.md<br/>Key decisions:<br/>- File locations<br/>- Design rationale<br/>- Tradeoffs made<br/>- Updated continuously"]
        
        Tasks["[task-name]-tasks.md<br/>Concrete checklist:<br/>☐ Create UserService<br/>☐ Add validation<br/>☐ Write tests<br/>☑ Completed items"]
    end
    
    subgraph Commands["Slash Commands"]
        GenCmd["/dev-docs<br/>Generate initial structure"]
        UpdateCmd["/dev-docs-update<br/>Update before reset"]
    end
    
    subgraph Lifecycle["Development Lifecycle"]
        Start["Start task"]
        Work["Implement changes"]
        BeforeReset["Before context reset"]
        AfterReset["After context reset"]
    end
    
    Start --> GenCmd
    GenCmd --> Plan
    GenCmd --> Context
    GenCmd --> Tasks
    
    Work --> Context
    Work --> Tasks
    
    BeforeReset --> UpdateCmd
    UpdateCmd --> Context
    UpdateCmd --> Tasks
    
    AfterReset --> |"Claude reads"| Plan
    AfterReset --> |"Claude reads"| Context
    AfterReset --> |"Claude reads"| Tasks
```

**File Roles**

| File | Content | Update Frequency | Purpose |
|------|---------|------------------|---------|
| `[task]-plan.md` | Strategic plan, architecture decisions | Once at start | Provides "why" and "what" |
| `[task]-context.md` | File locations, design rationale, key decisions | Continuously | Provides "how" and "where" |
| `[task]-tasks.md` | Checklist of concrete steps | Every completion | Tracks progress |

**Example: public-infrastructure-repo**

The repository documents itself using this pattern:

```
dev/active/public-infrastructure-repo/
├── public-infrastructure-repo-plan.md      # Why create this showcase
├── public-infrastructure-repo-context.md   # Key decisions made
└── public-infrastructure-repo-tasks.md     # Documentation tasks
```

**Command Usage**

Generate initial structure:
```
/dev-docs create structure for task: implement-user-authentication
```

Update before context reset:
```
/dev-docs-update
```

Claude's response includes:
1. Read existing context/tasks files
2. Update with recent changes
3. Maintain checklist format
4. Preserve completed items

See [Dev Docs Pattern](#2.4) for detailed file structure examples and update workflows.

Sources: [README.md:225-235](), [.claude/commands/dev-docs.md:1-100](), Diagram 6

---

## Summary

The core concepts enabling this infrastructure are:

1. **Auto-Activation**: `skill-activation-prompt` hook + `skill-rules.json` enables automatic skill suggestion based on file paths and prompt content
2. **Progressive Disclosure**: 500-line rule with `SKILL.md` + `resources/` structure prevents context overflow while providing comprehensive guidance
3. **Event-Driven Workflow**: Hooks respond to UserPromptSubmit, PostToolUse, and Stop events, triggering skills, tracking state, and launching agents
4. **State Management**: `.claude/tsc-cache/` directory enables communication between hooks and agents across events
5. **Component Separation**: Hooks (automation), Skills (guidance), Agents (task execution), and Commands (workflows) serve distinct purposes with clear integration paths

For implementation details of auto-activation, see [Auto-Activation Pipeline](#2.1). For skill structure details, see [Progressive Disclosure Pattern](#2.2). For component type specifics, see [Component Types Overview](#2.3).

---

# Page: Auto-Activation Pipeline

# Auto-Activation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/post-tool-use-tracker.sh](.claude/hooks/post-tool-use-tracker.sh)
- [.claude/hooks/skill-activation-prompt.sh](.claude/hooks/skill-activation-prompt.sh)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

The Auto-Activation Pipeline is the core mechanism that enables skills to automatically suggest themselves based on user prompts and file context. This system solves the fundamental problem that "skills don't activate automatically" by intercepting user prompts, analyzing their content and context, and injecting relevant skill suggestions before Claude processes them.

This document covers the technical implementation of the auto-activation system, including the `skill-activation-prompt` hook, `skill-rules.json` configuration, and the matching algorithm. For information about the skills themselves and their structure, see [Skills System](#4). For hook configuration details, see [Essential Hooks](#3.1).

---

## System Architecture

The auto-activation pipeline operates at the boundary between user input and Claude's processing, using the `UserPromptSubmit` event to intercept and enhance prompts with skill context.

### Component Overview

```mermaid
graph TB
    User["User"]
    ClaudeCode["Claude Code<br/>Event System"]
    ShellHook["skill-activation-prompt.sh"]
    TSImplementation["skill-activation-prompt.ts"]
    SkillRules["skill-rules.json"]
    SkillFiles[".claude/skills/<br/>SKILL.md files"]
    
    User -->|"Types prompt"| ClaudeCode
    ClaudeCode -->|"UserPromptSubmit<br/>event"| ShellHook
    ShellHook -->|"npx tsx"| TSImplementation
    TSImplementation -->|"Load patterns"| SkillRules
    TSImplementation -->|"Check context"| FileSystem["File System<br/>Current file path"]
    TSImplementation -->|"Inject suggestions"| ClaudeCode
    ClaudeCode -->|"Load if matched"| SkillFiles
    
    subgraph Configuration
        SkillRules
        SettingsJSON["settings.json<br/>Hook registration"]
    end
    
    subgraph Runtime
        ShellHook
        TSImplementation
    end
```

**System Flow Diagram: Auto-Activation Pipeline Components**

Sources: [.claude/hooks/skill-activation-prompt.sh:1-5](), [.claude/hooks/README.md:21-66](), [README.md:72-80]()

---

## skill-rules.json Structure

The `skill-rules.json` file defines the patterns that trigger skill activation. Each entry specifies conditions under which a skill should be suggested.

### Configuration Format

```mermaid
graph LR
    SkillRules["skill-rules.json"]
    
    SkillRules --> SkillEntry["Skill Entry"]
    
    SkillEntry --> Name["name: string<br/>Skill directory name"]
    SkillEntry --> Keywords["keywords: string[]<br/>Prompt trigger words"]
    SkillEntry --> PathPatterns["pathPatterns: string[]<br/>File glob patterns"]
    
    Keywords --> K1["'error handling'"]
    Keywords --> K2["'async'"]
    Keywords --> K3["'validation'"]
    
    PathPatterns --> P1["'backend/**/*.ts'"]
    PathPatterns --> P2["'src/services/**'"]
    PathPatterns --> P3["'**/*.service.ts'"]
```

**Configuration Structure: skill-rules.json Schema**

The configuration uses two matching criteria:
- **keywords**: Array of strings to match against user prompt text
- **pathPatterns**: Array of glob patterns to match against the current file path

Both criteria must match for a skill to be suggested. This dual-matching approach ensures skills activate only when they're contextually relevant.

Sources: [.claude/hooks/README.md:26-29](), [README.md:207-212]()

### Example Configuration

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `name` | string | Skill directory name | `"backend-dev-guidelines"` |
| `keywords` | string[] | Prompt trigger phrases | `["error handling", "async", "try-catch"]` |
| `pathPatterns` | string[] | File location patterns | `["backend/**/*.ts", "src/services/**"]` |

Sources: [.claude/hooks/README.md:21-29]()

---

## Matching Algorithm

The hook executes a two-phase matching algorithm to determine skill relevance.

### Phase 1: Prompt Analysis

```mermaid
flowchart TD
    Start["User Prompt Input"]
    
    Start --> Parse["Parse prompt text<br/>to lowercase"]
    Parse --> LoadRules["Load skill-rules.json"]
    
    LoadRules --> Loop["For each skill entry"]
    
    Loop --> CheckKeywords["Check if any keyword<br/>exists in prompt"]
    CheckKeywords -->|"Match found"| Phase2["Proceed to Phase 2"]
    CheckKeywords -->|"No match"| Skip["Skip this skill"]
    
    Skip --> Loop
    
    Phase2 --> FileContext["Get current file path<br/>from CLAUDE_CURRENT_FILE"]
    
    FileContext --> CheckPatterns["Match file path<br/>against pathPatterns"]
    CheckPatterns -->|"Pattern matches"| Score["Calculate relevance score"]
    CheckPatterns -->|"No match"| Skip
    
    Score --> Threshold{"Score > 0?"}
    Threshold -->|"Yes"| AddToList["Add to suggestion list"]
    Threshold -->|"No"| Skip
    
    AddToList --> Loop
    
    Loop --> Output["Output skill suggestions<br/>to stdout"]
```

**Matching Algorithm Flow: Two-Phase Pattern Matching**

The algorithm prioritizes efficiency by filtering on keywords first (inexpensive string matching) before checking file patterns (requires filesystem access).

Sources: [.claude/hooks/README.md:23-29](), [README.md:207-212]()

### Phase 2: File Context Detection

The hook accesses the `CLAUDE_CURRENT_FILE` environment variable to determine which file the user is working with. This context is critical for pathPattern matching.

**File Pattern Matching Rules:**

| Pattern Syntax | Matches | Example |
|----------------|---------|---------|
| `**/*.ts` | All TypeScript files recursively | `src/services/user.service.ts` |
| `backend/**` | All files under backend/ | `backend/controllers/auth.ts` |
| `**/test/**` | All files in any test directory | `src/test/unit/service.test.ts` |
| `*.service.ts` | Service files in current directory | `user.service.ts` |

Sources: [.claude/hooks/README.md:26-29]()

---

## Hook Execution Flow

The pipeline executes as a shell script wrapper around a TypeScript implementation, enabling both performance and type safety.

### Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant CC as Claude Code
    participant Shell as skill-activation-prompt.sh
    participant TS as skill-activation-prompt.ts
    participant Rules as skill-rules.json
    participant FS as File System
    
    User->>CC: Submit prompt:<br/>"Add error handling to user service"
    CC->>Shell: Trigger UserPromptSubmit event<br/>stdin: prompt + metadata
    Shell->>TS: Execute via npx tsx<br/>pipe stdin
    
    TS->>TS: Parse stdin JSON
    TS->>Rules: Read skill-rules.json
    Rules-->>TS: Return skill patterns
    
    TS->>TS: Extract prompt text:<br/>"Add error handling to user service"
    TS->>TS: keywords.some(k => prompt.includes(k))<br/>Match: "error handling"
    
    TS->>FS: Read CLAUDE_CURRENT_FILE env
    FS-->>TS: "backend/services/userService.ts"
    
    TS->>TS: pathPatterns.some(p => match(file, p))<br/>Match: "backend/**/*.ts"
    
    TS->>TS: calculateRelevanceScore()<br/>keyword match + path match
    
    TS->>Shell: Write to stdout:<br/>Skill suggestions JSON
    Shell->>CC: Return modified prompt:<br/>"[Original prompt]<br/><br/>Relevant skills detected:<br/>- backend-dev-guidelines"
    
    CC->>User: Display skill suggestion:<br/>"💡 backend-dev-guidelines activated"
```

**Sequence Diagram: UserPromptSubmit Event Handling**

Sources: [.claude/hooks/skill-activation-prompt.sh:1-5](), [.claude/hooks/README.md:21-30]()

---

## Skill Injection Mechanism

When a skill match is detected, the hook modifies the user's original prompt by appending skill suggestions. This injection occurs before Claude processes the prompt, ensuring Claude is aware of relevant skills from the start.

### Injection Format

The hook appends structured text to the user prompt:

```
[User's original prompt text]

---

💡 Relevant skills detected based on your prompt and file context:

• backend-dev-guidelines
  Trigger: keywords ["error handling"], file: backend/**/*.ts
  See: .claude/skills/backend-dev-guidelines/SKILL.md
```

This format:
- Preserves the original user intent
- Provides transparency about why skills were activated
- Guides Claude to load appropriate skill context
- Shows file path patterns that triggered activation

Sources: [.claude/hooks/README.md:27-29](), [README.md:207-212]()

### Progressive Loading

The injection mechanism supports progressive disclosure:
1. **Initial injection**: Only skill names and paths are injected
2. **Main skill load**: Claude loads `SKILL.md` for overview
3. **Resource load**: Detailed resources loaded only when needed

This prevents context overflow while maintaining access to deep knowledge.

Sources: [README.md:95-107](), [README.md:214-224]()

---

## Integration with Claude Code Event System

The auto-activation pipeline integrates with Claude Code through the hooks configuration in `settings.json`.

### Hook Registration

```mermaid
graph TB
    SettingsJSON["settings.json"]
    
    SettingsJSON --> Hooks["hooks object"]
    Hooks --> UserPromptSubmit["UserPromptSubmit array"]
    
    UserPromptSubmit --> HookEntry["Hook entry object"]
    HookEntry --> Type["type: 'command'"]
    HookEntry --> Command["command: string"]
    
    Command --> Path["$CLAUDE_PROJECT_DIR/<br/>.claude/hooks/<br/>skill-activation-prompt.sh"]
    
    style SettingsJSON fill:#f9f9f9
    style UserPromptSubmit fill:#e6f3ff
```

**Configuration Diagram: Hook Registration in settings.json**

The `$CLAUDE_PROJECT_DIR` environment variable resolves to the project root at runtime, ensuring the hook path is portable across different installations.

Sources: [.claude/hooks/README.md:47-63](), [.claude/hooks/CONFIG.md:11-55]()

### Event Type: UserPromptSubmit

| Property | Value | Purpose |
|----------|-------|---------|
| Event Name | `UserPromptSubmit` | Triggers when user submits a prompt |
| Hook Type | `command` | Executes shell command |
| Input | stdin (JSON) | Prompt text + metadata |
| Output | stdout (text) | Modified prompt with skill suggestions |
| Blocking | Yes | Claude waits for hook completion |

The blocking nature ensures skill suggestions are available before Claude begins processing.

Sources: [.claude/hooks/README.md:9-15](), [.claude/hooks/README.md:21-23]()

---

## Implementation Details

### File Structure

```
.claude/hooks/
├── skill-activation-prompt.sh      # Shell wrapper (5 lines)
├── skill-activation-prompt.ts      # TypeScript implementation
├── package.json                     # Node dependencies
└── node_modules/                    # TypeScript, tsx, etc.
```

### Shell Wrapper Implementation

The shell script at [.claude/hooks/skill-activation-prompt.sh:1-5]() is minimal:

```bash
#!/bin/bash
set -e

cd "$CLAUDE_PROJECT_DIR/.claude/hooks"
cat | npx tsx skill-activation-prompt.ts
```

**Key design decisions:**
- **`set -e`**: Fail fast on errors
- **`cd` to hooks directory**: Ensures relative imports work
- **`cat | npx tsx`**: Pipes stdin through TypeScript execution
- **`npx tsx`**: Just-in-time TypeScript compilation (no build step)

Sources: [.claude/hooks/skill-activation-prompt.sh:1-5]()

### Dependencies

The hook requires Node.js dependencies installed in `.claude/hooks/`:

```bash
cd .claude/hooks
npm install
```

This installs:
- `tsx`: TypeScript execution engine
- `typescript`: TypeScript compiler
- Other dependencies for pattern matching

Sources: [.claude/hooks/README.md:42-44](), [.claude/hooks/CONFIG.md:59-62]()

---

## Pattern Matching Examples

### Example 1: Backend Error Handling

**User Prompt:**
```
"Add try-catch blocks to the user service methods"
```

**Current File:**
```
backend/services/userService.ts
```

**skill-rules.json Entry:**
```json
{
  "name": "backend-dev-guidelines",
  "keywords": ["error handling", "try-catch", "async"],
  "pathPatterns": ["backend/**/*.ts", "src/services/**"]
}
```

**Match Result:**
- ✅ Keyword match: "try-catch" found in prompt
- ✅ Path match: "backend/services/userService.ts" matches "backend/**/*.ts"
- ✅ Skill activated: `backend-dev-guidelines`

### Example 2: Frontend Component Development

**User Prompt:**
```
"Create a new MUI data grid component"
```

**Current File:**
```
frontend/components/UserGrid.tsx
```

**skill-rules.json Entry:**
```json
{
  "name": "frontend-dev-guidelines",
  "keywords": ["component", "MUI", "data grid", "react"],
  "pathPatterns": ["frontend/**/*.tsx", "src/components/**"]
}
```

**Match Result:**
- ✅ Keyword match: "MUI" and "component" found
- ✅ Path match: "frontend/components/UserGrid.tsx" matches "frontend/**/*.tsx"
- ✅ Skill activated: `frontend-dev-guidelines`

### Example 3: No Match Scenario

**User Prompt:**
```
"Update the README file"
```

**Current File:**
```
README.md
```

**skill-rules.json Entries:**
All have pathPatterns like `**/*.ts`, `**/*.tsx`, `backend/**`

**Match Result:**
- ❌ Path match fails: README.md doesn't match any TypeScript patterns
- ❌ No skills activated

Sources: [.claude/hooks/README.md:21-29](), [README.md:207-212]()

---

## Customization and Extension

### Customizing Path Patterns for Different Project Structures

The `skill-rules.json` pathPatterns should match your project structure:

| Project Structure | Recommended Pattern | Example |
|-------------------|---------------------|---------|
| Monorepo with packages | `packages/*/src/**/*.ts` | `packages/api/src/user.ts` |
| Single-service app | `src/**/*.ts` | `src/services/user.ts` |
| Nx workspace | `apps/*/src/**/*.ts` | `apps/backend/src/user.ts` |
| Services in root | `services/**/*.ts` | `services/auth/user.ts` |

Sources: [README.md:267-289](), [.claude/hooks/README.md:64-66]()

### Adding Custom Keywords

Keywords should reflect the actual terminology users employ when requesting work:

**Backend Development:**
- Technical: `"error handling"`, `"async"`, `"validation"`, `"middleware"`
- User intent: `"add try-catch"`, `"handle errors"`, `"validate input"`

**Frontend Development:**
- Technical: `"component"`, `"MUI"`, `"state management"`
- User intent: `"create form"`, `"add button"`, `"display data"`

The more keywords you include, the higher the activation rate, but be careful not to over-activate skills in irrelevant contexts.

Sources: [.claude/hooks/README.md:26-29]()

---

## Performance Considerations

### Execution Time

The hook executes synchronously on every user prompt. Typical execution time:

| Operation | Time | Impact |
|-----------|------|--------|
| Shell startup | ~10ms | Negligible |
| TypeScript execution (tsx) | ~50-100ms | Acceptable |
| JSON parsing | <5ms | Negligible |
| Pattern matching | <10ms | Negligible |
| **Total** | **~70-120ms** | **Barely noticeable** |

The hook is designed for speed:
- No network calls
- Minimal file I/O (only `skill-rules.json`)
- Simple string matching (no regex compilation)

Sources: [.claude/hooks/skill-activation-prompt.sh:1-5]()

### Optimization Strategies

1. **Keep skill-rules.json small**: More skills = slower matching
2. **Use specific keywords**: Reduces false positives
3. **Limit pathPattern complexity**: Simple patterns match faster
4. **Cache tsx compilation**: Node caches compiled TypeScript

Sources: [.claude/hooks/CONFIG.md:348-364]()

---

## Troubleshooting

### Skill Not Activating

**Symptoms:**
- User prompt contains expected keywords
- File path should match pattern
- Skill not suggested

**Debugging Steps:**

1. **Verify hook is registered** in `.claude/settings.json`:
   ```bash
   cat .claude/settings.json | grep skill-activation-prompt
   ```

2. **Check hook permissions**:
   ```bash
   ls -la .claude/hooks/skill-activation-prompt.sh
   # Should show: -rwxr-xr-x
   ```

3. **Validate skill-rules.json syntax**:
   ```bash
   cat .claude/skills/skill-rules.json | jq .
   # Should parse without errors
   ```

4. **Test pattern matching manually**:
   ```bash
   # Check if file matches pattern
   cd .claude/hooks
   node -e "
   const file = 'backend/services/user.ts';
   const pattern = 'backend/**/*.ts';
   console.log('Match:', require('minimatch')(file, pattern));
   "
   ```

Sources: [.claude/hooks/README.md:152-163](), [.claude/hooks/CONFIG.md:327-379]()

### Hook Execution Errors

**Symptoms:**
- Hook fails silently
- No skill suggestions appear
- Claude Code shows hook error

**Common Causes:**

| Error | Cause | Solution |
|-------|-------|----------|
| `command not found: npx` | Node.js not installed | Install Node.js |
| `Cannot find module 'tsx'` | Dependencies not installed | Run `npm install` in hooks/ |
| `Permission denied` | Script not executable | Run `chmod +x *.sh` |
| `$CLAUDE_PROJECT_DIR not set` | Environment issue | Check Claude Code configuration |

Sources: [.claude/hooks/README.md:156-161](), [.claude/hooks/CONFIG.md:328-334]()

---

## Summary

The Auto-Activation Pipeline is the core innovation that makes Claude Code skills proactive rather than reactive. By intercepting user prompts at the `UserPromptSubmit` event and analyzing both prompt content and file context, the system ensures relevant skills are suggested automatically.

**Key Components:**
- `skill-activation-prompt.sh`: Shell wrapper for hook execution
- `skill-activation-prompt.ts`: TypeScript implementation of matching logic
- `skill-rules.json`: Configuration defining trigger patterns
- `settings.json`: Hook registration with Claude Code

**Key Characteristics:**
- Zero-configuration after setup (reads `skill-rules.json` automatically)
- Fast execution (~70-120ms per prompt)
- Dual-matching algorithm (keywords + file paths)
- Progressive disclosure support (injects skill names, not full content)
- Transparent activation (shows why skills were triggered)

This pipeline transforms skills from passive documentation into active development assistants.

Sources: [README.md:1-360](), [.claude/hooks/README.md:1-164](), [.claude/hooks/CONFIG.md:1-449]()

---

# Page: Progressive Disclosure Pattern

# Progressive Disclosure Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Progressive Disclosure Pattern, a core architectural principle that enables skills to contain thousands of lines of guidance while respecting Claude's context window limits. The pattern structures skills as a main overview file plus modular resource files, each under 500 lines, with incremental loading based on user needs.

For information about how skills are automatically activated, see [Auto-Activation Pipeline](#2.1). For the complete skills system and available skills, see [Skills System](#4).

---

## The Problem: Context Window Limits

Claude Code's context window is finite. When skills exceed this limit, several problems occur:

| Problem | Impact |
|---------|--------|
| **Entire skill doesn't fit** | Critical guidance is truncated or omitted |
| **Loading multiple skills fails** | Can't combine backend + frontend guidance |
| **Examples are cut off** | Code patterns incomplete or missing |
| **User queries don't get answers** | Relevant information not in active context |

Early skill development attempted to put all guidance in a single file. Skills quickly grew to 1,000+ lines, causing consistent context overflow issues.

**Sources:** [README.md:93-107](), [README.md:214-224]()

---

## The Solution: 500-Line Rule

The Progressive Disclosure Pattern solves context overflow through strict file size limits and modular organization:

### Core Principle

**Every markdown file must be under 500 lines.**

This limit applies to:
- The main `SKILL.md` file
- Every file in the `resources/` directory
- All documentation regardless of depth

### Directory Structure

```
skill-name/
├── SKILL.md                          # <500 lines - high-level overview
└── resources/                        # Modular deep-dive topics
    ├── topic-1.md                    # <500 lines
    ├── topic-2.md                    # <500 lines
    ├── topic-3.md                    # <500 lines
    └── topic-n.md                    # <500 lines
```

Each topic file covers a distinct area. Claude loads files incrementally as needed, never loading all content at once.

**Sources:** [README.md:93-107](), [README.md:214-224]()

---

## Skill Structure

### Main File: SKILL.md

The main skill file serves two purposes:

1. **High-level overview** - Core concepts and principles
2. **Navigation hub** - Links to resource files for deep dives

#### Structure Template

```markdown
# Skill Name

## Overview
Brief description of what this skill covers.

## Core Principles
- Principle 1
- Principle 2
- Principle 3

## Quick Reference
Summary tables, checklists, or decision trees.

## Topics
Link to each resource file with brief description:
- **[Topic 1](resources/topic-1.md)** - What it covers
- **[Topic 2](resources/topic-2.md)** - What it covers

## Common Workflows
Step-by-step guides that reference resource files.
```

The main file never includes complete examples or detailed patterns - those go in resource files.

### Resource Files

Each resource file is:
- **Focused** - Covers one specific topic
- **Complete** - Contains all needed information for that topic
- **Self-contained** - Can be loaded independently
- **Under 500 lines** - Respects context limits

#### Typical Resource File Structure

```markdown
# Topic Name

## When to Use
Clear criteria for when this pattern applies.

## The Pattern
Detailed explanation with code examples.

## Complete Example
Full working code demonstrating the pattern.

## Common Pitfalls
Mistakes to avoid with solutions.

## Related Topics
Links to other resource files.
```

**Sources:** [README.md:93-107]()

---

## Production Skills Analysis

### Resource Distribution

The five production-tested skills demonstrate the pattern at scale:

| Skill | Main File | Resources | Total Topics | Focus Area |
|-------|-----------|-----------|--------------|------------|
| **backend-dev-guidelines** | 304 lines | 12 files | Architecture, async, database, middleware, config | Node.js/Express/Prisma |
| **frontend-dev-guidelines** | 398 lines | 11 files | Components, state, forms, MUI, routing | React/MUI v7 |
| **skill-developer** | 426 lines | 7 files | Skill creation, testing, integration | Meta-development |
| **route-tester** | 389 lines | 4 files | API testing, auth, debugging | API testing |
| **error-tracking** | ~250 lines | 3 files | Sentry setup, error handling, monitoring | Error tracking |

### Directory Structure Example: backend-dev-guidelines

**Diagram: backend-dev-guidelines File Structure**

```mermaid
graph TB
    Main["SKILL.md<br/>304 lines<br/>Overview + Navigation"]
    
    subgraph Resources["resources/ Directory"]
        R1["architecture-overview.md<br/>Layered architecture"]
        R2["async-and-errors.md<br/>Async patterns + AppError"]
        R3["complete-examples.md<br/>Full controller/service/repo"]
        R4["config-management.md<br/>UnifiedConfig pattern"]
        R5["database-best-practices.md<br/>Prisma patterns"]
        R6["middleware-patterns.md<br/>Auth + audit + errors"]
        R7["quick-reference.md<br/>Checklists + decisions"]
        R8["repository-pattern.md<br/>Data access layer"]
        R9["service-layer-patterns.md<br/>Business logic layer"]
        R10["testing-guidelines.md<br/>Unit + integration tests"]
        R11["validation-patterns.md<br/>Zod validation"]
        R12["workflow-engine.md<br/>State machine patterns"]
    end
    
    Main --> R1
    Main --> R2
    Main --> R3
    Main --> R4
    Main --> R5
    Main --> R6
    Main --> R7
    Main --> R8
    Main --> R9
    Main --> R10
    Main --> R11
    Main --> R12
```

**Sources:** [README.md:114-138](), [README.md:144-156]()

---

## Incremental Loading Pattern

### Loading Sequence

**Diagram: Progressive Loading Workflow with backend-dev-guidelines**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SkillMain[".claude/skills/backend-dev-guidelines/SKILL.md<br/>(304 lines)"]
    participant ArchResource[".claude/skills/backend-dev-guidelines/resources/architecture-overview.md"]
    participant ErrorResource[".claude/skills/backend-dev-guidelines/resources/async-and-errors.md"]
    
    User->>Claude: "How do I structure my backend?"
    Claude->>SkillMain: "Load SKILL.md"
    SkillMain-->>Claude: "Overview + navigation<br/>Core Principles section"
    Claude->>User: "Use layered architecture.<br/>See architecture-overview.md for details"
    
    Note over Claude: "Only SKILL.md loaded (304 lines)"
    
    User->>Claude: "Show me the layered architecture"
    Claude->>ArchResource: "Load resources/architecture-overview.md"
    ArchResource-->>Claude: "ROUTES → CONTROLLERS → SERVICES → REPOSITORIES<br/>Detailed pattern + examples"
    Claude->>User: "[Complete layered architecture pattern]"
    
    Note over Claude: "SKILL.md + 1 resource (~700 lines total)"
    
    User->>Claude: "What about error handling?"
    Claude->>ErrorResource: "Load resources/async-and-errors.md"
    ErrorResource-->>Claude: "AppError class hierarchy<br/>asyncErrorWrapper pattern"
    Claude->>User: "[Error handling patterns]"
    
    Note over Claude: "SKILL.md + 2 resources (~1100 lines total)"
```

**Sources:** [README.md:214-224](), [README.md:144-156]()

### Key Behaviors

1. **Initial Load** - Only `SKILL.md` is loaded when skill activates
2. **On-Demand** - Resource files load only when user asks about that topic
3. **Selective** - Never loads all resources simultaneously
4. **Cumulative** - Previously loaded files remain in context (until context reset)

---

## Context Overflow Prevention

### Traditional Approach vs Progressive Disclosure

**Diagram: Context Usage - Monolithic vs Progressive**

```mermaid
graph TB
    subgraph Traditional["Traditional Monolithic Approach"]
        T1["backend-dev-guidelines-MONOLITHIC.md<br/>(2000+ lines)"]
        T2["Load entire file at activation"]
        T3["Context overflow<br/>Information truncated<br/>Cannot load multiple skills"]
    end
    
    subgraph Progressive["Progressive Disclosure Approach"]
        P1[".claude/skills/backend-dev-guidelines/SKILL.md<br/>(304 lines)"]
        P2["Load on demand:<br/>resources/architecture-overview.md (400 lines)<br/>resources/async-and-errors.md (380 lines)<br/>resources/database-best-practices.md (450 lines)"]
        P3["Context preserved<br/>Load 1-3 resources as needed<br/>Can load multiple skills simultaneously"]
    end
    
    T1 --> T2
    T2 --> T3
    
    P1 --> P2
    P2 --> P3
    
    style T3 fill:#ffcccc
    style P3 fill:#ccffcc
```
</old_str>
<new_str>
**Diagram: File Structure Comparison - Monolithic vs Progressive**

```mermaid
graph TB
    subgraph Monolithic["Monolithic Skill Structure"]
        M1[".claude/skills/backend-monolithic/<br/>SKILL.md<br/>(2500 lines - everything in one file)"]
        M2["Architecture section (500 lines)"]
        M3["Error handling section (400 lines)"]
        M4["Database patterns section (450 lines)"]
        M5["Middleware section (350 lines)"]
        M6["Config section (300 lines)"]
        M7["Testing section (500 lines)"]
        
        M1 --> M2
        M1 --> M3
        M1 --> M4
        M1 --> M5
        M1 --> M6
        M1 --> M7
    end
    
    subgraph Progressive["Progressive Disclosure Structure"]
        P1[".claude/skills/backend-dev-guidelines/<br/>SKILL.md<br/>(304 lines - overview + navigation)"]
        P2["resources/architecture-overview.md<br/>(400 lines)"]
        P3["resources/async-and-errors.md<br/>(380 lines)"]
        P4["resources/database-best-practices.md<br/>(450 lines)"]
        P5["resources/middleware-patterns.md<br/>(350 lines)"]
        P6["resources/config-management.md<br/>(300 lines)"]
        P7["resources/testing-guidelines.md<br/>(500 lines)"]
        
        P1 -.->|"Links to"| P2
        P1 -.->|"Links to"| P3
        P1 -.->|"Links to"| P4
        P1 -.->|"Links to"| P5
        P1 -.->|"Links to"| P6
        P1 -.->|"Links to"| P7
    end
    
    Note1["Monolithic: All 2500 lines load at once"]
    Note2["Progressive: 304 lines load initially<br/>Resources load incrementally as needed"]
    
    style M1 fill:#ffcccc
    style P1 fill:#ccffcc
```

### Context Budget Management

| Scenario | Traditional Monolithic | Progressive Disclosure | Context Saved |
|----------|------------------------|------------------------|---------------|
| **Initial activation** | 2000+ lines (entire skill) | 304 lines (SKILL.md only) | 85% reduction |
| **User asks architecture question** | 2000+ lines | 304 + 400 = 704 lines | 65% reduction |
| **User asks error handling** | 2000+ lines | 304 + 400 + 380 = 1084 lines | 46% reduction |
| **User asks database patterns** | 2000+ lines | 304 + 400 + 380 + 450 = 1534 lines | 23% reduction |

**Key insight:** Most user sessions only need 1-3 resource files. Progressive disclosure keeps context usage at 700-1100 lines instead of loading the entire skill's 2000+ lines upfront. This allows multiple skills to be active simultaneously and preserves context space for user's codebase files.

**Sources:** [README.md:214-224](), [README.md:93-107]()

---

## Navigation Patterns in SKILL.md

### Linking to Resources

The main skill file uses clear navigation to guide users:

```markdown
## Available Resources

### Architecture
- **[Layered Architecture](resources/architecture-overview.md)** - 
  ROUTES → CONTROLLERS → SERVICES → REPOSITORIES pattern
- **[Service Layer](resources/service-layer-patterns.md)** - 
  Business logic organization and dependency injection

### Error Handling
- **[Async and Errors](resources/async-and-errors.md)** - 
  AppError class, asyncErrorWrapper, global error handling

### Database
- **[Repository Pattern](resources/repository-pattern.md)** - 
  Data access layer with Prisma
- **[Database Best Practices](resources/database-best-practices.md)** - 
  Transactions, N+1 prevention, query optimization
```

Each link includes:
1. **Topic name** - What the resource covers
2. **Brief description** - When you need it
3. **Key concepts** - What you'll learn

### Quick Reference Sections

`SKILL.md` files often include quick reference material that doesn't require loading resources:

- Decision trees
- Checklists
- Command reference
- File structure diagrams
- Common pitfalls summary

This allows Claude to answer simple questions without loading additional files.

**Sources:** [README.md:93-107]()

---

## Implementation Guidelines

### Creating New Skills

When creating a new skill that follows this pattern:

1. **Start with outline** - List all topics that need coverage
2. **Group related content** - Combine topics that fit in <500 lines
3. **Create SKILL.md** - High-level overview with navigation
4. **Create resource files** - One file per topic or topic group
5. **Add cross-references** - Link between related resources
6. **Verify line counts** - Check all files are <500 lines

### File Naming Conventions

Resource files use descriptive names:

| Convention | Example | Purpose |
|------------|---------|---------|
| **Pattern name** | `repository-pattern.md` | Specific design pattern |
| **Topic area** | `middleware-patterns.md` | Collection of related patterns |
| **Workflow type** | `testing-guidelines.md` | Process documentation |
| **Feature name** | `workflow-engine.md` | Specific functionality |

### Line Count Enforcement

**Monitor file sizes:**

```bash
# Check all skill markdown files
find .claude/skills -name "*.md" -exec wc -l {} \; | sort -rn

# Identify files over 500 lines
find .claude/skills -name "*.md" -exec sh -c 'lines=$(wc -l < "$1"); \
  if [ $lines -gt 500 ]; then echo "$1: $lines lines"; fi' _ {} \;
```

When a file exceeds 500 lines, split it:
1. **Identify natural boundaries** - Sections that are independent
2. **Extract to new resource** - Create focused topic file
3. **Update main skill** - Add link to new resource
4. **Add cross-references** - Link from related resources

**Sources:** [README.md:93-107]()

---

## Real-World Example: backend-dev-guidelines

### Main Skill File Structure

`backend-dev-guidelines/SKILL.md` (304 lines) contains:

| Section | Purpose | Lines |
|---------|---------|-------|
| **Overview** | What this skill covers | ~30 |
| **Core Principles** | Layered architecture summary | ~50 |
| **Quick Start** | Getting started checklist | ~40 |
| **Resource Navigation** | Links to all 12 resources | ~80 |
| **Common Workflows** | Step-by-step guides | ~60 |
| **Quick Reference** | Tables and decision trees | ~44 |

### Loading Scenarios

**Scenario 1: Architecture Question**

```
User: "How should I structure my Express API?"

Files loaded by Claude:
1. .claude/skills/backend-dev-guidelines/SKILL.md (304 lines)
   - Core Principles section
   - Quick Start checklist
   
Claude responds with:
- Layered architecture overview: ROUTES → CONTROLLERS → SERVICES → REPOSITORIES
- Suggests: "See architecture-overview.md for detailed pattern and examples"

Context usage: 304 lines (12% of typical monolithic skill)
```

**Scenario 2: Detailed Pattern Request**

```
User: "Show me the complete layered architecture pattern"

Files loaded by Claude:
1. .claude/skills/backend-dev-guidelines/SKILL.md (304 lines) - still in context
2. .claude/skills/backend-dev-guidelines/resources/architecture-overview.md (~400 lines)
   - Four-layer pattern explanation
   - Email service example (mature implementation)
   - Form service example (transitioning implementation)
   - Code examples for each layer
   
Context usage: 304 + 400 = 704 lines (28% of typical monolithic skill)
```

**Scenario 3: Implementation Help**

```
User: "How do I implement a service with error handling?"

Files loaded by Claude:
1. .claude/skills/backend-dev-guidelines/SKILL.md (304 lines) - still in context
2. .claude/skills/backend-dev-guidelines/resources/service-layer-patterns.md (~450 lines)
   - Business logic organization
   - Dependency injection patterns
3. .claude/skills/backend-dev-guidelines/resources/async-and-errors.md (~380 lines)
   - AppError class hierarchy
   - asyncErrorWrapper utility
   - Global error handler patterns

Context usage: 304 + 450 + 380 = 1134 lines (45% of typical monolithic skill)
```

All three scenarios stay well under context limits while providing complete, actionable information. User's codebase files can still occupy majority of context window.

**Sources:** [README.md:144-156](), [README.md:214-224](), [README.md:93-107]()

---

## Integration with Auto-Activation

The progressive disclosure pattern works seamlessly with the auto-activation pipeline:

**Diagram: Integration of Auto-Activation with Progressive Loading**

```mermaid
graph TB
    UserPrompt["User edits:<br/>backend/services/UserService.ts"]
    
    PostToolHook[".claude/hooks/post-tool-use-tracker.sh<br/>(PostToolUse event)"]
    SkillRules[".claude/skills/skill-rules.json<br/>pathPatterns: 'backend/**/*.ts'"]
    
    LoadMain["Claude loads:<br/>.claude/skills/backend-dev-guidelines/SKILL.md<br/>(304 lines)"]
    Notification["User sees:<br/>'💡 backend-dev-guidelines activated'"]
    
    Question1["User asks:<br/>'Show error handling pattern'"]
    LoadResource1["Claude loads:<br/>resources/async-and-errors.md<br/>(380 lines)"]
    
    Question2["User asks:<br/>'Show complete service example'"]
    LoadResource2["Claude loads:<br/>resources/complete-examples.md<br/>(~400 lines)"]
    
    TotalContext["Total context used:<br/>304 + 380 + 400 = 1084 lines<br/>(vs 2000+ for monolithic)"]
    
    UserPrompt --> PostToolHook
    PostToolHook --> SkillRules
    SkillRules --> LoadMain
    LoadMain --> Notification
    
    Notification --> Question1
    Question1 --> LoadResource1
    
    LoadResource1 --> Question2
    Question2 --> LoadResource2
    
    LoadResource2 --> TotalContext
```

**Process:**
1. Hook activates skill based on `skill-rules.json` patterns
2. Only `SKILL.md` loads initially (minimal context usage)
3. User sees skill is active and asks specific questions
4. Claude loads relevant resource files incrementally
5. Context remains manageable throughout conversation

**Sources:** [README.md:204-213]()

---

## Benefits Summary

### Context Management

| Benefit | Impact |
|---------|--------|
| **85% reduction in initial load** | Skill activates without overwhelming context |
| **Selective loading** | Only relevant topics consume context |
| **Multiple skills possible** | Can load 2-3 skills simultaneously |
| **Preserved capacity** | Room for codebase files in context |

### Maintainability

| Benefit | Impact |
|---------|--------|
| **Focused files** | Easy to update specific topics |
| **Clear boundaries** | Reduced risk of duplication |
| **Independent changes** | Update one resource without affecting others |
| **Version control friendly** | Smaller diffs, clearer history |

### User Experience

| Benefit | Impact |
|---------|--------|
| **Fast activation** | Skill loads immediately |
| **Relevant answers** | Claude loads what's needed |
| **No overwhelm** | User isn't buried in documentation |
| **Natural flow** | Ask → Load → Answer pattern feels responsive |

**Sources:** [README.md:214-224](), [README.md:309-328]()

---

## Anti-Patterns to Avoid

### ❌ Single Large File

```
skill-name/
└── SKILL.md (2500 lines)
```

**Problems:**
- Exceeds context limits
- Can't be loaded completely
- Information gets truncated
- No selective loading

### ❌ Oversplit Files

```
skill-name/
├── SKILL.md (100 lines)
└── resources/
    ├── topic-1-part-1.md (150 lines)
    ├── topic-1-part-2.md (150 lines)
    ├── topic-1-part-3.md (150 lines)
    └── topic-1-part-4.md (150 lines)
```

**Problems:**
- Unnatural boundaries
- Must load multiple files for single topic
- Increases cognitive overhead
- Makes navigation confusing

### ❌ No Navigation

```markdown
# Skill Name

[3000 lines of mixed content with no organization]
```

**Problems:**
- User can't find relevant sections
- Claude can't efficiently locate information
- No clear loading strategy
- Defeats purpose of modular structure

### ✅ Correct Pattern

```
skill-name/
├── SKILL.md (300 lines - overview + navigation)
└── resources/
    ├── topic-1.md (450 lines - complete topic)
    ├── topic-2.md (380 lines - complete topic)
    └── topic-3.md (420 lines - complete topic)
```

**Advantages:**
- Each file is complete and focused
- Natural topic boundaries
- Clear navigation in main file
- Efficient selective loading

**Sources:** [README.md:93-107]()

---

## Relationship to Other Patterns

The Progressive Disclosure Pattern integrates with other system components:

| Component | Relationship |
|-----------|--------------|
| **Auto-Activation** | Skills activate efficiently due to small initial load (see [#2.1](#2.1)) |
| **skill-rules.json** | Pattern matching works regardless of skill size |
| **Agents** | Agents can reference specific resource files in instructions |
| **Commands** | Slash commands can generate documentation following this pattern |
| **Dev Docs** | Similar modular structure with plan/context/tasks files |

**Sources:** [README.md:202-235]()

---

## Verification Checklist

When implementing the progressive disclosure pattern:

- [ ] Main `SKILL.md` file is under 500 lines
- [ ] Each resource file is under 500 lines
- [ ] Main file contains navigation links to all resources
- [ ] Each resource file is focused on one topic
- [ ] Resource files include cross-references where relevant
- [ ] Examples are complete within individual files (not split)
- [ ] File names are descriptive and follow conventions
- [ ] Quick reference material is in main file (not resources)
- [ ] Resources can be loaded independently
- [ ] Total skill can answer questions without loading everything

**Sources:** [README.md:93-107]()

---

# Page: Component Types Overview

# Component Types Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



**Purpose**: This page provides a high-level taxonomy of the four component types in the Claude Code Infrastructure repository: Skills, Hooks, Agents, and Commands. It explains the characteristics, dependencies, and use cases for each type to help users understand when and how to integrate each component.

For details on the auto-activation mechanism that powers hooks, see [Auto-Activation Pipeline](#2.1). For the modular skill structure pattern, see [Progressive Disclosure Pattern](#2.2). For hook implementation details, see [Hooks System](#3). For agent implementation details, see [Agents System](#5).

---

## Component Type Taxonomy

The repository contains four distinct component types, each serving a different role in the development workflow:

```mermaid
graph TB
    subgraph Skills["Skills (5)"]
        SkillsDesc["Modular knowledge patterns<br/>Progressive disclosure<br/>&lt;500 lines per file"]
        backend-dev-guidelines["backend-dev-guidelines"]
        frontend-dev-guidelines["frontend-dev-guidelines"]
        skill-developer["skill-developer"]
        route-tester["route-tester"]
        error-tracking["error-tracking"]
    end
    
    subgraph Hooks["Hooks (6)"]
        HooksDesc["Event-driven automation<br/>settings.json configuration"]
        subgraph Essential["Essential (2)"]
            skill-activation-prompt["skill-activation-prompt.sh/.ts"]
            post-tool-use-tracker["post-tool-use-tracker.sh"]
        end
        subgraph Optional["Optional (4)"]
            tsc-check["tsc-check.sh"]
            trigger-build-resolver["trigger-build-resolver.sh"]
            error-handling-reminder["error-handling-reminder.sh"]
            stop-build-check["stop-build-check-enhanced.sh"]
        end
    end
    
    subgraph Agents["Agents (10)"]
        AgentsDesc["Standalone tools<br/>No hook system needed"]
        auto-error-resolver["auto-error-resolver.md"]
        code-architecture-reviewer["code-architecture-reviewer.md"]
        auth-route-tester["auth-route-tester.md"]
        AgentsMore["+ 7 more agents"]
    end
    
    subgraph Commands["Commands (3)"]
        CommandsDesc["User-invoked documentation"]
        dev-docs["dev-docs.md"]
        dev-docs-update["dev-docs-update.md"]
        route-research["route-research-for-testing.md"]
    end
    
    skill-activation-prompt -.->|"Suggests"| Skills
    post-tool-use-tracker -.->|"Provides context"| tsc-check
    trigger-build-resolver -.->|"May invoke"| auto-error-resolver
    Skills -.->|"Used by"| Commands
```

**Diagram: Component Type Hierarchy**

The four types operate at different abstraction levels: Hooks provide automation, Skills provide knowledge, Agents provide specialized capabilities, and Commands provide structured documentation workflows.

**Sources**: [README.md:110-199]()

---

## Skills: Modular Knowledge Patterns

### Characteristics

| Attribute | Value |
|-----------|-------|
| **Purpose** | Reference patterns for development best practices |
| **Structure** | Main `SKILL.md` + `resources/` subdirectory |
| **Size Limit** | <500 lines per file (progressive disclosure) |
| **Activation** | Via `skill-activation-prompt` hook + `skill-rules.json` |
| **Customization** | Path patterns in `skill-rules.json` |
| **Dependencies** | Optional but enhanced by hooks |
| **Integration Time** | 10 minutes per skill |

### Available Skills

| Skill Name | Main File Size | Resources | Domain |
|------------|---------------|-----------|--------|
| `backend-dev-guidelines` | 304 lines | 12 files | Express/Prisma/TypeScript |
| `frontend-dev-guidelines` | 398 lines | 11 files | React/MUI/TypeScript |
| `skill-developer` | 426 lines | 7 files | Meta-skill creation |
| `route-tester` | 389 lines | - | API testing |
| `error-tracking` | ~250 lines | - | Sentry integration |

### File Structure Pattern

```
.claude/skills/[skill-name]/
├── SKILL.md                    # Main file <500 lines
├── resources/
│   ├── topic-1.md             # <500 lines each
│   ├── topic-2.md
│   └── topic-3.md
└── README.md                   # Optional metadata
```

### Activation Mechanism

Skills activate through pattern matching defined in `.claude/skills/skill-rules.json`:

```json
{
  "skills": [
    {
      "name": "backend-dev-guidelines",
      "pathPatterns": ["backend/**/*.ts", "api/**/*.ts"],
      "promptKeywords": ["API", "endpoint", "controller", "service"]
    }
  ]
}
```

When a user edits a file matching `pathPatterns` or uses `promptKeywords`, the `skill-activation-prompt` hook suggests the skill.

**Sources**: [README.md:93-107](), [README.md:144-156]()

---

## Hooks: Event-Driven Automation

### Characteristics

| Attribute | Value |
|-----------|-------|
| **Purpose** | Automate skill activation and validation |
| **Event Types** | `UserPromptSubmit`, `PostToolUse`, `Stop` |
| **Configuration** | `.claude/settings.json` |
| **Categories** | Essential (2) vs Optional (4) |
| **Essential Customization** | None required |
| **Optional Customization** | Heavy - monorepo-specific |
| **Integration Time** | 15 minutes (essential only) |

### Hook Categories

```mermaid
graph LR
    subgraph Essential["Essential Hooks"]
        EssentialDesc["Work out-of-box<br/>Zero customization"]
        SAP["skill-activation-prompt.sh<br/>skill-activation-prompt.ts"]
        PTUT["post-tool-use-tracker.sh"]
    end
    
    subgraph Optional["Optional Hooks"]
        OptionalDesc["Require heavy customization<br/>Monorepo-specific"]
        TSC["tsc-check.sh"]
        TBR["trigger-build-resolver.sh"]
        EHR["error-handling-reminder.sh"]
        SBC["stop-build-check-enhanced.sh"]
    end
    
    UserPromptSubmit["UserPromptSubmit Event"] --> SAP
    PostToolUse["PostToolUse Event"] --> PTUT
    Stop["Stop Event"] --> TSC
    Stop --> TBR
    Stop --> EHR
    Stop --> SBC
    
    SAP -.->|"Reads"| skill-rules.json["skill-rules.json"]
    PTUT -.->|"Writes"| tsc-cache[".claude/tsc-cache/"]
    TSC -.->|"Reads"| tsc-cache
```

**Diagram: Hook Event System**

### Essential vs Optional Hooks

**Essential Hooks** (recommended starting point):

1. **`skill-activation-prompt.sh` / `skill-activation-prompt.ts`**
   - Event: `UserPromptSubmit`
   - Function: Analyzes user prompts and file context to suggest skills
   - Customization: None required
   - Dependencies: `skill-rules.json`

2. **`post-tool-use-tracker.sh`**
   - Event: `PostToolUse`
   - Function: Tracks file changes, caches repository structure
   - Customization: None required
   - Dependencies: None

**Optional Hooks** (advanced use cases only):

3. **`tsc-check.sh`**
   - Event: `Stop`
   - Function: Runs TypeScript validation, can block Stop event
   - Customization: Heavy - repository detection logic
   - Dependencies: Reads cache from `post-tool-use-tracker`

4. **`trigger-build-resolver.sh`**
   - Event: `Stop`
   - Function: Detects build failures, invokes `auto-error-resolver` agent
   - Customization: Heavy - hardcoded service names
   - Dependencies: May invoke agents

5. **`error-handling-reminder.sh`**
   - Event: `Stop`
   - Function: Reminds about error handling patterns
   - Customization: Moderate

6. **`stop-build-check-enhanced.sh`**
   - Event: `Stop`
   - Function: Enhanced build validation
   - Customization: Moderate

### Configuration in settings.json

[.claude/settings.json:1-50]() maps events to hook scripts:

```json
{
  "mcpServers": { ... },
  "hooks": {
    "UserPromptSubmit": [
      ".claude/hooks/skill-activation-prompt.sh"
    ],
    "PostToolUse": [
      ".claude/hooks/post-tool-use-tracker.sh"
    ],
    "Stop": [
      ".claude/hooks/tsc-check.sh",
      ".claude/hooks/trigger-build-resolver.sh"
    ]
  }
}
```

**Sources**: [README.md:158-171](), [.claude/hooks/README.md]()

---

## Agents: Standalone Specialized Tools

### Characteristics

| Attribute | Value |
|-----------|-------|
| **Purpose** | Complex development tasks requiring specialized logic |
| **Standalone** | Yes - no hook system required |
| **Usage** | Direct invocation or hook-triggered |
| **File Format** | Markdown with instructions |
| **Customization** | Minimal - use as-is |
| **Integration Time** | Immediate (copy and use) |
| **Count** | 10 agents |

### Agent Catalog

```mermaid
graph TB
    subgraph ErrorResolution["Error Resolution"]
        auto-error-resolver["auto-error-resolver.md<br/>Auto-fix TypeScript errors"]
        frontend-error-fixer["frontend-error-fixer.md<br/>Debug frontend errors"]
        auth-route-debugger["auth-route-debugger.md<br/>Debug auth issues"]
    end
    
    subgraph CodeQuality["Code Quality"]
        code-architecture-reviewer["code-architecture-reviewer.md<br/>Architecture consistency"]
        code-refactor-master["code-refactor-master.md<br/>Refactoring execution"]
        refactor-planner["refactor-planner.md<br/>Refactoring strategy"]
    end
    
    subgraph Testing["Testing"]
        auth-route-tester["auth-route-tester.md<br/>JWT authentication testing"]
    end
    
    subgraph Documentation["Documentation"]
        documentation-architect["documentation-architect.md<br/>Comprehensive docs"]
        plan-reviewer["plan-reviewer.md<br/>Development plan review"]
    end
    
    subgraph Research["Research"]
        web-research-specialist["web-research-specialist.md<br/>Technical research"]
    end
    
    trigger-build-resolver["trigger-build-resolver.sh"] -.->|"May invoke"| auto-error-resolver
```

**Diagram: Agent Catalog by Function**

### Agent Invocation Patterns

**Pattern 1: Direct Invocation**
User explicitly invokes agent:
```
User: "@auto-error-resolver fix the errors in src/api/users.ts"
```

**Pattern 2: Hook-Triggered Invocation**
Hook invokes agent automatically:
- `trigger-build-resolver.sh` detects build failures
- Invokes `@auto-error-resolver` with cached error context

**Pattern 3: Multi-Agent Workflow**
Agents chain together:
- `code-refactor-master` → `plan-reviewer` → `code-architecture-reviewer`

### Agent File Structure

Each agent is a single markdown file in `.claude/agents/`:

```
.claude/agents/
├── auto-error-resolver.md
├── code-architecture-reviewer.md
├── auth-route-tester.md
└── ... 7 more
```

The markdown contains:
- Agent persona definition
- Task-specific instructions
- Code patterns and examples
- Workflow steps

**Sources**: [README.md:173-190]()

---

## Commands: User-Invoked Documentation

### Characteristics

| Attribute | Value |
|-----------|-------|
| **Purpose** | Generate structured documentation |
| **Invocation** | Slash commands (`/command-name`) |
| **File Format** | Markdown instructions |
| **Primary Pattern** | Dev docs (plan/context/tasks) |
| **Persistence** | Files survive context resets |
| **Count** | 3 commands |

### Command Catalog

| Command | Purpose | Output Files |
|---------|---------|-------------|
| `/dev-docs` | Generate initial dev docs structure | `[task]-plan.md`, `[task]-context.md`, `[task]-tasks.md` |
| `/dev-docs-update` | Update docs before context reset | Updates existing dev docs files |
| `/route-research-for-testing` | Research API routes for testing | API documentation for route-tester |

### Dev Docs Pattern Structure

```mermaid
graph LR
    subgraph DevDocs["dev/active/[task-name]/"]
        Plan["[task]-plan.md<br/>Strategic Why and What"]
        Context["[task]-context.md<br/>Key decisions and files"]
        Tasks["[task]-tasks.md<br/>Concrete checklist"]
    end
    
    User["User"] -->|"/dev-docs"| Generate["Generate Structure"]
    Generate --> Plan
    Generate --> Context
    Generate --> Tasks
    
    Work["Development Work"] --> UpdateContext["Update Context"]
    Work --> UpdateTasks["Update Tasks"]
    UpdateContext --> Context
    UpdateTasks --> Tasks
    
    BeforeReset["/dev-docs-update"] --> Context
    BeforeReset --> Tasks
    
    AfterReset["Context Reset"] -.->|"Files persist"| Plan
    AfterReset -.->|"Files persist"| Context
    AfterReset -.->|"Files persist"| Tasks
    
    Resume["Resume Work"] --> Plan
    Resume --> Context
    Resume --> Tasks
```

**Diagram: Dev Docs Lifecycle**

For complete details on the dev docs pattern, see [Dev Docs Pattern](#2.4).

**Sources**: [README.md:192-198](), [README.md:225-235]()

---

## Component Dependencies and Integration Order

```mermaid
graph TB
    subgraph Phase1["Phase 1: Foundation (15 min)"]
        P1A["Copy skill-activation-prompt.sh/.ts<br/>Copy post-tool-use-tracker.sh"]
        P1B["Update settings.json<br/>UserPromptSubmit + PostToolUse"]
        P1C["Install dependencies<br/>npm install in .claude/hooks/"]
        P1A --> P1B --> P1C
    end
    
    subgraph Phase2["Phase 2: First Skill (10 min)"]
        P2A["Choose ONE relevant skill<br/>backend-dev-guidelines OR<br/>frontend-dev-guidelines OR<br/>skill-developer"]
        P2B["Copy .claude/skills/[skill-name]/"]
        P2C["Create skill-rules.json<br/>Define pathPatterns"]
        P2A --> P2B --> P2C
    end
    
    subgraph Phase3["Phase 3: Validation (5 min)"]
        P3A["Test file-based activation"]
        P3B["Test prompt-based activation"]
        P3C["Verify JSON syntax"]
        P3A --> P3B --> P3C
    end
    
    subgraph Phase4["Phase 4: Optional (as needed)"]
        P4A["Add more skills"]
        P4B["Add agents<br/>auto-error-resolver"]
        P4C["Add commands<br/>/dev-docs"]
        P4D["Add Stop hooks<br/>ONLY if monorepo"]
    end
    
    Phase1 --> Phase2 --> Phase3 --> Phase4
    
    P1C -.->|"Enables"| P2C
    P2C -.->|"Activates"| P2B
```

**Diagram: Component Integration Phases**

### Dependency Matrix

| Component | Depends On | Optional Enhancements |
|-----------|------------|----------------------|
| **Essential Hooks** | None | - |
| **Skills** | `skill-activation-prompt` (recommended) | `skill-rules.json` |
| **Agents** | None | May be invoked by hooks |
| **Commands** | None | Works with skills |
| **Optional Hooks** | `post-tool-use-tracker` cache | Agents |

**Sources**: [README.md:264-289]()

---

## Decision Guide: When to Use Each Type

### Use Skills When:

- You have recurring development patterns (backend APIs, frontend components)
- You want auto-activation based on file context or prompt keywords
- You need progressive disclosure to avoid context limits
- You want to maintain consistency across a team

**Examples**:
- Backend API development → `backend-dev-guidelines`
- React frontend → `frontend-dev-guidelines`
- Creating new skills → `skill-developer`

### Use Hooks When:

- You want automatic skill suggestions (essential hooks)
- You need validation gates on Stop events (optional hooks)
- You have a monorepo requiring build orchestration (optional hooks)
- You want to cache project structure for later use

**Examples**:
- Enable auto-activation → `skill-activation-prompt` + `post-tool-use-tracker`
- TypeScript validation → `tsc-check` (requires customization)
- Multi-service builds → `trigger-build-resolver` (requires heavy customization)

### Use Agents When:

- You have complex, multi-step tasks
- You need specialized logic not suited for skills
- You want standalone tools that don't require hooks
- You may invoke them from hooks or directly

**Examples**:
- Fix TypeScript errors → `@auto-error-resolver`
- Review architecture → `@code-architecture-reviewer`
- Test auth endpoints → `@auth-route-tester`

### Use Commands When:

- You need structured documentation generation
- You want to preserve context across resets
- You're starting a new task or feature
- You need to research patterns for testing

**Examples**:
- Start new feature → `/dev-docs`
- Before context reset → `/dev-docs-update`
- Prepare for testing → `/route-research-for-testing`

**Sources**: [README.md:309-328]()

---

## Customization Requirements by Type

| Component Type | Essential Customization | Optional Customization | Example |
|----------------|------------------------|----------------------|---------|
| **Essential Hooks** | None | - | Works out-of-box |
| **Skills** | `skill-rules.json` pathPatterns | Domain-specific examples | `"backend/**/*.ts"` → your paths |
| **Optional Hooks** | Repository structure detection | Service names, build commands | Hardcoded 10 services in `trigger-build-resolver` |
| **Agents** | None | - | Copy and use |
| **Commands** | None | Task naming conventions | `/dev-docs` uses task name |

### Critical Customization Points

**For Skills** ([.claude/skills/skill-rules.json]()):
```json
{
  "skills": [
    {
      "name": "backend-dev-guidelines",
      "pathPatterns": [
        "YOUR_PATH/**/*.ts",  // ← Customize to your structure
        "YOUR_API_PATH/**/*.ts"
      ]
    }
  ]
}
```

**For Optional Hooks** ([.claude/hooks/trigger-build-resolver.sh:20-35]()):
```bash
# Hardcoded service list - requires customization
services=(
  "blog-api"      # ← Replace with your services
  "user-service"
  "auth-service"
  # ... etc
)
```

**Sources**: [README.md:238-261]()

---

## Summary Table: Component Type Comparison

| Aspect | Skills | Essential Hooks | Optional Hooks | Agents | Commands |
|--------|--------|----------------|----------------|--------|----------|
| **Count** | 5 | 2 | 4 | 10 | 3 |
| **Standalone** | Yes (enhanced by hooks) | No | No | Yes | Yes |
| **Customization** | Path patterns | None | Heavy | None | None |
| **Integration Time** | 10 min | 15 min | Varies | Immediate | Immediate |
| **File Location** | `.claude/skills/` | `.claude/hooks/` | `.claude/hooks/` | `.claude/agents/` | `.claude/commands/` |
| **Config File** | `skill-rules.json` | `settings.json` | `settings.json` | None | None |
| **Event-Driven** | No | Yes | Yes | Optional | No |
| **Progressive Disclosure** | Yes | N/A | N/A | N/A | N/A |
| **Monorepo-Specific** | No | No | Yes | No | No |

This overview provides the foundation for understanding component types. For implementation details, see the respective sections: [Hooks System](#3), [Skills System](#4), [Agents System](#5), and [Commands System](#6).

**Sources**: [README.md:110-199](), [README.md:264-289]()

---

# Page: Dev Docs Pattern

# Dev Docs Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the **Dev Docs Pattern**, a three-file documentation structure designed to maintain project knowledge across Claude Code context resets. The pattern uses a standardized format (`plan.md`, `context.md`, `tasks.md`) stored in the filesystem to preserve strategic decisions, key implementation details, and task progress when conversation history is lost.

For information about the Skills system that provides coding guidelines, see [Skills System](#4). For information about Hooks that automate skill activation, see [Hooks System](#3). For information about slash commands generally, see [Commands System](#6).

---

## The Context Reset Problem

Claude Code conversations have a finite context window. When conversations become too long (typically after several hours of intensive development), a **context reset** is necessary—Claude's conversation history is cleared to reclaim context space.

**What is lost:**
- All previous conversation messages and responses
- Implicit understanding of project goals and decisions
- Mental model of which files have been modified and why
- Progress tracking on multi-step tasks

**What persists:**
- Files in the codebase (code, documentation, configuration)
- File system structure and directory organization

The Dev Docs Pattern exploits this asymmetry: by storing critical project knowledge in standardized markdown files, Claude can restore understanding after a context reset by reading from the filesystem.

**Sources:** [README.md:225-234]()

---

## Three-File Structure

The pattern uses three distinct file types, each serving a specific cognitive purpose:

| File Type | Purpose | Content Type | When Updated |
|-----------|---------|--------------|--------------|
| `[task]-plan.md` | Strategic plan | Why and What | At task start |
| `[task]-context.md` | Key decisions | How and Where | During development |
| `[task]-tasks.md` | Progress tracking | Concrete checklist | Frequently |

### File Naming Convention

Files follow the pattern: `{task-name}-{type}.md`

Example for a task named "public-infrastructure-repo":
- `public-infrastructure-repo-plan.md`
- `public-infrastructure-repo-context.md`
- `public-infrastructure-repo-tasks.md`

**Sources:** [README.md:225-234]()

---

## Directory Structure

### Standard Layout

Dev docs are stored in a consistent location within the project:

```
dev/
└── active/
    └── {task-name}/
        ├── {task-name}-plan.md
        ├── {task-name}-context.md
        └── {task-name}-tasks.md
```

### Example: Real Usage

The infrastructure showcase repository itself uses this pattern:

```
dev/
└── active/
    └── public-infrastructure-repo/
        ├── public-infrastructure-repo-plan.md
        ├── public-infrastructure-repo-context.md
        └── public-infrastructure-repo-tasks.md
```

This demonstrates **meta-documentation**: the pattern documents its own development.

**Sources:** [README.md:135-138]()

---

## Plan File Format

### Purpose

The `plan.md` file captures **strategic intent**: the high-level "why" and "what" of the task. This file changes infrequently—typically written once at task inception and revised only when fundamental goals shift.

### Content Structure

**Strategic sections:**
- **Goal:** What are we trying to achieve?
- **Architecture decisions:** What structural choices were made?
- **Constraints:** What limitations or requirements exist?
- **Success criteria:** How will we know when it's complete?

### Characteristics

- **High-level:** Avoids implementation details
- **Stable:** Rarely modified during execution
- **Context-independent:** Readable without deep codebase knowledge
- **Decision record:** Explains "why" for key architectural choices

**Sources:** [README.md:229-234]()

---

## Context File Format

### Purpose

The `context.md` file tracks **tactical decisions**: the "how" and "where" of implementation. This file evolves continuously during development as new files are created, patterns are established, and integration points are identified.

### Content Structure

**Tactical sections:**
- **Key files:** What files have been created/modified and why?
- **Integration points:** How does this work connect to existing systems?
- **Design rationale:** Why were specific implementation approaches chosen?
- **Dependencies:** What external systems or libraries are involved?
- **File locations:** Where to find specific functionality

### Update Frequency

Updated during development whenever:
- New files are created
- Important design decisions are made
- Integration patterns are established
- File locations need to be recorded

**Sources:** [README.md:229-234]()

---

## Tasks File Format

### Purpose

The `tasks.md` file provides **execution tracking**: concrete, actionable items in checklist format. This is the most frequently updated file, changing with each completed subtask.

### Content Structure

**Checklist format:**
```markdown
## Phase 1: Setup
- [x] Create directory structure
- [x] Initialize configuration files
- [ ] Set up dependencies

## Phase 2: Implementation
- [ ] Implement core logic
- [ ] Add error handling
- [ ] Write tests
```

### Characteristics

- **Concrete:** Specific, actionable items
- **Checkboxes:** `[ ]` for pending, `[x]` for complete
- **Granular:** Small, achievable subtasks
- **Sequential:** Often organized by phases or dependencies

### Update Frequency

Updated multiple times per session:
- After completing each subtask
- When discovering new subtasks
- When re-prioritizing work

**Sources:** [README.md:229-234]()

---

## Command: /dev-docs

### Purpose

The `/dev-docs` command **generates** the initial three-file structure for a new task. It creates the directory and stub files based on current project context.

### Usage Pattern

1. **Start new task:** User begins work on a feature or refactoring
2. **Invoke command:** User types `/dev-docs` in Claude Code
3. **Claude generates:** Creates `dev/active/{task-name}/` with three files
4. **Initial content:** Files contain preliminary plan/context/tasks based on conversation

### When to Use

- At the beginning of any substantial development task
- Before starting work that will span multiple sessions
- When embarking on complex refactoring or feature development

**Sources:** [README.md:193-198](), [README.md:229-234]()

---

## Command: /dev-docs-update

### Purpose

The `/dev-docs-update` command **refreshes** existing dev docs before a context reset. It ensures that all recent progress, decisions, and file changes are captured in the documentation files.

### Usage Pattern

1. **Sense context limit:** Conversation is getting long
2. **Invoke command:** User types `/dev-docs-update` in Claude Code
3. **Claude updates:** Reviews conversation and file changes since last update
4. **Update files:** Modifies `context.md` and `tasks.md` with current state
5. **Context reset:** User can now safely reset without losing progress

### What Gets Updated

| File | Update Scope |
|------|-------------|
| `plan.md` | Rarely—only if goals fundamentally changed |
| `context.md` | Frequently—new files, design decisions, integration patterns |
| `tasks.md` | Always—current progress, completed items, new subtasks |

### Critical Timing

**Best practice:** Run `/dev-docs-update` immediately before a context reset, not during one. The command requires conversation history to determine what has changed.

**Sources:** [README.md:193-198](), [README.md:229-234]()

---

## Development Lifecycle Diagram

**Title: Dev Docs Pattern Lifecycle**

```mermaid
graph TB
    Start["Start New Task"]
    DevDocsCmd["/dev-docs command"]
    GenFiles["Generate files in<br/>dev/active/{task-name}/"]
    PlanMD["Create {task}-plan.md"]
    ContextMD["Create {task}-context.md"]
    TasksMD["Create {task}-tasks.md"]
    
    Development["Development Work"]
    ModifyCode["Modify code files"]
    UpdateContext["Update context.md<br/>(design decisions)"]
    UpdateTasks["Update tasks.md<br/>(check off items)"]
    
    ContextLimit["Context getting full"]
    UpdateCmd["/dev-docs-update command"]
    RefreshContext["Refresh context.md<br/>(recent file changes)"]
    RefreshTasks["Refresh tasks.md<br/>(current progress)"]
    
    ContextReset["Context Reset"]
    ReadDocs["Read dev/active/{task-name}/<br/>all three files"]
    RestoreUnderstanding["Restore understanding<br/>of task state"]
    
    Continue["Continue Development"]
    
    Start --> DevDocsCmd
    DevDocsCmd --> GenFiles
    GenFiles --> PlanMD
    GenFiles --> ContextMD
    GenFiles --> TasksMD
    
    PlanMD --> Development
    ContextMD --> Development
    TasksMD --> Development
    
    Development --> ModifyCode
    ModifyCode --> UpdateContext
    ModifyCode --> UpdateTasks
    
    UpdateContext --> Development
    UpdateTasks --> Development
    
    Development --> ContextLimit
    ContextLimit --> UpdateCmd
    UpdateCmd --> RefreshContext
    UpdateCmd --> RefreshTasks
    
    RefreshContext --> ContextReset
    RefreshTasks --> ContextReset
    
    ContextReset --> ReadDocs
    ReadDocs --> RestoreUnderstanding
    RestoreUnderstanding --> Continue
    
    Continue --> Development
```

**Sources:** [README.md:225-234]()

---

## File Persistence vs Conversation Ephemeral

**Title: What Survives Context Reset**

```mermaid
graph LR
    subgraph "Ephemeral (Lost)"
        ConvHistory["Conversation History"]
        Messages["All messages"]
        Reasoning["Implicit reasoning"]
        Mental["Mental model"]
    end
    
    subgraph "Persistent (Survives)"
        FileSystem["File System"]
        DevActive["dev/active/task-name/"]
        PlanFile["task-name-plan.md"]
        ContextFile["task-name-context.md"]
        TasksFile["task-name-tasks.md"]
        CodeFiles["Code files"]
    end
    
    subgraph "Context Reset Event"
        Reset["Context Reset<br/>(user action)"]
    end
    
    ConvHistory --> Reset
    Messages --> Reset
    Reasoning --> Reset
    Mental --> Reset
    
    Reset -.->|"destroys"| ConvHistory
    Reset -->|"preserves"| FileSystem
    
    FileSystem --> DevActive
    DevActive --> PlanFile
    DevActive --> ContextFile
    DevActive --> TasksFile
    FileSystem --> CodeFiles
    
    subgraph "After Reset"
        ReadFiles["Claude reads<br/>dev/active/ files"]
        Restore["Understanding restored<br/>from file contents"]
    end
    
    PlanFile --> ReadFiles
    ContextFile --> ReadFiles
    TasksFile --> ReadFiles
    ReadFiles --> Restore
```

**Sources:** [README.md:225-234]()

---

## Integration with Development Workflow

### Continuous Updates During Development

The Dev Docs Pattern is not a one-time setup—it requires **continuous maintenance** during active development:

**Typical workflow:**
1. Read `tasks.md` to determine next action
2. Implement the task (modify code files)
3. Update `context.md` with new files or decisions
4. Check off completed item in `tasks.md`
5. Add newly discovered subtasks to `tasks.md`
6. Repeat

### Relationship to Other Systems

| System | Relationship |
|--------|--------------|
| **Skills** | Dev docs describe what to build; skills describe how to build it |
| **Hooks** | Independent—hooks don't interact with dev docs |
| **Agents** | Agents may reference dev docs when invoked; docs don't trigger agents |
| **Commands** | `/dev-docs` and `/dev-docs-update` are the interface to this pattern |

**Sources:** [README.md:225-234]()

---

## Example: Real-World Usage

### Directory Contents

The infrastructure showcase repository uses this pattern for its own development:

```
dev/active/public-infrastructure-repo/
├── public-infrastructure-repo-plan.md
├── public-infrastructure-repo-context.md
└── public-infrastructure-repo-tasks.md
```

These files document:
- **Plan:** Goal of creating a public reference repository
- **Context:** Structure of `.claude/` directories, generic blog domain examples
- **Tasks:** Checklist for creating skills, hooks, agents, documentation

This demonstrates **self-documenting infrastructure**: the pattern is used to organize the work of building the pattern itself.

**Sources:** [README.md:135-138]()

---

## Command Execution Flow

**Title: /dev-docs and /dev-docs-update Command Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant FileSystem as "File System<br/>(dev/active/)"
    participant PlanMD as "plan.md"
    participant ContextMD as "context.md"
    participant TasksMD as "tasks.md"
    
    rect rgb(240, 240, 240)
        Note over User,TasksMD: Initial Generation (/dev-docs)
        User->>Claude: "/dev-docs"
        Claude->>Claude: "Analyze current task<br/>from conversation"
        Claude->>FileSystem: "Create dev/active/{task-name}/"
        Claude->>PlanMD: "Write strategic plan"
        Claude->>ContextMD: "Write initial context"
        Claude->>TasksMD: "Write task checklist"
        FileSystem-->>User: "Files created"
    end
    
    rect rgb(240, 240, 240)
        Note over User,TasksMD: Development Phase
        User->>Claude: "Implement feature X"
        Claude->>Claude: "Modify code files"
        Claude->>ContextMD: "Update with new files<br/>and decisions"
        Claude->>TasksMD: "Check off completed task"
    end
    
    rect rgb(240, 240, 240)
        Note over User,TasksMD: Pre-Reset Update (/dev-docs-update)
        User->>Claude: "/dev-docs-update"
        Claude->>Claude: "Review conversation<br/>for changes"
        Claude->>ContextMD: "Add recent file changes"
        Claude->>TasksMD: "Update progress status"
        FileSystem-->>User: "Files updated"
    end
    
    rect rgb(240, 240, 240)
        Note over User,TasksMD: Post-Reset Restoration
        User->>Claude: "New conversation<br/>(after context reset)"
        User->>Claude: "Continue task X"
        Claude->>PlanMD: "Read strategic plan"
        Claude->>ContextMD: "Read implementation context"
        Claude->>TasksMD: "Read current progress"
        Claude-->>User: "Understanding restored"
    end
```

**Sources:** [README.md:193-198](), [README.md:225-234]()

---

## File Content Examples

### Example plan.md Structure

```markdown
# Task: Implement User Authentication System

## Goal
Build JWT-based authentication for the blog API with role-based access control.

## Architecture Decisions
- Use JWT tokens with 1-hour expiration
- Store refresh tokens in Redis
- Implement middleware for route protection
- Support three roles: admin, author, reader

## Constraints
- Must integrate with existing user service
- Cannot break current public API routes
- Need to maintain backwards compatibility

## Success Criteria
- All protected routes require valid JWT
- Token refresh flow works correctly
- Role permissions enforced at route level
- Tests cover authentication edge cases
```

### Example context.md Structure

```markdown
# Context: User Authentication Implementation

## Key Files Created
- `src/middleware/auth.ts` - JWT validation middleware
- `src/services/auth-service.ts` - Authentication business logic
- `src/utils/jwt.ts` - Token generation and verification
- `src/types/auth.ts` - TypeScript types for auth

## Integration Points
- Integrates with `UserService` via dependency injection
- Uses `RedisService` for refresh token storage
- Protected routes in `src/routes/posts.ts` updated
- Error handling uses `AppError` from global handler

## Design Rationale
- Chose JWT over sessions for stateless scaling
- Refresh tokens in Redis for revocation capability
- Middleware pattern allows reuse across routes

## Dependencies
- `jsonwebtoken` library for JWT handling
- `ioredis` for Redis connection
- Existing `UserService` and `RedisService`
```

### Example tasks.md Structure

```markdown
# Tasks: User Authentication

## Phase 1: Core Authentication
- [x] Create JWT utility functions
- [x] Implement token generation
- [x] Implement token verification
- [x] Add token refresh logic

## Phase 2: Middleware
- [x] Create auth middleware
- [x] Add role checking to middleware
- [ ] Add error handling for expired tokens
- [ ] Test middleware with different roles

## Phase 3: Integration
- [ ] Update user routes to use auth
- [ ] Update post routes to use auth
- [ ] Add authentication to comment routes
- [ ] Update API documentation

## Phase 4: Testing
- [ ] Unit tests for JWT utility
- [ ] Integration tests for auth flow
- [ ] Test role-based permissions
- [ ] Test token refresh edge cases
```

**Sources:** [README.md:229-234]()

---

## Best Practices

### When to Use Dev Docs

**Use for:**
- Tasks spanning multiple sessions (>2 hours of work)
- Complex refactoring with many file changes
- Feature development requiring architectural decisions
- Any work where losing context would be costly

**Skip for:**
- Quick bug fixes (<30 minutes)
- Simple file edits
- Exploratory prototyping
- One-off scripts

### Update Discipline

**Critical habit:** Update `tasks.md` after **every** completed subtask. This creates a continuous record of progress that survives context resets.

**Less critical:** Update `context.md` when significant decisions are made or new files are created. Not required for every minor edit.

**Rare:** Update `plan.md` only when fundamental goals or architecture changes.

### Directory Organization

**Single task pattern:**
```
dev/active/current-feature/
```

**Multiple tasks pattern:**
```
dev/active/
├── auth-refactor/
├── api-optimization/
└── frontend-redesign/
```

Keep only **active tasks** in `dev/active/`. Archive completed tasks to `dev/completed/` or delete them.

**Sources:** [README.md:225-234]()

---

## Limitations and Tradeoffs

### Manual Maintenance Required

The pattern **does not** automatically update files. The developer must:
- Remember to invoke `/dev-docs-update` before resets
- Manually update `context.md` and `tasks.md` during development
- Maintain discipline in keeping documentation current

**Mitigation:** Make updating `tasks.md` part of your workflow—check off items immediately after completion.

### Not a Replacement for Code Comments

Dev docs capture **task-level** context, not code-level details. They complement, but do not replace:
- Inline code comments
- Function documentation
- README files
- API documentation

### Storage in Filesystem

Dev docs are **visible files** in your repository. Consider:
- Adding `dev/` to `.gitignore` if tasks are private
- Or committing `dev/` to share context with team members
- Or using `dev/active/` (gitignored) and `dev/completed/` (committed)

**Sources:** [README.md:225-234]()

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **Problem Solved** | Context resets lose project knowledge |
| **Solution** | Three standardized markdown files in filesystem |
| **Files** | `plan.md`, `context.md`, `tasks.md` |
| **Location** | `dev/active/{task-name}/` |
| **Commands** | `/dev-docs` (create), `/dev-docs-update` (refresh) |
| **Update Frequency** | plan (rare), context (occasional), tasks (frequent) |
| **Best For** | Multi-session tasks with many decisions |
| **Maintenance** | Manual—requires developer discipline |
| **Integration** | Independent of Skills, Hooks, Agents |

**Sources:** [README.md:225-234](), [README.md:193-198]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces the event-driven hooks system that enables automation and skill auto-activation in Claude Code. It covers the three primary event types (`UserPromptSubmit`, `PostToolUse`, `Stop`), the distinction between essential and optional hooks, hook configuration via `settings.json`, and the overall architecture that connects events to hook scripts.

For detailed information about individual hooks, see:
- Essential hooks (skill-activation-prompt, post-tool-use-tracker): [Essential Hooks](#3.1)
- Optional hooks (tsc-check, trigger-build-resolver, etc.): [Optional Hooks](#3.2)
- Skill auto-activation mechanism: [Auto-Activation Pipeline](#2.1)

---

## What Are Hooks?

Hooks are shell scripts or executable programs that run at specific points in Claude Code's workflow. They can:

- **Modify prompts** before Claude processes them
- **Track state** across tool executions
- **Block actions** when validation fails
- **Inject context** into Claude's workspace
- **Trigger external processes** (e.g., build validation, error resolution agents)

The hooks system addresses Claude Code's limitation: skills and context cannot activate themselves automatically. Hooks bridge this gap by monitoring user actions and file changes, then programmatically activating relevant skills or validation processes.

**Sources:** [README.md:1-90](), [.claude/hooks/README.md:1-20]()

---

## Event-Driven Architecture

The hooks system operates on an event-driven model where Claude Code emits events at specific lifecycle points. Hooks register themselves to respond to these events via `.claude/settings.json` configuration.

### Event Types

| Event Type | When Triggered | Primary Use Case | Can Block? |
|------------|----------------|------------------|------------|
| `UserPromptSubmit` | User submits a prompt | Analyze prompt, suggest skills | No |
| `PostToolUse` | After Edit/Write/MultiEdit completes | Track file changes, cache state | No |
| `Stop` | User clicks stop button | Validate work, check errors | Yes |
| `PreToolUse` | Before tool execution | Guard against unsafe operations | Yes |

**Sources:** [.claude/hooks/README.md:8-15](), [.claude/hooks/CONFIG.md:14-52]()

---

## Hook Event Lifecycle

**Diagram: Claude Code Event Lifecycle with Hook Execution Points**

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant UserPromptHooks as "UserPromptSubmit<br/>Hooks"
    participant PostToolHooks as "PostToolUse<br/>Hooks"
    participant StopHooks as "Stop<br/>Hooks"
    
    User->>ClaudeCode: "Type prompt"
    ClaudeCode->>UserPromptHooks: "Emit UserPromptSubmit event"
    UserPromptHooks->>UserPromptHooks: "skill-activation-prompt.sh"
    UserPromptHooks-->>ClaudeCode: "Inject skill suggestions"
    ClaudeCode->>User: "Present modified context"
    
    User->>ClaudeCode: "Claude executes Edit tool"
    ClaudeCode->>ClaudeCode: "File modification"
    ClaudeCode->>PostToolHooks: "Emit PostToolUse event"
    PostToolHooks->>PostToolHooks: "post-tool-use-tracker.sh"
    PostToolHooks->>PostToolHooks: "Write to .claude/tsc-cache/"
    PostToolHooks-->>ClaudeCode: "Success"
    
    User->>ClaudeCode: "Click stop"
    ClaudeCode->>StopHooks: "Emit Stop event"
    StopHooks->>StopHooks: "tsc-check.sh<br/>Run tsc --noEmit"
    alt TypeScript Errors Found
        StopHooks-->>ClaudeCode: "Block: Exit code 1"
        ClaudeCode->>User: "Show validation error"
    else No Errors
        StopHooks->>StopHooks: "trigger-build-resolver.sh"
        StopHooks-->>ClaudeCode: "Allow: Exit code 0"
        ClaudeCode->>User: "Stop successful"
    end
```

**Sources:** [.claude/hooks/README.md:9-15](), [.claude/hooks/CONFIG.md:202-220]()

---

## Hook Configuration in settings.json

Hooks are registered in `.claude/settings.json` in the project root. The configuration maps event types to executable commands.

### Configuration Structure

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/trigger-build-resolver.sh"
          }
        ]
      }
    ]
  }
}
```

### Key Configuration Elements

- **`$CLAUDE_PROJECT_DIR`**: Environment variable pointing to project root
- **`matcher`**: Optional regex pattern to filter tool names (e.g., `"Edit|MultiEdit|Write"` matches file modification tools)
- **`type`**: Always `"command"` for shell scripts
- **`command`**: Absolute or relative path to hook executable

**Sources:** [.claude/hooks/CONFIG.md:7-55](), [.claude/hooks/README.md:47-63]()

---

## Essential vs Optional Hooks

The repository contains 6 hooks divided into two categories based on customization requirements:

### Essential Hooks (2)

Work **out-of-the-box** with zero customization. These form the foundation of the auto-activation system.

| Hook | Event | Purpose | Customization | File |
|------|-------|---------|---------------|------|
| `skill-activation-prompt` | UserPromptSubmit | Suggest skills based on prompt analysis | ✅ None needed | [.claude/hooks/skill-activation-prompt.sh]() |
| `post-tool-use-tracker` | PostToolUse | Track file changes and cache build commands | ✅ None needed | [.claude/hooks/post-tool-use-tracker.sh]() |

**Why essential:** These hooks enable the core value proposition—automatic skill activation. Without them, skills remain dormant and require manual invocation.

**Sources:** [README.md:158-169](), [.claude/hooks/README.md:19-110]()

### Optional Hooks (4)

Require **heavy customization** for project-specific structures, particularly monorepos.

| Hook | Event | Purpose | Customization | File |
|------|-------|---------|---------------|------|
| `tsc-check` | Stop | Validate TypeScript compilation | ⚠️ Heavy (service names) | [.claude/hooks/tsc-check.sh]() |
| `trigger-build-resolver` | Stop | Invoke auto-error-resolver agent on build failures | ✅ None (depends on tsc-check) | [.claude/hooks/trigger-build-resolver.sh]() |
| `error-handling-reminder` | Stop | Display error handling pattern reminders | ⚠️ Moderate (file categories) | [.claude/hooks/error-handling-reminder.sh]() |
| `stop-build-check-enhanced` | Stop | Enhanced build validation with error counting | ⚠️ Moderate (thresholds) | [.claude/hooks/stop-build-check-enhanced.sh]() |

**Why optional:** These hooks contain hardcoded assumptions about directory structure (e.g., specific service names in monorepos). They can **block** user actions if misconfigured, making them unsuitable for generic installation.

**Sources:** [README.md:164-167](), [.claude/hooks/README.md:113-148]()

---

## Hook File System Architecture

**Diagram: Hook System File Structure and Dependencies**

```mermaid
graph TB
    subgraph ProjectRoot["$CLAUDE_PROJECT_DIR"]
        SettingsJSON[".claude/settings.json<br/>Hook registration"]
        SkillRulesJSON[".claude/skills/skill-rules.json<br/>Activation patterns"]
        
        subgraph HooksDir[".claude/hooks/"]
            PromptSH["skill-activation-prompt.sh<br/>Shell wrapper"]
            PromptTS["skill-activation-prompt.ts<br/>TypeScript logic"]
            TrackerSH["post-tool-use-tracker.sh<br/>Bash script"]
            TscCheckSH["tsc-check.sh<br/>Bash script"]
            BuildResolverSH["trigger-build-resolver.sh<br/>Bash script"]
            ErrorReminderSH["error-handling-reminder.sh<br/>Shell wrapper"]
            ErrorReminderTS["error-handling-reminder.ts<br/>TypeScript logic"]
            StopBuildSH["stop-build-check-enhanced.sh<br/>Bash script"]
            PackageJSON["package.json<br/>npm dependencies"]
        end
        
        subgraph CacheDir[".claude/tsc-cache/"]
            SessionCache["[session-id]/<br/>build_commands.txt<br/>tsc_commands.txt<br/>project_repos.txt"]
        end
        
        subgraph AgentsDir[".claude/agents/"]
            AutoErrorAgent["auto-error-resolver.md"]
            BuildErrorAgent["build-error-resolver.md"]
        end
    end
    
    SettingsJSON -->|"registers"| PromptSH
    SettingsJSON -->|"registers"| TrackerSH
    SettingsJSON -->|"registers"| TscCheckSH
    SettingsJSON -->|"registers"| BuildResolverSH
    
    PromptSH -->|"executes"| PromptTS
    PromptTS -->|"reads"| SkillRulesJSON
    PromptTS -->|"requires"| PackageJSON
    
    ErrorReminderSH -->|"executes"| ErrorReminderTS
    ErrorReminderTS -->|"requires"| PackageJSON
    
    TrackerSH -->|"writes to"| SessionCache
    TrackerSH -->|"creates"| SessionCache
    
    TscCheckSH -->|"reads from"| SessionCache
    TscCheckSH -->|"validates using"| SessionCache
    
    BuildResolverSH -->|"reads from"| SessionCache
    BuildResolverSH -->|"may invoke"| BuildErrorAgent
    BuildErrorAgent -->|"uses"| AutoErrorAgent
```

**Sources:** [README.md:110-138](), [.claude/hooks/README.md:34-110](), [.claude/hooks/CONFIG.md:306-321]()

---

## Hook Execution Flow

### UserPromptSubmit Flow (skill-activation-prompt)

1. User types prompt in Claude Code
2. Claude Code emits `UserPromptSubmit` event
3. [.claude/hooks/skill-activation-prompt.sh:1-50]() executes as shell wrapper
4. Shell script invokes [.claude/hooks/skill-activation-prompt.ts:1-200]() with environment variables
5. TypeScript logic:
   - Parses `skill-rules.json` for activation patterns
   - Analyzes prompt text for keyword matches
   - Checks file context from `PROMPT_PAYLOAD`
   - Matches file paths against `pathPatterns`
6. Outputs skill suggestions to stdout
7. Claude Code injects suggestions into context

**Sources:** [.claude/hooks/README.md:21-66](), [README.md:70-80]()

### PostToolUse Flow (post-tool-use-tracker)

1. User accepts tool use (Edit, MultiEdit, or Write)
2. Tool modifies files
3. Claude Code emits `PostToolUse` event with tool payload
4. [.claude/hooks/post-tool-use-tracker.sh:1-300]() executes
5. Script functions:
   - `detect_repo()`: Identifies repository/service from file path
   - `get_build_command()`: Determines npm/pnpm/yarn build command
   - `get_tsc_command()`: Finds TypeScript compilation command
6. Writes to [.claude/tsc-cache/[session-id]/:1-10]():
   - `build_commands.txt`
   - `tsc_commands.txt`
   - `project_repos.txt`
7. Cache persists for session, feeds Stop hooks

**Sources:** [.claude/hooks/README.md:69-110](), [.claude/hooks/CONFIG.md:73-97]()

### Stop Flow (tsc-check → trigger-build-resolver)

1. User clicks stop button
2. Claude Code emits `Stop` event
3. **First:** [.claude/hooks/tsc-check.sh:1-150]() executes:
   - Reads cache from [.claude/tsc-cache/[session-id]/:1-10]()
   - Runs `npx tsc --noEmit` for each repository
   - **If errors found:** Exit code 1 → **BLOCKS** stop event
   - **If no errors:** Exit code 0 → Continue
4. **Second:** [.claude/hooks/trigger-build-resolver.sh:1-200]() executes:
   - Reads `git status` to find modified services
   - Checks 10 hardcoded service names (monorepo-specific)
   - If build failures detected, suggests invoking `build-error-resolver` agent
5. User receives validation results

**Sources:** [.claude/hooks/README.md:115-148](), [.claude/hooks/CONFIG.md:202-214]()

---

## Cache Management System

The `post-tool-use-tracker` creates a session-based cache that persists knowledge across tool executions and feeds Stop hooks.

### Cache Structure

```
$CLAUDE_PROJECT_DIR/.claude/tsc-cache/
└── [session-id]/
    ├── build_commands.txt    # Commands to build each service
    ├── tsc_commands.txt       # Commands to run tsc for each service
    └── project_repos.txt      # List of detected repositories/services
```

### Cache Lifecycle

| Phase | Action | Responsible Hook |
|-------|--------|------------------|
| **Creation** | Session starts, first file edit | `post-tool-use-tracker.sh` |
| **Population** | Each Edit/Write/MultiEdit | `post-tool-use-tracker.sh` |
| **Reading** | Stop event validation | `tsc-check.sh`, `trigger-build-resolver.sh` |
| **Cleanup** | Successful build completes | `stop-build-check-enhanced.sh` |

**Sources:** [.claude/hooks/CONFIG.md:304-325](), [.claude/hooks/README.md:75-77]()

---

## Hook Dependencies and Prerequisites

### TypeScript Hooks

Hooks `skill-activation-prompt` and `error-handling-reminder` require Node.js dependencies.

**Installation:**
```bash
cd .claude/hooks
npm install
```

The [.claude/hooks/package.json:1-20]() includes dependencies for TypeScript compilation and prompt parsing.

### Bash-Only Hooks

Hooks `post-tool-use-tracker`, `tsc-check`, `trigger-build-resolver`, and `stop-build-check-enhanced` are pure Bash scripts with no external dependencies beyond standard Unix utilities (`grep`, `sed`, `awk`, `git`, `npx`).

### File Permissions

All hook scripts must be executable:
```bash
chmod +x .claude/hooks/*.sh
```

**Sources:** [.claude/hooks/README.md:42-45](), [.claude/hooks/CONFIG.md:59-68]()

---

## Integration Patterns

### Minimal Setup (Auto-Activation Only)

Register only the two essential hooks:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

**Use case:** Projects that want skill auto-activation without validation gates.

**Sources:** [.claude/hooks/CONFIG.md:223-243](), [README.md:264-279]()

### Full Validation Setup (Monorepo)

Add Stop hooks for build validation (requires customization):

```json
{
  "hooks": {
    "UserPromptSubmit": [...],
    "PostToolUse": [...],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/trigger-build-resolver.sh"
          }
        ]
      }
    ]
  }
}
```

**Use case:** Multi-service TypeScript monorepos requiring compilation validation before stopping.

**Sources:** [.claude/hooks/CONFIG.md:245-302](), [README.md:238-261]()

---

## Blocking vs Non-Blocking Hooks

### Non-Blocking Events

- **UserPromptSubmit**: Cannot block (prompt always proceeds)
- **PostToolUse**: Cannot block (tool already executed)

These hooks inject context or track state but never prevent user actions.

### Blocking Events

- **Stop**: Can block with exit code 1
- **PreToolUse**: Can block with exit code 1

**Example:** [.claude/hooks/tsc-check.sh:100-120]() exits with code 1 when TypeScript errors are found, preventing the stop action until errors are resolved.

**Sources:** [README.md:14-15](), [.claude/hooks/README.md:157-158]()

---

## Customization Requirements by Hook

**Table: Hook Customization Matrix**

| Hook | Customization Level | What Needs Customization | Example Location |
|------|---------------------|--------------------------|------------------|
| `skill-activation-prompt` | ✅ None | Reads `skill-rules.json` automatically | N/A |
| `post-tool-use-tracker` | ✅ None | Auto-detects structure via `detect_repo()` | N/A |
| `tsc-check` | ⚠️ Heavy | Service/repository names in case statement | [.claude/hooks/tsc-check.sh:28-50]() |
| `trigger-build-resolver` | ✅ None | Depends on `tsc-check` being configured | N/A |
| `error-handling-reminder` | ⚠️ Moderate | File category detection patterns | [.claude/hooks/error-handling-reminder.ts:20-40]() |
| `stop-build-check-enhanced` | ⚠️ Moderate | Error count thresholds | [.claude/hooks/stop-build-check-enhanced.sh:80-90]() |

**Sources:** [README.md:158-169](), [.claude/hooks/README.md:113-148](), [.claude/hooks/CONFIG.md:71-177]()

---

## Hook Interaction with Other Systems

**Diagram: Hooks System Integration Points**

```mermaid
graph TB
    subgraph HooksSystem["Hooks System"]
        PromptHook["skill-activation-prompt"]
        TrackerHook["post-tool-use-tracker"]
        TscHook["tsc-check"]
        BuildResolverHook["trigger-build-resolver"]
    end
    
    subgraph SkillsSystem["Skills System"]
        SkillRules["skill-rules.json"]
        BackendSkill["backend-dev-guidelines/"]
        FrontendSkill["frontend-dev-guidelines/"]
    end
    
    subgraph AgentsSystem["Agents System"]
        AutoErrorAgent["auto-error-resolver.md"]
        BuildErrorAgent["build-error-resolver.md"]
    end
    
    subgraph CommandsSystem["Commands System"]
        DevDocs["/dev-docs"]
    end
    
    subgraph FileSystem["File System"]
        TscCache[".claude/tsc-cache/"]
        SettingsJSON[".claude/settings.json"]
    end
    
    PromptHook -->|"reads patterns from"| SkillRules
    PromptHook -->|"suggests"| BackendSkill
    PromptHook -->|"suggests"| FrontendSkill
    
    TrackerHook -->|"writes session data to"| TscCache
    
    TscHook -->|"reads build commands from"| TscCache
    TscHook -->|"validates using npx tsc"| TscCache
    
    BuildResolverHook -->|"reads cache from"| TscCache
    BuildResolverHook -->|"may suggest"| BuildErrorAgent
    BuildErrorAgent -->|"invokes"| AutoErrorAgent
    
    SettingsJSON -->|"registers"| PromptHook
    SettingsJSON -->|"registers"| TrackerHook
    SettingsJSON -->|"registers"| TscHook
    SettingsJSON -->|"registers"| BuildResolverHook
```

**Sources:** [README.md:204-235](), [.claude/hooks/README.md:1-164]()

---

## Phased Integration Approach

The recommended integration strategy installs hooks in phases:

1. **Phase 1 (Essential):** Install `skill-activation-prompt` and `post-tool-use-tracker`
2. **Phase 2 (Verify):** Test that skills activate automatically
3. **Phase 3 (Optional):** Add Stop hooks only if needed for validation

This phased approach ensures core auto-activation works before adding potentially blocking validation hooks.

For complete integration instructions, see [Integration Guide](#7).

**Sources:** [README.md:264-289](), [.claude/hooks/README.md:151-164]()

---

## Summary

The hooks system is an event-driven architecture that:

- **Listens** to three primary events: `UserPromptSubmit`, `PostToolUse`, `Stop`
- **Activates** skills automatically via prompt and file analysis
- **Tracks** file changes and build commands in session cache
- **Validates** TypeScript compilation on stop events (optional)
- **Integrates** with skills, agents, and commands systems

The two essential hooks (`skill-activation-prompt`, `post-tool-use-tracker`) work universally across projects with zero customization, while four optional hooks require project-specific configuration for monorepo structures.

**Sources:** [README.md:1-360](), [.claude/hooks/README.md:1-164](), [.claude/hooks/CONFIG.md:1-449]()

---

# Page: Essential Hooks

# Essential Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/post-tool-use-tracker.sh](.claude/hooks/post-tool-use-tracker.sh)
- [.claude/hooks/skill-activation-prompt.sh](.claude/hooks/skill-activation-prompt.sh)

</details>



## Purpose and Scope

This document covers the two essential hooks that form the foundation of the auto-activation system: `skill-activation-prompt` and `post-tool-use-tracker`. These hooks work out-of-box with no customization required and enable skills to activate automatically based on user prompts and file edits.

For detailed implementation of each hook, see [skill-activation-prompt](#3.1.1) and [post-tool-use-tracker](#3.1.2). For optional hooks that require heavy customization, see [Optional Hooks](#3.2). For the overall hooks system architecture, see [Hooks System](#3).

---

## Essential vs Optional Hooks

The two essential hooks differ fundamentally from optional hooks in their customization requirements and universal applicability:

| Characteristic | Essential Hooks | Optional Hooks |
|---|---|---|
| **Files** | `skill-activation-prompt.sh/.ts`<br/>`post-tool-use-tracker.sh` | `tsc-check.sh`<br/>`trigger-build-resolver.sh`<br/>`error-handling-reminder.sh`<br/>`stop-build-check-enhanced.sh` |
| **Events** | `UserPromptSubmit`<br/>`PostToolUse` | `Stop` |
| **Customization** | ✅ None required | ⚠️ Heavy - project-specific paths, build commands, service detection |
| **Applicability** | Universal - works for any project structure | Monorepo-specific - hardcoded service names |
| **Primary Purpose** | Auto-activation of skills | Validation gates and error resolution |
| **Integration Time** | 15 minutes (Phase 1) | Optional (Phase 4) |
| **Blocking Behavior** | Non-blocking | Can block `Stop` events |

**Sources:** [.claude/hooks/README.md:19-110]()

---

## The Two Essential Hooks

### Overview Table

| Hook | Event | Input | Output | State Management |
|---|---|---|---|---|
| `skill-activation-prompt` | `UserPromptSubmit` | User prompt text<br/>Open file context<br/>Session metadata | Modified prompt with skill suggestions injected | Reads `skill-rules.json` |
| `post-tool-use-tracker` | `PostToolUse` | Tool name (`Edit`/`MultiEdit`/`Write`)<br/>File path<br/>Session ID | Session cache files:<br/>`edited-files.log`<br/>`affected-repos.txt`<br/>`commands.txt` | Writes to `.claude/tsc-cache/[session_id]/` |

**Sources:** [.claude/hooks/README.md:21-110](), [.claude/hooks/post-tool-use-tracker.sh:1-178]()

---

## Event-Driven Architecture

### Hook Execution Flow

```mermaid
graph TB
    subgraph "Claude Code Event System"
        UserPrompt["UserPromptSubmit Event<br/>Triggered: User types prompt"]
        PostTool["PostToolUse Event<br/>Triggered: Edit/MultiEdit/Write completes"]
    end
    
    subgraph "skill-activation-prompt"
        SAWrapper["skill-activation-prompt.sh<br/>Shell wrapper"]
        SATypeScript["skill-activation-prompt.ts<br/>TypeScript implementation"]
        SARead["Read skill-rules.json"]
        SAAnalyze["Analyze prompt + file context"]
        SAInject["Inject skill suggestions"]
        
        SAWrapper --> SATypeScript
        SATypeScript --> SARead
        SATypeScript --> SAAnalyze
        SATypeScript --> SAInject
    end
    
    subgraph "post-tool-use-tracker"
        PTMain["post-tool-use-tracker.sh"]
        PTDetect["detect_repo() function<br/>Line 33-85"]
        PTBuild["get_build_command() function<br/>Line 88-120"]
        PTTsc["get_tsc_command() function<br/>Line 123-141"]
        PTCache["Write to cache directory"]
        
        PTMain --> PTDetect
        PTMain --> PTBuild
        PTMain --> PTTsc
        PTDetect --> PTCache
        PTBuild --> PTCache
        PTTsc --> PTCache
    end
    
    subgraph "Session Cache"
        CacheDir[".claude/tsc-cache/[session_id]/"]
        EditedFiles["edited-files.log"]
        AffectedRepos["affected-repos.txt"]
        Commands["commands.txt"]
        
        CacheDir --> EditedFiles
        CacheDir --> AffectedRepos
        CacheDir --> Commands
    end
    
    UserPrompt --> SAWrapper
    PostTool --> PTMain
    PTCache --> CacheDir
```

**Sources:** [.claude/hooks/README.md:21-110](), [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/skill-activation-prompt.sh:1-6]()

---

## Dual-Trigger Activation Mechanism

The essential hooks implement a dual-trigger mechanism that enables automatic skill activation through two independent paths:

### Trigger Path Comparison

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant PromptHook as "skill-activation-prompt.sh"
    participant TrackerHook as "post-tool-use-tracker.sh"
    participant SkillRules as "skill-rules.json"
    participant Cache as ".claude/tsc-cache/"
    
    rect rgb(240, 240, 240)
        Note over User,Cache: PATH 1: Prompt-Based Activation
        User->>Claude: "How should I structure my Express endpoint?"
        Claude->>PromptHook: UserPromptSubmit event
        PromptHook->>SkillRules: Read activation patterns
        SkillRules-->>PromptHook: Match "Express endpoint" keyword
        PromptHook->>Claude: Inject "backend-dev-guidelines" suggestion
        Claude->>User: "I can help with backend-dev-guidelines skill"
    end
    
    rect rgb(240, 240, 240)
        Note over User,Cache: PATH 2: File-Based Activation
        User->>Claude: Edit backend/api/users.ts
        Claude->>TrackerHook: PostToolUse event
        TrackerHook->>TrackerHook: detect_repo("backend/api/users.ts")
        TrackerHook->>TrackerHook: Result: "backend"
        TrackerHook->>SkillRules: Check pathPatterns for "backend"
        SkillRules-->>TrackerHook: Match "backend/**/*.ts"
        TrackerHook->>Cache: Write to edited-files.log
        TrackerHook->>Cache: Update affected-repos.txt
        TrackerHook->>Cache: Store build/tsc commands
        Cache->>Claude: Context for future operations
    end
```

**Sources:** [.claude/hooks/README.md:21-66](), [.claude/hooks/post-tool-use-tracker.sh:33-85]()

---

## Repository Detection Logic

The `post-tool-use-tracker.sh` hook uses pattern matching to detect repository structure without requiring configuration:

### detect_repo() Function Flow

```mermaid
graph TB
    Input["File path:<br/>backend/api/users/controller.ts"]
    
    StripRoot["Strip CLAUDE_PROJECT_DIR<br/>Result: backend/api/users/controller.ts"]
    
    ExtractFirst["Extract first directory<br/>cut -d'/' -f1<br/>Result: 'backend'"]
    
    CaseMatch["case statement match"]
    
    Frontend["frontend|client|web|app|ui"]
    Backend["backend|server|api|src|services"]
    Database["database|prisma|migrations"]
    Packages["packages"]
    Examples["examples"]
    Root["No slash in path"]
    Unknown["Unknown"]
    
    OutputBackend["Return: 'backend'"]
    OutputPackages["Return: 'packages/[name]'"]
    OutputRoot["Return: 'root'"]
    OutputUnknown["Return: 'unknown'"]
    
    Input --> StripRoot
    StripRoot --> ExtractFirst
    ExtractFirst --> CaseMatch
    
    CaseMatch --> Frontend
    CaseMatch --> Backend
    CaseMatch --> Database
    CaseMatch --> Packages
    CaseMatch --> Examples
    CaseMatch --> Root
    CaseMatch --> Unknown
    
    Backend --> OutputBackend
    Packages --> OutputPackages
    Root --> OutputRoot
    Unknown --> OutputUnknown
```

**Supported Directory Patterns:**
- **Frontend:** `frontend/`, `client/`, `web/`, `app/`, `ui/`
- **Backend:** `backend/`, `server/`, `api/`, `src/`, `services/`
- **Database:** `database/`, `prisma/`, `migrations/`
- **Monorepo Packages:** `packages/[package-name]`
- **Examples:** `examples/[example-name]`

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:33-85](), [.claude/hooks/CONFIG.md:72-96]()

---

## Build Command Auto-Detection

The `get_build_command()` function automatically discovers build commands without user configuration:

### Detection Priority Order

| Priority | Check | Command Generated | Package Manager Detection |
|---|---|---|---|
| 1 | `package.json` with `"build"` script | `cd [repo] && [pm] build` | `pnpm-lock.yaml` → `pnpm build`<br/>`package-lock.json` → `npm run build`<br/>`yarn.lock` → `yarn build` |
| 2 | `schema.prisma` file (database repos) | `cd [repo] && npx prisma generate` | N/A |
| 3 | No build config found | Returns empty string | N/A |

**Implementation Details:**
- Checks for `package.json` at `$CLAUDE_PROJECT_DIR/$repo/package.json`
- Uses `grep -q '"build"'` to verify build script exists [.claude/hooks/post-tool-use-tracker.sh:95]()
- Prefers `pnpm` over `npm` over `yarn` based on lockfile presence [.claude/hooks/post-tool-use-tracker.sh:96-106]()
- Special handling for Prisma schemas in `database/` or `prisma/` repos [.claude/hooks/post-tool-use-tracker.sh:111-116]()

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:88-120]()

---

## TypeScript Config Auto-Detection

The `get_tsc_command()` function detects TypeScript configurations:

### Detection Logic

```mermaid
graph TB
    CheckMain["Check for tsconfig.json<br/>at repo root"]
    
    FoundMain{"tsconfig.json<br/>exists?"}
    
    CheckApp["Check for tsconfig.app.json<br/>Vite/React-specific config"]
    
    FoundApp{"tsconfig.app.json<br/>exists?"}
    
    ViteCmd["Return: npx tsc --project tsconfig.app.json --noEmit"]
    StandardCmd["Return: npx tsc --noEmit"]
    NoCmd["Return: empty string"]
    
    CheckMain --> FoundMain
    FoundMain -->|Yes| CheckApp
    FoundMain -->|No| NoCmd
    CheckApp --> FoundApp
    FoundApp -->|Yes| ViteCmd
    FoundApp -->|No| StandardCmd
```

**Command Examples:**
- **Standard TypeScript:** `cd backend && npx tsc --noEmit`
- **Vite/React Project:** `cd frontend && npx tsc --project tsconfig.app.json --noEmit`

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:123-141]()

---

## Session Cache Structure

The `post-tool-use-tracker` creates a session-specific cache that persists file change context:

### Cache Directory Layout

```
$CLAUDE_PROJECT_DIR/.claude/tsc-cache/
└── [session_id]/
    ├── edited-files.log           # Timestamp:path:repo entries
    ├── affected-repos.txt         # Unique list of modified repos
    └── commands.txt               # Repo-specific build/tsc commands
```

### Cache File Formats

**edited-files.log:**
```
1703001234:backend/api/users/controller.ts:backend
1703001235:frontend/src/components/UserList.tsx:frontend
1703001236:database/schema.prisma:database
```

**affected-repos.txt:**
```
backend
frontend
database
```

**commands.txt:**
```
backend:build:cd backend && npm run build
backend:tsc:cd backend && npx tsc --noEmit
frontend:build:cd frontend && pnpm build
frontend:tsc:cd frontend && npx tsc --project tsconfig.app.json --noEmit
database:build:cd database && npx prisma generate
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:29-175](), [.claude/hooks/CONFIG.md:306-324]()

---

## Integration Overview

### Minimal Working Setup

The essential hooks require three integration steps:

**1. Copy Hook Files:**
```bash
cp skill-activation-prompt.sh your-project/.claude/hooks/
cp skill-activation-prompt.ts your-project/.claude/hooks/
cp post-tool-use-tracker.sh your-project/.claude/hooks/
chmod +x your-project/.claude/hooks/*.sh
```

**2. Install Dependencies:**
```bash
cd your-project/.claude/hooks
npm install
```

**3. Register in settings.json:**
```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

For complete integration workflow, see [Phase 1: Essential Hooks](#7.1).

**Sources:** [.claude/hooks/README.md:34-110](), [.claude/hooks/CONFIG.md:8-55]()

---

## Zero-Customization Design Principles

### Why These Hooks Work Out-of-Box

| Design Principle | Implementation | Benefit |
|---|---|---|
| **Universal Patterns** | Detects common directory names (`backend/`, `frontend/`, `packages/`) | Works for most project structures without config |
| **Package Manager Agnostic** | Auto-detects from lockfiles (`pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`) | No need to specify build commands |
| **Standard Config Files** | Looks for `package.json`, `tsconfig.json`, `schema.prisma` | Follows ecosystem conventions |
| **Graceful Fallbacks** | Returns empty strings instead of errors when config not found | Non-blocking behavior |
| **Read-Only Caching** | Only writes to `.claude/tsc-cache/` directory | No modification of project files |
| **Session Isolation** | Cache organized by `session_id` | Parallel sessions don't conflict |

**Contrast with Optional Hooks:**
- Optional hooks require hardcoded service names [.claude/hooks/README.md:129-134]()
- Optional hooks can block execution if misconfigured [.claude/hooks/README.md:119]()
- Optional hooks assume specific monorepo structures

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:44-85](), [.claude/hooks/README.md:19-138]()

---

## File Change Filtering

The `post-tool-use-tracker` implements selective file tracking to reduce noise:

### Skip Conditions

**Condition 1: Non-Edit Tools**
```bash
if [[ ! "$tool_name" =~ ^(Edit|MultiEdit|Write)$ ]]; then
    exit 0
fi
```
Only processes file modification tools, ignoring `Read`, `ListDir`, `Bash`, etc.

**Condition 2: Markdown Files**
```bash
if [[ "$file_path" =~ \.(md|markdown)$ ]]; then
    exit 0
fi
```
Skips documentation files that don't affect builds.

**Condition 3: Unknown Repos**
```bash
if [[ "$repo" == "unknown" ]] || [[ -z "$repo" ]]; then
    exit 0
fi
```
Ignores files outside recognized directory structures.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:18-149]()

---

## Shell Wrapper Pattern

The `skill-activation-prompt.sh` uses a minimal shell wrapper to delegate to TypeScript:

### Wrapper Implementation

```bash
#!/bin/bash
set -e

cd "$CLAUDE_PROJECT_DIR/.claude/hooks"
cat | npx tsx skill-activation-prompt.ts
```

**Design Rationale:**
- Shell script satisfies Claude Code's hook execution requirements
- TypeScript provides type-safe prompt analysis and JSON parsing
- `npx tsx` enables TypeScript execution without build step
- `cat | npx tsx` pipes stdin (prompt data) to TypeScript process
- `cd "$CLAUDE_PROJECT_DIR/.claude/hooks"` ensures correct working directory for `npm install` dependencies

This pattern allows complex logic in TypeScript while maintaining simple shell integration.

**Sources:** [.claude/hooks/skill-activation-prompt.sh:1-6]()

---

# Page: skill-activation-prompt

# skill-activation-prompt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/skill-activation-prompt.sh](.claude/hooks/skill-activation-prompt.sh)

</details>



## Purpose and Scope

The `skill-activation-prompt` hook is one of two essential hooks in the auto-activation system. It responds to the `UserPromptSubmit` event and analyzes user prompts to automatically suggest relevant skills based on keyword patterns and file context. This hook is the primary mechanism that enables prompt-based skill activation (see [#2.1]() for the complete auto-activation pipeline).

This document covers the implementation architecture, prompt analysis logic, and integration steps. For file-based activation, see [#3.1.2](). For skill configuration patterns, see [#8]().

**Sources:** [.claude/hooks/README.md:1-163]()

---

## Architecture Overview

The hook consists of two files working in tandem:

| Component | File | Role | Language |
|-----------|------|------|----------|
| Shell Wrapper | `skill-activation-prompt.sh` | Hook entry point, environment setup, stdout piping | Bash |
| Analysis Engine | `skill-activation-prompt.ts` | Prompt parsing, pattern matching, skill suggestion injection | TypeScript |

The shell wrapper invokes the TypeScript logic using `npx tsx`, enabling the hook to use TypeScript's type system and npm packages for prompt analysis.

**Sources:** [.claude/hooks/README.md:20-66](), [.claude/hooks/skill-activation-prompt.sh:1-5]()

---

## Event Flow

### Diagram: UserPromptSubmit Hook Execution Pipeline

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant HookSystem as "Hook System"
    participant ShellWrapper as "skill-activation-prompt.sh"
    participant TSLogic as "skill-activation-prompt.ts"
    participant SkillRules as "skill-rules.json"
    participant SkillsDir as ".claude/skills/*"
    
    User->>ClaudeCode: "Submit prompt"
    ClaudeCode->>HookSystem: "Trigger UserPromptSubmit event"
    HookSystem->>ShellWrapper: "Execute hook"
    ShellWrapper->>ShellWrapper: "cd $CLAUDE_PROJECT_DIR/.claude/hooks"
    ShellWrapper->>TSLogic: "cat | npx tsx skill-activation-prompt.ts"
    
    TSLogic->>TSLogic: "Read stdin (user prompt + context)"
    TSLogic->>SkillRules: "Load skill-rules.json"
    
    TSLogic->>TSLogic: "Parse prompt keywords"
    TSLogic->>TSLogic: "Extract file paths from context"
    
    TSLogic->>SkillRules: "Match against promptPatterns"
    TSLogic->>SkillRules: "Match against pathPatterns"
    
    alt "Matches found"
        TSLogic->>SkillsDir: "Check skill exists"
        TSLogic->>TSLogic: "Format suggestion message"
        TSLogic->>ShellWrapper: "Output suggestion to stdout"
        ShellWrapper->>HookSystem: "Return modified prompt"
        HookSystem->>ClaudeCode: "Inject suggestion into context"
        ClaudeCode->>User: "Display: 'I can help with [skill-name]'"
    else "No matches"
        TSLogic->>ShellWrapper: "Output empty string"
        ShellWrapper->>HookSystem: "Return unchanged"
        HookSystem->>ClaudeCode: "No modification"
    end
```

**Sources:** [.claude/hooks/README.md:23-33](), [.claude/hooks/skill-activation-prompt.sh:1-5]()

---

## Implementation Components

### Shell Wrapper

The shell script [.claude/hooks/skill-activation-prompt.sh:1-5]() performs three operations:

1. **Environment Setup:** Changes directory to `.claude/hooks/` to ensure npm dependencies are accessible
2. **Stdin Piping:** Pipes the event payload (user prompt + context) via `cat`
3. **TypeScript Invocation:** Executes `skill-activation-prompt.ts` using `npx tsx` for on-the-fly TypeScript execution

```bash
#!/bin/bash
set -e

cd "$CLAUDE_PROJECT_DIR/.claude/hooks"
cat | npx tsx skill-activation-prompt.ts
```

The `set -e` flag ensures the hook exits on any error, preventing malformed suggestions from reaching Claude.

**Sources:** [.claude/hooks/skill-activation-prompt.sh:1-5]()

### TypeScript Analysis Engine

The TypeScript file `skill-activation-prompt.ts` (not shown in provided files, but referenced) implements the analysis logic:

1. **Stdin Parsing:** Reads the JSON payload from stdin containing:
   - User's submitted prompt
   - Currently open files
   - Recent file edits
   - Session context

2. **skill-rules.json Loading:** Parses the skill configuration file to retrieve:
   - `promptPatterns`: Keyword/phrase patterns for prompt matching
   - `pathPatterns`: File glob patterns for context matching
   - `priority`: Skill activation priority when multiple matches occur

3. **Pattern Matching:** Applies matching algorithms:
   - Keyword detection in user prompt (case-insensitive)
   - Regex pattern matching against prompt text
   - File path matching against active file context

4. **Suggestion Formatting:** Constructs suggestion message for Claude's context

**Sources:** [.claude/hooks/README.md:25-29]()

### skill-rules.json Integration

The hook reads [.claude/skill-rules.json]() (see [#8]()) to determine which skills to suggest. The structure expected:

```json
{
  "skills": [
    {
      "name": "backend-dev-guidelines",
      "promptPatterns": [
        "api endpoint",
        "controller",
        "service layer",
        "database query"
      ],
      "pathPatterns": [
        "backend/**/*.ts",
        "api/**/*.ts",
        "server/**/*.ts"
      ]
    }
  ]
}
```

The hook matches both prompt content and file context, enabling dual-trigger activation (see [#2.1]()).

**Sources:** [.claude/hooks/README.md:26](), [.claude/hooks/CONFIG.md:1-449]()

---

## Prompt Analysis Mechanism

### Diagram: Pattern Matching Logic Flow

```mermaid
graph TB
    Input["Input: User Prompt + File Context"]
    
    subgraph "Prompt Analysis"
        ExtractKeywords["Extract keywords from prompt"]
        NormalizeText["Normalize text (lowercase, trim)"]
        TokenizePrompt["Tokenize into phrases"]
    end
    
    subgraph "File Context Analysis"
        ExtractFiles["Extract open file paths"]
        ExtractEdits["Extract recently edited files"]
        CombineContext["Combine into active file list"]
    end
    
    subgraph "skill-rules.json Processing"
        LoadRules["Load skill-rules.json"]
        IterateSkills["Iterate through skills array"]
    end
    
    subgraph "Pattern Matching"
        PromptMatch["Match promptPatterns against keywords"]
        PathMatch["Match pathPatterns against files"]
        CombineScores["Combine match scores"]
        SortByPriority["Sort by priority field"]
    end
    
    subgraph "Output Generation"
        CheckSkillExists["Verify .claude/skills/[name]/ exists"]
        FormatSuggestion["Format suggestion message"]
        OutputStdout["Write to stdout"]
    end
    
    Input --> ExtractKeywords
    Input --> ExtractFiles
    
    ExtractKeywords --> NormalizeText
    NormalizeText --> TokenizePrompt
    
    ExtractFiles --> ExtractEdits
    ExtractEdits --> CombineContext
    
    LoadRules --> IterateSkills
    
    TokenizePrompt --> PromptMatch
    CombineContext --> PathMatch
    IterateSkills --> PromptMatch
    IterateSkills --> PathMatch
    
    PromptMatch --> CombineScores
    PathMatch --> CombineScores
    CombineScores --> SortByPriority
    
    SortByPriority --> CheckSkillExists
    CheckSkillExists --> FormatSuggestion
    FormatSuggestion --> OutputStdout
```

**Sources:** [.claude/hooks/README.md:25-29]()

---

## Skill Suggestion Injection

The hook modifies Claude's prompt context by outputting a formatted suggestion to stdout. The Hook System intercepts this output and injects it before Claude processes the user's prompt.

**Injection Format (inferred):**
```
[SKILL SUGGESTION] Based on your prompt, I can help with the following skill:
- backend-dev-guidelines: Provides Express + Prisma patterns for API development

Would you like me to activate this skill?
```

This approach enables Claude to:
1. **Present the suggestion** as part of its response
2. **Wait for user confirmation** before loading the skill
3. **Maintain context** about which skills are available

The progressive disclosure pattern (see [#2.2]()) is preserved because the skill's main file is only loaded after user confirmation.

**Sources:** [.claude/hooks/README.md:29]()

---

## Integration Steps

### Prerequisites

| Requirement | Details |
|-------------|---------|
| Node.js | Required for `npx tsx` |
| npm packages | Installed in `.claude/hooks/` directory |
| File permissions | Execute permission on `.sh` file |

### Installation Process

**Step 1: Copy Hook Files**

```bash
cp skill-activation-prompt.sh your-project/.claude/hooks/
cp skill-activation-prompt.ts your-project/.claude/hooks/
```

**Step 2: Set Execute Permission**

```bash
chmod +x your-project/.claude/hooks/skill-activation-prompt.sh
```

**Step 3: Install Dependencies**

```bash
cd your-project/.claude/hooks
npm install
```

**Step 4: Register in settings.json**

Add to [.claude/settings.json]():

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ]
  }
}
```

**Step 5: Create skill-rules.json**

Create [.claude/skill-rules.json]() with at least one skill configuration (see [#8]()).

**Sources:** [.claude/hooks/README.md:34-65](), [.claude/hooks/CONFIG.md:8-55]()

---

## Activation Examples

The following table demonstrates how different prompts trigger skill suggestions:

| User Prompt | Matched Pattern | File Context | Suggested Skill | Activation Type |
|-------------|-----------------|--------------|-----------------|-----------------|
| "How should I structure my API endpoint?" | `"api endpoint"` | None | `backend-dev-guidelines` | Prompt-based |
| "Add error handling to this controller" | `"error handling"` | `api/users/controller.ts` | `backend-dev-guidelines` | Combined |
| [Opens `frontend/components/Form.tsx`] | None | `frontend/**/*.tsx` | `frontend-dev-guidelines` | Context-based |
| "Fix TypeScript errors in my service" | `"TypeScript errors"` | `backend/services/**` | `auto-error-resolver` (agent) | Prompt-based |
| "How do I test this authenticated route?" | `"test"`, `"authenticated"` | `api/auth/routes.ts` | `route-tester` | Combined |

**Note:** Context-based activation requires [#3.1.2]() (`post-tool-use-tracker`) to populate file context.

**Sources:** [.claude/hooks/README.md:25-29]()

---

## Customization

Unlike optional hooks (see [#3.2]()), `skill-activation-prompt` requires **zero customization**. It reads [.claude/skill-rules.json]() automatically, making it project-agnostic.

**Customization Points (via skill-rules.json):**
- Add/remove skills
- Modify `promptPatterns` for keyword matching
- Adjust `pathPatterns` for file-based triggers
- Set `priority` for multi-skill scenarios

The hook implementation itself should not be modified. All customization happens through configuration files.

**Sources:** [.claude/hooks/README.md:65](), [.claude/hooks/CONFIG.md:70-164]()

---

## Relationship to Other Components

### Diagram: skill-activation-prompt Integration Points

```mermaid
graph TB
    subgraph "Hook Execution Context"
        UserPromptSubmit["UserPromptSubmit Event"]
        ActivationHook["skill-activation-prompt.sh/.ts"]
    end
    
    subgraph "Configuration Files"
        SettingsJSON[".claude/settings.json"]
        SkillRulesJSON[".claude/skill-rules.json"]
    end
    
    subgraph "Skills Directory"
        SkillsDir[".claude/skills/"]
        BackendSkill["backend-dev-guidelines/"]
        FrontendSkill["frontend-dev-guidelines/"]
        OtherSkills["...other skills/"]
    end
    
    subgraph "Session Context"
        PostToolTracker["post-tool-use-tracker"]
        FileCache[".claude/tsc-cache/[session]/"]
    end
    
    subgraph "Claude Code Response"
        SkillSuggestion["Skill suggestion in Claude's response"]
        UserConfirmation["User confirms → Load SKILL.md"]
    end
    
    UserPromptSubmit --> ActivationHook
    SettingsJSON --> ActivationHook
    ActivationHook --> SkillRulesJSON
    SkillRulesJSON --> SkillsDir
    
    PostToolTracker --> FileCache
    FileCache -.->|"Provides file context"| ActivationHook
    
    ActivationHook --> SkillSuggestion
    SkillSuggestion --> UserConfirmation
    UserConfirmation --> BackendSkill
    UserConfirmation --> FrontendSkill
    UserConfirmation --> OtherSkills
```

**Key Relationships:**

1. **Depends on:** [.claude/skill-rules.json]() for pattern configuration
2. **Registered in:** [.claude/settings.json]() under `UserPromptSubmit` event
3. **Suggests:** Skills in [.claude/skills/]() directory (see [#4]())
4. **Enhanced by:** [#3.1.2]() (`post-tool-use-tracker`) for file context
5. **Part of:** [#2.1]() (Auto-Activation Pipeline)

**Sources:** [.claude/hooks/README.md:1-163](), [.claude/hooks/CONFIG.md:1-449]()

---

## Verification

After integration, verify the hook is working:

**Test 1: Check Executable Status**
```bash
ls -la .claude/hooks/skill-activation-prompt.sh | grep rwx
```

**Test 2: Verify Dependencies**
```bash
cd .claude/hooks && npm list tsx
```

**Test 3: Trigger Prompt-Based Activation**
1. Submit a prompt containing a keyword from `skill-rules.json`
2. Observe Claude suggesting the relevant skill
3. Confirm skill loads when accepted

**Test 4: Check Hook Output (Debug)**
```bash
echo '{"prompt": "How do I structure my API?"}' | .claude/hooks/skill-activation-prompt.sh
```

**Sources:** [.claude/hooks/README.md:157-162](), [.claude/hooks/CONFIG.md:326-379]()

---

# Page: post-tool-use-tracker

# post-tool-use-tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/post-tool-use-tracker.sh](.claude/hooks/post-tool-use-tracker.sh)

</details>



## Purpose and Scope

The `post-tool-use-tracker` hook is one of two essential hooks that enable auto-activation and context management in the Claude Code Infrastructure system. This hook executes after Edit, MultiEdit, or Write tool operations complete, tracking which files were modified and maintaining a session-scoped cache of project structure information.

The hook's primary responsibilities are:
- Detecting which repository/service a modified file belongs to
- Determining appropriate build and TypeScript validation commands
- Creating persistent cache files that downstream hooks consume
- Maintaining a log of edited files and affected repositories per session

This hook works universally across project structures with no customization required. For information about the companion prompt-based activation hook, see [skill-activation-prompt](#3.1.1). For details on how this hook's cache is consumed by validation hooks, see [tsc-check](#3.2.1) and [trigger-build-resolver](#3.2.2).

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/README.md:69-110]()

---

## Hook Trigger and Execution Flow

### Event Registration

The hook is registered in `.claude/settings.json` to respond to `PostToolUse` events with a matcher for specific tool types:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

### Execution Pipeline

```mermaid
graph TB
    ToolComplete["PostToolUse Event Triggered"]
    ReadStdin["Read JSON from stdin<br/>(tool_info)"]
    ExtractData["Extract tool_name, file_path, session_id"]
    ToolCheck{"tool_name matches<br/>Edit|MultiEdit|Write?"}
    PathCheck{"file_path exists?"}
    MarkdownCheck{"file_path ends in<br/>.md or .markdown?"}
    
    DetectRepo["detect_repo(file_path)"]
    RepoCheck{"repo == 'unknown'<br/>or empty?"}
    
    LogFile["Append to edited-files.log:<br/>timestamp:file_path:repo"]
    UpdateRepos["Update affected-repos.txt:<br/>Add repo if not present"]
    
    GetBuild["get_build_command(repo)"]
    GetTsc["get_tsc_command(repo)"]
    
    StoreCommands["Append to commands.txt.tmp:<br/>repo:build:command<br/>repo:tsc:command"]
    Deduplicate["sort -u commands.txt.tmp<br/> > commands.txt"]
    
    ExitSkip["exit 0 (skip)"]
    ExitClean["exit 0 (success)"]
    
    ToolComplete --> ReadStdin
    ReadStdin --> ExtractData
    ExtractData --> ToolCheck
    ToolCheck -->|No| ExitSkip
    ToolCheck -->|Yes| PathCheck
    PathCheck -->|No| ExitSkip
    PathCheck -->|Yes| MarkdownCheck
    MarkdownCheck -->|Yes| ExitSkip
    MarkdownCheck -->|No| DetectRepo
    DetectRepo --> RepoCheck
    RepoCheck -->|Yes| ExitSkip
    RepoCheck -->|No| LogFile
    LogFile --> UpdateRepos
    UpdateRepos --> GetBuild
    GetBuild --> GetTsc
    GetTsc --> StoreCommands
    StoreCommands --> Deduplicate
    Deduplicate --> ExitClean
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:8-26](), [.claude/hooks/post-tool-use-tracker.sh:143-176]()

### Skip Conditions

The hook exits early (status 0) under these conditions:

| Condition | Check Location | Reason |
|-----------|---------------|--------|
| Tool name not Edit/MultiEdit/Write | Line 19 | Only track file modifications |
| No file path in tool input | Line 19 | Cannot process without path |
| File is markdown (`.md`, `.markdown`) | Line 24-26 | Documentation changes don't affect builds |
| Detected repo is "unknown" or empty | Line 147-149 | Cannot cache without repo context |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:18-26](), [.claude/hooks/post-tool-use-tracker.sh:146-149]()

---

## Cache Directory Structure

### Session-Scoped Cache Location

The hook creates a session-specific cache at:

```
$CLAUDE_PROJECT_DIR/.claude/tsc-cache/${session_id:-default}/
```

If no session ID is provided, it defaults to "default". This structure allows multiple concurrent Claude Code sessions to maintain separate caches.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:29-30]()

### Cache File Contents

```mermaid
graph LR
    CacheDir[".claude/tsc-cache/session-xyz/"]
    
    EditedLog["edited-files.log"]
    ReposFile["affected-repos.txt"]
    CommandsFile["commands.txt"]
    TmpFile["commands.txt.tmp"]
    
    CacheDir --> EditedLog
    CacheDir --> ReposFile
    CacheDir --> CommandsFile
    CacheDir --> TmpFile
    
    EditedLog --> LogFormat["Format:<br/>timestamp:file_path:repo<br/>Example:<br/>1704067200:backend/api/users.ts:backend"]
    
    ReposFile --> RepoFormat["Format:<br/>One repo per line<br/>Example:<br/>backend<br/>frontend<br/>packages/shared"]
    
    CommandsFile --> CmdFormat["Format:<br/>repo:type:command<br/>Example:<br/>backend:build:cd backend && npm run build<br/>backend:tsc:cd backend && npx tsc --noEmit"]
    
    TmpFile --> TmpNote["Temporary file<br/>Sorted and deduped<br/>into commands.txt"]
```

| File | Purpose | Format | Consuming Hooks |
|------|---------|--------|-----------------|
| `edited-files.log` | Historical record of all file edits | `timestamp:file_path:repo` | Debugging, analytics |
| `affected-repos.txt` | List of unique repos touched this session | One repo per line | [tsc-check](#3.2.1), [trigger-build-resolver](#3.2.2) |
| `commands.txt` | Deduplicated build and tsc commands | `repo:type:command` | [tsc-check](#3.2.1), [trigger-build-resolver](#3.2.2) |
| `commands.txt.tmp` | Temporary staging file | Same as commands.txt | Internal use only |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:152-175](), [.claude/hooks/CONFIG.md:306-324]()

---

## Repository Detection Logic

### `detect_repo` Function

The `detect_repo()` function at [.claude/hooks/post-tool-use-tracker.sh:32-85]() implements pattern matching to identify which part of a monorepo or multi-service project a file belongs to.

```mermaid
graph TD
    Input["file_path:<br/>$CLAUDE_PROJECT_DIR/backend/api/users.ts"]
    StripRoot["Strip project root:<br/>backend/api/users.ts"]
    ExtractFirst["Extract first directory:<br/>backend"]
    
    CaseMatch{"Match against<br/>known patterns"}
    
    Frontend["Match: frontend|client|web|app|ui<br/>Return: 'frontend'"]
    Backend["Match: backend|server|api|src|services<br/>Return: 'backend'"]
    Database["Match: database|prisma|migrations<br/>Return: 'database'"]
    Packages["Match: packages<br/>Extract second component"]
    Examples["Match: examples<br/>Extract second component"]
    RootFile["No slash in path<br/>Return: 'root'"]
    Unknown["Return: 'unknown'"]
    
    Input --> StripRoot
    StripRoot --> ExtractFirst
    ExtractFirst --> CaseMatch
    
    CaseMatch --> Frontend
    CaseMatch --> Backend
    CaseMatch --> Database
    CaseMatch --> Packages
    CaseMatch --> Examples
    CaseMatch --> RootFile
    CaseMatch --> Unknown
    
    Packages --> PackageReturn["Return: 'packages/package-name'"]
    Examples --> ExampleReturn["Return: 'examples/example-name'"]
```

### Pattern Matching Table

| Pattern | Detected Repo | Example Input | Example Output |
|---------|--------------|---------------|----------------|
| `frontend/`, `client/`, `web/`, `app/`, `ui/` | First directory | `frontend/src/App.tsx` | `frontend` |
| `backend/`, `server/`, `api/`, `src/`, `services/` | First directory | `backend/api/users.ts` | `backend` |
| `database/`, `prisma/`, `migrations/` | First directory | `database/schema.prisma` | `database` |
| `packages/*` | Monorepo package | `packages/shared/utils.ts` | `packages/shared` |
| `examples/*` | Example directory | `examples/basic/index.ts` | `examples/basic` |
| No slash (root files) | Root | `index.ts` | `root` |
| Unmatched | Unknown | `random/file.ts` | `unknown` |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:32-85](), [.claude/hooks/CONFIG.md:73-96]()

### Monorepo Support

For monorepo structures, the function extracts the second path component:

```bash
# Example: packages/auth/src/index.ts
# repo = "packages" (first component)
# package = "auth" (second component)
# Result: "packages/auth"
```

This granular detection allows different packages in a monorepo to have independent build and TypeScript configurations.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:58-75]()

---

## Build Command Detection

### `get_build_command` Function

The `get_build_command()` function at [.claude/hooks/post-tool-use-tracker.sh:87-120]() determines the appropriate build command for each detected repository.

```mermaid
graph TD
    Input["repo = 'backend'"]
    CheckPkgJson{"package.json exists<br/>in repo path?"}
    CheckBuildScript{"Has 'build' script<br/>in package.json?"}
    
    DetectPM["Detect package manager"]
    
    PnpmCheck{"pnpm-lock.yaml<br/>exists?"}
    NpmCheck{"package-lock.json<br/>exists?"}
    YarnCheck{"yarn.lock<br/>exists?"}
    
    PnpmCmd["Return: cd repo && pnpm build"]
    NpmCmd["Return: cd repo && npm run build"]
    YarnCmd["Return: cd repo && yarn build"]
    DefaultNpm["Return: cd repo && npm run build"]
    
    PrismaCheck{"Is database/prisma repo?"}
    SchemaCheck{"schema.prisma<br/>exists?"}
    PrismaCmd["Return: cd repo && npx prisma generate"]
    
    NoCmd["Return: empty string"]
    
    Input --> CheckPkgJson
    CheckPkgJson -->|No| PrismaCheck
    CheckPkgJson -->|Yes| CheckBuildScript
    CheckBuildScript -->|No| PrismaCheck
    CheckBuildScript -->|Yes| DetectPM
    
    DetectPM --> PnpmCheck
    PnpmCheck -->|Yes| PnpmCmd
    PnpmCheck -->|No| NpmCheck
    NpmCheck -->|Yes| NpmCmd
    NpmCheck -->|No| YarnCheck
    YarnCheck -->|Yes| YarnCmd
    YarnCheck -->|No| DefaultNpm
    
    PrismaCheck -->|Yes| SchemaCheck
    PrismaCheck -->|No| NoCmd
    SchemaCheck -->|Yes| PrismaCmd
    SchemaCheck -->|No| NoCmd
```

### Package Manager Priority

The function detects package managers in this priority order:

1. **pnpm** - If `pnpm-lock.yaml` exists
2. **npm** - If `package-lock.json` exists  
3. **yarn** - If `yarn.lock` exists
4. **npm (default)** - If no lock files found

This allows the hook to work correctly in projects using any Node.js package manager.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:94-106]()

### Special Case: Prisma

For database repositories, the function checks for Prisma schema files and returns `npx prisma generate` instead of a build command:

```bash
# Checks these locations:
# - $repo_path/schema.prisma
# - $repo_path/prisma/schema.prisma
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:111-116]()

---

## TypeScript Command Detection

### `get_tsc_command` Function

The `get_tsc_command()` function at [.claude/hooks/post-tool-use-tracker.sh:122-141]() determines the appropriate TypeScript validation command.

```mermaid
graph TD
    Input["repo = 'frontend'"]
    CheckTsConfig{"tsconfig.json exists<br/>in repo path?"}
    
    CheckVite{"tsconfig.app.json<br/>exists?<br/>(Vite/React pattern)"}
    
    ViteCmd["Return:<br/>cd repo && npx tsc<br/>--project tsconfig.app.json<br/>--noEmit"]
    
    StandardCmd["Return:<br/>cd repo && npx tsc<br/>--noEmit"]
    
    NoCmd["Return: empty string"]
    
    Input --> CheckTsConfig
    CheckTsConfig -->|No| NoCmd
    CheckTsConfig -->|Yes| CheckVite
    CheckVite -->|Yes| ViteCmd
    CheckVite -->|No| StandardCmd
```

### TypeScript Configuration Detection

| Config File | Command Returned | Use Case |
|-------------|------------------|----------|
| `tsconfig.json` only | `npx tsc --noEmit` | Standard TypeScript projects |
| `tsconfig.json` + `tsconfig.app.json` | `npx tsc --project tsconfig.app.json --noEmit` | Vite/React projects with split configs |
| No config | Empty string | Non-TypeScript repositories |

The `--noEmit` flag is always included to prevent generating output files during validation, as this is only for type checking.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:122-141](), [.claude/hooks/CONFIG.md:117-132]()

---

## Integration with Downstream Hooks

### Cache Consumer Architecture

```mermaid
graph LR
    PTU["post-tool-use-tracker.sh"]
    Cache[".claude/tsc-cache/session-id/"]
    
    EditedLog["edited-files.log"]
    ReposFile["affected-repos.txt"]
    CommandsFile["commands.txt"]
    
    TscCheck["tsc-check.sh<br/>(Stop hook)"]
    BuildResolver["trigger-build-resolver.sh<br/>(Stop hook)"]
    
    PTU -->|Writes| Cache
    Cache --> EditedLog
    Cache --> ReposFile
    Cache --> CommandsFile
    
    ReposFile -->|Reads| TscCheck
    CommandsFile -->|Reads| TscCheck
    
    ReposFile -->|Reads| BuildResolver
    CommandsFile -->|Reads| BuildResolver
```

### How `tsc-check` Consumes Cache

The [tsc-check](#3.2.1) hook reads:
- `affected-repos.txt` - To determine which repositories to validate
- `commands.txt` - To find the `tsc` command for each repository

Example workflow:
1. User edits `backend/api/users.ts` and `frontend/src/App.tsx`
2. `post-tool-use-tracker` writes to cache:
   - `affected-repos.txt`: `backend\nfrontend`
   - `commands.txt`: `backend:tsc:cd backend && npx tsc --noEmit\nfrontend:tsc:cd frontend && npx tsc --noEmit`
3. User clicks Stop
4. `tsc-check` reads cache and runs both `tsc` commands
5. If errors found, blocks Stop event

**Sources:** [.claude/hooks/README.md:115-138]()

### How `trigger-build-resolver` Consumes Cache

The [trigger-build-resolver](#3.2.2) hook reads the same cache files to:
- Identify which services have changes (`affected-repos.txt`)
- Determine if those services have build errors (runs commands from `commands.txt`)
- Invoke the `auto-error-resolver` agent if needed

This creates a complete validation pipeline: file tracking → type checking → build validation → automated fixes.

**Sources:** [.claude/hooks/README.md:141-148]()

---

## Configuration and Customization

### Zero Configuration Default

Unlike optional hooks, `post-tool-use-tracker` requires **no customization** for most projects. It automatically:
- Detects common directory patterns (frontend, backend, packages, etc.)
- Identifies package managers (pnpm, npm, yarn)
- Finds TypeScript configurations (tsconfig.json, tsconfig.app.json)
- Handles Prisma schemas

**Sources:** [.claude/hooks/README.md:109](), [.claude/hooks/CONFIG.md:70-79]()

### Adding Custom Directory Patterns

For projects with non-standard directory names, edit the `detect_repo()` function:

```bash
# File: .claude/hooks/post-tool-use-tracker.sh
# Location: Lines 44-85

case "$repo" in
    # Add custom patterns here
    my-service|admin|dashboard)
        echo "$repo"
        ;;
    # Existing patterns follow...
    frontend|client|web|app|ui)
        echo "$repo"
        ;;
esac
```

**Sources:** [.claude/hooks/CONFIG.md:81-96]()

### Customizing Build Commands

For services with non-standard build processes:

```bash
# File: .claude/hooks/post-tool-use-tracker.sh
# Location: Lines 88-120

get_build_command() {
    local repo="$1"
    
    # Add custom build logic before standard detection
    if [[ "$repo" == "my-service" ]]; then
        echo "cd $repo_path && make build"
        return
    fi
    
    # Standard detection follows...
}
```

**Sources:** [.claude/hooks/CONFIG.md:98-115]()

### Customizing TypeScript Validation

For projects with custom tsconfig files:

```bash
# File: .claude/hooks/post-tool-use-tracker.sh  
# Location: Lines 123-141

get_tsc_command() {
    local repo="$1"
    
    # Add custom TypeScript config handling
    if [[ "$repo" == "my-service" ]]; then
        echo "cd $repo_path && npx tsc --project tsconfig.build.json --noEmit"
        return
    fi
    
    # Standard detection follows...
}
```

**Sources:** [.claude/hooks/CONFIG.md:117-132]()

### Docker/Container Projects

For build commands that must run inside containers:

```bash
# In get_build_command()
if [[ "$repo" == "api" ]]; then
    echo "docker-compose exec api npm run build"
    return
fi
```

**Sources:** [.claude/hooks/CONFIG.md:424-435]()

---

## Debugging and Troubleshooting

### Verifying Hook Execution

Check that the hook is executable and registered:

```bash
# Verify executable permission
ls -la .claude/hooks/post-tool-use-tracker.sh | grep rwx

# Verify registration in settings.json
cat .claude/settings.json | jq '.hooks.PostToolUse'
```

**Sources:** [.claude/hooks/README.md:158-162]()

### Inspecting Cache Contents

```bash
# View most recent session (if you know session ID)
cat .claude/tsc-cache/your-session-id/edited-files.log
cat .claude/tsc-cache/your-session-id/affected-repos.txt
cat .claude/tsc-cache/your-session-id/commands.txt

# Find most recent session automatically
ls -lt .claude/tsc-cache/ | head -n 5
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Hook not executing | Missing executable permission | Run `chmod +x .claude/hooks/post-tool-use-tracker.sh` |
| Empty `affected-repos.txt` | All repos detected as "unknown" | Add custom patterns to `detect_repo()` |
| Missing tsc commands | No `tsconfig.json` found | Verify TypeScript is configured in repo |
| Cache not found by downstream hooks | Wrong session ID | Check `$CLAUDE_PROJECT_DIR` environment variable |

**Sources:** [.claude/hooks/CONFIG.md:327-347]()

### Enabling Debug Output

Add debug mode at the top of the script:

```bash
#!/bin/bash
set -x  # Enable trace mode
set -e

# ... rest of script
```

This will output each command as it executes, visible in Claude Code's logs.

**Sources:** [.claude/hooks/CONFIG.md:366-379]()

---

## Cache Lifecycle Management

### Automatic Cache Creation

The cache directory is created on-demand:

```bash
# From post-tool-use-tracker.sh:29-30
cache_dir="$CLAUDE_PROJECT_DIR/.claude/tsc-cache/${session_id:-default}"
mkdir -p "$cache_dir"
```

No manual setup is required. The first file edit in a session creates the cache.

### Session Isolation

Each Claude Code session maintains a separate cache, preventing conflicts when multiple sessions run concurrently. The session ID is provided by Claude Code in the tool information JSON.

### Manual Cache Cleanup

```bash
# Remove all cached data
rm -rf $CLAUDE_PROJECT_DIR/.claude/tsc-cache/*

# Remove specific session
rm -rf $CLAUDE_PROJECT_DIR/.claude/tsc-cache/abc123-session-id
```

The cache is intentionally persistent across context resets, allowing validation hooks to maintain state even when Claude's conversation memory is cleared.

**Sources:** [.claude/hooks/CONFIG.md:306-324]()

---

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/README.md:69-110](), [.claude/hooks/CONFIG.md:1-449]()

---

# Page: Optional Hooks

# Optional Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/trigger-build-resolver.sh](.claude/hooks/trigger-build-resolver.sh)
- [.claude/hooks/tsc-check.sh](.claude/hooks/tsc-check.sh)

</details>



## Purpose and Scope

This document covers the four optional Stop hooks that provide TypeScript validation, build orchestration, and error handling reminders. Unlike the essential hooks that work universally out-of-box (see [Essential Hooks](#3.1)), these hooks require heavy project-specific customization and are designed for multi-service monorepo structures. They respond to the Stop event and can block Claude Code execution if errors are detected.

For details on individual optional hooks, see [tsc-check](#3.2.1) and [trigger-build-resolver](#3.2.2).

---

## Optional Hooks Overview

The optional hooks differ fundamentally from essential hooks in their design philosophy and integration requirements:

| Characteristic | Essential Hooks | Optional Hooks |
|---|---|---|
| **Event Type** | `UserPromptSubmit`, `PostToolUse` | `Stop` |
| **Customization** | None required | Heavy project-specific customization |
| **Target Architecture** | Universal (any project) | Multi-service monorepos |
| **Blocking Behavior** | Never blocks execution | Can block Stop event if errors found |
| **Service Detection** | Auto-detects patterns | Hardcoded service names |
| **Integration Priority** | Phase 1 (essential) | Phase 4 (advanced) |
| **Dependencies** | Independent | Depends on `post-tool-use-tracker` cache |

**Sources:** [.claude/hooks/README.md:113-148]()

---

## Stop Event Architecture

Optional hooks execute when the user clicks the Stop button in Claude Code. This event type enables validation gates that prevent proceeding with errors.

### Stop Event Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant StopEvent as "Stop Event"
    participant TscCheck as "tsc-check.sh"
    participant BuildResolver as "trigger-build-resolver.sh"
    participant ErrorReminder as "error-handling-reminder.sh"
    participant StopBuild as "stop-build-check-enhanced.sh"
    participant AutoErrorAgent as "auto-error-resolver agent"
    
    User->>ClaudeCode: Clicks Stop button
    ClaudeCode->>StopEvent: Trigger Stop event
    
    rect rgb(245, 245, 245)
        Note over StopEvent,StopBuild: Optional Hooks Execute in Order
        
        StopEvent->>TscCheck: Execute first
        TscCheck->>TscCheck: Read tsc-cache from session
        TscCheck->>TscCheck: Run npx tsc --noEmit per service
        
        alt TypeScript Errors Found
            TscCheck->>TscCheck: Save errors to cache
            TscCheck->>ClaudeCode: Exit code 1 (BLOCKS)
            ClaudeCode->>User: Show error output in stderr
            Note over User,ClaudeCode: Execution blocked - user must fix
        else No Errors
            TscCheck->>StopEvent: Continue (exit 0)
            
            StopEvent->>BuildResolver: Execute second
            BuildResolver->>BuildResolver: Check git status per service
            BuildResolver->>BuildResolver: Detect changed services
            
            alt Services Have Changes
                BuildResolver->>AutoErrorAgent: Invoke agent
                Note over AutoErrorAgent: Fix errors in changed services
            else No Changes
                BuildResolver->>StopEvent: Continue
            end
            
            StopEvent->>ErrorReminder: Execute third
            ErrorReminder->>ErrorReminder: Analyze modified files
            ErrorReminder->>ClaudeCode: Show error handling reminders
            
            StopEvent->>StopBuild: Execute fourth
            StopBuild->>StopBuild: Final validation
        end
    end
    
    ClaudeCode->>User: Stop complete
```

**Key behaviors:**

- `tsc-check` can **block** the Stop event by returning exit code 1, forcing errors to be fixed before proceeding
- Hooks execute in the order specified in `settings.json` ([.claude/hooks/CONFIG.md:200-214]())
- Error output displays in stderr for visibility ([.claude/hooks/tsc-check.sh:108-161]())
- The hook chain creates a validation pipeline: check → resolve → remind → validate

**Sources:** [.claude/hooks/README.md:115-148](), [.claude/hooks/tsc-check.sh:1-173](), [.claude/hooks/CONFIG.md:200-220]()

---

## The Four Optional Hooks

### Hook Inventory and Characteristics

```mermaid
graph TB
    subgraph StopEvent["Stop Event Triggered"]
        Stop["User clicks Stop button"]
    end
    
    subgraph Hook1["1. tsc-check.sh"]
        TscPurpose["Purpose: TypeScript validation"]
        TscCache["Reads: tsc-cache from session"]
        TscCmd["Runs: npx tsc --noEmit"]
        TscBlock["Can BLOCK execution"]
        TscServices["Hardcoded services: email, exports,<br/>form, frontend, projects, uploads,<br/>users, utilities, events, database"]
        TscImportance["Importance: 2.29"]
    end
    
    subgraph Hook2["2. trigger-build-resolver.sh"]
        BuildPurpose["Purpose: Build orchestration"]
        BuildGit["Reads: git status per service"]
        BuildDetect["Detects: Changed services"]
        BuildInvoke["Invokes: build-error-resolver agent"]
        BuildServices["Hardcoded services: Same 10 services"]
        BuildImportance["Importance: 2.29"]
    end
    
    subgraph Hook3["3. error-handling-reminder.sh"]
        RemindPurpose["Purpose: Pattern guidance"]
        RemindAnalyze["Analyzes: Modified file types"]
        RemindShow["Shows: Error handling reminders"]
        RemindCustom["Requires: File category detection"]
    end
    
    subgraph Hook4["4. stop-build-check-enhanced.sh"]
        BuildCheckPurpose["Purpose: Final build validation"]
        BuildCheckRun["Runs: Build commands per service"]
        BuildCheckThreshold["Threshold: Error count limits"]
        BuildCheckCache["Cleanup: Session cache on success"]
    end
    
    Stop --> TscPurpose
    TscPurpose --> BuildPurpose
    BuildPurpose --> RemindPurpose
    RemindPurpose --> BuildCheckPurpose
    
    TscCache -.->|"Depends on"| PostToolCache["post-tool-use-tracker cache"]
    BuildInvoke -.->|"May trigger"| Agent["auto-error-resolver agent"]
```

**Sources:** [.claude/hooks/README.md:113-148](), [.claude/hooks/tsc-check.sh:1-173](), [.claude/hooks/trigger-build-resolver.sh:1-78]()

---

## Hardcoded Service Detection

The critical customization requirement for optional hooks is the **hardcoded service names** that must match your project structure. This is the primary reason these hooks are not universal like essential hooks.

### Service Names in Code

**tsc-check.sh Service Detection:**

```mermaid
graph LR
    FileModified["Modified file:<br/>backend/api/users.ts"]
    GetRepo["get_repo_for_file()"]
    CaseStatement["case statement<br/>Line 25-30"]
    Services["email | exports | form |<br/>frontend | projects | uploads |<br/>users | utilities | events | database"]
    RepoMatch["Match: 'users'"]
    
    FileModified --> GetRepo
    GetRepo --> CaseStatement
    CaseStatement --> Services
    Services --> RepoMatch
```

**Code reference:** [.claude/hooks/tsc-check.sh:18-34]()

```bash
get_repo_for_file() {
    local file_path="$1"
    local relative_path="${file_path#$CLAUDE_PROJECT_DIR/}"
    
    if [[ "$relative_path" =~ ^([^/]+)/ ]]; then
        local repo="${BASH_REMATCH[1]}"
        case "$repo" in
            email|exports|form|frontend|projects|uploads|users|utilities|events|database)
                echo "$repo"
                return 0
                ;;
        esac
    fi
    echo ""
    return 1
}
```

**trigger-build-resolver.sh Service Array:**

```mermaid
graph TB
    ServicesArray["services_dirs array<br/>Line 13"]
    
    S1["email"]
    S2["exports"]
    S3["form"]
    S4["frontend"]
    S5["projects"]
    S6["uploads"]
    S7["users"]
    S8["utilities"]
    S9["events"]
    S10["database"]
    
    ServicesArray --> S1
    ServicesArray --> S2
    ServicesArray --> S3
    ServicesArray --> S4
    ServicesArray --> S5
    ServicesArray --> S6
    ServicesArray --> S7
    ServicesArray --> S8
    ServicesArray --> S9
    ServicesArray --> S10
    
    ForLoop["for service in services_dirs"]
    GitCheck["git status --porcelain<br/>per service directory"]
    
    S1 --> ForLoop
    S2 --> ForLoop
    S3 --> ForLoop
    S4 --> ForLoop
    S5 --> ForLoop
    S6 --> ForLoop
    S7 --> ForLoop
    S8 --> ForLoop
    S9 --> ForLoop
    S10 --> ForLoop
    
    ForLoop --> GitCheck
```

**Code reference:** [.claude/hooks/trigger-build-resolver.sh:12-39]()

```bash
# Define the service directories to check
services_dirs=("email" "exports" "form" "frontend" "projects" "uploads" "users" "utilities" "events" "database")
services_with_changes=()

# Check each service directory for git changes
for service in "${services_dirs[@]}"; do
    service_path="$CLAUDE_PROJECT_DIR/$service"
    # ...
    if [ -d "$service_path" ] && [ -d "$service_path/.git" ]; then
        cd "$service_path"
        git_status=$(git status --porcelain 2>/dev/null)
        # ...
    fi
done
```

**Required customization steps:**

1. Identify your project's service/package names
2. Replace the 10 hardcoded service names in both `tsc-check.sh` and `trigger-build-resolver.sh`
3. Verify each service has its own git repository (for `trigger-build-resolver.sh`)
4. Test manually before adding to `settings.json`

**Sources:** [.claude/hooks/tsc-check.sh:18-34](), [.claude/hooks/trigger-build-resolver.sh:12-39](), [.claude/hooks/README.md:119-138]()

---

## Hook Dependency Chain

Optional hooks depend on data cached by essential hooks, creating a multi-phase workflow:

### Cache Flow and Dependencies

```mermaid
graph TB
    subgraph Phase1["Phase 1: Essential Hook (PostToolUse)"]
        PostTool["post-tool-use-tracker.sh"]
        DetectRepo["detect_repo() function"]
        GetTscCmd["get_tsc_command() function"]
        CacheWrite["Write to:<br/>.claude/tsc-cache/[session_id]/"]
        
        PostTool --> DetectRepo
        PostTool --> GetTscCmd
        DetectRepo --> CacheWrite
        GetTscCmd --> CacheWrite
    end
    
    subgraph CacheFiles["Session Cache Files"]
        RepoTscCmd["[repo]-tsc-cmd.cache<br/>Contains: tsc command for repo"]
        LastErrors["last-errors.txt<br/>Contains: TypeScript error output"]
        AffectedRepos["affected-repos.txt<br/>Contains: Space-separated repo names"]
        TscCommands["tsc-commands.txt<br/>Contains: TSC command per repo"]
    end
    
    subgraph Phase2["Phase 2: Optional Hook (Stop)"]
        TscCheck["tsc-check.sh"]
        ReadCache["Read cache files"]
        RunTsc["run_tsc_check() function"]
        CheckErrors["Detect 'error TS' in output"]
        SaveErrors["Save error info to cache"]
        BlockOrContinue["exit 1 (block) or exit 0 (continue)"]
        
        TscCheck --> ReadCache
        ReadCache --> RunTsc
        RunTsc --> CheckErrors
        CheckErrors --> SaveErrors
        SaveErrors --> BlockOrContinue
    end
    
    subgraph Phase3["Phase 3: Optional Hook (Stop)"]
        BuildResolver["trigger-build-resolver.sh"]
        CheckGit["Check git status per service"]
        ReadServices["Read services_with_changes array"]
        InvokeAgent["claude --agent build-error-resolver"]
        
        BuildResolver --> CheckGit
        CheckGit --> ReadServices
        ReadServices --> InvokeAgent
    end
    
    CacheWrite --> RepoTscCmd
    CacheWrite --> LastErrors
    CacheWrite --> AffectedRepos
    CacheWrite --> TscCommands
    
    RepoTscCmd -.->|"Read by"| ReadCache
    
    SaveErrors --> LastErrors
    SaveErrors --> AffectedRepos
    SaveErrors --> TscCommands
    
    LastErrors -.->|"Used by"| InvokeAgent
    AffectedRepos -.->|"Used by"| InvokeAgent
    TscCommands -.->|"Used by"| InvokeAgent
    
    style Phase1 fill:#f0f0f0
    style Phase2 fill:#f0f0f0
    style Phase3 fill:#f0f0f0
    style CacheFiles fill:#e8e8e8
```

**Cache directory structure:**

```
$CLAUDE_PROJECT_DIR/.claude/tsc-cache/
└── [session_id]/
    ├── users-tsc-cmd.cache          # "npx tsc --project tsconfig.app.json --noEmit"
    ├── frontend-tsc-cmd.cache       # "npx tsc --noEmit"
    ├── last-errors.txt              # Full TypeScript error output
    ├── affected-repos.txt           # "users frontend"
    └── tsc-commands.txt             # "users: npx tsc...\nfrontend: npx tsc..."
```

**Automatic cleanup:** [.claude/hooks/tsc-check.sh:170-172]() removes cache directories older than 7 days.

**Sources:** [.claude/hooks/tsc-check.sh:9-12, 62-80, 133-143, 170-172](), [.claude/hooks/trigger-build-resolver.sh:1-78]()

---

## TypeScript Command Detection

The `tsc-check` hook automatically detects the appropriate TypeScript compilation command based on project configuration files:

### TSC Command Resolution Logic

```mermaid
graph TD
    Start["get_tsc_command(repo_path)"]
    CDRepo["cd to repo_path"]
    
    CheckApp{"tsconfig.app.json<br/>exists?"}
    CheckBuild{"tsconfig.build.json<br/>exists?"}
    CheckJson{"tsconfig.json<br/>exists?"}
    CheckRefs{"Has 'references'<br/>in tsconfig.json?"}
    CheckAppAgain{"tsconfig.app.json<br/>exists?"}
    CheckSrc{"tsconfig.src.json<br/>exists?"}
    
    CmdApp["npx tsc --project tsconfig.app.json --noEmit"]
    CmdBuild["npx tsc --project tsconfig.build.json --noEmit"]
    CmdBuildNoEmit["npx tsc --build --noEmit"]
    CmdSrc["npx tsc --project tsconfig.src.json --noEmit"]
    CmdDefault["npx tsc --noEmit"]
    
    Start --> CDRepo
    CDRepo --> CheckApp
    
    CheckApp -->|Yes| CmdApp
    CheckApp -->|No| CheckBuild
    
    CheckBuild -->|Yes| CmdBuild
    CheckBuild -->|No| CheckJson
    
    CheckJson -->|Yes| CheckRefs
    CheckJson -->|No| CmdDefault
    
    CheckRefs -->|Yes| CheckAppAgain
    CheckRefs -->|No| CmdDefault
    
    CheckAppAgain -->|Yes| CmdApp
    CheckAppAgain -->|No| CheckSrc
    
    CheckSrc -->|Yes| CmdSrc
    CheckSrc -->|No| CmdBuildNoEmit
```

**Code reference:** [.claude/hooks/tsc-check.sh:36-60]()

**Priority order:**
1. `tsconfig.app.json` (Vite/React projects)
2. `tsconfig.build.json` (Build-specific configs)
3. `tsconfig.json` with project references → check for `tsconfig.app.json` or `tsconfig.src.json`, fallback to `--build`
4. `tsconfig.json` without references → standard `--noEmit`
5. No config → fallback to `--noEmit`

**Sources:** [.claude/hooks/tsc-check.sh:36-60]()

---

## Decision Criteria: When to Use Optional Hooks

### Integration Decision Tree

```mermaid
graph TD
    Start["Considering Optional Hooks?"]
    
    Q1{"Multi-service<br/>monorepo?"}
    Q2{"Each service has<br/>own git repo?"}
    Q3{"TypeScript<br/>project?"}
    Q4{"Want Stop event<br/>validation?"}
    Q5{"Willing to customize<br/>service names?"}
    
    UseAll["✅ Use all 4 optional hooks:<br/>tsc-check, trigger-build-resolver,<br/>error-handling-reminder,<br/>stop-build-check-enhanced"]
    UseTscOnly["✅ Use tsc-check only<br/>⚠️ Still requires customization"]
    UseNone["❌ Skip optional hooks<br/>Use essential hooks only"]
    UseBuildCheck["✅ Use stop-build-check-enhanced<br/>Consider error-handling-reminder"]
    
    Start --> Q1
    
    Q1 -->|Yes| Q2
    Q1 -->|No| Q3
    
    Q2 -->|Yes| Q5
    Q2 -->|No| Q3
    
    Q5 -->|Yes| UseAll
    Q5 -->|No| UseNone
    
    Q3 -->|Yes| Q4
    Q3 -->|No| UseBuildCheck
    
    Q4 -->|Yes| UseTscOnly
    Q4 -->|No| UseNone
```

**Recommended configurations by project type:**

| Project Type | tsc-check | trigger-build-resolver | error-handling-reminder | stop-build-check-enhanced |
|---|---|---|---|---|
| Multi-service monorepo (10+ services, separate git repos) | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes |
| Multi-service monorepo (shared git repo) | ✅ Yes | ❌ Skip | ✅ Yes | ✅ Yes |
| Single TypeScript app | ✅ Adapt | ❌ Skip | ⚠️ Optional | ⚠️ Optional |
| Non-TypeScript project | ❌ Skip | ❌ Skip | ⚠️ Optional | ⚠️ Optional |
| Polyrepo (separate repos per service) | ❌ Skip | ❌ Skip | ❌ Skip | ❌ Skip |

**Sources:** [.claude/hooks/README.md:113-148](), [.claude/hooks/CONFIG.md:1-449]()

---

## Integration Requirements

### Prerequisites

Before integrating optional hooks:

1. **Essential hooks must be working** ([Essential Hooks](#3.1))
   - `post-tool-use-tracker.sh` creates the session cache that `tsc-check` reads
   - Verify cache directory exists: `$CLAUDE_PROJECT_DIR/.claude/tsc-cache/[session_id]/`

2. **Project structure mapping**
   - Document your service/package names
   - Verify each service is a valid directory under `$CLAUDE_PROJECT_DIR/`
   - For `trigger-build-resolver`, verify each service has `.git/` directory

3. **TypeScript configuration** (if using `tsc-check`)
   - Each service must have valid `tsconfig.json` or variant
   - Test manually: `cd service && npx tsc --noEmit`

### settings.json Configuration

**Code reference:** [.claude/hooks/CONFIG.md:36-54]()

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/trigger-build-resolver.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/error-handling-reminder.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/stop-build-check-enhanced.sh"
          }
        ]
      }
    ]
  }
}
```

**Execution order matters:** Hooks run sequentially in the order listed. The recommended order is:
1. `tsc-check` - Fast TypeScript validation, blocks if errors found
2. `trigger-build-resolver` - Orchestrates build error fixes
3. `error-handling-reminder` - Displays guidance
4. `stop-build-check-enhanced` - Final validation and cache cleanup

**Sources:** [.claude/hooks/CONFIG.md:8-55, 200-220]()

---

## Customization Examples

### Single TypeScript App Adaptation

For a single-app TypeScript project (not monorepo), adapt `tsc-check.sh`:

**Original (monorepo):** [.claude/hooks/tsc-check.sh:25-30]()
```bash
case "$repo" in
    email|exports|form|frontend|projects|uploads|users|utilities|events|database)
        echo "$repo"
        return 0
        ;;
esac
```

**Adapted (single app):**
```bash
case "$repo" in
    src|app|lib)
        echo "root"  # Treat as single service
        return 0
        ;;
esac
```

### Monorepo with Different Service Names

**Original services:** [.claude/hooks/trigger-build-resolver.sh:13]()
```bash
services_dirs=("email" "exports" "form" "frontend" "projects" "uploads" "users" "utilities" "events" "database")
```

**Custom services (e.g., e-commerce platform):**
```bash
services_dirs=("api" "web" "auth" "payments" "inventory" "notifications" "analytics")
```

**Note:** Both `tsc-check.sh` and `trigger-build-resolver.sh` must use the same service names.

**Sources:** [.claude/hooks/tsc-check.sh:18-34](), [.claude/hooks/trigger-build-resolver.sh:12-13](), [.claude/hooks/README.md:123-138]()

---

## Blocking Behavior Details

### Stop Event Blocking Mechanism

The `tsc-check` hook uses exit codes to control Stop event execution:

**Code reference:** [.claude/hooks/tsc-check.sh:163-164]()

```bash
# Exit with code 1 to make stderr visible
exit 1
```

**Behavior:**
- `exit 0` - Hook succeeds, Stop event continues to next hook
- `exit 1` - Hook fails, Stop event execution blocked, stderr output displayed prominently

**Error output format:** [.claude/hooks/tsc-check.sh:146-161]()

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 TypeScript errors found in 2 repo(s):  users frontend
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👉 IMPORTANT: Use the auto-error-resolver agent to fix the errors

WE DO NOT LEAVE A MESS BEHIND
Error Preview:
users/src/controllers/UserController.ts(45,10): error TS2304: Cannot find name 'UserDto'.
frontend/src/components/UserList.tsx(12,15): error TS2339: Property 'id' does not exist on type 'User'.

... and 8 more errors
```

**User workflow when blocked:**
1. Fix errors manually, or
2. Invoke `auto-error-resolver` agent (see [auto-error-resolver](#5.1))
3. Click Stop again to re-validate

**Sources:** [.claude/hooks/tsc-check.sh:104-165](), [.claude/hooks/README.md:115-119]()

---

## Troubleshooting Optional Hooks

### Common Issues and Solutions

| Issue | Cause | Solution |
|---|---|---|
| Hook never executes | Not registered in `settings.json` | Add to `Stop` event array |
| Permission denied | File not executable | `chmod +x .claude/hooks/*.sh` |
| Service not detected | Service name not in case statement | Add service name to `tsc-check.sh:25-30` and `trigger-build-resolver.sh:13` |
| Wrong TSC command | Incorrect tsconfig detection | Manually check command with `get_tsc_command()`, or set explicitly in cache |
| Cache not found | `post-tool-use-tracker` not running | Verify essential hooks are configured and working |
| Git changes not detected | Service not a git repository | Ensure each service has `.git/` directory, or skip `trigger-build-resolver` |
| Hook runs but no output | Output going to stdout | Hooks should write to stderr for visibility: `echo "..." >&2` |

### Debug Logging

All hooks write to `/tmp/claude-hook-debug.log` for debugging:

**Code reference:** [.claude/hooks/trigger-build-resolver.sh:1-10]()

```bash
echo "Hook triggered at $(date)" >> /tmp/claude-hook-debug.log
echo "Args: $@" >> /tmp/claude-hook-debug.log
echo "Stdin:" >> /tmp/claude-hook-debug.log
cat >> /tmp/claude-hook-debug.log
echo "=== DEBUG SECTION ===" >> /tmp/claude-hook-debug.log
echo "CLAUDE_PROJECT_DIR: $CLAUDE_PROJECT_DIR" >> /tmp/claude-hook-debug.log
echo "Current working directory: $(pwd)" >> /tmp/claude-hook-debug.log
```

**View logs:**
```bash
tail -f /tmp/claude-hook-debug.log
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:1-10](), [.claude/hooks/CONFIG.md:326-380]()

---

## Summary

Optional hooks provide Stop event validation for multi-service monorepos but require significant customization:

**Key takeaways:**

1. **Not universal** - Designed for specific monorepo architectures with 10 hardcoded service names
2. **Blocking capability** - `tsc-check` can prevent Stop event completion if errors exist
3. **Cache dependency** - Requires `post-tool-use-tracker` (essential hook) to create session cache
4. **Execution order** - Runs sequentially: validate → resolve → remind → final check
5. **Integration priority** - Phase 4 (advanced), not Phase 1 (essential)

**Next steps:**

- See [tsc-check](#3.2.1) for TypeScript validation details
- See [trigger-build-resolver](#3.2.2) for build orchestration details
- See [Integration Guide](#7) for phased integration approach
- See [auto-error-resolver](#5.1) for the agent invoked by these hooks

**Sources:** [.claude/hooks/README.md:1-164](), [.claude/hooks/tsc-check.sh:1-173](), [.claude/hooks/trigger-build-resolver.sh:1-78](), [.claude/hooks/CONFIG.md:1-449]()

---

# Page: tsc-check

# tsc-check

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/tsc-check.sh](.claude/hooks/tsc-check.sh)

</details>



**Purpose:** This page documents the `tsc-check.sh` hook, an optional Stop event hook that validates TypeScript compilation across multiple services in a monorepo. It reads cached file modifications, executes TypeScript checks for affected repositories, and reports errors to trigger automated resolution workflows.

**Scope:** This page covers the hook's architecture, service detection logic, TSC command selection, error reporting, and cache integration. For information about the cache generation that feeds this hook, see [post-tool-use-tracker](#3.1.2). For information about the agent that resolves detected errors, see [auto-error-resolver](#5.1). For the hook that automatically launches the resolver agent, see [trigger-build-resolver](#3.2.2).

---

## Overview

`tsc-check.sh` is an optional Stop hook that performs TypeScript compilation validation when a user hits the Stop button in Claude Code. Unlike essential hooks that work out-of-the-box, this hook requires heavy customization because it contains hardcoded service name detection logic specific to the original monorepo structure.

| Property | Value |
|----------|-------|
| Event Type | `Stop` |
| File Path | `.claude/hooks/tsc-check.sh` |
| Dependencies | `post-tool-use-tracker.sh` (cache generation) |
| Customization | ⚠️⚠️⚠️ Heavy (service names) |
| Integration Risk | High (can block Stop if misconfigured) |
| Target Projects | Multi-service TypeScript monorepos |

**When to use:**
- ✅ Multi-service monorepo with TypeScript
- ✅ Each service has its own `package.json` and `tsconfig.json`
- ✅ Need immediate validation feedback on Stop

**When to skip:**
- ❌ Single-service projects
- ❌ Non-TypeScript projects
- ❌ Different build tool setup (e.g., Webpack without TypeScript)

**Sources:** [.claude/hooks/README.md:115-139](), [.claude/hooks/tsc-check.sh:1-173]()

---

## Execution Flow

The following diagram shows how `tsc-check.sh` integrates with the cache system and error resolution pipeline:

```mermaid
sequenceDiagram
    participant User
    participant StopEvent as "Stop Event"
    participant TscCheck as "tsc-check.sh"
    participant Cache as ".claude/tsc-cache/"
    participant FS as "File System"
    participant Agent as "auto-error-resolver"

    User->>StopEvent: "Hits Stop button"
    StopEvent->>TscCheck: "Trigger hook"
    
    TscCheck->>Cache: "Read modified_files.txt"
    Cache-->>TscCheck: "List of modified .ts/.tsx files"
    
    TscCheck->>TscCheck: "Extract file paths from HOOK_INPUT"
    Note over TscCheck: "TOOL_NAME: Write|Edit|MultiEdit"
    
    loop "For each modified file"
        TscCheck->>TscCheck: "get_repo_for_file(file_path)"
        Note over TscCheck: "Extract repo from path:<br/>frontend/src/App.tsx → frontend"
        TscCheck->>TscCheck: "Match against hardcoded services"
        Note over TscCheck: "case $repo in<br/>  email|exports|form|...)"
    end
    
    TscCheck->>TscCheck: "Deduplicate repos: sort -u"
    
    loop "For each affected repo"
        TscCheck->>Cache: "Read $repo-tsc-cmd.cache"
        Cache-->>TscCheck: "npx tsc --project tsconfig.app.json --noEmit"
        
        TscCheck->>FS: "cd $CLAUDE_PROJECT_DIR/$repo"
        TscCheck->>FS: "eval $tsc_cmd"
        FS-->>TscCheck: "TSC output + exit code"
        
        alt "Errors detected"
            TscCheck->>TscCheck: "ERROR_COUNT++"
            TscCheck->>TscCheck: "Append to ERROR_OUTPUT"
        else "No errors"
            TscCheck->>User: "✅ OK (stderr)"
        end
    end
    
    alt "ERROR_COUNT > 0"
        TscCheck->>Cache: "Write last-errors.txt"
        TscCheck->>Cache: "Write affected-repos.txt"
        TscCheck->>Cache: "Write tsc-commands.txt"
        TscCheck->>User: "🚨 Error summary (stderr)<br/>Preview first 10 errors<br/>Recommend auto-error-resolver"
        TscCheck->>StopEvent: "exit 1 (make stderr visible)"
        Note over User: "Can now launch auto-error-resolver<br/>which reads from cache"
    else "All checks passed"
        TscCheck->>User: "⚡ TypeScript check: all OK"
        TscCheck->>StopEvent: "exit 0"
    end
```

**Sources:** [.claude/hooks/tsc-check.sh:83-168]()

---

## Service Detection Logic

The core customization point is the `get_repo_for_file()` function, which extracts service names from file paths and validates them against a hardcoded whitelist.

### Function: `get_repo_for_file()`

**Location:** [.claude/hooks/tsc-check.sh:18-34]()

```bash
get_repo_for_file() {
    local file_path="$1"
    local relative_path="${file_path#$CLAUDE_PROJECT_DIR/}"
    
    if [[ "$relative_path" =~ ^([^/]+)/ ]]; then
        local repo="${BASH_REMATCH[1]}"
        case "$repo" in
            email|exports|form|frontend|projects|uploads|users|utilities|events|database)
                echo "$repo"
                return 0
                ;;
        esac
    fi
    echo ""
    return 1
}
```

### Customization Steps

| Step | Action | Example |
|------|--------|---------|
| 1 | Identify service directories | `ls -d */` in monorepo root |
| 2 | Update case statement | Replace `email\|exports\|form\|...` with your services |
| 3 | Handle nested structures | Modify regex for `apps/*/src/**` patterns |
| 4 | Test extraction | `get_repo_for_file "frontend/src/App.tsx"` should echo `frontend` |

### Path Pattern Examples

| File Path | Extracted Repo | Match Result |
|-----------|---------------|--------------|
| `frontend/src/components/Button.tsx` | `frontend` | ✅ (if in case list) |
| `backend/services/user.service.ts` | `backend` | ❌ (not in original list) |
| `packages/shared/types.ts` | `packages` | ❌ (not in original list) |
| `src/index.ts` | `src` | ❌ (not in original list) |

**Warning:** If your project structure differs (e.g., `apps/*`, `packages/*`, single `src/` directory), this function will return empty strings and no TypeScript checks will run.

**Sources:** [.claude/hooks/tsc-check.sh:18-34](), [.claude/hooks/README.md:129-134]()

---

## TSC Command Detection

The hook intelligently detects the correct TypeScript configuration for each repository using the `get_tsc_command()` function.

### Detection Algorithm

```mermaid
flowchart TD
    Start["get_tsc_command(repo_path)"]
    Start --> CD["cd $repo_path"]
    
    CD --> CheckApp{"tsconfig.app.json<br/>exists?"}
    CheckApp -->|"Yes"| UseApp["Return:<br/>npx tsc --project tsconfig.app.json --noEmit"]
    
    CheckApp -->|"No"| CheckBuild{"tsconfig.build.json<br/>exists?"}
    CheckBuild -->|"Yes"| UseBuild["Return:<br/>npx tsc --project tsconfig.build.json --noEmit"]
    
    CheckBuild -->|"No"| CheckBase{"tsconfig.json<br/>exists?"}
    CheckBase -->|"No"| Default["Return:<br/>npx tsc --noEmit"]
    
    CheckBase -->|"Yes"| CheckRefs{"Has 'references'<br/>in tsconfig.json?"}
    CheckRefs -->|"No"| UseBase["Return:<br/>npx tsc --noEmit"]
    
    CheckRefs -->|"Yes"| CheckAppAgain{"tsconfig.app.json<br/>exists?"}
    CheckAppAgain -->|"Yes"| UseApp
    
    CheckAppAgain -->|"No"| CheckSrc{"tsconfig.src.json<br/>exists?"}
    CheckSrc -->|"Yes"| UseSrc["Return:<br/>npx tsc --project tsconfig.src.json --noEmit"]
    
    CheckSrc -->|"No"| UseBuildMode["Return:<br/>npx tsc --build --noEmit"]
```

**Sources:** [.claude/hooks/tsc-check.sh:36-60]()

### Command Caching

To optimize performance across Stop events, detected commands are cached per repository:

| Cache File | Purpose | Format |
|-----------|---------|--------|
| `$CACHE_DIR/$repo-tsc-cmd.cache` | Store detected TSC command | Single-line text: `npx tsc --project tsconfig.app.json --noEmit` |
| Cache Lifetime | Session-based | Lives in `$HOME/.claude/tsc-cache/$SESSION_ID/` |
| Invalidation | Manual only | Set `FORCE_DETECT=1` to re-detect |

**Function:** [.claude/hooks/tsc-check.sh:62-80]()

```bash
run_tsc_check() {
    local repo="$1"
    local repo_path="$CLAUDE_PROJECT_DIR/$repo"
    local cache_file="$CACHE_DIR/$repo-tsc-cmd.cache"
    
    cd "$repo_path" 2>/dev/null || return 1
    
    # Get or cache the TSC command for this repo
    local tsc_cmd
    if [ -f "$cache_file" ] && [ -z "$FORCE_DETECT" ]; then
        tsc_cmd=$(cat "$cache_file")
    else
        tsc_cmd=$(get_tsc_command "$repo_path")
        echo "$tsc_cmd" > "$cache_file"
    fi
    
    eval "$tsc_cmd" 2>&1
}
```

**Sources:** [.claude/hooks/tsc-check.sh:62-80]()

---

## Hook Input Processing

The hook receives input via stdin as JSON from Claude Code's Stop event. It processes file modification tools to determine which repositories need checking.

### Input Structure

```json
{
  "tool_name": "Write" | "Edit" | "MultiEdit",
  "tool_input": {
    "file_path": "frontend/src/App.tsx",  // For Write, Edit
    "edits": [                             // For MultiEdit
      { "file_path": "frontend/src/A.tsx" },
      { "file_path": "backend/src/B.ts" }
    ]
  }
}
```

### Processing Logic

**Location:** [.claude/hooks/tsc-check.sh:83-102]()

```bash
# Only process file modification tools
case "$TOOL_NAME" in
    Write|Edit|MultiEdit)
        # Extract file paths
        if [ "$TOOL_NAME" = "MultiEdit" ]; then
            FILE_PATHS=$(echo "$TOOL_INPUT" | jq -r '.edits[].file_path // empty')
        else
            FILE_PATHS=$(echo "$TOOL_INPUT" | jq -r '.file_path // empty')
        fi
        
        # Collect repos that need checking (only for TS/JS files)
        REPOS_TO_CHECK=$(echo "$FILE_PATHS" | grep -E '\.(ts|tsx|js|jsx)$' | while read -r file_path; do
            if [ -n "$file_path" ]; then
                repo=$(get_repo_for_file "$file_path")
                [ -n "$repo" ] && echo "$repo"
            fi
        done | sort -u | tr '\n' ' ')
```

### File Type Filtering

Only TypeScript and JavaScript files trigger checks:

| Extension | Checked | Reason |
|-----------|---------|--------|
| `.ts` | ✅ | TypeScript source |
| `.tsx` | ✅ | TypeScript React |
| `.js` | ✅ | JavaScript (may have type errors) |
| `.jsx` | ✅ | JavaScript React |
| `.json` | ❌ | Not compiled by TSC |
| `.md` | ❌ | Documentation |
| `.css` | ❌ | Styling |

**Sources:** [.claude/hooks/tsc-check.sh:83-102]()

---

## Error Detection and Reporting

When TypeScript errors are found, the hook performs three actions: saves error details to cache, displays a summary to the user, and exits with code 1 to ensure stderr visibility.

### Error Detection Logic

**Location:** [.claude/hooks/tsc-check.sh:111-130]()

```bash
for repo in $REPOS_TO_CHECK; do
    echo -n "  Checking $repo... " >&2
    
    # Run the check and capture output
    CHECK_OUTPUT=$(run_tsc_check "$repo" 2>&1)
    CHECK_EXIT_CODE=$?
    
    # Check for TypeScript errors in output
    if [ $CHECK_EXIT_CODE -ne 0 ] || echo "$CHECK_OUTPUT" | grep -q "error TS"; then
        echo "❌ Errors found" >&2
        ERROR_COUNT=$((ERROR_COUNT + 1))
        FAILED_REPOS="$FAILED_REPOS $repo"
        ERROR_OUTPUT="${ERROR_OUTPUT}

=== Errors in $repo ===
$CHECK_OUTPUT"
    else
        echo "✅ OK" >&2
    fi
done
```

### Cache Files Written

When errors are detected, three cache files are created for the `auto-error-resolver` agent:

| File | Content | Usage |
|------|---------|-------|
| `last-errors.txt` | Full TSC output with all errors | Agent reads to understand what's broken |
| `affected-repos.txt` | Space-separated list of repos with errors | Agent knows which directories to fix |
| `tsc-commands.txt` | TSC command for each repo | Agent uses to verify fixes |

**Location:** [.claude/hooks/tsc-check.sh:133-143]()

```bash
# Save error information for the agent
echo "$ERROR_OUTPUT" > "$CACHE_DIR/last-errors.txt"
echo "$FAILED_REPOS" > "$CACHE_DIR/affected-repos.txt"

# Save the TSC commands used for each repo
echo "# TSC Commands by Repo" > "$CACHE_DIR/tsc-commands.txt"
for repo in $FAILED_REPOS; do
    cmd=$(cat "$CACHE_DIR/$repo-tsc-cmd.cache" 2>/dev/null || echo "npx tsc --noEmit")
    echo "$repo: $cmd" >> "$CACHE_DIR/tsc-commands.txt"
done
```

### User-Facing Output

The hook outputs to stderr (visible in Claude Code UI) with structured formatting:

```
⚡ TypeScript check on: frontend backend
  Checking frontend... ❌ Errors found
  Checking backend... ✅ OK

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 TypeScript errors found in 1 repo(s):  frontend
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👉 IMPORTANT: Use the auto-error-resolver agent to fix the errors

WE DO NOT LEAVE A MESS BEHIND
Error Preview:
frontend/src/App.tsx:45:12 - error TS2322: Type 'string' is not assignable to type 'number'.
frontend/src/utils/helper.ts:12:5 - error TS2304: Cannot find name 'undefined'.
...

... and 8 more errors
```

**Sources:** [.claude/hooks/tsc-check.sh:133-164]()

---

## Cache Integration

The hook integrates with the cache system created by `post-tool-use-tracker.sh` and consumed by `auto-error-resolver`.

### Cache Directory Structure

```
$HOME/.claude/tsc-cache/
└── $SESSION_ID/
    ├── modified_files.txt              # Created by post-tool-use-tracker
    ├── frontend-tsc-cmd.cache          # Created by tsc-check (per repo)
    ├── backend-tsc-cmd.cache           # Created by tsc-check (per repo)
    ├── last-errors.txt                 # Created by tsc-check (on error)
    ├── affected-repos.txt              # Created by tsc-check (on error)
    └── tsc-commands.txt                # Created by tsc-check (on error)
```

### Cache Lifecycle

```mermaid
graph TB
    subgraph "PostToolUse Event"
        PTU["post-tool-use-tracker.sh"]
        PTU --> CreateCache["Create session cache dir:<br/>$HOME/.claude/tsc-cache/$SESSION_ID"]
        CreateCache --> WriteFiles["Write modified_files.txt"]
    end
    
    subgraph "Stop Event - First Run"
        Stop1["tsc-check.sh runs"]
        Stop1 --> DetectCmd["Detect TSC commands<br/>for each repo"]
        DetectCmd --> CacheCmd["Write $repo-tsc-cmd.cache"]
        CacheCmd --> RunTSC["Run TSC with cached cmd"]
    end
    
    subgraph "Stop Event - Subsequent Runs"
        Stop2["tsc-check.sh runs"]
        Stop2 --> ReadCache["Read $repo-tsc-cmd.cache"]
        ReadCache --> RunTSC2["Run TSC with cached cmd<br/>(skip detection)"]
    end
    
    subgraph "Error Scenario"
        Errors["TSC errors detected"]
        Errors --> WriteErrors["Write last-errors.txt<br/>affected-repos.txt<br/>tsc-commands.txt"]
        WriteErrors --> AgentReads["auto-error-resolver reads cache"]
    end
    
    subgraph "Cleanup"
        Cleanup["Automatic cleanup"]
        Cleanup --> FindOld["find cache dirs > 7 days old"]
        FindOld --> Remove["rm -rf old dirs"]
    end
    
    WriteFiles -.-> Stop1
    Stop1 -.-> Stop2
    RunTSC -.-> Errors
    RunTSC2 -.-> Errors
```

**Sources:** [.claude/hooks/tsc-check.sh:8-12](), [.claude/hooks/tsc-check.sh:170-171]()

### Session ID

The `$SESSION_ID` environment variable is provided by Claude Code and isolates cache between different sessions:

```bash
SESSION_ID="${session_id:-default}"
CACHE_DIR="$HOME/.claude/tsc-cache/$SESSION_ID"
```

**Fallback:** If `session_id` is not set, defaults to `"default"` directory.

**Sources:** [.claude/hooks/tsc-check.sh:8-9]()

---

## Configuration Requirements

### settings.json Registration

To enable the hook, add it to the Stop event in `.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          }
        ]
      }
    ]
  }
}
```

**Warning:** If the hook exits with code 1 (errors found), the Stop event will be blocked until the error is addressed or the hook is removed from settings.

### File Permissions

The hook must be executable:

```bash
chmod +x .claude/hooks/tsc-check.sh
```

### Environment Variables

| Variable | Source | Default | Purpose |
|----------|--------|---------|---------|
| `CLAUDE_PROJECT_DIR` | Claude Code | `$HOME/project` | Project root path |
| `session_id` | Claude Code | `default` | Isolate cache between sessions |
| `FORCE_DETECT` | User | (unset) | Force re-detection of TSC commands |

**Sources:** [.claude/hooks/tsc-check.sh:6-9](), [.claude/hooks/CONFIG.md:178-198]()

---

## Integration with Other Components

### Upstream: post-tool-use-tracker

The `post-tool-use-tracker.sh` hook runs on PostToolUse events and creates the initial cache structure. While `tsc-check.sh` doesn't directly read files created by the tracker, they share the same cache directory and session ID for consistency.

**Related page:** [post-tool-use-tracker](#3.1.2)

### Downstream: auto-error-resolver

When `tsc-check.sh` detects errors, it writes cache files specifically for the `auto-error-resolver` agent to consume:

```bash
# In tsc-check.sh
echo "$ERROR_OUTPUT" > "$CACHE_DIR/last-errors.txt"
echo "$FAILED_REPOS" > "$CACHE_DIR/affected-repos.txt"

# Later, in auto-error-resolver agent
errors=$(cat "$HOME/.claude/tsc-cache/$SESSION_ID/last-errors.txt")
affected_repos=$(cat "$HOME/.claude/tsc-cache/$SESSION_ID/affected-repos.txt")
```

**Related pages:** [auto-error-resolver](#5.1), [trigger-build-resolver](#3.2.2)

### Parallel: trigger-build-resolver

The `trigger-build-resolver.sh` hook also runs on Stop events (typically after `tsc-check.sh`) and automatically launches the `auto-error-resolver` agent if errors are detected.

**Related page:** [trigger-build-resolver](#3.2.2)

**Sources:** [.claude/hooks/tsc-check.sh:133-143]()

---

## Common Issues and Troubleshooting

### Issue: Hook Not Running

**Symptoms:** No TypeScript checks when hitting Stop

**Diagnosis:**
1. Check hook registration: `cat .claude/settings.json | grep tsc-check`
2. Check permissions: `ls -la .claude/hooks/tsc-check.sh | grep rwx`
3. Check syntax: `bash -n .claude/hooks/tsc-check.sh`

**Solutions:**
- Add to settings.json if missing
- Run `chmod +x .claude/hooks/tsc-check.sh`
- Fix any bash syntax errors

### Issue: No Repos Detected

**Symptoms:** Hook runs but says "⚡ TypeScript check on: (empty)"

**Cause:** Service names don't match the hardcoded case statement at [.claude/hooks/tsc-check.sh:25-30]()

**Diagnosis:**
```bash
# Test service detection manually
echo "frontend/src/App.tsx" | .claude/hooks/tsc-check.sh
# Should output: frontend (if configured)
```

**Solution:** Update the `case "$repo" in` statement with your actual service names:
```bash
case "$repo" in
    your-frontend|your-backend|your-api|...)
        echo "$repo"
        return 0
        ;;
esac
```

### Issue: Wrong TSC Command

**Symptoms:** Hook reports errors but TSC runs successfully manually

**Cause:** Incorrect TSC command detection or stale cache

**Diagnosis:**
```bash
# Check cached command
cat $HOME/.claude/tsc-cache/default/frontend-tsc-cmd.cache

# Run manually
cd frontend && npx tsc --noEmit
```

**Solutions:**
- Force re-detection: `FORCE_DETECT=1` before next Stop
- Clear cache: `rm $HOME/.claude/tsc-cache/default/*-tsc-cmd.cache`
- Override detection in `get_tsc_command()` for specific repos

### Issue: Hook Blocks Stop

**Symptoms:** Cannot stop Claude Code session after hitting Stop

**Cause:** Hook exits with code 1 (errors found) which blocks Stop event

**Immediate fix:** Comment out hook in settings.json:
```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          // {
          //   "type": "command",
          //   "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          // }
        ]
      }
    ]
  }
}
```

**Permanent fix:**
- Fix TypeScript errors in code
- Or use `auto-error-resolver` agent to fix automatically
- Or modify hook to exit 0 even on errors (not recommended)

**Sources:** [.claude/hooks/README.md:119-139](), [.claude/hooks/CONFIG.md:326-347]()

---

## Performance Considerations

### Execution Time

TypeScript compilation checks can be slow for large repositories:

| Repository Size | Typical Time | Impact |
|----------------|-------------|---------|
| < 100 files | < 2 seconds | Negligible |
| 100-500 files | 2-10 seconds | Noticeable delay |
| 500-1000 files | 10-30 seconds | Significant delay |
| > 1000 files | > 30 seconds | May want to disable |

### Optimization Strategies

1. **Cache TSC commands** (already implemented): Avoids re-detection on each Stop
2. **Filter by file type** (already implemented): Only checks `.ts`/`.tsx`/`.js`/`.jsx` files
3. **Parallel execution** (not implemented): Could run TSC checks in parallel
4. **Incremental compilation**: Use `--incremental` flag if supported by project

**Example optimization in `get_tsc_command()`:**
```bash
# Add incremental flag if tsconfig supports it
if grep -q '"incremental": true' tsconfig.json 2>/dev/null; then
    echo "npx tsc --noEmit --incremental"
else
    echo "npx tsc --noEmit"
fi
```

### Cache Cleanup

Old cache directories are automatically cleaned up:

**Location:** [.claude/hooks/tsc-check.sh:170-171]()
```bash
# Cleanup old cache directories (older than 7 days)
find "$HOME/.claude/tsc-cache" -maxdepth 1 -type d -mtime +7 -exec rm -rf {} \; 2>/dev/null || true
```

**Sources:** [.claude/hooks/tsc-check.sh:170-171]()

---

## Alternative Approaches

For projects where `tsc-check.sh` doesn't fit:

### Single-Service Projects

Remove service detection entirely:

```bash
# Instead of get_repo_for_file(), use:
REPOS_TO_CHECK="."  # Always check current directory
```

### Different Directory Structures

Adapt the regex pattern in `get_repo_for_file()`:

```bash
# For apps/* structure
if [[ "$relative_path" =~ ^apps/([^/]+)/ ]]; then
    local repo="apps/${BASH_REMATCH[1]}"
    echo "$repo"
    return 0
fi

# For packages/* structure
if [[ "$relative_path" =~ ^packages/([^/]+)/ ]]; then
    local repo="packages/${BASH_REMATCH[1]}"
    echo "$repo"
    return 0
fi
```

### Non-TypeScript Build Tools

Replace TSC with other validation commands:

```bash
# For ESLint
run_check() {
    local repo="$1"
    cd "$CLAUDE_PROJECT_DIR/$repo"
    npx eslint src/ 2>&1
}

# For custom build tools
run_check() {
    local repo="$1"
    cd "$CLAUDE_PROJECT_DIR/$repo"
    pnpm run type-check 2>&1
}
```

**Sources:** [.claude/hooks/CONFIG.md:82-97](), [.claude/hooks/CONFIG.md:406-435]()

---

# Page: trigger-build-resolver

# trigger-build-resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/trigger-build-resolver.sh](.claude/hooks/trigger-build-resolver.sh)

</details>



## Purpose and Scope

The `trigger-build-resolver` hook is an **optional Stop hook** that provides build orchestration for multi-service monorepo structures. When the user clicks stop, this hook detects which services have uncommitted changes via `git status`, aggregates them, and automatically invokes the `build-error-resolver` agent to address compilation failures across affected services.

This hook is **monorepo-specific** and requires **heavy customization** to match your project's service structure. For information about the TypeScript validation that typically precedes this hook, see [tsc-check](#3.2.1). For details on the agent that this hook invokes, see [auto-error-resolver](#5.1). For guidance on when to integrate optional hooks, see [Phase 4: Optional Components](#7.4).

**Sources:** [.claude/hooks/README.md:141-148](), [.claude/hooks/trigger-build-resolver.sh:1-79]()

---

## Hook Characteristics

| Property | Value |
|----------|-------|
| **Event Type** | `Stop` |
| **Execution Order** | After `tsc-check` in typical configurations |
| **Customization Level** | ⚠️⚠️⚠️ Heavy (hardcoded service names) |
| **Dependencies** | Git repositories per service, `build-error-resolver` agent |
| **Blocks Stop Event** | No (runs asynchronously) |
| **Works Out-of-Box** | ❌ No - requires service name customization |

**Sources:** [.claude/hooks/README.md:141-148](), [.claude/hooks/trigger-build-resolver.sh:12-14]()

---

## Execution Flow Overview

**Diagram: trigger-build-resolver Hook Execution Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code"
    participant Hook as "trigger-build-resolver.sh"
    participant Git as "git status"
    participant Logger as "/tmp/claude-hook-debug.log"
    participant Agent as "build-error-resolver agent"

    User->>Claude: "Click Stop button"
    Claude->>Hook: "Trigger Stop event"
    
    Hook->>Logger: "echo Hook triggered at $(date)"
    Hook->>Logger: "echo CLAUDE_PROJECT_DIR: $CLAUDE_PROJECT_DIR"
    
    rect rgb(240, 240, 240)
        Note over Hook,Git: Service Detection Loop
        loop "For each service in services_dirs[]"
            Hook->>Hook: "Check $CLAUDE_PROJECT_DIR/$service exists"
            Hook->>Hook: "Check .git directory exists"
            Hook->>Git: "cd $service && git status --porcelain"
            Git-->>Hook: "Return uncommitted changes"
            Hook->>Logger: "Log changes for $service"
            Hook->>Hook: "Add to services_with_changes[]"
        end
    end
    
    rect rgb(240, 240, 240)
        Note over Hook,Agent: Agent Invocation
        Hook->>Hook: "Check ${#services_with_changes[@]} -gt 0"
        Hook->>Logger: "echo Changes detected in: $services_list"
        Hook->>Agent: "claude --agent build-error-resolver"
        Note over Agent: "Build and fix errors in<br/>these specific services only:<br/>${services_list}"
        Hook->>Logger: "echo Claude command completed with exit code: $?"
    end
    
    Hook->>Claude: "exit 0 (always succeeds)"
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:1-79]()

---

## Hardcoded Service Structure

The hook checks exactly **10 service directories** by name. This is the primary customization point.

**Diagram: Service Detection Logic**

```mermaid
graph TB
    Start["trigger-build-resolver.sh<br/>Stop event triggered"]
    
    DefineServices["services_dirs=()<br/>Line 13"]
    Email["email"]
    Exports["exports"]
    Form["form"]
    Frontend["frontend"]
    Projects["projects"]
    Uploads["uploads"]
    Users["users"]
    Utilities["utilities"]
    Events["events"]
    Database["database"]
    
    DefineServices --> Email
    DefineServices --> Exports
    DefineServices --> Form
    DefineServices --> Frontend
    DefineServices --> Projects
    DefineServices --> Uploads
    DefineServices --> Users
    DefineServices --> Utilities
    DefineServices --> Events
    DefineServices --> Database
    
    Start --> DefineServices
    
    CheckLoop["for service in services_dirs[]<br/>Line 17"]
    
    DefineServices --> CheckLoop
    
    BuildPath["service_path=<br/>$CLAUDE_PROJECT_DIR/$service<br/>Line 18"]
    
    CheckLoop --> BuildPath
    
    CheckExists{"[ -d $service_path ]<br/>Line 22"}
    
    BuildPath --> CheckExists
    
    CheckGit{"[ -d $service_path/.git ]<br/>Line 22"}
    
    CheckExists -->|"Yes"| CheckGit
    CheckExists -->|"No"| Skip["Log: Not a git repository<br/>or doesn't exist<br/>Line 37"]
    
    GitStatus["cd $service_path<br/>git status --porcelain<br/>Lines 26-27"]
    
    CheckGit -->|"Yes"| GitStatus
    CheckGit -->|"No"| Skip
    
    CheckChanges{"[ -n $git_status ]<br/>Line 29"}
    
    GitStatus --> CheckChanges
    
    AddToList["services_with_changes+=($service)<br/>Line 32"]
    NoChanges["Log: No changes<br/>Line 34"]
    
    CheckChanges -->|"Has changes"| AddToList
    CheckChanges -->|"Empty"| NoChanges
    
    AddToList --> CheckLoop
    NoChanges --> CheckLoop
    Skip --> CheckLoop
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:12-39]()

---

## Git Change Detection

The hook uses `git status --porcelain` to identify uncommitted changes in each service's repository.

**Code Entity Mapping:**

| Variable | Type | Purpose | Line Reference |
|----------|------|---------|----------------|
| `services_dirs` | Bash array | List of service directory names | [.claude/hooks/trigger-build-resolver.sh:13]() |
| `services_with_changes` | Bash array | Accumulates services with git changes | [.claude/hooks/trigger-build-resolver.sh:14]() |
| `service_path` | String | Full path to service: `$CLAUDE_PROJECT_DIR/$service` | [.claude/hooks/trigger-build-resolver.sh:18]() |
| `git_status` | String | Output of `git status --porcelain` | [.claude/hooks/trigger-build-resolver.sh:27]() |
| `services_list` | String | Comma-separated list for agent prompt | [.claude/hooks/trigger-build-resolver.sh:47]() |

**Example Git Status Output:**

```bash
# For service_path="$CLAUDE_PROJECT_DIR/users"
$ cd users && git status --porcelain
 M src/controllers/UserController.ts
 M src/services/UserService.ts
?? src/utils/newHelper.ts
```

If non-empty, `users` is added to `services_with_changes[]`.

**Sources:** [.claude/hooks/trigger-build-resolver.sh:17-39]()

---

## Agent Invocation Mechanism

When services with changes are detected, the hook invokes the `build-error-resolver` agent using the Claude CLI.

**Diagram: Agent Invocation Flow**

```mermaid
graph TB
    CheckArray{"${#services_with_changes[@]}<br/>-gt 0<br/>Line 46"}
    
    BuildList["services_list=<br/>$(IFS=', '; echo ${services_with_changes[*]})<br/>Line 47"]
    
    LogMessage["echo Changes detected in: $services_list<br/>Lines 48-49"]
    
    CheckCLI{"command -v claude<br/>>/dev/null 2>&1<br/>Line 55"}
    
    CheckArray -->|"Yes (changes found)"| BuildList
    CheckArray -->|"No (no changes)"| Skip["echo No services with changes<br/>Line 74-75"]
    
    BuildList --> LogMessage
    LogMessage --> CheckCLI
    
    AgentInvoke["claude --agent build-error-resolver<br/>Line 57"]
    
    CheckCLI -->|"Claude CLI found"| AgentInvoke
    CheckCLI -->|"Not found"| LogError["echo Claude CLI not found in PATH<br/>Line 69"]
    
    AgentPrompt["Build and fix errors in<br/>these specific services only:<br/>${services_list}<br/><br/>Focus on these services in<br/>the monorepo structure.<br/>Lines 58-60"]
    
    AgentInvoke --> AgentPrompt
    
    CheckExit{"$? -ne 0<br/>Line 64"}
    
    AgentPrompt --> CheckExit
    
    Fallback["claude chat<br/>Use the build-error-resolver agent<br/>to build and fix errors in: ${services_list}<br/>Line 66"]
    
    CheckExit -->|"Failed"| Fallback
    CheckExit -->|"Success"| LogExit["echo Claude command completed<br/>with exit code: $?<br/>Line 72"]
    
    Fallback --> LogExit
    
    Exit0["exit 0<br/>Line 79"]
    
    LogExit --> Exit0
    Skip --> Exit0
    LogError --> Exit0
```

**Key Implementation Details:**

- **Primary invocation method:** `claude --agent build-error-resolver` [.claude/hooks/trigger-build-resolver.sh:57]()
- **Fallback method:** `claude chat "Use the build-error-resolver agent..."` [.claude/hooks/trigger-build-resolver.sh:66]()
- **Always exits 0:** Does not block Stop event, even if agent invocation fails [.claude/hooks/trigger-build-resolver.sh:79]()

**Sources:** [.claude/hooks/trigger-build-resolver.sh:46-79]()

---

## Debug Logging Structure

The hook logs extensively to `/tmp/claude-hook-debug.log` for troubleshooting.

**Log Output Structure:**

```bash
# Timestamp and basic info
Hook triggered at Mon Jan 15 14:32:10 PST 2024
Args: 
Stdin:

# Environment context
=== DEBUG SECTION ===
CLAUDE_PROJECT_DIR: /Users/dev/my-project
Current working directory: /Users/dev/my-project

# Per-service checking
Checking service: email at /Users/dev/my-project/email
  -> Is a git repository
  -> Has changes:
     M src/email.service.ts
Checking service: exports at /Users/dev/my-project/exports
  -> Not a git repository or doesn't exist
Checking service: users at /Users/dev/my-project/users
  -> Is a git repository
  -> No changes

# Aggregation result
Services with changes: email frontend users

# Agent invocation
Changes detected in: email, frontend, users — triggering build-error-resolver...
Attempting to run claude with sub-agent...
Claude command completed with exit code: 0
=== END DEBUG SECTION ===
```

**Log Entry Points:**

| Log Statement | Line | Purpose |
|---------------|------|---------|
| `echo "Hook triggered at $(date)"` | [.claude/hooks/trigger-build-resolver.sh:2]() | Execution timestamp |
| `echo "CLAUDE_PROJECT_DIR: $CLAUDE_PROJECT_DIR"` | [.claude/hooks/trigger-build-resolver.sh:9]() | Environment verification |
| `echo "Checking service: $service at $service_path"` | [.claude/hooks/trigger-build-resolver.sh:19]() | Service enumeration |
| `echo "Services with changes: ${services_with_changes[@]}"` | [.claude/hooks/trigger-build-resolver.sh:44]() | Detection summary |
| `echo "Claude command completed with exit code: $?"` | [.claude/hooks/trigger-build-resolver.sh:72]() | Agent invocation result |

**Sources:** [.claude/hooks/trigger-build-resolver.sh:1-79]()

---

## Customization Requirements

This hook **requires heavy customization** to work with your monorepo structure.

### Required Changes

**1. Update Service Names (Line 13)**

Replace the 10 hardcoded service names with your actual service directories:

```bash
# Original - Line 13
services_dirs=("email" "exports" "form" "frontend" "projects" "uploads" "users" "utilities" "events" "database")

# Example customization for different monorepo
services_dirs=("api" "web" "auth" "payments" "notifications" "admin" "mobile-backend")
```

**2. Verify Directory Structure Assumptions**

The hook assumes each service is:
- A **direct child** of `$CLAUDE_PROJECT_DIR` (e.g., `$CLAUDE_PROJECT_DIR/email`)
- A **separate git repository** with its own `.git` directory
- Named exactly as listed in `services_dirs[]`

**Alternative Project Structures:**

| Structure | Requires Hook Modification |
|-----------|---------------------------|
| Monorepo with `packages/` subdirectory | ✅ Yes - update path construction at [.claude/hooks/trigger-build-resolver.sh:18]() |
| Single git repo with multiple services | ✅ Yes - remove git check at [.claude/hooks/trigger-build-resolver.sh:22]() |
| Nx workspace with `apps/` and `libs/` | ✅ Yes - check both directories |
| Services in nested subdirectories | ✅ Yes - update path joining logic |

**Sources:** [.claude/hooks/trigger-build-resolver.sh:12-39](), [.claude/hooks/README.md:141-148]()

---

## Integration with Hook Ecosystem

**Diagram: Position in Hook Execution Chain**

```mermaid
graph LR
    PostToolUse["post-tool-use-tracker.sh<br/>PostToolUse event<br/>Caches file changes"]
    
    StopEvent["User clicks Stop<br/>Stop event triggered"]
    
    TscCheck["tsc-check.sh<br/>Stop hook 1<br/>Validates TypeScript"]
    
    BuildResolver["trigger-build-resolver.sh<br/>Stop hook 2<br/>Detects changed services"]
    
    ErrorReminder["error-handling-reminder.sh<br/>Stop hook 3<br/>Provides guidance"]
    
    Agent["build-error-resolver agent<br/>Fixes compilation errors"]
    
    PostToolUse -->|"Builds cache"| TscCheck
    StopEvent --> TscCheck
    TscCheck -->|"Creates tsc-cache"| BuildResolver
    BuildResolver -->|"May invoke"| Agent
    BuildResolver --> ErrorReminder
    
    style BuildResolver fill:#f5f5f5
```

**Typical settings.json Configuration:**

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/trigger-build-resolver.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/error-handling-reminder.sh"
          }
        ]
      }
    ]
  }
}
```

**Execution Order Rationale:**

1. **tsc-check** runs first to validate TypeScript and create error cache
2. **trigger-build-resolver** runs second to detect services needing builds
3. **error-handling-reminder** runs last to provide context-specific guidance

**Sources:** [.claude/hooks/README.md:141-148](), [.claude/hooks/CONFIG.md:35-54]()

---

## When to Use This Hook

### ✅ Use trigger-build-resolver if:

- You have a **multi-service monorepo** with independent git repositories
- Each service can be built/validated independently
- You want **automated error resolution** across multiple services
- You experience frequent TypeScript errors across service boundaries

### ❌ Skip trigger-build-resolver if:

- You have a **single-service project** (hook adds unnecessary complexity)
- Services are in a **single git repository** (service detection won't work)
- You prefer **manual error resolution** (agent invocation may be disruptive)
- You're in the **initial integration phase** (add after essential hooks work)

**Alternative Approaches:**

| Project Type | Recommended Approach |
|--------------|----------------------|
| Single service | Use only [tsc-check](#3.2.1) for validation |
| Single git repo with multiple packages | Customize git check logic or skip this hook |
| Microservices with CI/CD | Rely on CI pipeline instead of local hook |
| Early integration | Start with [essential hooks](#3.1) only |

**Sources:** [.claude/hooks/README.md:113-148]()

---

## Example: Service Detection Output

For a monorepo with the default 10 services, if user edits files in `email/` and `users/`:

**Git Status Results:**

```
# email service
$ cd /project/email && git status --porcelain
 M src/email.service.ts
 M src/templates/welcome.html

# users service  
$ cd /project/users && git status --porcelain
 M src/controllers/UserController.ts
?? src/middleware/newAuth.ts

# All other services return empty (no changes)
```

**Hook Behavior:**

1. `services_with_changes[]` = `["email", "users"]`
2. `services_list` = `"email, users"`
3. Agent invocation:
   ```bash
   claude --agent build-error-resolver <<EOF
   Build and fix errors in these specific services only: email, users
   
   Focus on these services in the monorepo structure. Each service has its own build process.
   EOF
   ```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:26-60]()

---

## Debugging and Troubleshooting

### Check Debug Log

All execution details are logged to `/tmp/claude-hook-debug.log`:

```bash
# View full log
cat /tmp/claude-hook-debug.log

# Tail log in real-time
tail -f /tmp/claude-hook-debug.log

# Search for specific service
grep "Checking service: email" /tmp/claude-hook-debug.log
```

### Common Issues

| Symptom | Cause | Solution |
|---------|-------|----------|
| "No services with changes" (but you made changes) | Service name mismatch | Verify names in `services_dirs[]` match directory names |
| "Not a git repository or doesn't exist" | Missing `.git` directory | Each service must be its own git repo, or customize line 22 |
| "Claude CLI not found in PATH" | Claude CLI not installed | Install Claude CLI or agent won't invoke |
| Agent invokes for wrong services | Path detection incorrect | Check `$CLAUDE_PROJECT_DIR` environment variable |
| Hook doesn't run at all | Not registered in settings.json | Add to `"Stop"` hooks array |

### Manual Testing

Test the hook without triggering a Stop event:

```bash
# Set required environment variable
export CLAUDE_PROJECT_DIR=/path/to/your/project

# Make some changes to test services
cd $CLAUDE_PROJECT_DIR/email
echo "// test change" >> src/test.ts

# Run hook manually
bash .claude/hooks/trigger-build-resolver.sh

# Check what was detected
tail -20 /tmp/claude-hook-debug.log
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:1-79](), [.claude/hooks/README.md:151-163]()

---

## Performance Considerations

**Git Status Performance:**

- Each service requires a `cd` and `git status` call [.claude/hooks/trigger-build-resolver.sh:26-27]()
- With 10 services, this means 10 subprocess invocations
- Typical execution time: **100-300ms total** for responsive git repos

**Optimization Strategies:**

1. **Reduce service count:** Only check services actively being developed
2. **Parallel execution:** Modify loop to run `git status` in background
3. **Skip known-unchanged:** Add skip logic for services without TypeScript

**Example Parallel Optimization:**

```bash
# Instead of sequential loop (lines 17-39)
for service in "${services_dirs[@]}"; do
    (
        # Run in subshell background
        service_path="$CLAUDE_PROJECT_DIR/$service"
        if [ -d "$service_path/.git" ]; then
            cd "$service_path"
            if [ -n "$(git status --porcelain)" ]; then
                echo "$service"
            fi
        fi
    ) &
done
wait  # Wait for all background jobs
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:17-39]()

---

## Related Components

- **[tsc-check](#3.2.1)** - Runs before this hook to validate TypeScript
- **[auto-error-resolver](#5.1)** - Agent invoked by this hook for error resolution
- **[post-tool-use-tracker](#3.1.2)** - Creates cache used by tsc-check
- **[Optional Hooks](#3.2)** - Overview of all Stop hooks
- **[Phase 4: Optional Components](#7.4)** - When to add optional hooks during integration

**Sources:** [.claude/hooks/README.md:141-148]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Overview

The Skills System provides five modular, production-tested development guideline documents that serve as persistent reference patterns for Claude Code. Each skill is derived from real-world TypeScript microservices development and implements the 500-line progressive disclosure pattern to avoid context limits.

Skills differ from other component types in their purpose:
- **Skills**: Persistent architectural guidelines that activate automatically
- **Hooks**: Event-driven automation scripts that enable skills to activate
- **Agents**: Standalone task executors for complex operations
- **Commands**: User-invoked actions for specific operations

This page introduces the five skills and their content structure, with detailed focus on `backend-dev-guidelines` as the primary reference pattern.

**Cross-references:**
- Auto-activation mechanism: See page 2.1 (Auto-Activation Pipeline)
- Hook implementation: See page 3.1.1 (skill-activation-prompt)
- Integration workflow: See page 7.2 (Phase 2: First Skill)

**Sources:** [README.md:11-19](), [README.md:44-53]()

## Skill Characteristics

Skills are markdown documents in `.claude/skills/` that provide technology-specific development patterns. Each skill consists of:

| Characteristic | Description | Example |
|----------------|-------------|---------|
| **Storage Location** | `.claude/skills/{skill-name}/` | `.claude/skills/backend-dev-guidelines/` |
| **Entry Point** | `SKILL.md` file (<500 lines) | Main architecture overview and navigation |
| **Resources** | `resources/*.md` files (<500 lines each) | Detailed topic files loaded on-demand |
| **Activation** | `skill-rules.json` pattern matching | `keywords` + `pathPatterns` triggers |
| **Scope** | Single technology domain | Backend, frontend, testing, etc. |

### What Skills Contain

Each skill encapsulates:
- Architectural layering patterns (e.g., routes → controllers → services → repositories)
- Technology-specific best practices (e.g., Prisma patterns, React hooks usage)
- Error handling conventions and custom error types
- Configuration management approaches
- Testing strategies and patterns
- Integration examples with third-party services

**Sources:** [README.md:96-107](), [README.md:144-154]()

---

## Directory Structure

### Standard Skill Layout

Each skill follows a modular structure that implements the **500-line rule** for progressive disclosure:

```
.claude/skills/
├── skill-name/
│   ├── SKILL.md                    # Main entry point (<500 lines)
│   ├── resources/                   # Detailed topic files
│   │   ├── topic-1.md              # <500 lines each
│   │   ├── topic-2.md
│   │   ├── topic-3.md
│   │   └── ...
│   └── [optional supporting files]
└── skill-rules.json                # Activation configuration
```

### File Responsibilities

| File/Directory | Purpose | Size Constraint |
|----------------|---------|-----------------|
| `SKILL.md` | High-level overview, navigation, and architectural principles | <500 lines |
| `resources/*.md` | Deep-dive documentation on specific topics | <500 lines each |
| `skill-rules.json` | Pattern matching rules for auto-activation | Single JSON file |

**Sources:** [README.md:96-107](), [README.md:113-139]()

---

## The Five Production Skills

The showcase includes five production-tested skills:

| Skill | Main Lines | Resources | Technology Stack | Primary Use Case |
|-------|-----------|-----------|------------------|------------------|
| [`backend-dev-guidelines`](.claude/skills/backend-dev-guidelines/) | 304 | 12 files | Node.js, Express, Prisma, TypeScript | Backend API development with layered architecture |
| [`frontend-dev-guidelines`](.claude/skills/frontend-dev-guidelines/) | 398 | 11 files | React, MUI v7, TypeScript | Frontend development with Material-UI components |
| [`skill-developer`](.claude/skills/skill-developer/) | 426 | 7 files | Skill development patterns | Meta-skill for creating new skills |
| [`route-tester`](.claude/skills/route-tester/) | 389 | 4 files | API testing, authentication | Testing authenticated API endpoints |
| [`error-tracking`](.claude/skills/error-tracking/) | ~250 | 3 files | Sentry integration | Error monitoring and reporting |

The `backend-dev-guidelines` skill receives detailed coverage in subsequent sections as the primary reference pattern. Other skills follow similar structural principles.

**Sources:** [README.md:144-154]()

### File Structure Across All Skills

**Diagram: Modular Skill Structure Pattern**

```mermaid
graph TB
    subgraph SkillDir[".claude/skills/backend-dev-guidelines/"]
        MainFile["SKILL.md<br/>304 lines<br/>High-level architecture"]
        ResourcesDir["resources/"]
    end
    
    subgraph Resources["resources/ directory (12 files)"]
        ArchFile["architecture-overview.md"]
        AsyncFile["async-and-errors.md"]
        DBFile["database-patterns.md"]
        MiddlewareFile["middleware-guide.md"]
        ConfigFile["configuration.md"]
        ExamplesFile["complete-examples.md"]
        SentryFile["sentry-and-monitoring.md"]
        OtherFiles["+ 5 more resource files"]
    end
    
    MainFile --> ResourcesDir
    ResourcesDir --> ArchFile
    ResourcesDir --> AsyncFile
    ResourcesDir --> DBFile
    ResourcesDir --> MiddlewareFile
    ResourcesDir --> ConfigFile
    ResourcesDir --> ExamplesFile
    ResourcesDir --> SentryFile
    ResourcesDir --> OtherFiles
    
    ArchFile -.->|"References"| Layers["Routes → Controllers<br/>→ Services → Repositories"]
    AsyncFile -.->|"Defines"| ErrorClasses["AppError<br/>BadRequestError<br/>NotFoundError"]
    DBFile -.->|"Uses"| PrismaService["PrismaService.main"]
    ConfigFile -.->|"Implements"| UnifiedConfig["UnifiedConfig pattern"]
    SentryFile -.->|"Initializes"| InstrumentFile["instrument.ts"]
```

This structure pattern applies to all five skills with varying numbers of resource files. The `SKILL.md` file serves as a table of contents pointing to specific resource files for detailed information.

**Sources:** [README.md:96-107](), [README.md:144-154]()

---

## Activation Configuration

### skill-rules.json Structure

The `.claude/skills/skill-rules.json` file defines pattern matching rules for skill activation. The `skill-activation-prompt` hook reads this file to determine which skills match the current context.

**Configuration schema:**

```json
{
  "skills": [
    {
      "name": "skill-directory-name",
      "triggers": {
        "keywords": ["keyword1", "keyword2"],
        "pathPatterns": ["glob/pattern/*.ts"]
      }
    }
  ]
}
```

| Field | Type | Purpose | Example Value |
|-------|------|---------|---------------|
| `name` | string | Skill directory name | `"backend-dev-guidelines"` |
| `keywords` | string[] | Prompt content triggers | `["service", "controller", "error"]` |
| `pathPatterns` | string[] | File path glob patterns | `["backend/**/*.ts", "api/**/*.ts"]` |

### Activation Logic

Skills activate when **both** conditions match:
1. User prompt contains ≥1 keyword from `keywords` array
2. Current file path matches ≥1 pattern from `pathPatterns` array

**Example configuration for backend skill:**

```json
{
  "name": "backend-dev-guidelines",
  "triggers": {
    "keywords": [
      "service", "controller", "route", "api", "endpoint",
      "middleware", "error", "async", "database", "prisma",
      "repository", "layer", "architecture"
    ],
    "pathPatterns": [
      "backend/**/*.ts",
      "services/**/*.ts",
      "api/**/*.ts",
      "**/controllers/**/*.ts",
      "**/routes/**/*.ts"
    ]
  }
}
```

For detailed matching algorithm, see page 2.1 (Auto-Activation Pipeline).

**Sources:** [README.md:204-213](), [README.md:74-79]()

## Progressive Disclosure Implementation

### 500-Line Rule

Each skill file is constrained to approximately 500 lines to prevent context overflow:

| File Type | Max Lines | Content | Loading Strategy |
|-----------|-----------|---------|------------------|
| `SKILL.md` | ~500 | Overview, navigation, high-level patterns | Loaded immediately on skill activation |
| `resources/*.md` | ~500 each | Detailed topic documentation with examples | Loaded on-demand when topic is discussed |

### Navigation Pattern

**Diagram: Progressive Loading Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SkillMD[".claude/skills/backend-dev-guidelines/SKILL.md"]
    participant AsyncRes["resources/async-and-errors.md"]
    participant DBRes["resources/database-patterns.md"]
    
    User->>Claude: "How do I structure my backend service?"
    
    Note over Claude: skill-rules.json match triggers
    Claude->>SkillMD: Load main file
    SkillMD-->>Claude: "Architecture overview<br/>Navigation links to resources/"
    
    Claude->>User: "Use layered architecture:<br/>Routes → Controllers → Services → Repositories"
    
    User->>Claude: "Show me error handling patterns"
    
    Claude->>AsyncRes: Load resources/async-and-errors.md
    AsyncRes-->>Claude: "AppError classes<br/>asyncErrorWrapper<br/>Promise.allSettled patterns"
    
    Claude->>User: "Shows detailed error handling code"
    
    User->>Claude: "What about database transactions?"
    
    Claude->>DBRes: Load resources/database-patterns.md
    DBRes-->>Claude: "PrismaService usage<br/>Transaction patterns<br/>Repository pattern"
    
    Claude->>User: "Shows Prisma transaction examples"
```

The main `SKILL.md` contains navigation pointers:

```markdown
## Error Handling Patterns
For detailed async/await and custom error classes:
👉 See `resources/async-and-errors.md`

## Database Access
For Prisma patterns and repository architecture:
👉 See `resources/database-patterns.md`
```

This allows Claude to understand available topics without loading all content immediately.

**Sources:** [README.md:213-224](), [README.md:96-107]()

## backend-dev-guidelines Skill

The `backend-dev-guidelines` skill provides Express + Prisma + TypeScript patterns derived from production microservices. It consists of a 304-line main file and 12 resource files covering architecture, error handling, database patterns, middleware, configuration, testing, and monitoring.

### Skill File Locations

```
.claude/skills/backend-dev-guidelines/
├── SKILL.md                           (304 lines)
└── resources/
    ├── architecture-overview.md
    ├── async-and-errors.md
    ├── complete-examples.md
    ├── configuration.md
    ├── database-patterns.md
    ├── middleware-guide.md
    ├── sentry-and-monitoring.md
    └── [5 additional resource files]
```

**Sources:** [README.md:144-154]()

### Layered Architecture

The skill defines a four-layer architecture pattern for backend services:

**Diagram: Backend Layering Pattern**

```mermaid
graph TB
    Routes["Routes Layer<br/>app.use('/api/users', userRoutes)"]
    Controllers["Controllers Layer<br/>UserController.getById()"]
    Services["Services Layer<br/>UserService.getUserById()"]
    Repositories["Repositories Layer<br/>UserRepository.findById()"]
    Prisma["PrismaService.main"]
    Database[("Database")]
    
    Routes --> Controllers
    Controllers --> Services
    Services --> Repositories
    Repositories --> Prisma
    Prisma --> Database
    
    Routes -.->|"Express routing"| RouteFiles["routes/userRoutes.ts"]
    Controllers -.->|"Request/response"| ControllerFiles["controllers/UserController.ts"]
    Services -.->|"Business logic"| ServiceFiles["services/UserService.ts"]
    Repositories -.->|"Data access"| RepoFiles["repositories/UserRepository.ts"]
```

### Layer Responsibilities

| Layer | File Pattern | Responsibilities | Example Methods |
|-------|--------------|------------------|-----------------|
| **Routes** | `routes/*.ts` | Express route definitions, HTTP method mapping | `router.get('/:id', UserController.getById)` |
| **Controllers** | `controllers/*.ts` | Request parsing, response formatting, validation | `getById(req, res, next)` |
| **Services** | `services/*.ts` | Business logic, orchestration, transactions | `getUserById(id: string)` |
| **Repositories** | `repositories/*.ts` | Database queries, Prisma operations | `findById(id: string)` |

The skill documents service maturity levels:
- **Email service**: ✅ Mature implementation following all patterns
- **Form service**: ⚠️ Transitioning from anti-patterns to clean architecture

This layering is referenced in `.claude/skills/backend-dev-guidelines/resources/architecture-overview.md`.

**Sources:** [README.md:144-154]()

### Async and Error Handling

The skill defines custom error classes and async error handling patterns.

**Diagram: Error Class Hierarchy**

```mermaid
classDiagram
    class AppError {
        +statusCode: number
        +message: string
        +constructor(message, statusCode)
    }
    
    class BadRequestError {
        +statusCode: 400
        +constructor(message)
    }
    
    class NotFoundError {
        +statusCode: 404
        +constructor(resource, id)
    }
    
    class UnauthorizedError {
        +statusCode: 401
        +constructor(message)
    }
    
    class ConflictError {
        +statusCode: 409
        +constructor(resource, field)
    }
    
    AppError <|-- BadRequestError
    AppError <|-- NotFoundError
    AppError <|-- UnauthorizedError
    AppError <|-- ConflictError
```

### Error Handling Utilities

| Utility | Purpose | Usage Location |
|---------|---------|----------------|
| `asyncErrorWrapper` | Wraps async route handlers to catch errors | `routes/*.ts` |
| `Promise.allSettled` | Parallel operations with error isolation | `services/*.ts` |
| Global error handler | Express error middleware | `app.ts` or `server.ts` |

The skill provides patterns for:
- Custom `AppError` base class with HTTP status codes
- Specific error subclasses: `BadRequestError`, `NotFoundError`, `UnauthorizedError`, `ConflictError`
- `asyncErrorWrapper` utility for route handler error propagation
- `Promise.allSettled` patterns for parallel operations

Error handling details are in `.claude/skills/backend-dev-guidelines/resources/async-and-errors.md`.

**Sources:** [README.md:144-154]()

### Database Patterns

The skill documents Prisma usage patterns and the Repository pattern.

**Diagram: Repository Pattern with Prisma**

```mermaid
graph TB
    Service["UserService<br/>Business logic layer"]
    Repo["UserRepository<br/>Data access layer"]
    PrismaService["PrismaService.main<br/>Singleton Prisma client"]
    DB[("PostgreSQL Database")]
    
    Service --> Repo
    Repo --> PrismaService
    PrismaService --> DB
    
    Repo -.->|"Uses"| RepoInterface["IUserRepository interface<br/>findById()<br/>create()<br/>update()<br/>delete()"]
    
    Repo -.->|"Implements"| QueryMethods["Query optimization:<br/>- select vs include<br/>- N+1 prevention<br/>- Transaction patterns"]
    
    PrismaService -.->|"Manages"| Connection["Connection pooling<br/>Error handling<br/>Type generation"]
```

### Key Prisma Patterns

| Pattern | Purpose | File Reference |
|---------|---------|----------------|
| `PrismaService.main` | Singleton Prisma client accessor | `services/PrismaService.ts` |
| Repository interface | Abstract data access contracts | `repositories/interfaces/` |
| Transaction handling | Multi-operation atomicity | `repositories/*.ts` |
| Query optimization | `select` vs `include`, eager loading | All repository files |
| Error transformation | Prisma errors → AppError subclasses | Repository error handlers |

The skill covers:
- `PrismaService.main` singleton pattern for database client
- Repository pattern abstraction over Prisma operations
- Transaction patterns using `prisma.$transaction()`
- Query optimization with `select` and `include`
- N+1 query prevention strategies
- Prisma error handling and transformation

Database patterns are documented in `.claude/skills/backend-dev-guidelines/resources/database-patterns.md`.

**Sources:** [README.md:144-154]()

### Middleware Patterns

The skill defines middleware execution order and common middleware implementations.

**Diagram: Middleware Execution Flow**

```mermaid
sequenceDiagram
    participant Request
    participant Logging["Logging Middleware"]
    participant SSO["SSO Auth Middleware"]
    participant Audit["Audit Middleware<br/>(AsyncLocalStorage)"]
    participant Route["Route Handler"]
    participant ErrorHandler["Error Handler"]
    
    Request->>Logging: Incoming request
    Logging->>SSO: Log request details
    SSO->>SSO: Validate JWT token
    SSO->>Audit: Set req.user
    Audit->>Audit: Store user in AsyncLocalStorage
    Audit->>Route: Call next()
    
    alt Success
        Route->>Audit: Return response
        Audit->>SSO: Log action to audit trail
        SSO->>Logging: Continue
        Logging->>Request: Send response
    else Error
        Route->>ErrorHandler: Throw error
        ErrorHandler->>Request: Send error response
    end
```

### Middleware Types

| Middleware | Purpose | Implementation File |
|------------|---------|-------------------|
| Logging | Request/response logging | `middleware/logging.ts` |
| SSO Authentication | JWT validation, user context | `middleware/auth.ts` |
| Audit tracking | User action logging with `AsyncLocalStorage` | `middleware/audit.ts` |
| Error boundary | Global error handler | `middleware/errorHandler.ts` |

The skill documents:
- Middleware execution order and placement
- SSO authentication with JWT validation
- Audit middleware using `AsyncLocalStorage` for user context
- Global error boundary implementation
- Custom middleware creation patterns

Middleware patterns are in `.claude/skills/backend-dev-guidelines/resources/middleware-guide.md`.

**Sources:** [README.md:144-154]()

### Configuration Management

The skill defines the `UnifiedConfig` pattern for centralized configuration.

**Diagram: Configuration Precedence Chain**

```mermaid
graph LR
    ConfigIni["config.ini file<br/>Highest priority"]
    ProcessEnv["process.env<br/>Medium priority"]
    Defaults["Default values<br/>Lowest priority"]
    UnifiedConfig["UnifiedConfig object<br/>Type-safe access"]
    Application["Application code"]
    
    ConfigIni -->|"Overrides"| ProcessEnv
    ProcessEnv -->|"Overrides"| Defaults
    
    Defaults --> UnifiedConfig
    ProcessEnv --> UnifiedConfig
    ConfigIni --> UnifiedConfig
    
    UnifiedConfig --> Application
    
    Application -.->|"❌ Never access"| DirectEnv["Direct process.env usage"]
    Application -.->|"✅ Always use"| UnifiedConfig
```

### Configuration Pattern Details

| Component | Purpose | Example Usage |
|-----------|---------|---------------|
| `config.ini` | Local configuration file (git-ignored) | `DATABASE_URL=postgresql://...` |
| `UnifiedConfig` | Centralized configuration object | `UnifiedConfig.database.url` |
| Type definitions | Configuration schema interface | `interface IConfig { database: {...} }` |
| Default values | Fallback configuration | `port: process.env.PORT ?? 3000` |

The skill enforces:
- **UnifiedConfig pattern**: Centralized configuration object
- **Precedence chain**: `config.ini` → `process.env` → defaults
- **Type safety**: Configuration schema with interfaces
- **Anti-pattern**: ❌ Direct `process.env` access in application code
- **Migration strategy**: Refactoring from direct environment variable usage

Configuration patterns are in `.claude/skills/backend-dev-guidelines/resources/configuration.md`.

**Sources:** [README.md:144-154]()

### Complete Examples

The skill provides end-to-end examples showing all layers working together.

**Example: User Management Implementation**

| Layer | Class/File | Key Methods |
|-------|------------|-------------|
| Route | `routes/userRoutes.ts` | `router.get('/:id', UserController.getById)` |
| Controller | `controllers/UserController.ts` | `getById(req, res, next)` with Zod validation |
| Service | `services/UserService.ts` | `getUserById(id: string)` with business logic |
| Repository | `repositories/UserRepository.ts` | `findById(id: string)` with Prisma query |

### Example Components

The complete examples demonstrate:
- **UserController**: Request validation with Zod schemas, response formatting
- **UserService**: Business logic, error handling, service orchestration
- **UserRepository**: Prisma queries, data access abstraction, error transformation
- **Dependency injection**: Constructor-based DI for testability
- **Refactoring examples**: Anti-patterns → clean architecture migration

Complete examples are in `.claude/skills/backend-dev-guidelines/resources/complete-examples.md`.

**Sources:** [README.md:144-154]()

### Sentry and Monitoring

The skill documents Sentry v8 integration for error tracking and performance monitoring.

**Diagram: Sentry Integration Architecture**

```mermaid
graph TB
    InstrumentFile["instrument.ts<br/>Sentry initialization"]
    AppEntry["app.ts or server.ts<br/>Application entry point"]
    
    ErrorHandler["Error handler middleware"]
    Controllers["Controller methods"]
    Services["Service methods"]
    CronJobs["Cron job handlers"]
    
    InstrumentFile -->|"Must import first"| AppEntry
    
    AppEntry --> Controllers
    AppEntry --> Services
    AppEntry --> CronJobs
    
    Controllers -->|"Errors captured"| SentryCapture["Sentry.captureException()"]
    Services -->|"Errors captured"| SentryCapture
    CronJobs -->|"Monitored"| SentryCheckIn["Sentry.withCheckIn()"]
    
    ErrorHandler --> SentryCapture
    
    SentryCapture --> SentryDashboard["Sentry Dashboard"]
    SentryCheckIn --> SentryDashboard
```

### Sentry Integration Points

| Component | File | Purpose |
|-----------|------|---------|
| Initialization | `instrument.ts` | Sentry SDK initialization (must be first import) |
| Error capture | Controllers, services | `Sentry.captureException()` in catch blocks |
| Performance | API routes | `Sentry.startTransaction()` for monitoring |
| Cron monitoring | Scheduled jobs | `Sentry.withCheckIn()` for job tracking |
| PII protection | Configuration | Strip sensitive data from error contexts |

The skill covers:
- `instrument.ts` initialization file (must be imported first)
- Error capture across all application layers
- Performance monitoring with transactions
- Cron job monitoring with check-ins
- PII protection in error contexts
- Custom contexts and tags for debugging

Sentry integration is documented in `.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md`.

**Sources:** [README.md:144-154]()

---

## Skill Customization for Project Integration

When integrating skills into a new project, the primary customization point is the `pathPatterns` array in `skill-rules.json`. This allows skills to activate for your specific project structure.

### Common Project Structure Patterns

| Project Type | Example pathPatterns | Use Case |
|--------------|---------------------|----------|
| Monorepo with named packages | `["packages/backend/**/*.ts", "packages/api/**/*.ts"]` | pnpm/yarn workspaces with package naming |
| Nx monorepo | `["apps/api/**/*.ts", "apps/backend/**/*.ts", "libs/shared/**/*.ts"]` | Nx workspace structure |
| Single application | `["src/**/*.ts", "api/**/*.ts", "server/**/*.ts"]` | Non-monorepo Node.js app |
| Services-based monorepo | `["services/user-service/**/*.ts", "services/*/src/**/*.ts"]` | Microservices architecture |

### Customization Example

**Original (showcase structure):**
```json
{
  "name": "backend-dev-guidelines",
  "triggers": {
    "pathPatterns": [
      "backend/**/*.ts",
      "services/**/*.ts"
    ]
  }
}
```

**Customized (user's monorepo):**
```json
{
  "name": "backend-dev-guidelines",
  "triggers": {
    "pathPatterns": [
      "packages/api-gateway/**/*.ts",
      "packages/user-service/**/*.ts",
      "packages/order-service/**/*.ts",
      "packages/shared-utils/**/*.ts"
    ]
  }
}
```

The `keywords` array typically requires no customization, as domain terms (like "service", "controller", "error") are universal across projects.

**Sources:** [README.md:253-261](), [README.md:276-279]()

---

## Skill vs Agent vs Command Comparison

Understanding when to use each component type helps determine if skills are the right solution for a particular need.

| Aspect | Skills | Agents | Commands |
|--------|--------|--------|----------|
| **Activation** | Automatic via hooks and `skill-rules.json` | Manual invocation via `claude --agent` | Manual invocation via `/command` |
| **Purpose** | Provide context and guidelines | Execute autonomous tasks | Perform specific actions |
| **Duration** | Persist throughout development session | Complete task and exit | Execute and return result |
| **Interactivity** | Referenced during conversation | Minimal user interaction during execution | User triggers, command completes |
| **Context** | Available for Claude to reference | Agent has own isolated context | Executes in current context |
| **Example Use** | "Use layered architecture for services" | "Fix all TypeScript errors in project" | "Generate dev docs for current task" |
| **Storage** | [`.claude/skills/`]() | [`.claude/agents/`]() | [`.claude/commands/`]() |

### When to Create a Skill

Create a skill when you need:
- Persistent architectural guidance across multiple development sessions
- Context-aware suggestions based on file location or prompt content
- Progressive disclosure of complex topics (main overview + detailed resources)
- Consistency enforcement for team conventions
- Technology-specific best practices

### When NOT to Create a Skill

Use other components when you need:
- **One-time task execution** → Use an agent
- **Specific action on command** → Use a slash command  
- **Event-driven validation** → Use a hook
- **Interactive troubleshooting** → Use an agent with conversation capability

**Sources:** [README.md:144-199](), [README.md:11-19]()

---

## Integration References

For step-by-step integration of skills into your project:
- Setting up skill activation: [Phase 1: Essential Hooks](#7.1)
- Adding your first skill: [Phase 2: First Skill](#7.2)
- Customizing path patterns: [Customization Reference](#7.6)
- Tech stack adaptation strategies: [Tech Stack Adaptation](#7.5)

For understanding the auto-activation mechanism:
- Pattern matching details: [Auto-Activation Pipeline](#2.1)
- Hook implementation: [skill-activation-prompt](#3.1.1)

For individual skill documentation:
- Backend patterns: [backend-dev-guidelines](#4.1)
- Other available skills: [Other Skills](#4.2)

**Sources:** [README.md:263-290](), [README.md:352-359]()

---

# Page: backend-dev-guidelines

# backend-dev-guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md](.claude/skills/backend-dev-guidelines/resources/architecture-overview.md)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

The `backend-dev-guidelines` skill provides production-tested patterns for building Node.js backend services using Express, TypeScript, and Prisma. This skill contains a main overview file plus 12 resource files covering architecture, error handling, database patterns, middleware, configuration, and testing.

This page introduces the skill structure and activation mechanism. For detailed pattern documentation, see:
- [Layered Architecture](#4.1.1) - ROUTES → CONTROLLERS → SERVICES → REPOSITORIES pattern
- [Async and Error Handling](#4.1.2) - Error boundaries and custom error types
- [Database Patterns](#4.1.3) - Prisma usage and repository pattern
- [Middleware Patterns](#4.1.4) - Authentication and audit middleware
- [Configuration Management](#4.1.5) - UnifiedConfig pattern
- [Complete Examples](#4.1.6) - End-to-end controller/service/repository examples

For other skills in the system, see [Other Skills](#4.2).

---

## Skill Structure

The `backend-dev-guidelines` skill follows the progressive disclosure pattern to prevent context overflow.

### File Organization

**Skill Structure Diagram**

```mermaid
graph TB
    subgraph ".claude/skills/backend-dev-guidelines/"
        Main["SKILL.md<br/>304 lines<br/>Overview + Navigation"]
        
        subgraph "resources/ directory"
            R1["architecture-overview.md<br/>Layered architecture"]
            R2["routing-and-controllers.md<br/>Routes and controllers"]
            R3["services-and-repositories.md<br/>Services and repositories"]
            R4["async-and-errors.md<br/>Error handling"]
            R5["database-patterns.md<br/>Prisma operations"]
            R6["middleware-guide.md<br/>Middleware patterns"]
            R7["configuration-guide.md<br/>Config management"]
            R8["dependency-injection.md<br/>DI patterns"]
            R9["testing.md<br/>Test strategies"]
            R10["validation.md<br/>Zod validation"]
            R11["typescript.md<br/>TypeScript patterns"]
            R12["sentry-integration.md<br/>Error tracking"]
        end
    end
    
    Main --> R1
    Main --> R2
    Main --> R3
    Main --> R4
    Main --> R5
    Main --> R6
    Main --> R7
    Main --> R8
    Main --> R9
    Main --> R10
    Main --> R11
    Main --> R12
```

Sources: [README.md:149](), [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:1-452]()

### Loading Pattern

| Phase | File Loaded | Purpose | Lines |
|-------|-------------|---------|-------|
| 1. Initial | `SKILL.md` | High-level overview and navigation | 304 |
| 2. On-demand | `resources/{topic}.md` | Detailed patterns for specific topic | <500 each |
| 3. Incremental | Additional resources | Load only when user asks for more details | <500 each |

Claude loads the main `SKILL.md` file first, which provides navigation links to resource files. Detailed resource files are loaded only when needed, preventing context overflow.

Sources: [README.md:94-107]()

---

## Tech Stack Coverage

The skill targets the following technology stack:

| Technology | Purpose | Version Guidance |
|------------|---------|------------------|
| **Node.js** | Runtime environment | Modern versions with async/await |
| **Express** | Web framework | 4.x+ |
| **TypeScript** | Type safety | 4.x+ with strict mode |
| **Prisma** | ORM | 4.x+ with MySQL/PostgreSQL |
| **Zod** | Runtime validation | For request/response validation |
| **Sentry** | Error tracking | Integration patterns provided |

The patterns are framework-specific but the architectural concepts (layering, separation of concerns) transfer to other stacks.

Sources: [README.md:47](), [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:1-5]()

---

## Layered Architecture Pattern

The core pattern taught by this skill is the four-layer architecture that separates HTTP concerns from business logic.

**Layered Architecture Diagram**

```mermaid
graph TB
    HTTP["HTTP Request<br/>POST /api/users"]
    
    Routes["ROUTES Layer<br/>userRoutes.ts<br/>Route definitions<br/>Middleware registration"]
    
    Controllers["CONTROLLERS Layer<br/>UserController.ts<br/>Request/response handling<br/>Input validation"]
    
    Services["SERVICES Layer<br/>userService.ts<br/>Business logic<br/>Orchestration"]
    
    Repos["REPOSITORIES Layer<br/>UserRepository.ts<br/>Data access<br/>Prisma operations"]
    
    DB["Database<br/>MySQL/PostgreSQL"]
    
    HTTP --> Routes
    Routes --> Controllers
    Controllers --> Services
    Services --> Repos
    Repos --> DB
```

Sources: [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:16-61]()

### Layer Responsibilities

**Routes Layer** ([architecture-overview.md:364-371]()):
- Register routes with Express
- Apply middleware (authentication, audit)
- Delegate to controller methods
- NO business logic

**Controllers Layer** ([architecture-overview.md:372-380]()):
- Parse request parameters
- Validate input with Zod schemas
- Call service methods
- Format responses
- Handle errors

**Services Layer** ([architecture-overview.md:381-388]()):
- Implement business logic
- Enforce business rules
- Orchestrate multiple repositories
- Manage transactions
- No HTTP knowledge

**Repositories Layer** ([architecture-overview.md:389-396]()):
- Abstract Prisma operations
- Construct optimized queries
- Handle database errors
- Implement caching

Sources: [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:362-396]()

---

## Skill Activation

The `backend-dev-guidelines` skill activates automatically via the skill-activation-prompt hook and pattern matching in `skill-rules.json`.

**Activation Flow Diagram**

```mermaid
sequenceDiagram
    participant User
    participant Hook as skill-activation-prompt
    participant Rules as skill-rules.json
    participant FS as File System
    participant Skill as backend-dev-guidelines
    
    User->>Hook: "Add error handling to userService.ts"
    Hook->>FS: Get current file path
    FS-->>Hook: backend/services/userService.ts
    
    Hook->>Rules: Load trigger rules
    Rules-->>Hook: backend-dev-guidelines patterns
    
    Note over Hook: Match "error handling" keyword
    Note over Hook: Match "backend/**/*.ts" path pattern
    
    Hook->>Skill: Load SKILL.md
    Skill-->>Hook: High-level guidance
    
    Hook->>User: "💡 backend-dev-guidelines activated<br/>See resources/async-and-errors.md"
    
    alt User needs details
        User->>Hook: "Show error handling patterns"
        Hook->>Skill: Load resources/async-and-errors.md
        Skill-->>User: Detailed error patterns
    end
```

Sources: README.md, Diagram 3 from provided context

### Trigger Patterns

The skill activates when BOTH conditions match:

**1. Keyword Matching** (in user prompt):
- "express", "route", "controller", "service", "repository"
- "middleware", "prisma", "database"
- "error handling", "async", "validation"
- "backend", "api", "endpoint"

**2. File Pattern Matching** (current file context):
- `backend/**/*.ts`
- `services/**/*.ts`
- `api/**/*.ts`
- `server/**/*.ts`

These patterns are configured in `.claude/skills/skill-rules.json`.

Sources: [README.md:72-80]()

---

## Resource Files Overview

Each resource file covers a specific topic in depth (<500 lines each).

| Resource File | Topic | Key Patterns |
|--------------|-------|--------------|
| `architecture-overview.md` | System architecture | Four-layer pattern, request lifecycle, separation of concerns |
| `routing-and-controllers.md` | Routes and controllers | Express router setup, controller base classes, route organization |
| `services-and-repositories.md` | Business logic layer | Service patterns, repository pattern, dependency injection |
| `async-and-errors.md` | Error handling | AppError classes, asyncErrorWrapper, global error boundary |
| `database-patterns.md` | Prisma operations | Query optimization, transactions, N+1 prevention, error handling |
| `middleware-guide.md` | Middleware patterns | SSOMiddleware, auditMiddleware with AsyncLocalStorage, ordering |
| `configuration-guide.md` | Config management | UnifiedConfig pattern, config.ini vs process.env, validation |
| `dependency-injection.md` | DI patterns | Constructor injection, service composition, testability |
| `testing.md` | Testing strategies | Unit tests, integration tests, mocking patterns |
| `validation.md` | Input validation | Zod schemas, runtime validation, error messages |
| `typescript.md` | TypeScript patterns | Strict mode, type safety, generics, utility types |
| `sentry-integration.md` | Error tracking | Sentry setup, context breadcrumbs, error reporting |

Each file is loaded on-demand based on user questions.

Sources: [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:1-5](), [README.md:154]()

---

## Request Lifecycle Example

This diagram bridges natural language concepts to actual code entities in a typical backend service.

**Complete Request Flow**

```mermaid
graph LR
    Client["Client<br/>POST /api/users<br/>{email, name}"]
    
    Router["userRoutes.ts<br/>router.post('/users', ...)"]
    
    Auth["SSOMiddleware.verifyLoginStatus<br/>Authentication check"]
    
    Audit["auditMiddleware<br/>AsyncLocalStorage context"]
    
    Controller["UserController.create()<br/>Zod validation<br/>userService.create()"]
    
    Service["userService.create()<br/>Business rules<br/>userRepository.create()"]
    
    Repo["UserRepository.create()<br/>PrismaService.main.user.create()"]
    
    Prisma["PrismaService.main<br/>Database connection"]
    
    DB[("MySQL Database<br/>users table")]
    
    Client --> Router
    Router --> Auth
    Auth --> Audit
    Audit --> Controller
    Controller --> Service
    Service --> Repo
    Repo --> Prisma
    Prisma --> DB
```

Sources: [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:88-120]()

### Code Entity Mapping

| Concept | Code Entity | File Location |
|---------|-------------|---------------|
| Route definition | `router.post('/users', ...)` | `userRoutes.ts` |
| Authentication | `SSOMiddleware.verifyLoginStatus` | `middleware/SSOMiddleware.ts` |
| Audit tracking | `auditMiddleware` | `middleware/auditMiddleware.ts` |
| Controller method | `UserController.create(req, res)` | `controllers/UserController.ts` |
| Service method | `userService.create(data)` | `services/userService.ts` |
| Repository method | `UserRepository.create(data)` | `repositories/UserRepository.ts` |
| Prisma client | `PrismaService.main.user.create()` | `database/PrismaService.ts` |

Sources: [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:399-442]()

---

## Directory Structure

The skill teaches a specific directory structure that enforces separation of concerns.

**Directory Organization**

```mermaid
graph TB
    subgraph "src/"
        Controllers["controllers/<br/>BaseController.ts<br/>UserController.ts<br/>PostController.ts"]
        
        Services["services/<br/>userService.ts<br/>postService.ts<br/>emailService.ts"]
        
        Repos["repositories/<br/>UserRepository.ts<br/>PostRepository.ts"]
        
        Routes["routes/<br/>userRoutes.ts<br/>postRoutes.ts<br/>index.ts"]
        
        Middleware["middleware/<br/>errorBoundary.ts<br/>auditMiddleware.ts<br/>SSOMiddleware.ts"]
        
        Config["config/<br/>unifiedConfig.ts<br/>database.ts"]
        
        Types["types/<br/>user.types.ts<br/>post.types.ts<br/>api.types.ts"]
        
        Database["database/<br/>PrismaService.ts<br/>migrations/"]
    end
    
    Routes -.-> Controllers
    Controllers -.-> Services
    Services -.-> Repos
    Repos -.-> Database
```

Sources: [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:210-311]()

### Directory Rationale

| Directory | Purpose | Naming Convention |
|-----------|---------|-------------------|
| `controllers/` | HTTP request/response handling | `{Feature}Controller.ts` (PascalCase) |
| `services/` | Business logic and orchestration | `{feature}Service.ts` (camelCase or PascalCase) |
| `repositories/` | Data access abstraction | `{Entity}Repository.ts` (PascalCase) |
| `routes/` | Route registration only | `{feature}Routes.ts` (camelCase) |
| `middleware/` | Cross-cutting concerns | `{name}.ts` (camelCase) |
| `config/` | Configuration management | `unifiedConfig.ts`, etc. |
| `types/` | TypeScript definitions | `{feature}.types.ts` |
| `database/` | Database connection and migrations | `PrismaService.ts` |

Sources: [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:213-311]()

---

## When to Use This Skill

### Compatible Projects

The skill is most valuable for:

✅ **Express-based APIs** - Direct application of patterns  
✅ **TypeScript backends** - Type safety patterns included  
✅ **Prisma projects** - Database patterns are Prisma-specific  
✅ **Microservices** - Patterns scale to multiple services  
✅ **Monorepo structures** - Directory patterns work well in monorepos  

### Adaptation Required

The skill can be adapted for:

⚠️ **Different ORMs** (TypeORM, Sequelize) - Repository pattern transfers, specific queries don't  
⚠️ **Different frameworks** (NestJS, Fastify) - Architectural concepts transfer, routing patterns don't  
⚠️ **Other databases** (MongoDB, PostgreSQL) - Transaction patterns may differ  

For adaptation strategies, see [Tech Stack Adaptation](#7.5).

Sources: [README.md:254-261]()

---

## Integration with Auto-Activation

The skill works seamlessly with the skill-activation-prompt hook to suggest itself at the right time.

### Activation Scenarios

| Scenario | Trigger | Result |
|----------|---------|--------|
| Editing `backend/services/userService.ts` | File path pattern match | Skill suggested on any backend question |
| Prompt: "Add error handling" | Keyword match | Skill suggests `async-and-errors.md` resource |
| Prompt: "How do I structure routes?" | Keyword match | Skill suggests `routing-and-controllers.md` resource |
| Editing `api/controllers/PostController.ts` | File path pattern match | Skill suggested for controller questions |
| Prompt: "Database query optimization" | Keyword match | Skill suggests `database-patterns.md` resource |

The hook analyzes both the current file context and the user's prompt to determine relevance.

Sources: [README.md:204-213]()

---

## Skill Dependencies

The `backend-dev-guidelines` skill has no runtime dependencies. However, it integrates with other system components:

**Integration Points**

```mermaid
graph TB
    Skill["backend-dev-guidelines<br/>SKILL.md + 12 resources"]
    
    Hook["skill-activation-prompt<br/>Auto-activation hook"]
    
    Rules["skill-rules.json<br/>Trigger configuration"]
    
    Agent["auto-error-resolver<br/>TypeScript error fixing"]
    
    Command["/dev-docs<br/>Documentation generation"]
    
    Hook --> Rules
    Rules --> Skill
    Skill -.->|"Validates code against"| Agent
    Skill -.->|"Patterns documented in"| Command
```

Sources: [README.md:204-213](), Diagram 1 from provided context

### Related Components

- **skill-activation-prompt hook** - Triggers skill based on context (see [skill-activation-prompt](#3.1.1))
- **skill-rules.json** - Configuration file defining activation patterns (see [Configuration Files](#8))
- **auto-error-resolver agent** - Applies patterns from this skill when fixing errors (see [auto-error-resolver](#5.1))
- **/dev-docs command** - Documents patterns taught by this skill (see [Commands System](#6))

---

## Customization

### Path Patterns

The skill's file path patterns in `skill-rules.json` should be customized for your project structure:

| Project Structure | Recommended Pattern |
|-------------------|---------------------|
| Monorepo with services | `services/*/src/**/*.ts` |
| Monorepo with packages | `packages/backend-*/src/**/*.ts` |
| Single backend app | `src/**/*.ts` |
| Nx workspace | `apps/*/src/**/*.ts` |
| Separated by feature | `features/*/backend/**/*.ts` |

For detailed customization guidance, see [Customization Reference](#7.6).

Sources: [README.md:254-261]()

### Content Adaptation

If your tech stack differs from Express/Prisma:

**Keep:**
- Layered architecture concepts
- Separation of concerns principles
- Directory organization rationale
- Testing strategies
- Error handling philosophy

**Replace:**
- Framework-specific routing code
- ORM-specific database patterns
- Middleware implementation details
- Validation library examples

Sources: [README.md:254-261]()

---

## Common Usage Patterns

Based on production usage, these are the most common ways developers interact with this skill:

### 1. Architecture Questions

**User:** "How should I structure my new backend service?"  
**Skill loads:** `SKILL.md` → suggests `architecture-overview.md`  
**Result:** Four-layer pattern with examples

### 2. Error Handling

**User:** "Add error handling to userService.ts"  
**Skill loads:** `SKILL.md` → suggests `async-and-errors.md`  
**Result:** AppError classes and asyncErrorWrapper pattern

### 3. Database Operations

**User:** "How do I prevent N+1 queries in Prisma?"  
**Skill loads:** `SKILL.md` → suggests `database-patterns.md`  
**Result:** Include/select optimization patterns

### 4. Middleware Setup

**User:** "Set up authentication middleware"  
**Skill loads:** `SKILL.md` → suggests `middleware-guide.md`  
**Result:** SSOMiddleware implementation and ordering

### 5. Complete Examples

**User:** "Show me a complete CRUD example"  
**Skill loads:** `SKILL.md` → suggests `complete-examples.md` (see [Complete Examples](#4.1.6))  
**Result:** End-to-end UserController + UserService + UserRepository

Sources: [README.md:204-213]()

---

## Maintenance and Updates

The skill contains production-tested patterns extracted from 6 months of real-world usage across 6 microservices.

### Evolution Strategy

| Change Type | Approach |
|-------------|----------|
| New patterns | Add new resource file (keep <500 lines) |
| Framework updates | Update specific resource files, not entire skill |
| Deprecated patterns | Mark in SKILL.md, move to archive section |
| Bug fixes | Update specific resource file |

### Version Guidance

The patterns in this skill are tested with:
- Express 4.x
- TypeScript 4.x+
- Prisma 4.x+
- Node.js 16+

For newer versions, the architectural patterns remain valid even if specific APIs change.

Sources: [README.md:82-91]()

---

# Page: Layered Architecture

# Layered Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md](.claude/skills/backend-dev-guidelines/resources/architecture-overview.md)

</details>



## Purpose and Scope

This document details the four-layer architecture pattern (ROUTES → CONTROLLERS → SERVICES → REPOSITORIES) used in the backend microservices referenced by the `backend-dev-guidelines` skill. It covers separation of concerns, layer responsibilities, request lifecycle, and provides real-world examples from mature (Email service) and transitioning (Form service) implementations.

For async error handling patterns used within this architecture, see [Async and Error Handling](#4.1.2). For database-specific patterns in the Repository layer, see [Database Patterns](#4.1.3). For middleware execution within the Routes layer, see [Middleware Patterns](#4.1.4).

---

## The Four-Layer Pattern

**Architecture Overview Diagram**

```mermaid
graph TB
    HTTP["HTTP Request<br/>(POST /api/users)"]
    
    Routes["Layer 1: ROUTES<br/>userRoutes.ts<br/>Route definitions only"]
    Controllers["Layer 2: CONTROLLERS<br/>UserController.ts<br/>Request/response handling"]
    Services["Layer 3: SERVICES<br/>userService.ts<br/>Business logic"]
    Repositories["Layer 4: REPOSITORIES<br/>UserRepository.ts<br/>Data access"]
    
    Database["MySQL Database<br/>(via Prisma)"]
    
    HTTP --> Routes
    Routes --> Controllers
    Controllers --> Services
    Services --> Repositories
    Repositories --> Database
    
    Routes -.->|"Applies"| Middleware["Middleware<br/>SSOMiddleware<br/>auditMiddleware"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:16-61]()

This architecture enforces strict separation of concerns across four layers. Each layer has a single responsibility and communicates only with adjacent layers. Routes delegate to Controllers, Controllers call Services, Services use Repositories. No layer skipping is permitted.

### Why This Architecture?

| Benefit | Explanation |
|---------|-------------|
| **Testability** | Each layer mocks dependencies in adjacent layers. Business logic tested without HTTP. Database logic tested without business rules. |
| **Maintainability** | Changes isolated to specific layers. Bug in validation? Check Controller. Bug in business rule? Check Service. |
| **Reusability** | Services callable from routes, cron jobs, scripts. Business logic not tied to HTTP. |
| **Scalability** | Clear patterns for adding endpoints. Consistent structure across services. |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:63-84]()

---

## Layer Responsibilities

**Layer Responsibility Matrix**

```mermaid
graph LR
    subgraph "Layer 1: ROUTES"
        R1["Route definitions"]
        R2["Middleware registration"]
        R3["Controller delegation"]
        R4["❌ NO business logic"]
    end
    
    subgraph "Layer 2: CONTROLLERS"
        C1["Request parsing"]
        C2["Input validation (Zod)"]
        C3["Service calls"]
        C4["Response formatting"]
        C5["❌ NO business logic"]
    end
    
    subgraph "Layer 3: SERVICES"
        S1["Business logic"]
        S2["Business rules"]
        S3["Repository orchestration"]
        S4["Transaction management"]
        S5["❌ NO HTTP knowledge"]
    end
    
    subgraph "Layer 4: REPOSITORIES"
        P1["Prisma operations"]
        P2["Query construction"]
        P3["Database error handling"]
        P4["❌ NO business logic"]
    end
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:362-396]()

### Layer 1: Routes

**Purpose:** Register routes with Express, apply middleware, delegate to controllers.

**Allowed:**
- Route definitions (`router.post('/users', ...)`)
- Middleware registration (`SSOMiddleware.verifyLoginStatus`)
- Controller method delegation (`(req, res) => userController.create(req, res)`)

**Forbidden:**
- Business logic
- Database operations
- Validation logic (should be in Controller)

**Example:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:399-406]()

```typescript
// userRoutes.ts
router.post('/users',
    SSOMiddleware.verifyLoginStatus,
    auditMiddleware,
    (req, res) => userController.create(req, res)
);
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:364-371]()

### Layer 2: Controllers

**Purpose:** Handle HTTP request/response concerns, validate input, call services, format responses.

**Allowed:**
- Parse request parameters, body, query strings
- Input validation using Zod schemas
- Call service methods
- Format success/error responses
- Set HTTP status codes

**Forbidden:**
- Business logic (belongs in Services)
- Database operations (belongs in Repositories)

**Example:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:409-419]()

```typescript
// UserController.ts
async create(req: Request, res: Response): Promise<void> {
    try {
        const validated = createUserSchema.parse(req.body);
        const user = await this.userService.create(validated);
        this.handleSuccess(res, user, 'User created');
    } catch (error) {
        this.handleError(error, res, 'create');
    }
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:372-380]()

### Layer 3: Services

**Purpose:** Implement business logic, enforce business rules, orchestrate repositories.

**Allowed:**
- Business logic and business rules
- Orchestrate multiple repositories
- Transaction management
- Business validations
- Service-to-service calls

**Forbidden:**
- HTTP concerns (`Request`/`Response` types)
- Direct Prisma calls (use Repositories)

**Example:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:421-431]()

```typescript
// userService.ts
async create(data: CreateUserDTO): Promise<User> {
    // Business rule: check if email already exists
    const existing = await this.userRepository.findByEmail(data.email);
    if (existing) throw new ConflictError('Email already exists');

    return await this.userRepository.create(data);
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:381-388]()

### Layer 4: Repositories

**Purpose:** Abstract data access, hide Prisma implementation details.

**Allowed:**
- Prisma query operations (`PrismaService.main.user.create(...)`)
- Query optimization (select, include)
- Database error handling
- Caching layer

**Forbidden:**
- Business logic
- HTTP concerns

**Example:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:433-442]()

```typescript
// UserRepository.ts
async create(data: CreateUserDTO): Promise<User> {
    return PrismaService.main.user.create({ data });
}

async findByEmail(email: string): Promise<User | null> {
    return PrismaService.main.user.findUnique({ where: { email } });
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:389-396]()

---

## Request Lifecycle

**Complete Request Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Express
    participant Routes as "userRoutes.ts"
    participant Middleware as "SSOMiddleware<br/>auditMiddleware"
    participant Controller as "UserController"
    participant Service as "userService"
    participant Repository as "UserRepository"
    participant Prisma as "PrismaService.main"
    participant DB as "MySQL"

    Client->>Express: "POST /api/users"
    Express->>Routes: "Match route"
    Routes->>Middleware: "Execute middleware chain"
    Middleware->>Middleware: "SSOMiddleware.verifyLoginStatus"
    Middleware->>Middleware: "auditMiddleware"
    Middleware->>Controller: "userController.create(req, res)"
    Controller->>Controller: "Validate with Zod:<br/>createUserSchema.parse(req.body)"
    Controller->>Service: "userService.create(validated)"
    Service->>Repository: "userRepository.findByEmail(email)"
    Repository->>Prisma: "user.findUnique({ where: { email } })"
    Prisma->>DB: "SELECT query"
    DB-->>Prisma: "Result (null)"
    Prisma-->>Repository: "null"
    Repository-->>Service: "null (no existing user)"
    Service->>Repository: "userRepository.create(data)"
    Repository->>Prisma: "user.create({ data })"
    Prisma->>DB: "INSERT query"
    DB-->>Prisma: "Created user"
    Prisma-->>Repository: "User object"
    Repository-->>Service: "User object"
    Service-->>Controller: "User object"
    Controller->>Controller: "handleSuccess(res, user, 'User created')"
    Controller-->>Express: "res.status(201).json(...)"
    Express-->>Client: "201 Created with user data"
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:87-120]()

### Middleware Execution Order

Middleware executes in registration order. Error handlers must be registered **after** routes.

**Critical Order:**

```mermaid
graph TB
    M1["1. Sentry.Handlers.requestHandler()<br/>Tracing FIRST"]
    M2["2. express.json()<br/>Body parsing"]
    M3["3. express.urlencoded()<br/>URL encoding"]
    M4["4. cookieParser()<br/>Cookie parsing"]
    M5["5. SSOMiddleware.initialize()<br/>Auth initialization"]
    M6["6. Routes registered here"]
    M7["7. auditMiddleware (if global)<br/>Audit tracking"]
    M8["8. errorBoundary<br/>Error handler LAST"]
    M9["9. Sentry.Handlers.errorHandler()<br/>Sentry errors LAST"]
    
    M1 --> M2 --> M3 --> M4 --> M5 --> M6 --> M7 --> M8 --> M9
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:122-139]()

---

## Service Examples

### Email Service (Mature Pattern ✅)

The Email service demonstrates mature implementation of the layered architecture pattern. Use this as a template for new services.

**Directory Structure:**

```
email/src/
├── controllers/
│   ├── BaseController.ts          # ✅ Excellent template
│   ├── NotificationController.ts  # ✅ Extends BaseController
│   └── EmailController.ts         # ✅ Clean patterns
├── routes/
│   ├── notificationRoutes.ts      # ✅ Clean delegation
│   └── emailRoutes.ts             # ✅ No business logic
├── services/
│   ├── NotificationService.ts     # ✅ Dependency injection
│   └── BatchingService.ts         # ✅ Clear responsibility
└── middleware/
    ├── errorBoundary.ts           # ✅ Comprehensive
    └── DevImpersonationSSOMiddleware.ts
```

**Strengths:**

| Feature | Implementation |
|---------|----------------|
| **BaseController** | Comprehensive base class with Sentry integration. All controllers extend it. |
| **Route Delegation** | Routes contain only route definitions and middleware registration. Zero business logic. |
| **Dependency Injection** | Consistent constructor injection pattern across all services. |
| **Middleware Organization** | `errorBoundary.ts` provides comprehensive error handling. |
| **Type Safety** | TypeScript types throughout. No `any` types. |
| **Error Handling** | Structured error classes, proper error propagation. |

**Example Controller Pattern:**

The `BaseController` class provides reusable methods for all controllers:
- `handleSuccess(res, data, message)` - Format success responses
- `handleError(error, res, operation)` - Handle errors with Sentry capture
- `validateRequest(schema, data)` - Zod validation wrapper

All feature controllers (`NotificationController`, `EmailController`) extend `BaseController` and inherit these methods.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:142-173]()

### Form Service (Transitioning ⚠️)

The Form service demonstrates a service in transition from older patterns to the layered architecture. It has both excellent and problematic patterns.

**Directory Structure:**

```
form/src/
├── routes/
│   ├── responseRoutes.ts          # ❌ Business logic in routes
│   └── proxyRoutes.ts             # ✅ Good validation pattern
├── controllers/
│   ├── formController.ts          # ⚠️ Lowercase naming (inconsistent)
│   └── UserProfileController.ts   # ✅ PascalCase naming (correct)
├── workflow/                      # ✅ Excellent architecture!
│   ├── core/
│   │   ├── WorkflowEngineV3.ts   # ✅ Event sourcing pattern
│   │   └── DryRunWrapper.ts      # ✅ Innovative
│   └── services/
└── middleware/
    └── auditMiddleware.ts         # ✅ AsyncLocalStorage pattern
```

**Strengths:**

| Feature | Implementation |
|---------|----------------|
| **Workflow Architecture** | Excellent event sourcing pattern in `workflow/core/WorkflowEngineV3.ts`. |
| **Audit Middleware** | Innovative use of `AsyncLocalStorage` for context tracking. |
| **Permission System** | Comprehensive permission checking. |
| **Sentry Integration** | Good error tracking throughout. |

**Weaknesses:**

| Issue | Example | Impact |
|-------|---------|--------|
| **Business Logic in Routes** | `responseRoutes.ts` contains 200+ lines of business logic | Hard to test, violates separation of concerns |
| **Direct process.env Usage** | 60+ occurrences of `process.env.X` | Should use `UnifiedConfig` pattern (see [Configuration Management](#4.1.5)) |
| **Inconsistent Naming** | `formController.ts` (lowercase) vs `UserProfileController.ts` (PascalCase) | Reduces code discoverability |
| **Minimal Repository Usage** | Only `WorkflowRepository` exists | Direct Prisma calls scattered throughout |

**What to Learn:**
- **Adopt:** `workflow/` directory architecture (event sourcing)
- **Adopt:** `auditMiddleware.ts` (AsyncLocalStorage pattern)
- **Avoid:** Business logic in routes (like `responseRoutes.ts`)
- **Avoid:** Direct `process.env` access

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:174-208]()

---

## Directory Structure Rationale

**Layered Directory Mapping**

```mermaid
graph TB
    subgraph "src/ Directory"
        Routes["routes/<br/>userRoutes.ts<br/>notificationRoutes.ts"]
        Controllers["controllers/<br/>BaseController.ts<br/>UserController.ts<br/>NotificationController.ts"]
        Services["services/<br/>userService.ts<br/>NotificationService.ts<br/>BatchingService.ts"]
        Repositories["repositories/<br/>UserRepository.ts<br/>WorkflowRepository.ts"]
        Middleware["middleware/<br/>errorBoundary.ts<br/>auditMiddleware.ts<br/>SSOMiddleware.ts"]
        Config["config/<br/>unifiedConfig.ts"]
        Types["types/<br/>user.types.ts<br/>request.types.ts"]
    end
    
    Routes -->|"Delegates to"| Controllers
    Controllers -->|"Calls"| Services
    Services -->|"Uses"| Repositories
    Routes -->|"Applies"| Middleware
    Services -->|"Reads"| Config
    Controllers -->|"Uses"| Types
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:210-318]()

### Controllers Directory

**Naming Convention:** `{Feature}Controller.ts` (PascalCase)

**Contents:**
- `BaseController.ts` - Base class with common response/error handling methods
- `UserController.ts`, `NotificationController.ts`, etc. - Feature-specific controllers

**Responsibilities:**
- Parse request parameters (`req.params`, `req.body`, `req.query`)
- Validate input using Zod schemas
- Call service methods
- Format responses using `handleSuccess()` / `handleError()`
- Set HTTP status codes (200, 201, 400, 500, etc.)

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:213-230]()

### Services Directory

**Naming Convention:** `{feature}Service.ts` (camelCase or PascalCase)

**Contents:** Feature-specific business logic files

**Responsibilities:**
- Implement business rules ("email must not already exist")
- Orchestrate multiple repositories (e.g., create user + send notification)
- Transaction management (Prisma transactions)
- Business validations
- **Must not** import `Request`/`Response` types (no HTTP knowledge)

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:232-246]()

### Repositories Directory

**Naming Convention:** `{Entity}Repository.ts` (PascalCase)

**Contents:** Database operations for each entity (User, Notification, etc.)

**Responsibilities:**
- Prisma query operations (`PrismaService.main.user.create(...)`)
- Query optimization (`select`, `include`)
- Database error handling
- Caching layer (if needed)
- Hide Prisma implementation details from Services

**Current Gap:** As of the reference implementation, only `WorkflowRepository` exists. Other services make direct Prisma calls, which should be refactored into repositories.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:248-264]()

### Routes Directory

**Naming Convention:** `{feature}Routes.ts` (camelCase)

**Contents:** Express routers for each feature

**Responsibilities:**
- Register routes with Express (`router.post('/users', ...)`)
- Apply middleware (`SSOMiddleware.verifyLoginStatus`)
- Delegate to controller methods
- **Must not** contain business logic

**Anti-Pattern:** Routes files with 200+ lines indicate business logic has leaked into the Routes layer. Refactor to Controllers/Services.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:266-279]()

### Middleware Directory

**Naming Convention:** `{feature}Middleware.ts` or `{purpose}Middleware.ts` (camelCase)

**Types:**
- **Request Processing:** Execute before handler (e.g., `SSOMiddleware.verifyLoginStatus`)
- **Response Processing:** Execute after handler
- **Error Handling:** Error boundaries (e.g., `errorBoundary.ts`)

**Examples:**
- `SSOMiddleware` - Authentication
- `auditMiddleware` - Context tracking with `AsyncLocalStorage`
- `errorBoundary` - Global error handler

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:281-297]()

---

## Module Organization Strategies

### Feature-Based Organization

Use subdirectories when a feature has 5+ files or clear sub-domains.

**Example:** The `workflow/` feature in Form service

```
src/workflow/
├── core/              # Core engine (WorkflowEngineV3.ts, DryRunWrapper.ts)
├── services/          # Workflow-specific services
├── actions/           # System actions
├── models/            # Domain models
├── validators/        # Workflow validation
└── utils/             # Workflow utilities
```

**When to Use:**
- Feature has 5+ files
- Clear sub-domains exist (core, services, actions)
- Logical grouping improves clarity

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:320-340]()

### Flat Organization

Use flat structure for simple features with < 5 files.

**Example:**

```
src/
├── controllers/UserController.ts
├── services/userService.ts
├── routes/userRoutes.ts
└── repositories/UserRepository.ts
```

**When to Use:**
- Simple features (< 5 files)
- No clear sub-domains
- Flat structure is clearer than nested directories

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:342-357]()

---

## Separation of Concerns Summary

**Layer Constraints Table**

| Layer | ✅ Allowed | ❌ Forbidden |
|-------|-----------|-------------|
| **Routes** | Route definitions, middleware registration, controller delegation | Business logic, database operations, validation logic |
| **Controllers** | Request parsing, Zod validation, service calls, response formatting, error handling | Business logic, database operations |
| **Services** | Business logic, business rules, repository orchestration, transactions | HTTP concerns (`Request`/`Response`), direct Prisma calls |
| **Repositories** | Prisma operations, query construction, database error handling, caching | Business logic, HTTP concerns |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:360-396]()

### Validation Example: User Creation

The following example demonstrates proper separation across all four layers:

**Step 1: Route (userRoutes.ts)**
```typescript
router.post('/users',
    SSOMiddleware.verifyLoginStatus,  // Authentication
    auditMiddleware,                  // Context tracking
    (req, res) => userController.create(req, res)  // Delegation only
);
```

**Step 2: Controller (UserController.ts)**
```typescript
async create(req: Request, res: Response): Promise<void> {
    try {
        const validated = createUserSchema.parse(req.body);  // Validation
        const user = await this.userService.create(validated);  // Service call
        this.handleSuccess(res, user, 'User created');  // Response formatting
    } catch (error) {
        this.handleError(error, res, 'create');  // Error handling
    }
}
```

**Step 3: Service (userService.ts)**
```typescript
async create(data: CreateUserDTO): Promise<User> {
    // Business rule enforcement
    const existing = await this.userRepository.findByEmail(data.email);
    if (existing) throw new ConflictError('Email already exists');

    // Repository call
    return await this.userRepository.create(data);
}
```

**Step 4: Repository (UserRepository.ts)**
```typescript
async create(data: CreateUserDTO): Promise<User> {
    return PrismaService.main.user.create({ data });  // Database operation
}

async findByEmail(email: string): Promise<User | null> {
    return PrismaService.main.user.findUnique({ where: { email } });
}
```

**Notice:** Each layer has clear, distinct responsibilities. No layer contains logic from another layer.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:397-444]()

---

# Page: Async and Error Handling

# Async and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md](.claude/skills/backend-dev-guidelines/resources/async-and-errors.md)

</details>



## Purpose and Scope

This page documents the async/await patterns and custom error handling system used in backend development. It covers:

- `AppError` custom error type hierarchy
- `asyncErrorWrapper` utility for route handlers
- Error propagation through the ROUTES → CONTROLLERS → SERVICES → REPOSITORIES layers
- Promise handling patterns (`Promise.all`, `Promise.allSettled`)
- Common async pitfalls and their solutions
- Global error handlers for unhandled rejections

For information about the layered architecture that provides context for error propagation, see [Layered Architecture](#4.1.1). For Sentry integration and monitoring strategies, see the backend-dev-guidelines skill's `sentry-and-monitoring.md` resource.

---

## Custom Error Type Hierarchy

The system uses a base `AppError` class extended by specific error types that map to HTTP status codes.

### Error Class Structure

```mermaid
classDiagram
    class AppError {
        +string message
        +string code
        +number statusCode
        +boolean isOperational
        +constructor(message, code, statusCode, isOperational)
    }
    
    class ValidationError {
        +constructor(message)
        +code: "VALIDATION_ERROR"
        +statusCode: 400
    }
    
    class NotFoundError {
        +constructor(message)
        +code: "NOT_FOUND"
        +statusCode: 404
    }
    
    class ForbiddenError {
        +constructor(message)
        +code: "FORBIDDEN"
        +statusCode: 403
    }
    
    class ConflictError {
        +constructor(message)
        +code: "CONFLICT"
        +statusCode: 409
    }
    
    Error <|-- AppError
    AppError <|-- ValidationError
    AppError <|-- NotFoundError
    AppError <|-- ForbiddenError
    AppError <|-- ConflictError
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:103-146]()

### Error Type Usage

| Error Type | Status Code | Use Case | Example |
|------------|-------------|----------|---------|
| `ValidationError` | 400 | Input validation failures | `throw new ValidationError('User must be 18+')` |
| `NotFoundError` | 404 | Resource not found | `throw new NotFoundError('User not found')` |
| `ForbiddenError` | 403 | Authorization failures | `throw new ForbiddenError('Access denied')` |
| `ConflictError` | 409 | Resource conflicts | `throw new ConflictError('Email already exists')` |

All errors extend `AppError` with the `isOperational` flag set to `true`, indicating they are expected application errors (not programmer errors).

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:148-175]()

---

## Error Propagation Through Layers

Errors flow upward through the layered architecture, with each layer adding context via Sentry tags before re-throwing.

### Error Flow Diagram

```mermaid
sequenceDiagram
    participant Route as "Route Handler"
    participant Wrapper as "asyncErrorWrapper"
    participant Controller as "Controller Method"
    participant Service as "Service Method"
    participant Repository as "Repository Method"
    participant Prisma as "PrismaService"
    participant ErrorBoundary as "errorBoundary Middleware"
    participant Sentry as "Sentry"
    
    Route->>Wrapper: "Request arrives"
    Wrapper->>Controller: "await handler(req, res)"
    Controller->>Service: "await serviceMethod()"
    Service->>Repository: "await repositoryMethod()"
    Repository->>Prisma: "await prisma.user.findMany()"
    Prisma-->>Repository: "throws PrismaClientKnownRequestError"
    Repository->>Sentry: "captureException(error, {tags: {layer: 'repository'}})"
    Repository-->>Service: "throw error"
    Service->>Sentry: "captureException(error, {tags: {layer: 'service'}})"
    Service-->>Controller: "throw error"
    Controller->>Controller: "handleError(error, res)"
    Controller-->>Wrapper: "error thrown"
    Wrapper->>ErrorBoundary: "next(error)"
    ErrorBoundary->>ErrorBoundary: "instanceof AppError?"
    ErrorBoundary->>Sentry: "captureException if not AppError"
    ErrorBoundary-->>Route: "res.status(statusCode).json({error})"
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:215-247]()

### Layer-Specific Error Handling

Each layer has distinct responsibilities:

1. **Repository Layer**: Catches database errors, adds `{layer: 'repository'}` tag, re-throws
2. **Service Layer**: Catches business logic errors, adds `{layer: 'service'}` tag, re-throws
3. **Controller Layer**: Final error handler, calls `this.handleError(error, res, methodName)`
4. **Error Boundary Middleware**: Converts errors to HTTP responses, reports unknown errors to Sentry

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:219-247]()

---

## asyncErrorWrapper Utility

The `asyncErrorWrapper` utility wraps async route handlers to automatically catch errors and pass them to Express error middleware.

### Implementation Pattern

```mermaid
flowchart LR
    A["Route Definition"]
    B["asyncErrorWrapper"]
    C["Async Handler"]
    D["Try-Catch Block"]
    E["await handler(req, res, next)"]
    F["Error Caught?"]
    G["next(error)"]
    H["Express Error Middleware"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|"Yes"| G
    G --> H
    F -->|"No"| I["Handler Completes"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:179-211]()

### Function Signature

The utility is defined as:

```typescript
function asyncErrorWrapper(
    handler: (req: Request, res: Response, next: NextFunction) => Promise<any>
): (req: Request, res: Response, next: NextFunction) => Promise<void>
```

It returns a wrapped function that:
1. Calls the original handler within a try-catch block
2. Awaits the handler's Promise
3. Catches any errors and passes them to `next(error)`

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:183-194]()

### Usage Comparison

| Without Wrapper | With Wrapper |
|-----------------|--------------|
| `router.get('/users', async (req, res) => { ... })` | `router.get('/users', asyncErrorWrapper(async (req, res) => { ... }))` |
| Errors are **unhandled** | Errors are **caught and passed to middleware** |
| Requires manual try-catch in every route | Automatic error propagation |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:197-211]()

---

## Async/Await Best Practices

### Try-Catch Requirements

All async functions must wrap their logic in try-catch blocks to prevent unhandled promise rejections.

**Pattern:**
```
async function fetchData() {
    try {
        const data = await database.query();
        return data;
    } catch (error) {
        Sentry.captureException(error);
        throw error;
    }
}
```

**Anti-Pattern:**
```
async function fetchData() {
    const data = await database.query(); // Unhandled if throws!
    return data;
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:16-37]()

### Async/Await vs Promise Chains

The codebase prefers `async/await` over `.then()` chains for readability and error handling consistency.

```mermaid
graph TB
    subgraph "Promise Chain (Avoid)"
        A1["fetchData()"]
        A2[".then(data => transform(data))"]
        A3[".then(transformed => save(transformed))"]
        A4[".catch(error => ...)"]
        A1 --> A2
        A2 --> A3
        A3 --> A4
    end
    
    subgraph "Async/Await (Prefer)"
        B1["try {"]
        B2["const data = await fetchData()"]
        B3["const transformed = await transform(data)"]
        B4["return await save(transformed)"]
        B5["} catch (error) { ... }"]
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
    end
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:39-63]()

---

## Promise Handling Patterns

### Promise.all vs Promise.allSettled

Different parallel operation patterns serve different use cases.

```mermaid
flowchart TD
    Start["Parallel Operations Needed"]
    Decision{"Fail-Fast or<br/>Handle Individually?"}
    
    Decision -->|"Fail-Fast:<br/>One failure fails all"| PromiseAll["Promise.all()"]
    Decision -->|"Handle Each:<br/>Continue on partial failures"| PromiseAllSettled["Promise.allSettled()"]
    
    PromiseAll --> AllTry["try { const [a, b, c] = await Promise.all([...]) }"]
    AllTry --> AllCatch["catch (error) { // First error caught }"]
    
    PromiseAllSettled --> SettledResult["const results = await Promise.allSettled([...])"]
    SettledResult --> SettledLoop["results.forEach((result) => {<br/>  if (result.status === 'rejected') { ... }<br/>})"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:67-99]()

### Promise.all Usage

Use when **all operations must succeed** for the overall operation to be valid.

```typescript
try {
    const [users, profiles, settings] = await Promise.all([
        userService.getAll(),
        profileService.getAll(),
        settingsService.getAll(),
    ]);
} catch (error) {
    // One failure fails all
    Sentry.captureException(error);
    throw error;
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:71-84]()

### Promise.allSettled Usage

Use when operations are **independent** and partial failures are acceptable.

```typescript
const results = await Promise.allSettled([
    userService.getAll(),
    profileService.getAll(),
    settingsService.getAll(),
]);

results.forEach((result, index) => {
    if (result.status === 'rejected') {
        Sentry.captureException(result.reason, {
            tags: { operation: ['users', 'profiles', 'settings'][index] }
        });
    }
});
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:86-99]()

---

## Common Async Pitfalls

### Fire-and-Forget Pattern

Launching async operations without awaiting or handling their errors is a common source of unhandled rejections.

#### Anti-Pattern: Unhandled Fire-and-Forget

```typescript
async function processRequest(req, res) {
    sendEmail(user.email); // Fires async, errors unhandled!
    res.json({ success: true });
}
```

#### Solution 1: Await the Operation

```typescript
async function processRequest(req, res) {
    try {
        await sendEmail(user.email);
        res.json({ success: true });
    } catch (error) {
        Sentry.captureException(error);
        res.status(500).json({ error: 'Failed to send email' });
    }
}
```

#### Solution 2: Intentional Background Task

```typescript
async function processRequest(req, res) {
    sendEmail(user.email).catch(error => {
        Sentry.captureException(error);
    });
    res.json({ success: true });
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:252-280]()

### Unhandled Rejection Handlers

Global handlers catch errors that escape local try-catch blocks.

```mermaid
flowchart TD
    A["Async Operation"]
    B{"Error Thrown?"}
    C{"Caught in try-catch?"}
    D["Local Error Handler"]
    E["process.on('unhandledRejection')"]
    F["Sentry.captureException"]
    G["Log Error"]
    H["Continue"]
    I["process.on('uncaughtException')"]
    J["Sentry.captureException"]
    K["Log Error"]
    L["process.exit(1)"]
    
    A --> B
    B -->|"Yes"| C
    B -->|"No"| H
    C -->|"Yes"| D
    C -->|"No"| E
    D --> H
    E --> F
    F --> G
    G --> H
    
    A -.->|"Synchronous Error"| I
    I --> J
    J --> K
    K --> L
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:282-300]()

### Global Handler Implementation

```typescript
process.on('unhandledRejection', (reason, promise) => {
    Sentry.captureException(reason, {
        tags: { type: 'unhandled_rejection' }
    });
    console.error('Unhandled Rejection:', reason);
});

process.on('uncaughtException', (error) => {
    Sentry.captureException(error, {
        tags: { type: 'uncaught_exception' }
    });
    console.error('Uncaught Exception:', error);
    process.exit(1);
});
```

**Key Differences:**
- `unhandledRejection`: Promise rejection not caught, process continues
- `uncaughtException`: Synchronous error not caught, process exits (unstable state)

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:285-300]()

---

## Integration with Error Boundary Middleware

The `errorBoundary` middleware serves as the final error handler, converting `AppError` instances to HTTP responses.

### Error Boundary Logic

```mermaid
flowchart TD
    A["Error Arrives at errorBoundary"]
    B{"error instanceof AppError?"}
    C["Operational Error"]
    D["res.status(error.statusCode)"]
    E["res.json({<br/>  error: {<br/>    message: error.message,<br/>    code: error.code<br/>  }<br/>})"]
    F["Unknown Error"]
    G["Sentry.captureException(error)"]
    H["res.status(500)"]
    I["res.json({<br/>  error: {<br/>    message: 'Internal server error'<br/>  }<br/>})"]
    
    A --> B
    B -->|"Yes"| C
    B -->|"No"| F
    C --> D
    D --> E
    F --> G
    G --> H
    H --> I
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:160-175]()

### Error Response Format

| Condition | Status Code | Response Body |
|-----------|-------------|---------------|
| `ValidationError` | 400 | `{ error: { message: "...", code: "VALIDATION_ERROR" } }` |
| `NotFoundError` | 404 | `{ error: { message: "...", code: "NOT_FOUND" } }` |
| `ForbiddenError` | 403 | `{ error: { message: "...", code: "FORBIDDEN" } }` |
| `ConflictError` | 409 | `{ error: { message: "...", code: "CONFLICT" } }` |
| Unknown Error | 500 | `{ error: { message: "Internal server error" } }` |

Only `AppError` instances expose detailed error information to clients. Unknown errors are reported to Sentry with full stack traces but return generic 500 responses.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:160-175]()

---

## Related Resources

- [Layered Architecture](#4.1.1) - Context for error propagation through layers
- [Complete Examples](#4.1.6) - Full implementations showing error handling in practice
- Backend-dev-guidelines skill's `sentry-and-monitoring.md` resource - Sentry integration patterns

**Sources:** [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md:304-307]()

---

# Page: Database Patterns

# Database Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/database-patterns.md](.claude/skills/backend-dev-guidelines/resources/database-patterns.md)

</details>



## Purpose and Scope

This page documents Prisma-specific database access patterns used in backend microservices. It covers the usage of `PrismaService`, the repository pattern for data access, transaction management, query optimization techniques, N+1 query prevention, and Prisma error handling.

For information about how repositories fit into the overall layered architecture, see [Layered Architecture](#4.1.1). For async patterns and general error handling strategies, see [Async and Error Handling](#4.1.2). For complete working examples showing repositories in context, see [Complete Examples](#4.1.6).

---

## PrismaService Architecture

The codebase uses `PrismaService` from the `@project-lifecycle-portal/database` package as the centralized entry point for all database operations. All repositories and services access the database through `PrismaService.main`.

### PrismaService Call Flow

```mermaid
graph TB
    UserService["UserService"]
    UserRepository["UserRepository"]
    PrismaServiceMain["PrismaService.main"]
    PrismaClient["@prisma/client<br/>PrismaClient instance"]
    PostgreSQL["PostgreSQL"]
    
    UserService -->|"userRepo.findById(id)"| UserRepository
    UserRepository -->|"PrismaService.main.user.findUnique()"| PrismaServiceMain
    PrismaServiceMain --> PrismaClient
    PrismaClient -->|"SQL query"| PostgreSQL
    
    UserRepository -->|"if (!PrismaService.isAvailable)"| AvailCheck["PrismaService.isAvailable"]
    AvailCheck -->|"boolean"| UserRepository
```

### Prisma Client Method Mapping

| Repository Method | Prisma Client Method | Use Case |
|-------------------|---------------------|----------|
| `findById(id)` | `PrismaService.main.user.findUnique({ where: { id } })` | Single record lookup |
| `findActive()` | `PrismaService.main.user.findMany({ where: { isActive: true } })` | Filtered list |
| `create(data)` | `PrismaService.main.user.create({ data })` | Insert record |
| `update(id, data)` | `PrismaService.main.user.update({ where: { id }, data })` | Modify record |
| `delete(id)` | `PrismaService.main.user.delete({ where: { id } })` | Remove record |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:16-35]()
</thinking>

<old_str>
### Basic Usage Pattern

All database operations access the Prisma client through `PrismaService.main`:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:20-25]()

Availability checks should be performed for critical operations:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:28-35]()

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:16-35]()
</str>
<new_str>
### Basic Usage Pattern

Database operations use `PrismaService.main` to access Prisma client methods:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:20-25]()

The `PrismaService.isAvailable` check validates client initialization before critical operations:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:28-35]()

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:16-35]()

### Basic Usage Pattern

All database operations access the Prisma client through `PrismaService.main`:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:20-25]()

Availability checks should be performed for critical operations:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:28-35]()

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:16-35]()

---

## Repository Pattern

### When to Use Repositories

The repository pattern abstracts database access, but should be applied selectively:

| Scenario | Use Repository | Skip Repository |
|----------|----------------|-----------------|
| Complex queries with joins/includes | ✅ | |
| Query reused in multiple places | ✅ | |
| Need caching layer | ✅ | |
| Need to mock for testing | ✅ | |
| Simple one-off queries | | ❌ |
| Prototyping phase | | ❌ (refactor later) |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:39-52]()

### Repository Structure

```mermaid
graph LR
    UserRepo["UserRepository"]
    Methods["Repository Methods"]
    
    UserRepo --> findById["findById(id: string)<br/>Returns: User | null"]
    UserRepo --> findActive["findActive()<br/>Returns: User[]"]
    UserRepo --> create["create(data)<br/>Returns: User"]
    
    findById --> PrismaMain["PrismaService.main.user.findUnique()"]
    findActive --> PrismaMain2["PrismaService.main.user.findMany()"]
    create --> PrismaMain3["PrismaService.main.user.create()"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:54-75]()

### Repository Template

Standard repository implementation:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:54-75]()

Pattern characteristics:
- Methods call `PrismaService.main.<model>.<operation>()`
- Return types: `Promise<Model>`, `Promise<Model[]>`, or `Promise<Model | null>`
- Input types: `Prisma.<Model>CreateInput` for type safety
- Uses `include` option to load relations
- Uses `where` option for filtering
- Uses `orderBy` option for sorting

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:54-75]()

---

## Transaction Patterns

### Transaction Method Selection

```mermaid
graph TB
    Start["Need atomicity"]
    
    Start --> Decision{"Has conditional<br/>logic?"}
    
    Decision -->|"No - sequential operations"| Simple["PrismaService.main.$transaction(async (tx) => {<br/>  const user = await tx.user.create({data});<br/>  const profile = await tx.userProfile.create({data});<br/>  return {user, profile};<br/>})"]
    
    Decision -->|"Yes - checks/validation"| Interactive["PrismaService.main.$transaction(<br/>  async (tx) => { /* logic */ },<br/>  { maxWait: 5000, timeout: 10000 }<br/>)"]
    
    Simple --> Rollback["Auto-rollback on error"]
    Interactive --> Rollback
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:79-109]()

### Simple Transaction

Sequential operations wrapped in `.$transaction()`:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:82-89]()

The `tx` parameter provides an isolated Prisma client instance. If any operation throws an error, all operations in the transaction are rolled back automatically.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:79-89]()

### Interactive Transaction with Options

Transaction with conditional logic and timeout configuration:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:93-109]()

Options object parameters:
- `maxWait`: Maximum milliseconds to wait for transaction lock acquisition (default: 2000)
- `timeout`: Maximum milliseconds for transaction execution (default: 5000)

If `maxWait` expires, throws `P2024` error. If `timeout` expires, transaction rolls back.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:91-109]()

---

## Query Optimization

### Select Option for Field Limitation

```mermaid
graph TB
    FindMany["PrismaService.main.user.findMany()"]
    
    FindMany --> NoOptions["No options:<br/>PrismaService.main.user.findMany()"]
    FindMany --> WithSelect["With select:<br/>PrismaService.main.user.findMany({<br/>  select: {<br/>    id: true,<br/>    email: true,<br/>    profile: {<br/>      select: { firstName: true, lastName: true }<br/>    }<br/>  }<br/>})"]
    
    NoOptions --> AllFields["Returns all model fields:<br/>id, email, password,<br/>createdAt, updatedAt, etc."]
    
    WithSelect --> LimitedFields["Returns only specified fields:<br/>id, email,<br/>profile.firstName,<br/>profile.lastName"]
    
    AllFields --> MoreBytes["Larger payload"]
    LimitedFields --> FewerBytes["Smaller payload"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:113-129]()

### Select vs Include

| Pattern | Use Case | Example |
|---------|----------|---------|
| No options | Prototyping only | `findMany()` |
| `select` | Limit fields, explicit control | `select: { id: true, email: true }` |
| `include` | Add relations with all fields | `include: { profile: true }` |
| `select` + nested `select` | Relations with limited fields | `select: { profile: { select: { firstName: true } } }` |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:115-149]()

### Include Option Depth Control

Inefficient deep nesting with `include`:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:134-142]()

This executes multiple JOINs and returns large nested objects with potentially unused data.

Optimized shallow include:

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:144-149]()

Load only the immediate relations needed. Use separate queries if deeper relations are required conditionally.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:131-149]()

---

## N+1 Query Prevention

### Problem Visualization

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DB as "Database"
    
    Note over App,DB: ❌ N+1 Query Problem
    
    App->>DB: SELECT * FROM users (1 query)
    DB-->>App: 100 users
    
    loop For each user
        App->>DB: SELECT * FROM profiles WHERE userId = ?
        DB-->>App: profile data
    end
    
    Note over App,DB: Result: 101 queries (1 + 100)
    
    Note over App,DB: ✅ Solution: Include
    
    App->>DB: SELECT * FROM users<br/>LEFT JOIN profiles
    DB-->>App: 100 users with profiles
    
    Note over App,DB: Result: 1 query
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:153-182]()

### N+1 Problem Code Pattern

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:157-167]()

Execution breakdown:
1. `PrismaService.main.user.findMany()` executes 1 query
2. Loop executes `PrismaService.main.userProfile.findUnique()` N times (once per user)
3. Total: 1 + N queries

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:155-167]()

### N+1 Solutions

#### Solution 1: Include Option

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:172-175]()

Prisma generates a SQL JOIN query that fetches users and profiles in a single database round-trip.

#### Solution 2: Batch with IN Clause

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:177-182]()

Executes 2 queries total:
1. `PrismaService.main.user.findMany()` - fetch users
2. `PrismaService.main.userProfile.findMany({ where: { userId: { in: userIds } } })` - fetch all profiles matching user IDs

Then manually match profiles to users in application code.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:169-182]()

---

## Error Handling

### Prisma Error Code Handling Flow

```mermaid
graph TB
    Try["try {<br/>  PrismaService.main.user.create({data})<br/>}"]
    
    Try --> Catch["catch (error)"]
    
    Catch --> InstanceCheck{"error instanceof<br/>Prisma.PrismaClientKnownRequestError?"}
    
    InstanceCheck -->|"Yes"| CodeCheck{"error.code"}
    InstanceCheck -->|"No"| UnknownPath["Sentry.captureException(error);<br/>throw error;"]
    
    CodeCheck -->|"'P2002'"| P2002["Unique constraint violated<br/>throw new ConflictError('Email already exists')"]
    CodeCheck -->|"'P2003'"| P2003["Foreign key constraint failed<br/>throw new ValidationError('Invalid reference')"]
    CodeCheck -->|"'P2025'"| P2025["Record not found<br/>throw new NotFoundError('Record not found')"]
    CodeCheck -->|"Other"| OtherCode["Sentry.captureException(error);<br/>throw error;"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:186-216]()

### Common Prisma Error Codes

| Error Code | Meaning | Recommended Response |
|------------|---------|---------------------|
| `P2002` | Unique constraint violation | `ConflictError` (409) - Resource already exists |
| `P2003` | Foreign key constraint failed | `ValidationError` (400) - Invalid reference |
| `P2025` | Record not found | `NotFoundError` (404) - Resource doesn't exist |
| Other | Database or connection error | Log to Sentry, return 500 |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:186-216]()

### Error Handling Implementation

[.claude/skills/backend-dev-guidelines/resources/database-patterns.md:190-216]()

Implementation steps:
1. Import `Prisma` namespace from `@prisma/client`
2. Wrap database operations in `try-catch` block
3. Use `instanceof Prisma.PrismaClientKnownRequestError` to detect Prisma errors
4. Check `error.code` property against known codes (`P2002`, `P2003`, `P2025`)
5. Map error codes to `AppError` subclasses: `ConflictError`, `ValidationError`, `NotFoundError` (see [Async and Error Handling](#4.1.2))
6. Call `Sentry.captureException(error)` for unhandled errors before re-throwing

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:186-216]()

---

## Related Resources

This page is part of the backend-dev-guidelines skill. Related documentation:

- [backend-dev-guidelines](#4.1) - Parent skill overview
- [Layered Architecture](#4.1.1) - How repositories fit into the architecture
- [Async and Error Handling](#4.1.2) - `AppError` classes and `asyncErrorWrapper`
- [Complete Examples](#4.1.6) - Full working examples with repositories

**Sources:** [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:221-224]()

---

# Page: Middleware Patterns

# Middleware Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md](.claude/skills/backend-dev-guidelines/resources/architecture-overview.md)

</details>



## Purpose and Scope

This document describes Express.js middleware patterns used in the backend microservices, including authentication, audit context propagation, error handling, and middleware composition. These patterns ensure consistent request processing, security, and observability across all services.

For the overall layered architecture and where middleware fits in the request lifecycle, see [Layered Architecture](#4.1.1). For error handling patterns that integrate with the error boundary middleware, see [Async and Error Handling](#4.1.2).

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:1-14]()

---

## Authentication Middleware

### SSOMiddlewareClient Pattern

The `SSOMiddlewareClient` class provides authentication verification using JWT tokens stored in cookies. It validates refresh tokens and populates `res.locals` with claims and user identity.

**Key Implementation:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `SSOMiddlewareClient.verifyLoginStatus()` | Static method that verifies JWT tokens | `/form/src/middleware/SSOMiddleware.ts` |
| `res.locals.claims` | JWT decoded payload | Set by middleware |
| `res.locals.effectiveUserId` | User identifier from token `sub` claim | Set by middleware |

The middleware extracts `refresh_token` from cookies, verifies it using `jwt.verify()`, and stores decoded claims in `res.locals`. If verification fails, it returns a 401 response immediately without calling `next()`.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:16-41]()

---

## Audit Middleware with AsyncLocalStorage

### Context Propagation Pattern

The audit middleware uses Node.js `AsyncLocalStorage` to propagate request context through the entire async call chain without explicit parameter passing. This enables services and repositories to access audit information (user ID, request ID, impersonation status) without coupling to Express request/response objects.

**Core Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `AuditContext` | Interface | Defines context structure (userId, userName, impersonatedBy, sessionId, timestamp, requestId) |
| `auditContextStorage` | AsyncLocalStorage<AuditContext> | Storage mechanism for context |
| `auditMiddleware()` | Middleware function | Creates and stores context for each request |
| `getAuditContext()` | Getter function | Retrieves context from any layer |

The middleware constructs an `AuditContext` object from `res.locals` (populated by auth middleware) and wraps the `next()` call with `auditContextStorage.run()`. This makes the context available throughout the async execution chain.

**Diagram: Audit Context Flow Through Request Lifecycle**

```mermaid
sequenceDiagram
    participant Client
    participant SSOMiddleware as "SSOMiddlewareClient.verifyLoginStatus"
    participant AuditMW as "auditMiddleware()"
    participant Storage as "auditContextStorage"
    participant Controller
    participant Service
    participant Repository
    participant GetCtx as "getAuditContext()"

    Client->>SSOMiddleware: "HTTP Request with refresh_token cookie"
    SSOMiddleware->>SSOMiddleware: "jwt.verify(token, config.tokens.jwt)"
    SSOMiddleware->>SSOMiddleware: "res.locals.claims = decoded"
    SSOMiddleware->>SSOMiddleware: "res.locals.effectiveUserId = decoded.sub"
    SSOMiddleware->>AuditMW: "next()"
    
    AuditMW->>AuditMW: "Create AuditContext from res.locals"
    AuditMW->>Storage: "auditContextStorage.run(context, callback)"
    Storage->>Controller: "Context stored, execute next()"
    
    Controller->>Service: "Call service method"
    Service->>GetCtx: "getAuditContext()"
    GetCtx->>Storage: "auditContextStorage.getStore()"
    Storage-->>GetCtx: "Return AuditContext"
    GetCtx-->>Service: "{ userId, userName, impersonatedBy, ... }"
    
    Service->>Repository: "Call repository method"
    Repository->>GetCtx: "getAuditContext()"
    GetCtx->>Storage: "auditContextStorage.getStore()"
    Storage-->>Repository: "Same AuditContext"
    Repository-->>Service: "Data with audit info"
    Service-->>Controller: "Result"
    Controller-->>Client: "HTTP Response"
```

**Key Benefits:**

- Context automatically propagates through async boundaries
- No need to pass context as function parameters
- Services and repositories remain decoupled from Express
- Type-safe context access via `getAuditContext()`

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:45-100]()

---

## Error Boundary Middleware

### Comprehensive Error Handler

The `errorBoundary` middleware is a global error handler that catches all errors thrown or passed to `next(error)` in the application. It integrates with Sentry for error tracking, determines appropriate HTTP status codes, and provides user-friendly error responses.

**Error Processing Flow:**

1. **Status Code Determination:** `getStatusCodeForError(error)` maps error types to HTTP status codes
2. **Sentry Integration:** Captures exception with context (error level based on status code)
3. **Response Generation:** Creates standardized JSON error response with `requestId` for tracking

The `asyncErrorWrapper` utility wraps async route handlers to automatically catch promise rejections and forward them to the error boundary via `next(error)`.

**Diagram: Error Boundary Flow**

```mermaid
flowchart TB
    RouteHandler["Route Handler<br/>(wrapped with asyncErrorWrapper)"]
    AsyncWrapper["asyncErrorWrapper<br/>try-catch block"]
    NextError["next(error)"]
    ErrorBoundary["errorBoundary middleware"]
    StatusCode["getStatusCodeForError(error)"]
    SentryScope["Sentry.withScope()"]
    SentryCapture["Sentry.captureException(error)"]
    Response["res.status(statusCode).json()"]
    Client["Client receives JSON error"]

    RouteHandler -->|"throws Error"| AsyncWrapper
    AsyncWrapper -->|"catch block"| NextError
    NextError --> ErrorBoundary
    ErrorBoundary --> StatusCode
    StatusCode --> SentryScope
    SentryScope -->|"scope.setLevel()"| SentryScope
    SentryScope -->|"scope.setTag('error_type')"| SentryScope
    SentryScope -->|"scope.setContext('error_details')"| SentryScope
    SentryScope --> SentryCapture
    SentryCapture --> Response
    Response -->|"{ success: false, error: {...}, requestId }"| Client
```

**Key Functions:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `errorBoundary(error, req, res, next)` | Global error handler | void (sends response) |
| `asyncErrorWrapper(handler)` | Wraps async handlers to catch rejections | Middleware function |
| `getStatusCodeForError(error)` | Maps error types to status codes | number |
| `getUserFriendlyMessage(error)` | Converts errors to user-safe messages | string |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:102-153]()

---

## Composable Middleware Patterns

### withAuthAndAudit Pattern

The `withAuthAndAudit` function composes multiple middleware functions into a single array for route registration. This pattern ensures consistent ordering and reduces boilerplate in route definitions.

**Implementation:**

```typescript
// From middleware-guide.md
export function withAuthAndAudit(...authMiddleware: any[]) {
    return [
        ...authMiddleware,
        auditMiddleware,
    ];
}
```

**Usage in Routes:**

```typescript
router.post('/:formID/submit',
    ...withAuthAndAudit(SSOMiddlewareClient.verifyLoginStatus),
    async (req, res) => controller.submit(req, res)
);
```

This pattern spreads the composed middleware array into the route registration, ensuring authentication runs before audit context creation. The order is critical: auth middleware must populate `res.locals` before audit middleware reads from it.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:157-174]()

---

## Middleware Ordering Requirements

### Critical Ordering Rules

Express middleware executes in the order it's registered with `app.use()`. The following order must be maintained to ensure proper functionality:

**Diagram: Application-Level Middleware Stack**

```mermaid
flowchart TD
    Request["Incoming HTTP Request"]
    
    M1["1. Sentry.Handlers.requestHandler()<br/>MUST BE FIRST"]
    M2["2. express.json()<br/>Body parser"]
    M3["3. express.urlencoded({ extended: true })<br/>URL-encoded parser"]
    M4["4. cookieParser()<br/>Cookie parser"]
    M5["5. SSOMiddleware.initialize()<br/>Auth initialization"]
    M6["6. Route Handlers<br/>app.use('/api/users', userRoutes)"]
    M7["7. errorBoundary<br/>MUST BE AFTER ROUTES"]
    M8["8. Sentry.Handlers.errorHandler()<br/>MUST BE LAST"]
    
    Response["HTTP Response"]

    Request --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
    M6 --> M7
    M7 --> M8
    M8 --> Response
```

**Ordering Table:**

| Order | Middleware | Reason | Consequence if Misplaced |
|-------|------------|--------|--------------------------|
| 1 | `Sentry.Handlers.requestHandler()` | Initializes Sentry context for request tracking | Incomplete request context in error reports |
| 2-4 | Body/cookie parsers | Populates `req.body`, `req.cookies` | Undefined data in subsequent middleware |
| 5 | `SSOMiddleware.initialize()` | Sets up authentication | Auth checks fail |
| 6 | Route handlers | Application routes | N/A - must be before error handlers |
| 7 | `errorBoundary` | Catches errors from routes | Won't catch errors if registered before routes |
| 8 | `Sentry.Handlers.errorHandler()` | Captures errors to Sentry | Errors not sent to Sentry |

**Critical Rule:** Error handler middleware MUST be registered AFTER all route handlers. Express only forwards errors to middleware registered after the point where the error occurred.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:177-207]()

---

## Middleware Integration Example

The following table shows how middleware integrates with the route-controller-service architecture:

| Layer | Middleware Interaction | Data Available |
|-------|------------------------|----------------|
| **Route Definition** | `withAuthAndAudit()` composes middleware array | Raw `req`, `res` |
| **Auth Middleware** | `SSOMiddlewareClient.verifyLoginStatus()` validates token | `req.cookies.refresh_token` |
| **Audit Middleware** | `auditMiddleware()` creates context from `res.locals` | `res.locals.effectiveUserId`, `res.locals.claims` |
| **Controller** | Calls service methods | `getAuditContext()` available |
| **Service** | Business logic with audit context | `getAuditContext()` returns `AuditContext` |
| **Repository** | Database operations with audit info | `getAuditContext()` returns same `AuditContext` |
| **Error Boundary** | Catches all errors, sends to Sentry | Full `Error` object with stack |

This integration ensures consistent security, auditing, and error handling across all endpoints.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:1-207]()

---

## Related Documentation

- [Layered Architecture](#4.1.1) - Overview of ROUTES → CONTROLLERS → SERVICES → REPOSITORIES pattern
- [Async and Error Handling](#4.1.2) - AppError classes and asyncErrorWrapper usage details
- [Complete Examples](#4.1.6) - Full examples showing middleware integration with controllers and services

**Sources:** [.claude/skills/backend-dev-guidelines/resources/middleware-guide.md:210-214]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/configuration.md](.claude/skills/backend-dev-guidelines/resources/configuration.md)

</details>



## Purpose and Scope

This document describes the **UnifiedConfig pattern** for managing application configuration in backend microservices. This pattern provides type-safe, centralized configuration management with a three-tier precedence system (config.ini → process.env → defaults) to replace direct `process.env` usage.

This is a reference pattern from the backend-dev-guidelines skill. For the overall backend architecture context, see [Layered Architecture](#4.1.1). For how configuration integrates with database connections, see [Database Patterns](#4.1.3).

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:1-20]()

---

## The Core Problem

Direct `process.env` access creates multiple issues in production codebases:

| Problem | Example | Impact |
|---------|---------|--------|
| **No type safety** | `process.env.PORT` returns `string \| undefined` | Requires manual type coercion |
| **No validation** | Typo: `process.env.DB_HSOT` | Returns `undefined`, no error at compile time |
| **Scattered usage** | Configuration spread across 50+ files | Impossible to audit or test |
| **No defaults** | `process.env.TIMEOUT_MS \|\| '5000'` | Default values duplicated everywhere |
| **Runtime errors** | `parseInt(process.env.TIMEOUT)` when unset | Returns `NaN`, causing crashes |
| **Hard to test** | Mocking `process.env` requires global mutation | Brittle tests |

**Anti-pattern example:**

```typescript
// ❌ NEVER DO THIS - found throughout legacy code
const timeout = parseInt(process.env.TIMEOUT_MS || '5000');
const dbHost = process.env.DB_HOST || 'localhost';
const port = parseInt(process.env.PORT || '3000');
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:20-70]()

---

## Configuration Precedence Flow

### Diagram: Configuration Loading Mechanism

```mermaid
graph TB
    subgraph "Configuration Sources"
        ConfigIni["config.ini<br/>(highest priority)"]
        EnvVars["process.env<br/>(fallback)"]
        Defaults["Hard-coded defaults<br/>(lowest priority)"]
    end
    
    subgraph "unifiedConfig.ts"
        IniParser["ini.parse()<br/>Read config.ini"]
        ConfigBuilder["Build UnifiedConfig object"]
        Validator["Validate critical values"]
    end
    
    subgraph "Application Code"
        Import["import { config }<br/>from unifiedConfig"]
        Usage["config.database.host<br/>config.server.port<br/>config.tokens.jwt"]
    end
    
    ConfigIni -->|"Read at startup"| IniParser
    IniParser --> ConfigBuilder
    EnvVars -->|"Fallback if ini missing"| ConfigBuilder
    Defaults -->|"Fallback if both missing"| ConfigBuilder
    
    ConfigBuilder --> Validator
    Validator -->|"Throws if invalid"| Startup["Application fails fast"]
    Validator -->|"Valid"| Export["export const config"]
    
    Export --> Import
    Import --> Usage
```

**Precedence rules:**

1. **config.ini** values take highest priority (local development, explicit configuration)
2. **process.env** variables override defaults but not config.ini (production deployments)
3. **Hard-coded defaults** only used when neither config.ini nor process.env provide value

**Example implementation:**

```typescript
// From /blog-api/src/config/unifiedConfig.ts
database: {
    host: iniConfig.database?.host || process.env.DB_HOST || 'localhost',
    port: parseInt(iniConfig.database?.port || process.env.DB_PORT || '3306'),
}
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:117-155](), [.claude/skills/backend-dev-guidelines/resources/configuration.md:200-204]()

---

## UnifiedConfig Interface Structure

### Diagram: Type-Safe Configuration Hierarchy

```mermaid
graph TB
    subgraph "UnifiedConfig Interface"
        Root["UnifiedConfig"]
        
        Database["database:<br/>host, port,<br/>username, password,<br/>database"]
        Server["server:<br/>port,<br/>sessionSecret"]
        Tokens["tokens:<br/>jwt, inactivity,<br/>internal"]
        Keycloak["keycloak:<br/>realm, client,<br/>baseUrl, secret"]
        AWS["aws:<br/>region, emailQueueUrl,<br/>accessKeyId,<br/>secretAccessKey"]
        Sentry["sentry:<br/>dsn, environment,<br/>tracesSampleRate"]
        
        Root --> Database
        Root --> Server
        Root --> Tokens
        Root --> Keycloak
        Root --> AWS
        Root --> Sentry
    end
    
    subgraph "Usage in Application"
        PrismaService["PrismaService<br/>Uses config.database"]
        ExpressApp["Express app<br/>Uses config.server.port"]
        JWTMiddleware["JWT middleware<br/>Uses config.tokens.jwt"]
        KeycloakAuth["Keycloak auth<br/>Uses config.keycloak"]
        EmailService["Email service<br/>Uses config.aws"]
        SentryInit["Sentry init<br/>Uses config.sentry"]
    end
    
    Database --> PrismaService
    Server --> ExpressApp
    Tokens --> JWTMiddleware
    Keycloak --> KeycloakAuth
    AWS --> EmailService
    Sentry --> SentryInit
```

**Interface definition:**

The `UnifiedConfig` interface is defined at [/blog-api/src/config/unifiedConfig.ts]() and contains nested objects for each service domain. Each property has explicit TypeScript types:

- `database.port: number` (not `string | undefined`)
- `server.sessionSecret: string` (guaranteed to exist)
- `sentry.tracesSampleRate: number` (parsed from string)

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:73-114]()

---

## Implementation Pattern

### File Structure

```
blog-api/
├── config.ini                     # Gitignored, local overrides
├── src/
│   └── config/
│       └── unifiedConfig.ts       # Single source of truth
```

### Loading Implementation

[/blog-api/src/config/unifiedConfig.ts]() contains the loading logic:

```typescript
import * as fs from 'fs';
import * as path from 'path';
import * as ini from 'ini';

const configPath = path.join(__dirname, '../../config.ini');
const iniConfig = ini.parse(fs.readFileSync(configPath, 'utf-8'));

export const config: UnifiedConfig = {
    database: {
        host: iniConfig.database?.host || process.env.DB_HOST || 'localhost',
        port: parseInt(iniConfig.database?.port || process.env.DB_PORT || '3306'),
        username: iniConfig.database?.username || process.env.DB_USER || 'root',
        password: iniConfig.database?.password || process.env.DB_PASSWORD || '',
        database: iniConfig.database?.database || process.env.DB_NAME || 'blog_dev',
    },
    // ... more sections
};
```

**Key implementation details:**

1. **File read at module load time** - `fs.readFileSync` executes when module is imported
2. **INI parsing** - Uses `ini` package to parse section-based configuration
3. **Type coercion** - `parseInt()` converts string values to numbers
4. **Optional chaining** - `iniConfig.database?.host` prevents errors if section missing

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:117-155]()

---

## Validation and Fail-Fast

### Startup Validation

Critical configuration values are validated immediately after loading:

```typescript
// Validate critical config
if (!config.tokens.jwt) {
    throw new Error('JWT secret not configured!');
}

if (!config.database.host) {
    throw new Error('Database host not configured!');
}
```

This **fails fast** - application won't start with invalid configuration, preventing runtime errors in production.

**Validation locations:**

- Immediately after `config` object creation in `unifiedConfig.ts`
- Before database connection in `PrismaService`
- Before starting Express server in `app.ts`

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:144-146]()

---

## config.ini Structure

### Example Configuration File

```ini
[database]
host = localhost
port = 3306
username = root
password = password1
database = blog_dev

[server]
port = 3002
sessionSecret = your-secret-here

[tokens]
jwt = your-jwt-secret
inactivity = 30m
internal = internal-api-token

[keycloak]
realm = myapp
client = myapp-client
baseUrl = http://localhost:8080
secret = keycloak-client-secret

[sentry]
dsn = https://your-sentry-dsn
environment = development
tracesSampleRate = 0.1
```

**File characteristics:**

- **INI format** - Section-based, human-readable
- **Gitignored** - Never committed to repository
- **Development-focused** - Used for local development overrides
- **Optional** - Application falls back to environment variables

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:160-189]()

---

## Secrets Management

### Security Rules

| Rule | Applies To | Enforcement |
|------|-----------|-------------|
| **Never commit secrets** | config.ini, .env, *.pem, *.key | .gitignore |
| **Production uses env vars** | All secrets | Container/server environment |
| **Development uses config.ini** | Non-sensitive defaults | Local file |
| **Sentry DSN can be public** | sentry.dsn | Can be in code |

### .gitignore Configuration

```gitignore
# Configuration files with secrets
config.ini
.env
sentry.ini

# SSL certificates
*.pem
*.key
```

### Production Environment Variables

In production deployments (Docker, Kubernetes, AWS):

```bash
# Set via container environment
DB_PASSWORD=secure-production-password
JWT_SECRET=secure-production-jwt-secret
KEYCLOAK_SECRET=secure-keycloak-secret
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
```

The precedence order ensures production environment variables override development defaults, but `config.ini` (if present) takes highest priority for local testing.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:207-235]()

---

## Migration from process.env

### Detection Strategy

Find all direct `process.env` usage:

```bash
grep -r "process.env" blog-api/src/ --include="*.ts" | wc -l
```

In legacy codebases, this often returns 50-200+ instances spread across files.

### Refactoring Pattern

**Before migration:**

```typescript
// Scattered throughout UserService.ts, EmailService.ts, etc.
const timeout = parseInt(process.env.OPENID_HTTP_TIMEOUT_MS || '15000');
const keycloakUrl = process.env.KEYCLOAK_BASE_URL;
const jwtSecret = process.env.JWT_SECRET;
```

**After migration:**

```typescript
import { config } from './config/unifiedConfig';

const timeout = config.keycloak.timeout;
const keycloakUrl = config.keycloak.baseUrl;
const jwtSecret = config.tokens.jwt;
```

### Migration Benefits

| Aspect | Before | After |
|--------|--------|-------|
| **Type safety** | `string \| undefined` | `number`, `string` (guaranteed) |
| **Centralization** | 200+ scattered usages | 1 file defines all config |
| **Testing** | Mock `process.env` globally | Mock `config` object |
| **Validation** | Runtime crashes | Startup failure with clear error |
| **Defaults** | Duplicated 200+ times | Defined once |
| **Typo detection** | No compile error | TypeScript catches typos |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:237-270]()

---

## Usage in Application Code

### Diagram: Configuration Consumption Pattern

```mermaid
graph LR
    subgraph "unifiedConfig.ts"
        ConfigExport["export const config:<br/>UnifiedConfig"]
    end
    
    subgraph "Services Layer"
        PrismaService["PrismaService.ts<br/>import { config }"]
        EmailService["EmailService.ts<br/>import { config }"]
        KeycloakService["KeycloakService.ts<br/>import { config }"]
    end
    
    subgraph "Middleware Layer"
        JWTMiddleware["jwtMiddleware.ts<br/>import { config }"]
        SSOMiddleware["ssoMiddleware.ts<br/>import { config }"]
    end
    
    subgraph "Application Init"
        AppEntry["app.ts<br/>import { config }"]
        SentryInstrument["instrument.ts<br/>import { config }"]
    end
    
    ConfigExport --> PrismaService
    ConfigExport --> EmailService
    ConfigExport --> KeycloakService
    ConfigExport --> JWTMiddleware
    ConfigExport --> SSOMiddleware
    ConfigExport --> AppEntry
    ConfigExport --> SentryInstrument
    
    PrismaService -->|"config.database.*"| DBUsage["new PrismaClient()"]
    EmailService -->|"config.aws.*"| AWSUsage["SQS.sendMessage()"]
    JWTMiddleware -->|"config.tokens.jwt"| JWTUsage["jwt.verify()"]
    AppEntry -->|"config.server.port"| ServerUsage["app.listen()"]
    SentryInstrument -->|"config.sentry.*"| SentryUsage["Sentry.init()"]
```

**Import pattern:**

Every file that needs configuration imports from the single source:

```typescript
import { config } from './config/unifiedConfig';
// Or with relative path: '../../../config/unifiedConfig'
```

**No circular dependencies** - `unifiedConfig.ts` imports no application code, only Node.js built-ins and `ini` package.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:73-155](), [.claude/skills/backend-dev-guidelines/resources/configuration.md:248-263]()

---

## Testing with Mock Configuration

### Mock Implementation

```typescript
// test/mocks/mockConfig.ts
export const mockConfig = {
    database: {
        host: 'localhost',
        port: 5432,
        username: 'test',
        password: 'test',
        database: 'test_db',
    },
    server: {
        port: 0, // Random port for tests
        sessionSecret: 'test-secret',
    },
    tokens: {
        jwt: 'test-jwt-secret',
        inactivity: '30m',
        internal: 'test-internal-token',
    },
    // ... minimal test values
};
```

### Usage in Tests

```typescript
import { mockConfig } from './mocks/mockConfig';

jest.mock('../config/unifiedConfig', () => ({
    config: mockConfig,
}));

// Now all imports of config use mockConfig
```

**Benefits over mocking `process.env`:**

- No global state mutation
- Type-safe mock values
- Single mock file for all tests
- Easy to customize per test suite

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:28-35]()

---

## Summary Table

| Configuration Aspect | Implementation |
|---------------------|----------------|
| **Pattern name** | UnifiedConfig |
| **File location** | `/blog-api/src/config/unifiedConfig.ts` |
| **Precedence** | config.ini → process.env → defaults |
| **Type safety** | TypeScript interface with explicit types |
| **Validation** | Fail-fast at startup |
| **Secrets** | .gitignore config.ini, use env vars in prod |
| **Testing** | Mock `config` object, not `process.env` |
| **Migration** | Replace all `process.env` with `config.*` |
| **Related patterns** | See [Database Patterns](#4.1.3) for PrismaService, [Sentry and Monitoring](#4.1.7) for Sentry init |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/configuration.md:1-276]()

---

# Page: Complete Examples

# Complete Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/complete-examples.md](.claude/skills/backend-dev-guidelines/resources/complete-examples.md)

</details>



This page provides end-to-end working examples demonstrating how the layered architecture patterns from [Layered Architecture](#4.1.1), error handling from [Async and Error Handling](#4.1.2), database patterns from [Database Patterns](#4.1.3), and middleware patterns from [Middleware Patterns](#4.1.4) work together in complete, production-tested implementations.

Each example shows the full stack from route registration through controller validation, service business logic, and repository data access. These examples serve as reference implementations when building new features or refactoring existing code.

---

## Component Architecture Overview

The backend-dev-guidelines skill demonstrates a four-layer architecture. The following table maps each layer to its responsibilities and the example classes used throughout this page:

| Layer | Purpose | Example Class | File Path |
|-------|---------|---------------|-----------|
| **Routes** | HTTP endpoint registration, middleware ordering | `userRoutes` | `routes/userRoutes.ts` |
| **Controllers** | Request/response handling, validation, error formatting | `UserController` | `controllers/UserController.ts` |
| **Services** | Business logic, orchestration, permission checks | `UserService` | `services/userService.ts` |
| **Repositories** | Database access, query optimization | `UserRepository` | `repositories/UserRepository.ts` |

Each layer has a single, well-defined responsibility and depends only on the layer below it. Routes call Controllers, Controllers call Services, Services call Repositories.

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:1-639]()

---

## UserController: Complete Controller Pattern

The `UserController` class demonstrates all controller best practices in a single reference implementation. It extends `BaseController` to inherit standardized error handling and response formatting.

### Key Patterns Demonstrated

The controller at [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:20-120]() implements:

1. **Dependency Injection**: Instantiates `UserService` in constructor
2. **Validation**: Uses Zod schemas (`createUserSchema`, `updateUserSchema`) to validate request bodies
3. **Error Handling**: Catches validation errors separately and returns 400 status codes
4. **Performance Tracking**: Wraps database operations with `withTransaction()` for Sentry monitoring
5. **Breadcrumbs**: Adds context before operations using `addBreadcrumb()`
6. **Response Formatting**: Uses inherited `handleSuccess()` and `handleError()` methods

### Method Examples

| Method | Lines | Validates | Business Logic | Error Handling |
|--------|-------|-----------|----------------|----------------|
| `getUser()` | 36-61 | None | Checks if user exists | 404 for not found |
| `listUsers()` | 63-70 | None | None | Generic 500 |
| `createUser()` | 72-91 | `createUserSchema` | None (delegated to service) | 400 for validation |
| `updateUser()` | 93-109 | `updateUserSchema` | None | 400 for validation |
| `deleteUser()` | 111-118 | None | None | Generic 500 |

The pattern is consistent: validate input → call service → format response → catch errors.

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:16-121]()

---

## UserService: Complete Service Pattern

The `UserService` class at [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:128-201]() demonstrates service-layer patterns including business rule enforcement, dependency injection, and custom error types.

### Business Rule Enforcement

The service enforces two critical business rules:

1. **Age Validation** (line 151-153): Users must be 18 or older. Throws `ValidationError` if violated.
2. **Email Uniqueness** (lines 156-159, 182-187): Prevents duplicate email addresses. Throws `ConflictError` if email already exists.

These rules are **not** enforced at the database level (no constraints) or controller level (no validation schema checks). They exist purely as business logic in the service layer, allowing them to be modified without database migrations or API contract changes.

### Dependency Injection Pattern

```typescript
constructor(userRepository?: UserRepository) {
    this.userRepository = userRepository || new UserRepository();
}
```

This pattern at [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:137-139]() allows:
- **Production**: Default instantiation with `new UserRepository()`
- **Testing**: Inject mock repository for unit tests
- **Flexibility**: Swap repository implementations without changing service code

### Error Type Usage

The service uses custom error types from `../types/errors`:

| Error Type | Usage | HTTP Status |
|------------|-------|-------------|
| `ValidationError` | Business rule violations (age < 18) | 400 |
| `ConflictError` | Duplicate resources (email exists) | 409 |
| `NotFoundError` | Missing resources (user not found) | 404 |

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:124-201]()

---

## UserRepository: Complete Repository Pattern

The `UserRepository` class at [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:264-317]() demonstrates data access patterns using Prisma.

### Query Methods

Each method follows the pattern: use `PrismaService.main.user` → specify where conditions → include relations → return typed result.

| Method | Purpose | Includes | Special Logic |
|--------|---------|----------|---------------|
| `findById()` | Get single user by ID | `profile` | Returns `null` if not found |
| `findByEmail()` | Get single user by email | `profile` | Returns `null` if not found |
| `findActive()` | Get all active users | `profile` | Filters `isActive: true`, orders by `createdAt` |
| `create()` | Insert new user | `profile` | Accepts `Prisma.UserCreateInput` |
| `update()` | Modify existing user | `profile` | Accepts `Prisma.UserUpdateInput` |
| `delete()` | Soft delete user | None | Sets `isActive: false`, `deletedAt: Date` |

### Soft Delete Pattern

The `delete()` method at [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:306-315]() implements soft deletion:
- Does not use `PrismaService.main.user.delete()`
- Uses `update()` instead to set flags
- Preserves data for audit trails and recovery
- Pairs with `findActive()` which filters by `isActive: true`

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:259-317]()

---

## Route Registration Pattern

The route file at [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:209-255]() demonstrates Express route registration with consistent middleware ordering.

### Middleware Chain Structure

```
Route → SSOMiddlewareClient.verifyLoginStatus → auditMiddleware → controller method
```

Every route follows this exact pattern:

```typescript
router.METHOD(
    'path',
    SSOMiddlewareClient.verifyLoginStatus,  // Authentication first
    auditMiddleware,                         // Audit logging second
    async (req, res) => controller.method(req, res)  // Controller last
);
```

### Complete Route Table

| HTTP Method | Path | Controller Method | Purpose |
|-------------|------|-------------------|---------|
| GET | `/` | `listUsers()` | Get all active users |
| GET | `/:id` | `getUser()` | Get single user by ID |
| POST | `/` | `createUser()` | Create new user |
| PUT | `/:id` | `updateUser()` | Update existing user |
| DELETE | `/:id` | `deleteUser()` | Soft delete user |

The route file is 46 lines total. Each route is 5-6 lines. This demonstrates the principle: **routes should be thin**—they only register endpoints and apply middleware.

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:205-256]()

---

## Complete Request Flow

The following diagram shows the complete execution flow for a `POST /api/users` request, mapping to actual code entities:

```mermaid
sequenceDiagram
    participant Client
    participant Express as "Express Router"
    participant SSO as "SSOMiddlewareClient"
    participant Audit as "auditMiddleware"
    participant UC as "UserController"
    participant Zod as "createUserSchema"
    participant US as "UserService"
    participant UR as "UserRepository"
    participant Prisma as "PrismaService.main"
    
    Client->>Express: "POST /api/users"
    Note over Client,Express: Request body: { email, firstName, lastName, age }
    
    Express->>SSO: "verifyLoginStatus()"
    SSO-->>Express: "Sets res.locals.userId"
    
    Express->>Audit: "auditMiddleware()"
    Audit-->>Express: "Logs via AsyncLocalStorage"
    
    Express->>UC: "createUser(req, res)"
    
    UC->>Zod: "createUserSchema.parse(req.body)"
    alt "Validation Fails"
        Zod-->>UC: "Throws ZodError"
        UC->>Client: "400 Bad Request"
    else "Validation Succeeds"
        Zod-->>UC: "Returns CreateUserDTO"
        
        UC->>US: "create(validated)"
        
        US->>US: "Check age >= 18"
        alt "Age < 18"
            US-->>UC: "Throws ValidationError"
            UC->>Client: "400 Bad Request"
        end
        
        US->>UR: "findByEmail(email)"
        UR->>Prisma: "user.findUnique({ where: { email } })"
        Prisma-->>UR: "Returns User | null"
        UR-->>US: "Returns User | null"
        
        alt "Email Exists"
            US-->>UC: "Throws ConflictError"
            UC->>Client: "409 Conflict"
        else "Email Available"
            US->>UR: "create({ email, profile: { create: {...} } })"
            UR->>Prisma: "user.create({ data, include: { profile: true } })"
            Prisma-->>UR: "Returns User with Profile"
            UR-->>US: "Returns User with Profile"
            US-->>UC: "Returns User with Profile"
            
            UC->>UC: "handleSuccess(res, user, message, 201)"
            UC->>Client: "201 Created + User JSON"
        end
    end
```

### Key Observations

1. **Authentication happens first**: `SSOMiddlewareClient` sets `res.locals.userId` before controller runs
2. **Validation is the first controller action**: Zod parsing fails fast if input is invalid
3. **Business rules are enforced in service**: Age check and email uniqueness happen in `UserService`
4. **Repository abstracts Prisma**: `UserRepository` translates service calls to Prisma queries
5. **Error handling cascades up**: Each layer throws typed errors that bubble to `BaseController.handleError()`

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:605-630]()

---

## Refactoring Example: Bad to Good

The complete-examples.md file demonstrates a before/after refactoring at [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:321-460]().

### Before: Anti-Pattern (Business Logic in Routes)

The original route file was **200+ lines** with business logic embedded directly in route handlers:

**Problems Identified:**
- Permission checks in route handler (lines 334-338)
- Direct repository access from route (lines 341-345)
- Impersonation logic in route (lines 348-350)
- No separation of concerns
- Untestable without HTTP mocking
- Impossible to reuse logic elsewhere

### After: Clean Separation

The refactored implementation splits into three files with **8 + 25 + 40 = 73 total lines**:

| File | Lines | Responsibility |
|------|-------|----------------|
| `routes/postRoutes.ts` | 8 | Route registration only |
| `controllers/PostController.ts` | 25 | Validation and response formatting |
| `services/postService.ts` | 40 | Business logic, permissions, impersonation |

### Key Improvements

1. **Route file is 8 lines** (was 200+): Only registers endpoint and middleware
2. **Controller focuses on HTTP**: Validates input, calls service, formats response
3. **Service is testable**: Can unit test permission logic without HTTP layer
4. **Business logic is reusable**: Other entry points (CLI, cron jobs) can call `postService.createPost()`

This pattern appears throughout the codebase: when you see a route file over 50 lines, it's a refactoring candidate.

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:321-460]()

---

## End-to-End Feature Integration

The following diagram shows how all components connect for the complete user management feature:

```mermaid
graph TB
    subgraph "Route Layer (routes/userRoutes.ts)"
        Routes["userRoutes Router"]
        GET["/users (GET)"]
        POST["/users (POST)"]
        PUT["/users/:id (PUT)"]
        DELETE["/users/:id (DELETE)"]
    end
    
    subgraph "Middleware"
        SSO["SSOMiddlewareClient.verifyLoginStatus"]
        Audit["auditMiddleware"]
    end
    
    subgraph "Controller Layer (controllers/UserController.ts)"
        UC["UserController extends BaseController"]
        UC_Get["getUser(req, res)"]
        UC_Create["createUser(req, res)"]
        UC_Update["updateUser(req, res)"]
        UC_Delete["deleteUser(req, res)"]
    end
    
    subgraph "Validation (validators/userSchemas.ts)"
        CreateSchema["createUserSchema (Zod)"]
        UpdateSchema["updateUserSchema (Zod)"]
    end
    
    subgraph "Service Layer (services/userService.ts)"
        US["UserService"]
        US_Find["findById(id)"]
        US_Create["create(data)"]
        US_Update["update(id, data)"]
        US_Delete["delete(id)"]
    end
    
    subgraph "Repository Layer (repositories/UserRepository.ts)"
        UR["UserRepository"]
        UR_FindId["findById(id)"]
        UR_FindEmail["findByEmail(email)"]
        UR_Create["create(data)"]
        UR_Update["update(id, data)"]
        UR_Delete["delete(id) - soft delete"]
    end
    
    subgraph "Database (@project-lifecycle-portal/database)"
        Prisma["PrismaService.main.user"]
    end
    
    subgraph "Types (types/user.types.ts)"
        UserType["User interface"]
        CreateDTO["CreateUserDTO"]
        UpdateDTO["UpdateUserDTO"]
    end
    
    Routes --> GET
    Routes --> POST
    Routes --> PUT
    Routes --> DELETE
    
    GET --> SSO
    POST --> SSO
    PUT --> SSO
    DELETE --> SSO
    
    SSO --> Audit
    
    Audit --> UC_Get
    Audit --> UC_Create
    Audit --> UC_Update
    Audit --> UC_Delete
    
    UC_Get --> UC
    UC_Create --> UC
    UC_Update --> UC
    UC_Delete --> UC
    
    UC_Create --> CreateSchema
    UC_Update --> UpdateSchema
    
    UC_Get --> US_Find
    UC_Create --> US_Create
    UC_Update --> US_Update
    UC_Delete --> US_Delete
    
    US_Find --> US
    US_Create --> US
    US_Update --> US
    US_Delete --> US
    
    US_Find --> UR_FindId
    US_Create --> UR_FindEmail
    US_Create --> UR_Create
    US_Update --> UR_FindId
    US_Update --> UR_FindEmail
    US_Update --> UR_Update
    US_Delete --> UR_FindId
    US_Delete --> UR_Delete
    
    UR_FindId --> UR
    UR_FindEmail --> UR
    UR_Create --> UR
    UR_Update --> UR
    UR_Delete --> UR
    
    UR --> Prisma
    
    CreateSchema -.-> CreateDTO
    UpdateSchema -.-> UpdateDTO
    UC -.-> UserType
    US -.-> UserType
    US -.-> CreateDTO
    US -.-> UpdateDTO
    UR -.-> UserType
```

### File Structure Summary

The complete feature requires 7 files:

| File | Lines | Purpose |
|------|-------|---------|
| `types/user.types.ts` | ~20 | Type definitions (User, CreateUserDTO, UpdateUserDTO) |
| `validators/userSchemas.ts` | ~15 | Zod validation schemas |
| `repositories/UserRepository.ts` | ~54 | Data access (6 methods) |
| `services/userService.ts` | ~70 | Business logic (5 methods + validation) |
| `controllers/UserController.ts` | ~100 | Request handling (5 endpoints) |
| `routes/userRoutes.ts` | ~46 | Route registration (5 routes) |
| `app.ts` | ~1 | Register routes with Express |

**Total**: ~306 lines for complete CRUD functionality with authentication, validation, business rules, and soft deletion.

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:463-631]()

---

## Data Flow Architecture

The following diagram illustrates how data transforms as it flows through each layer:

```mermaid
graph LR
    subgraph "Client Request"
        Raw["Raw HTTP Body<br/>{ email, firstName, lastName, age }"]
    end
    
    subgraph "Controller Layer"
        Validated["Validated DTO<br/>createUserSchema.parse()"]
    end
    
    subgraph "Service Layer"
        BusinessChecked["Business-Rule Validated<br/>age >= 18<br/>email unique"]
    end
    
    subgraph "Repository Layer"
        PrismaInput["Prisma.UserCreateInput<br/>{ email, profile: { create: {...} } }"]
    end
    
    subgraph "Database"
        Stored["Stored Record<br/>User + UserProfile"]
    end
    
    subgraph "Repository Return"
        WithRelations["User with Relations<br/>include: { profile: true }"]
    end
    
    subgraph "Service Return"
        ServiceData["User with Profile<br/>(unchanged)"]
    end
    
    subgraph "Controller Return"
        Response["HTTP 201 Response<br/>{ success: true, data: user, message: '...' }"]
    end
    
    Raw --> Validated
    Validated --> BusinessChecked
    BusinessChecked --> PrismaInput
    PrismaInput --> Stored
    Stored --> WithRelations
    WithRelations --> ServiceData
    ServiceData --> Response
```

### Transformation Summary

1. **Controller**: `req.body` (unknown) → `CreateUserDTO` (typed)
2. **Service**: `CreateUserDTO` → `Prisma.UserCreateInput` (database format)
3. **Repository**: `Prisma.UserCreateInput` → Database write → `User` (with relations)
4. **Service**: `User` (unchanged, passes through)
5. **Controller**: `User` → HTTP response with metadata

Each layer adds value:
- **Controller**: Type safety and validation
- **Service**: Business logic enforcement
- **Repository**: Relation loading and query optimization
- **Service**: Transaction coordination (if needed)
- **Controller**: Response formatting and status codes

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:1-639]()

---

## Integration Checklist

When implementing a new feature using these patterns, follow this checklist:

### 1. Define Types First
- [ ] Create interface in `types/*.types.ts`
- [ ] Create DTOs for input/output
- [ ] Ensure types are exported

### 2. Create Validation Schemas
- [ ] Define Zod schemas in `validators/*.schemas.ts`
- [ ] Validate all required fields
- [ ] Add format checks (email, min/max, etc.)

### 3. Implement Repository
- [ ] Create class in `repositories/*Repository.ts`
- [ ] Use `PrismaService.main` for queries
- [ ] Include necessary relations
- [ ] Consider query optimization (N+1 prevention)

### 4. Implement Service
- [ ] Create class in `services/*Service.ts`
- [ ] Inject repository in constructor (with default)
- [ ] Enforce business rules
- [ ] Throw typed errors (ValidationError, ConflictError, NotFoundError)

### 5. Implement Controller
- [ ] Create class extending `BaseController` in `controllers/*Controller.ts`
- [ ] Inject service in constructor
- [ ] Use Zod schemas in try/catch
- [ ] Call service methods
- [ ] Use `handleSuccess()` and `handleError()`

### 6. Register Routes
- [ ] Create file in `routes/*Routes.ts`
- [ ] Apply `SSOMiddlewareClient.verifyLoginStatus` first
- [ ] Apply `auditMiddleware` second
- [ ] Call controller methods
- [ ] Keep route file under 50 lines

### 7. Register in App
- [ ] Import routes in `app.ts`
- [ ] Mount with `app.use('/api/resource', routes)`

This checklist ensures consistent implementation across all features.

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:463-631]()

---

## Related Resources

For deeper understanding of individual patterns demonstrated in these examples:

- **Architecture**: See [Layered Architecture](#4.1.1) for detailed explanation of the four-layer pattern
- **Error Handling**: See [Async and Error Handling](#4.1.2) for `BaseController`, custom error types, and `asyncErrorWrapper`
- **Database**: See [Database Patterns](#4.1.3) for `PrismaService`, transaction management, and N+1 prevention
- **Middleware**: See [Middleware Patterns](#4.1.4) for `SSOMiddlewareClient`, `auditMiddleware`, and ordering requirements
- **Configuration**: See [Configuration Management](#4.1.5) for `UnifiedConfig` usage in services

Sources: [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:634-639]()

---

# Page: Sentry and Monitoring

# Sentry and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md](.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md)

</details>



## Purpose and Scope

This document describes the Sentry v8 integration patterns used in the backend microservices architecture. It covers error capture across all application layers, performance monitoring for database operations and API endpoints, cron job tracking, and PII protection strategies.

For general error handling patterns (AppError classes, asyncErrorWrapper), see [Async and Error Handling](#4.1.2). For controller-specific error handling implementation, see [Complete Examples](#4.1.6).

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:1-337]()

---

## Initialization Architecture

### instrument.ts Pattern

Sentry initialization occurs in `src/instrument.ts`, which must be imported before any other code in both server entry points and cron jobs. The initialization file reads configuration from `sentry.ini`, applies PII protection filters, and registers comprehensive integrations.

**Configuration Loading Sequence:**

```mermaid
graph TB
    ServerEntry["server.ts / cron job entry"]
    Instrument["src/instrument.ts<br/>(first import)"]
    ConfigFile["sentry.ini"]
    SentryInit["Sentry.init()"]
    Integrations["Integration Registration"]
    BeforeSend["beforeSend Hook"]
    ServiceTags["Sentry.setTags()<br/>Sentry.setContext()"]
    
    ServerEntry --> Instrument
    Instrument --> ConfigFile
    ConfigFile --> SentryInit
    SentryInit --> Integrations
    SentryInit --> BeforeSend
    Instrument --> ServiceTags
    
    Integrations --> ExtraError["extraErrorDataIntegration<br/>(depth: 5)"]
    Integrations --> LocalVars["localVariablesIntegration"]
    Integrations --> RequestData["requestDataIntegration"]
    Integrations --> Console["consoleIntegration"]
    Integrations --> ContextLines["contextLinesIntegration"]
    Integrations --> PrismaInt["prismaIntegration"]
    
    BeforeSend --> FilterHealth["Filter /healthcheck"]
    BeforeSend --> ScrubHeaders["Delete authorization<br/>Delete cookie"]
    BeforeSend --> MaskEmail["Mask email PII<br/>(keep 2 chars + domain)"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:25-105]()

### Key Configuration Parameters

| Parameter | Location in Code | Purpose |
|-----------|------------------|---------|
| `dsn` | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:43]() | Sentry project identifier |
| `tracesSampleRate` | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:45]() | Performance monitoring sampling (default: 0.1) |
| `profilesSampleRate` | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:46]() | Profiling sampling (default: 0.1) |
| `beforeSend` | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:68-86]() | PII scrubbing and event filtering |
| `ignoreErrors` | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:88-92]() | Regex patterns for non-critical errors |

**PII Protection Implementation:**

The `beforeSend` hook at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:68-86]() implements three protection layers:

1. **Health check filtering:** Returns `null` for `/healthcheck` requests
2. **Header scrubbing:** Deletes `authorization` and `cookie` headers
3. **Email masking:** Reduces `user.email` to `ab***@domain.com` format using regex `^(.{2}).*(@.*)$`

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:25-113]()

---

## Error Capture by Layer

### Layer-Specific Capture Patterns

**Error Capture Flow Across Architecture Layers:**

```mermaid
graph TB
    Request["HTTP Request"]
    Route["Express Route Handler"]
    Controller["Controller.method()"]
    Service["Service.method()"]
    Repository["Repository.method()"]
    Prisma["Prisma Client"]
    
    Request --> Route
    Route --> Controller
    Controller --> Service
    Service --> Repository
    Repository --> Prisma
    
    Controller --> HandleError["BaseController.handleError()"]
    HandleError --> SentryScope1["Sentry.withScope()<br/>+ setTag('controller')<br/>+ setTag('operation')<br/>+ setUser()"]
    SentryScope1 --> Capture1["Sentry.captureException()"]
    
    Service --> TryCatch["try/catch block"]
    TryCatch --> SentryCapture["Sentry.captureException()<br/>+ tags: service, operation<br/>+ extra: userId, entityId"]
    SentryCapture --> Rethrow["throw error"]
    
    Repository --> WorkflowError["try/catch block"]
    WorkflowError --> SentryHelper["SentryHelper.captureOperationError()"]
    SentryHelper --> HelperScope["Sentry.withScope()<br/>+ operationType<br/>+ entityId<br/>+ userId<br/>+ operation"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:116-173]()

### Controller Layer Pattern

Controllers use the `BaseController.handleError()` method at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:122-134](). This method:

1. Creates isolated Sentry scope with `Sentry.withScope()`
2. Sets `controller` tag to `this.constructor.name`
3. Sets `operation` tag to context parameter
4. Extracts user ID from `res.locals.claims.userId`
5. Captures exception with full context
6. Returns standardized error response

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:118-135]()

### Service Layer Pattern

Service layer error capture at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:158-173]() uses inline `Sentry.captureException()` with structured metadata:

```typescript
Sentry.captureException(error, {
    tags: {
        service: 'form',
        operation: 'someOperation'
    },
    extra: {
        userId: currentUser.id,
        entityId: 123
    }
});
```

The pattern always re-throws after capturing to maintain error propagation up the stack.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:155-173]()

### Workflow Layer Pattern

Complex workflows use `SentryHelper.captureOperationError()` at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:145-151](). This helper standardizes operation metadata:

| Metadata Field | Type | Purpose |
|---------------|------|---------|
| `operationType` | Tag | Business operation category (e.g., `POST_CREATION`) |
| `entityId` | Extra | Database entity identifier |
| `userId` | Extra | User performing operation |
| `operation` | Tag | Specific method name |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:137-153]()

---

## Performance Monitoring

### Database Query Tracking

**DatabasePerformanceMonitor Integration:**

```mermaid
graph LR
    QueryCall["Service calls<br/>Prisma query"]
    Monitor["DatabasePerformanceMonitor<br/>.withPerformanceTracking()"]
    StartSpan["Sentry.startSpan()"]
    Execute["Execute Prisma<br/>operation"]
    EndSpan["Span ends<br/>(auto timing)"]
    
    QueryCall --> Monitor
    Monitor --> StartSpan
    StartSpan --> Execute
    Execute --> EndSpan
    
    StartSpan --> SpanName["name: 'db.query.{operation}'"]
    StartSpan --> SpanOp["op: 'db.query'"]
    StartSpan --> Attrs["attributes:<br/>- db.operation<br/>- db.model<br/>- db.duration"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:177-191]()

The `DatabasePerformanceMonitor.withPerformanceTracking()` wrapper at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:184-190]() accepts three parameters:

1. **operation:** Prisma method name (`findMany`, `create`, `update`, etc.)
2. **model:** Prisma model name (`UserProfile`, `Post`, etc.)
3. **callback:** Async function executing the query

Example usage:

```typescript
const result = await DatabasePerformanceMonitor.withPerformanceTracking(
    'findMany',
    'UserProfile',
    async () => {
        return await PrismaService.main.userProfile.findMany({ take: 5 });
    }
);
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:180-191]()

### API Endpoint Spans

Route handlers create performance spans at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:196-209]() using `Sentry.startSpan()`:

```typescript
router.post('/operation', async (req, res) => {
    return await Sentry.startSpan({
        name: 'operation.execute',
        op: 'http.server',
        attributes: {
            'http.method': 'POST',
            'http.route': '/operation'
        }
    }, async () => {
        const result = await performOperation();
        res.json(result);
    });
});
```

The span automatically captures:
- Request method and route
- Execution duration
- Child spans (database queries, external API calls)
- Error status if exception occurs

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:193-209]()

---

## Cron Job Monitoring

### Mandatory Structure

**Cron Job Instrumentation Architecture:**

```mermaid
graph TB
    Shebang["#!/usr/bin/env node"]
    Import["import '../instrument'<br/>(FIRST import)"]
    SentryImport["import * as Sentry"]
    MainFunc["async function main()"]
    StartSpan["Sentry.startSpan()"]
    Logic["Job logic<br/>try/catch"]
    Success["console.log + exit(0)"]
    Error["Sentry.captureException<br/>+ exit(1)"]
    
    Shebang --> Import
    Import --> SentryImport
    SentryImport --> MainFunc
    MainFunc --> StartSpan
    StartSpan --> Logic
    Logic --> Success
    Logic --> Error
    
    StartSpan --> SpanAttrs["name: 'cron.job-name'<br/>op: 'cron'<br/>cron.job: 'job-name'<br/>cron.startTime: ISO string"]
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:213-253]()

### Implementation Requirements

Cron jobs must follow this structure at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:217-253]():

1. **Shebang line:** `#!/usr/bin/env node`
2. **First import:** `import '../instrument'` before any other code
3. **Span wrapper:** All logic inside `Sentry.startSpan()`
4. **Error capture:** `try/catch` with `Sentry.captureException()` and `process.exit(1)`
5. **Success exit:** `console.log()` followed by `process.exit(0)`

Critical tags for cron monitoring:

| Tag | Location | Value Example |
|-----|----------|---------------|
| `cron.job` | Span attributes | `'email-digest-sender'` |
| `cron.startTime` | Span attributes | `new Date().toISOString()` |
| `error.type` | Exception tags | `'execution_error'` |

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:215-253]()

---

## Context Management

### Scope Configuration Pattern

**Sentry Scope Context Layers:**

```mermaid
graph TB
    WithScope["Sentry.withScope()"]
    User["scope.setUser()<br/>id, email, username"]
    Tags["scope.setTag()<br/>service, endpoint, method"]
    Context["scope.setContext()<br/>structured data"]
    Breadcrumbs["scope.addBreadcrumb()<br/>timeline events"]
    Capture["Sentry.captureException()"]
    
    WithScope --> User
    WithScope --> Tags
    WithScope --> Context
    WithScope --> Breadcrumbs
    User --> Capture
    Tags --> Capture
    Context --> Capture
    Breadcrumbs --> Capture
```

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:257-292]()

### Context Types

The rich context example at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:262-291]() demonstrates four context mechanisms:

**1. User Context (`setUser`)**
```typescript
scope.setUser({
    id: user.id,
    email: user.email,
    username: user.username
});
```

**2. Tags (`setTag`)**
- Purpose: Filterable key-value pairs
- Examples: `service`, `endpoint`, `method`
- Used for: Sentry issue grouping and search

**3. Structured Context (`setContext`)**
```typescript
scope.setContext('operation', {
    type: 'workflow.complete',
    workflowId: 123,
    stepId: 456
});
```

**4. Breadcrumbs (`addBreadcrumb`)**
```typescript
scope.addBreadcrumb({
    category: 'workflow',
    message: 'Starting step completion',
    level: 'info',
    data: { stepId: 456 }
});
```

Breadcrumbs create a timeline of events leading to an error, useful for debugging complex workflows.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:257-292]()

---

## Anti-patterns and Common Mistakes

### Critical Errors to Avoid

**Anti-pattern Matrix:**

| Anti-pattern | Code Location | Correct Pattern |
|-------------|---------------|-----------------|
| Swallowing errors | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:300-304]() | Always capture with `Sentry.captureException()` |
| Generic error messages | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:306-307]() | Use descriptive AppError classes |
| Exposing sensitive data | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:309-312]() | Never pass passwords, tokens, or raw PII |
| Unhandled async | [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:314-317]() | Use `async/await` with `try/catch` |

**Swallowing Errors Example:**

```typescript
// ❌ Silent failure
try {
    await riskyOperation();
} catch (error) {
    // No error capture or logging
}

// ✅ Proper capture
try {
    await riskyOperation();
} catch (error) {
    Sentry.captureException(error);
    throw error; // Propagate up stack
}
```

**Async Error Handling:**

The unhandled promise pattern at [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:315-328]() shows incorrect usage:

```typescript
// ❌ Missing async error handling
async function bad() {
    fetchData().then(data => processResult(data)); // Rejection unhandled
}

// ✅ Proper async handling
async function good() {
    try {
        const data = await fetchData();
        processResult(data);
    } catch (error) {
        Sentry.captureException(error);
        throw error;
    }
}
```

The correct pattern uses `await` with `try/catch` instead of `.then()` chains, ensuring all rejections are captured.

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:295-329]()

---

## Integration with Other Patterns

This monitoring strategy integrates with:

- **BaseController:** Uses controller error handling pattern (see [Complete Examples](#4.1.6))
- **AppError classes:** Custom error types with status codes (see [Async and Error Handling](#4.1.2))
- **PrismaService:** Database layer monitoring (see [Database Patterns](#4.1.3))
- **Middleware stack:** Error boundary implementation (see [Middleware Patterns](#4.1.4))

**Sources:** [.claude/skills/backend-dev-guidelines/resources/sentry-and-monitoring.md:333-337]()

---

# Page: Other Skills

# Other Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an overview of four production-tested skills beyond `backend-dev-guidelines`: `frontend-dev-guidelines`, `skill-developer`, `route-tester`, and `error-tracking`. These skills follow the same modular structure and progressive disclosure pattern described in [Progressive Disclosure Pattern](#2.2), with main SKILL.md files under 500 lines and focused resource files for detailed topics.

For detailed documentation of backend development patterns, see [backend-dev-guidelines](#4.1).

---

## Skill Overview

The following table summarizes the four skills covered in this section:

| Skill | Primary Focus | Resource Files | Total Lines | Target Users |
|-------|--------------|----------------|-------------|--------------|
| **frontend-dev-guidelines** | React/MUI v7/TypeScript | 11 | ~398 | Frontend developers |
| **skill-developer** | Skill creation/management | 7 | ~426 | Infrastructure developers |
| **route-tester** | API testing with authentication | 4 | ~389 | Backend/QA engineers |
| **error-tracking** | Sentry integration | 3 | ~250 | DevOps/monitoring teams |

All skills are located in [.claude/skills/]() and activate via pattern matching configured in [.claude/skills/skill-rules.json]().

**Sources:** [README.md:144-156]()

---

## Skill Activation Patterns

The following diagram shows how each skill activates based on file paths and prompt keywords:

```mermaid
graph TB
    subgraph "skill-activation-prompt Hook"
        PromptAnalysis["Analyze user prompt"]
        FileContext["Get current file path"]
    end
    
    subgraph "frontend-dev-guidelines"
        FE_Path["Path: frontend/**/*.tsx<br/>frontend/**/*.ts"]
        FE_Keywords["Keywords: component, hook,<br/>mui, material-ui, react"]
        FE_Skill[".claude/skills/<br/>frontend-dev-guidelines/"]
    end
    
    subgraph "skill-developer"
        SD_Path["Path: .claude/skills/**/*<br/>.claude/agents/**/*"]
        SD_Keywords["Keywords: skill, agent,<br/>hook, command"]
        SD_Skill[".claude/skills/<br/>skill-developer/"]
    end
    
    subgraph "route-tester"
        RT_Path["Path: backend/**/routes/**/*.ts<br/>backend/**/*Controller.ts"]
        RT_Keywords["Keywords: route test,<br/>api test, endpoint"]
        RT_Skill[".claude/skills/<br/>route-tester/"]
    end
    
    subgraph "error-tracking"
        ET_Path["Path: backend/**/*.ts<br/>frontend/**/*.tsx"]
        ET_Keywords["Keywords: sentry,<br/>error tracking, monitoring"]
        ET_Skill[".claude/skills/<br/>error-tracking/"]
    end
    
    PromptAnalysis --> FE_Keywords
    PromptAnalysis --> SD_Keywords
    PromptAnalysis --> RT_Keywords
    PromptAnalysis --> ET_Keywords
    
    FileContext --> FE_Path
    FileContext --> SD_Path
    FileContext --> RT_Path
    FileContext --> ET_Path
    
    FE_Keywords --> FE_Skill
    FE_Path --> FE_Skill
    
    SD_Keywords --> SD_Skill
    SD_Path --> SD_Skill
    
    RT_Keywords --> RT_Skill
    RT_Path --> RT_Skill
    
    ET_Keywords --> ET_Skill
    ET_Path --> ET_Skill
```

**Sources:** [README.md:204-213](), [.claude/skills/skill-rules.json]()

---

## frontend-dev-guidelines

### Purpose and Scope

The `frontend-dev-guidelines` skill provides production-tested patterns for React frontends using TypeScript and Material-UI v7. This skill covers component architecture, state management, styling patterns, and integration with backend APIs.

**When to use:**
- Building React components with TypeScript
- Implementing Material-UI v7 components and themes
- Managing form validation and data grids
- Handling frontend error boundaries and user feedback

**Sources:** [README.md:150]()

### Resource Files Structure

The skill contains 11 resource files organized by topic:

```mermaid
graph TB
    Main["SKILL.md<br/>398 lines<br/>High-level overview"]
    
    subgraph "Component Patterns"
        R1["component-structure.md<br/>Component architecture"]
        R2["mui-v7-patterns.md<br/>Material-UI usage"]
        R3["form-handling.md<br/>Validation patterns"]
    end
    
    subgraph "State & Data"
        R4["state-management.md<br/>React state patterns"]
        R5["api-integration.md<br/>Backend communication"]
        R6["data-grid.md<br/>MUI DataGrid usage"]
    end
    
    subgraph "Error Handling"
        R7["error-boundaries.md<br/>Error handling"]
        R8["user-feedback.md<br/>Notifications/alerts"]
    end
    
    subgraph "Testing & Build"
        R9["testing-patterns.md<br/>Component testing"]
        R10["build-config.md<br/>Build configuration"]
        R11["typescript-config.md<br/>TypeScript setup"]
    end
    
    Main --> R1
    Main --> R2
    Main --> R3
    Main --> R4
    Main --> R5
    Main --> R6
    Main --> R7
    Main --> R8
    Main --> R9
    Main --> R10
    Main --> R11
```

**Sources:** [README.md:150](), [.claude/skills/frontend-dev-guidelines/]()

### Key Patterns Covered

| Pattern Area | Description | Example Use Case |
|-------------|-------------|------------------|
| **Component Architecture** | Functional components with TypeScript | `UserProfile.tsx` with typed props |
| **MUI v7 Theming** | Custom theme configuration and usage | Brand colors, typography, breakpoints |
| **Form Validation** | React Hook Form + Zod integration | Login forms, user registration |
| **API Integration** | Axios/fetch patterns with error handling | CRUD operations on entities |
| **DataGrid Usage** | MUI DataGrid with server-side pagination | Post lists, user tables |
| **Error Boundaries** | Component-level error containment | Isolated component failures |

### Integration Considerations

**Path pattern customization required:**

```json
{
  "pathPatterns": [
    "frontend/src/**/*.tsx",
    "frontend/src/**/*.ts",
    "apps/frontend/src/**/*.tsx"
  ]
}
```

Adjust patterns based on your project structure (monorepo vs single app, `src` vs `app` directory).

**Sources:** [README.md:273-279]()

---

## skill-developer

### Purpose and Scope

The `skill-developer` skill is a meta-skill that teaches how to create, structure, and maintain Claude Code skills, agents, hooks, and commands. This skill activates when working on infrastructure files within the `.claude/` directory.

**When to use:**
- Creating new skills or agents
- Modifying existing infrastructure
- Debugging skill activation issues
- Learning the 500-line rule and progressive disclosure pattern

**Sources:** [README.md:148]()

### Resource Files Structure

The skill contains 7 resource files covering infrastructure development:

```mermaid
graph TB
    Main["SKILL.md<br/>426 lines<br/>Infrastructure overview"]
    
    subgraph "Skill Development"
        R1["skill-structure.md<br/>500-line rule"]
        R2["skill-activation.md<br/>skill-rules.json patterns"]
        R3["progressive-disclosure.md<br/>Resource organization"]
    end
    
    subgraph "Other Components"
        R4["agent-creation.md<br/>Agent architecture"]
        R5["hook-development.md<br/>Event-driven hooks"]
        R6["command-patterns.md<br/>Slash commands"]
    end
    
    subgraph "Integration"
        R7["testing-integration.md<br/>Verification steps"]
    end
    
    Main --> R1
    Main --> R2
    Main --> R3
    Main --> R4
    Main --> R5
    Main --> R6
    Main --> R7
```

**Sources:** [README.md:148](), [.claude/skills/skill-developer/]()

### Key Patterns Covered

| Pattern Area | Description | Example Use Case |
|-------------|-------------|------------------|
| **Skill Structure** | Main SKILL.md + resources/ pattern | Creating modular documentation |
| **Activation Rules** | `skill-rules.json` pattern matching | Defining when skills activate |
| **Progressive Disclosure** | Incremental loading strategy | Preventing context overflow |
| **Agent Architecture** | Specialized task executors | Building focused AI workflows |
| **Hook Development** | Event-driven automation | Creating UserPromptSubmit hooks |
| **Command Creation** | Slash command patterns | Building `/dev-docs` style commands |

### Integration Considerations

This skill is self-referential and activates when editing infrastructure files:

```json
{
  "pathPatterns": [
    ".claude/skills/**/*.md",
    ".claude/agents/**/*.md",
    ".claude/hooks/**/*",
    ".claude/commands/**/*"
  ]
}
```

**Sources:** [.claude/skills/skill-rules.json]()

---

## route-tester

### Purpose and Scope

The `route-tester` skill provides patterns for testing authenticated API endpoints, including SSO integration, request preparation, and response validation. This skill bridges development and testing workflows by providing reusable testing strategies.

**When to use:**
- Testing authenticated API routes
- Debugging authentication middleware issues
- Validating request/response payloads
- Creating integration test suites

**Sources:** [README.md:151]()

### Resource Files Structure

The skill contains 4 focused resource files:

```mermaid
graph TB
    Main["SKILL.md<br/>389 lines<br/>Testing overview"]
    
    subgraph "Authentication"
        R1["auth-setup.md<br/>SSO configuration"]
        R2["token-management.md<br/>JWT handling"]
    end
    
    subgraph "Testing Patterns"
        R3["request-preparation.md<br/>Building test requests"]
        R4["response-validation.md<br/>Assertion patterns"]
    end
    
    Main --> R1
    Main --> R2
    Main --> R3
    Main --> R4
```

**Sources:** [README.md:151](), [.claude/skills/route-tester/]()

### Integration with Commands and Agents

The `route-tester` skill works in conjunction with related infrastructure components:

```mermaid
graph LR
    Skill["route-tester skill"]
    Command["/route-research-for-testing<br/>command"]
    Agent1["auth-route-tester<br/>agent"]
    Agent2["auth-route-debugger<br/>agent"]
    
    Skill -->|"Provides patterns to"| Command
    Skill -->|"Guides"| Agent1
    Skill -->|"Guides"| Agent2
    
    Command -->|"Researches routes for"| Agent1
    Agent1 -->|"On failure, launches"| Agent2
```

| Component | File Path | Purpose |
|-----------|-----------|---------|
| **Skill** | `.claude/skills/route-tester/` | Testing patterns and guidelines |
| **Command** | `.claude/commands/route-research-for-testing.md` | Route discovery automation |
| **Tester Agent** | `.claude/agents/auth-route-tester.md` | Execute test workflows |
| **Debugger Agent** | `.claude/agents/auth-route-debugger.md` | Debug failed tests |

**Sources:** [README.md:177-189](), [README.md:193-199]()

### Key Patterns Covered

| Pattern Area | Description | Example Use Case |
|-------------|-------------|------------------|
| **SSO Integration** | SSOMiddlewareClient usage | Testing authenticated routes |
| **Token Management** | JWT acquisition and refresh | Maintaining test sessions |
| **Request Building** | Headers, body, query params | Creating test payloads |
| **Response Validation** | Status codes, schema checks | Verifying API contracts |

---

## error-tracking

### Purpose and Scope

The `error-tracking` skill documents patterns for integrating Sentry error monitoring into backend and frontend services. This skill covers Sentry SDK configuration, custom error contexts, and performance monitoring.

**When to use:**
- Setting up Sentry in new services
- Customizing error capture and filtering
- Adding contextual error information
- Configuring performance monitoring

**Sources:** [README.md:152]()

### Resource Files Structure

The skill contains 3 resource files focused on Sentry integration:

```mermaid
graph TB
    Main["SKILL.md<br/>~250 lines<br/>Sentry overview"]
    
    R1["sentry-config.md<br/>SDK initialization"]
    R2["error-contexts.md<br/>Custom context data"]
    R3["performance-monitoring.md<br/>Transaction tracking"]
    
    Main --> R1
    Main --> R2
    Main --> R3
```

**Sources:** [README.md:152](), [.claude/skills/error-tracking/]()

### Integration with Backend Patterns

The `error-tracking` skill complements backend error handling patterns documented in [Async and Error Handling](#4.1.2):

| Pattern | Backend Guidelines | Error Tracking |
|---------|-------------------|----------------|
| **Error Classes** | `AppError` custom errors | Sentry error classification |
| **Error Context** | Request data in errors | Custom Sentry contexts |
| **Error Handlers** | Global error middleware | Sentry.captureException() |
| **Performance** | Async operation tracking | Transaction monitoring |

### Key Patterns Covered

| Pattern Area | Description | Example Use Case |
|-------------|-------------|------------------|
| **Sentry Initialization** | SDK configuration with DSN | Service startup sequence |
| **Custom Contexts** | User, request, database contexts | Debugging production errors |
| **Error Filtering** | Excluding known/handled errors | Reducing noise in Sentry |
| **Performance Tracking** | Transaction and span creation | Monitoring API latency |
| **Source Maps** | Enabling readable stack traces | Frontend error debugging |

**Sources:** [.claude/skills/error-tracking/]()

---

## Skill-Rules Configuration

### Activation Rule Structure

Each skill requires an entry in [.claude/skills/skill-rules.json]() defining activation patterns:

```mermaid
graph TB
    Rules["skill-rules.json"]
    
    subgraph "Rule Structure"
        SkillID["skillId:<br/>Directory name"]
        Triggers["triggers:<br/>Keyword array"]
        PathPatterns["pathPatterns:<br/>Glob patterns"]
    end
    
    subgraph "Matching Logic"
        PromptMatch["Prompt contains<br/>ANY trigger keyword"]
        PathMatch["Current file matches<br/>ANY path pattern"]
        Both["BOTH conditions<br/>must be true"]
    end
    
    Rules --> SkillID
    Rules --> Triggers
    Rules --> PathPatterns
    
    SkillID --> PromptMatch
    Triggers --> PromptMatch
    PathPatterns --> PathMatch
    
    PromptMatch --> Both
    PathMatch --> Both
    
    Both --> Activate["Skill activates"]
```

### Example Configuration Entries

The following table shows typical `skill-rules.json` entries for each skill:

| Skill | Sample Triggers | Sample Path Patterns | Notes |
|-------|----------------|---------------------|-------|
| **frontend-dev-guidelines** | `["component", "react", "mui"]` | `["frontend/**/*.tsx"]` | Requires customization for project structure |
| **skill-developer** | `["skill", "agent", "hook"]` | `[".claude/**/*"]` | Self-referential, minimal customization |
| **route-tester** | `["route test", "api test"]` | `["**/routes/**/*.ts"]` | Works with backend file structures |
| **error-tracking** | `["sentry", "error tracking"]` | `["**/*.ts", "**/*.tsx"]` | Cross-cutting concern, broad patterns |

**Sources:** [.claude/skills/skill-rules.json](), [README.md:273-279]()

---

## Tech Stack Adaptation

### When Skills Transfer Directly

Skills can be used without modification when your tech stack matches:

| Skill | Required Match | Adaptation Needed |
|-------|---------------|-------------------|
| **frontend-dev-guidelines** | React + MUI v7 + TypeScript | ❌ Heavy if different framework |
| **skill-developer** | Claude Code infrastructure | ✅ None - universal patterns |
| **route-tester** | Any RESTful API | ✅ Minimal - adjust auth mechanism |
| **error-tracking** | Sentry | ❌ Heavy if different error service |

### Adaptation Strategies

**For frontend-dev-guidelines:**
- If using Vue/Angular: Extract component architecture patterns, replace React-specific code
- If using different UI library: Keep component structure, replace MUI examples
- If using JavaScript: Remove TypeScript-specific patterns

**For route-tester:**
- If using different auth: Replace SSO patterns with your authentication mechanism
- If using GraphQL: Adapt request/response patterns for GraphQL queries

**For error-tracking:**
- If using different service: Replace Sentry SDK calls with your provider's API
- Keep error classification and context patterns

**Sources:** [README.md:253-256](), [README.md:291-305]()

---

## Integration Checklist

Follow these steps to integrate any of the four skills:

1. **Copy skill directory** to [.claude/skills/]()
2. **Update skill-rules.json** with appropriate entry
3. **Customize pathPatterns** to match your project structure
4. **Adjust triggers** if using different terminology
5. **Test activation** by editing matching files
6. **Verify suggestions** by using trigger keywords in prompts

For detailed integration instructions, see [Phase 2: First Skill](#7.2).

**Sources:** [README.md:274-283]()

---

# Page: Agents System

# Agents System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/auto-error-resolver.md](.claude/agents/auto-error-resolver.md)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the agents system: specialized AI task executors that perform complex, multi-step operations beyond what skills and hooks provide. Agents are standalone markdown files that define focused workflows with specific objectives, instructions, and success criteria.

For information about development guidelines and patterns, see [Skills System](#4). For automated event-driven behaviors, see [Hooks System](#3). For the complete error resolution workflow that integrates hooks and agents, see [Error Detection and Resolution Workflow](#9).

---

## What Are Agents?

Agents are specialized AI assistants defined in markdown files located in [.claude/agents/]() that execute complex tasks requiring multiple steps, decision-making, and verification. Unlike skills (which provide reference guidelines) and hooks (which automate responses to events), agents are **invoked explicitly** to perform specific work.

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| **Invocation** | `claude --agent <agent-name>` from command line |
| **Structure** | Markdown file with instructions, tools, and success criteria |
| **Scope** | Single focused task (review code, fix errors, generate docs) |
| **State** | Can read from cache files, write results, make multiple edits |
| **Integration** | Standalone or hook-triggered (e.g., via `trigger-build-resolver.sh`) |

### File Structure Pattern

Agents follow a consistent markdown structure:

```
# Agent Name

## Purpose
Clear statement of what this agent does

## Instructions
Step-by-step process the agent should follow

## Tools Available
Which Claude Code tools the agent can use

## Success Criteria
How to verify the task is complete

## Examples (optional)
Sample scenarios or common patterns
```

**Sources:** [README.md:173-190](), [README.md:56-65]()

---

## Agents vs Other Component Types

Understanding how agents differ from other components helps determine when to use each:

| Aspect | Skills | Hooks | Agents | Commands |
|--------|--------|-------|--------|----------|
| **Activation** | Auto-suggested by hooks | Event-triggered (user prompt, tool use, stop) | Manual invocation: `claude --agent` | Manual: `/command-name` |
| **Purpose** | Reference guidelines and patterns | Automate responses to events | Execute complex multi-step tasks | Quick utilities and shortcuts |
| **Scope** | Broad domain knowledge (backend, frontend) | Single event response | Specific objective (review, fix, test) | Single focused action |
| **State** | Read-only reference | Read/write cache files | Read/write files and cache | Varies by command |
| **Customization** | Path patterns in `skill-rules.json` | None for essential, heavy for optional | Hardcoded paths may need updates | Minimal to moderate |
| **Integration Time** | 10 minutes per skill | 15 minutes for essential hooks | 5 minutes per agent | 5 minutes per command |

**Sources:** [README.md:144-199](), Diagram 1 from high-level architecture

---

## Agent Catalog

The repository provides 10 production-tested agents organized by function:

### Review and Planning Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `code-architecture-reviewer` | [.claude/agents/code-architecture-reviewer.md]() | Review code for architectural consistency against established patterns | Before merging features to verify layer separation |
| `plan-reviewer` | [.claude/agents/plan-reviewer.md]() | Analyze development plans for completeness and risk | Before starting complex features |
| `refactor-planner` | [.claude/agents/refactor-planner.md]() | Create detailed refactoring strategies with risk assessment | Planning large-scale code reorganization |

### Error Resolution Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `auto-error-resolver` | [.claude/agents/auto-error-resolver.md]() | Auto-fix TypeScript errors by reading from `.claude/tsc-cache/` | After Stop event when `trigger-build-resolver.sh` detects errors |
| `frontend-error-fixer` | [.claude/agents/frontend-error-fixer.md]() | Debug and fix frontend-specific errors (React, MUI, state) | Runtime errors in React components |

### Testing and Debugging Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `auth-route-tester` | [.claude/agents/auth-route-tester.md]() | Test authenticated API endpoints with proper tokens | Verify protected routes after implementation |
| `auth-route-debugger` | [.claude/agents/auth-route-debugger.md]() | Debug authentication and authorization issues | 401/403 errors or auth middleware problems |

### Documentation and Refactoring Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `documentation-architect` | [.claude/agents/documentation-architect.md]() | Generate comprehensive documentation for systems | Document new features or legacy systems |
| `code-refactor-master` | [.claude/agents/code-refactor-master.md]() | Execute complex refactoring operations | Implement refactoring plans with verification |

### Research Agent

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `web-research-specialist` | [.claude/agents/web-research-specialist.md]() | Research technical issues using web search | Investigate library updates or unfamiliar errors |

**Sources:** [README.md:173-190](), [.claude/agents/README.md]()

---

## Agent Invocation Patterns

### Manual Invocation

The standard pattern for using agents:

```bash
# From project root
claude --agent agent-name

# Examples
claude --agent code-architecture-reviewer
claude --agent auto-error-resolver
claude --agent auth-route-tester
```

Agents execute in the current working directory and have access to all files in scope.

### Hook-Triggered Invocation

Some agents integrate with hooks for automated execution. The primary example is the error resolution workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Claude as "Claude Code"
    participant Hook as "trigger-build-resolver.sh"
    participant Agent as "auto-error-resolver"
    participant Cache as ".claude/tsc-cache/"
    
    Dev->>Claude: "Hits Stop button"
    Claude->>Hook: "Stop event triggered"
    Hook->>Hook: "Check git status in services"
    
    alt "Uncommitted changes detected"
        Hook->>Claude: "Launch: claude --agent build-error-resolver"
        Claude->>Agent: "Agent starts execution"
        
        Agent->>Cache: "Read last-errors.txt<br/>(error details)"
        Agent->>Cache: "Read affected-repos.txt<br/>(repo list)"
        Agent->>Cache: "Read tsc-commands.txt<br/>(validation commands)"
        
        Agent->>Agent: "Categorize errors<br/>(imports, types, other)"
        Agent->>Agent: "Apply fixes in priority order"
        Agent->>Agent: "Run tsc validation"
        
        Agent-->>Dev: "Report: X errors fixed"
    else "No uncommitted changes"
        Hook-->>Dev: "Skip agent launch"
    end
```

**Diagram: Hook-Triggered Agent Invocation Pattern**

**Sources:** [.claude/hooks/trigger-build-resolver.sh](), [.claude/agents/auto-error-resolver.md:11-36](), Diagram 4 from high-level architecture

---

## Agent Architecture and Data Flow

The following diagram shows how agents fit into the broader system architecture and their interaction with the cache layer:

```mermaid
graph TB
    subgraph "Event Layer"
        UserPrompt["UserPromptSubmit"]
        ToolUse["PostToolUse"]
        Stop["Stop"]
    end
    
    subgraph "Hook Layer"
        SAP["skill-activation-prompt"]
        PTUT["post-tool-use-tracker"]
        TSC["tsc-check.sh"]
        TBR["trigger-build-resolver.sh"]
    end
    
    subgraph "Cache Layer"
        Cache[".claude/tsc-cache/[session_id]/<br/>last-errors.txt<br/>affected-repos.txt<br/>tsc-commands.txt<br/>modified_files.txt"]
    end
    
    subgraph "Agent Layer - 10 Agents"
        direction TB
        BER["auto-error-resolver<br/>(reads cache)"]
        FEF["frontend-error-fixer"]
        CAR["code-architecture-reviewer"]
        RP["refactor-planner"]
        CRM["code-refactor-master"]
        DA["documentation-architect"]
        ART["auth-route-tester"]
        ARD["auth-route-debugger"]
        PR["plan-reviewer"]
        WRS["web-research-specialist"]
    end
    
    subgraph "Manual Invocation"
        DevCmd["Developer runs:<br/>claude --agent <name>"]
    end
    
    UserPrompt --> SAP
    ToolUse --> PTUT
    Stop --> TSC
    Stop --> TBR
    
    PTUT --> Cache
    TSC --> Cache
    TBR --> BER
    
    BER --> Cache
    
    DevCmd --> FEF
    DevCmd --> CAR
    DevCmd --> RP
    DevCmd --> CRM
    DevCmd --> DA
    DevCmd --> ART
    DevCmd --> ARD
    DevCmd --> PR
    DevCmd --> WRS
    DevCmd --> BER
```

**Diagram: Agent System Architecture and Integration Points**

**Sources:** Diagram 2 and Diagram 4 from high-level architecture, [README.md:173-190](), [.claude/agents/auto-error-resolver.md:11-14]()

---

## When to Use Agents

### Decision Matrix

| Scenario | Use Agent? | Which Agent? | Alternative |
|----------|-----------|--------------|-------------|
| Need to review architecture before merge | ✅ Yes | `code-architecture-reviewer` | Manual review |
| TypeScript errors after editing | ✅ Yes (if auto-triggered) | `auto-error-resolver` | Manual fixing |
| Planning major refactoring | ✅ Yes | `refactor-planner` → `code-refactor-master` | Wing it (risky) |
| Testing auth-protected endpoints | ✅ Yes | `auth-route-tester` | Manual curl/Postman |
| Need coding patterns/guidelines | ❌ No | N/A | Use skills instead |
| Want automatic skill suggestions | ❌ No | N/A | Use hooks instead |
| Simple file operations | ❌ No | N/A | Manual editing |
| Documenting new system | ✅ Yes | `documentation-architect` | Manual writing |
| Frontend runtime errors | ✅ Yes | `frontend-error-fixer` | Console debugging |
| Researching library issues | ✅ Yes | `web-research-specialist` | Manual Google search |

### Agent Selection Guidelines

1. **Complexity threshold**: Use agents for tasks requiring >3 steps or multiple file edits
2. **Verification needs**: Use agents when results need validation (testing, error checking)
3. **Pattern matching**: Use agents when similar patterns repeat across codebase
4. **Risk mitigation**: Use review agents before major changes
5. **Time savings**: Use agents when manual work would take >15 minutes

**Sources:** [README.md:56-65](), [README.md:173-190]()

---

## Integration and Customization

### Integrating Agents into Your Project

Agents are the easiest component to integrate:

**Steps:**
1. Copy desired agent file from [.claude/agents/]() to your `.claude/agents/` directory
2. Review agent instructions for hardcoded paths or assumptions
3. Update any project-specific paths (rare - most agents are generic)
4. Test with `claude --agent <agent-name>`

**Time investment:** ~5 minutes per agent

### Common Customization Points

Most agents work without modification, but some may reference:

| Customization Point | Agents Affected | Fix Required |
|---------------------|-----------------|--------------|
| Cache file paths (`~/.claude/tsc-cache/[session_id]/`) | `auto-error-resolver` | Update if cache location differs |
| Service names (frontend, form, email, users, projects, uploads) | `auto-error-resolver` | Update if different service names |
| PM2 log paths | `auto-error-resolver` | Update log file locations |
| Test token sources | `auth-route-tester`, `auth-route-debugger` | Update token acquisition method |
| Documentation templates | `documentation-architect` | Customize output format |

### Best Practices

1. **Start with review agents**: `code-architecture-reviewer` and `plan-reviewer` provide value immediately
2. **Test error agents manually first**: Run `auto-error-resolver` manually before enabling automatic triggering
3. **Customize error categories**: Adjust error prioritization in `auto-error-resolver` for your codebase patterns
4. **Document agent workflows**: Create internal docs for which agent to use in which scenario
5. **Verify agent assumptions**: Check that agents' assumed project structure matches yours

**Sources:** [README.md:286-289](), [README.md:238-261]()

---

## Agent-Specific Details

### auto-error-resolver

The most sophisticated agent, designed to work with the error detection pipeline. See [auto-error-resolver](#5.1) for detailed documentation.

**Key features:**
- Reads error information from `~/.claude/tsc-cache/[session_id]/last-errors.txt`
- Reads affected repositories from `~/.claude/tsc-cache/[session_id]/affected-repos.txt`
- Gets validation commands from `~/.claude/tsc-cache/[session_id]/tsc-commands.txt`
- Categorizes errors: Missing Imports → Type Mismatches → Property Errors
- Uses MultiEdit for batch fixes across multiple files
- Verifies fixes by running the correct tsc command for each repository
- Can check PM2 service logs for runtime errors

**Process flow:**
1. Read cached error information from tsc-cache
2. Analyze errors systematically and group by type
3. Prioritize cascading errors (missing type definitions first)
4. Apply fixes starting with import errors, then type errors
5. Verify each fix by running `tsc` commands from `tsc-commands.txt`
6. Report completion with summary of fixes

**Supported repositories:**
- Frontend: Uses `npx tsc --project tsconfig.app.json --noEmit`
- Backend services (form, email, users, projects, uploads): Use `npx tsc --noEmit`
- Project references: Use `npx tsc --build --noEmit`

**Invocation:**
```bash
# Manual
claude --agent auto-error-resolver

# Automatic (via trigger-build-resolver.sh)
# Launches automatically on Stop if errors detected
```

**Sources:** [.claude/agents/auto-error-resolver.md:1-97]()

### frontend-error-fixer

Specializes in React/MUI/TypeScript frontend issues.

**Handles:**
- Component lifecycle errors
- State management bugs
- MUI theme/styling issues
- TypeScript prop type mismatches
- React hooks violations

**Does not handle:** Backend API errors (use `auto-error-resolver` instead)

**Sources:** [README.md:182]()

### auth-route-tester and auth-route-debugger

Paired agents for authentication workflows:

- **auth-route-tester**: Tests endpoints with valid tokens
- **auth-route-debugger**: Investigates auth failures (401, 403)

**Common workflow:**
1. Implement protected route
2. Run `claude --agent auth-route-tester` to verify success case
3. If failures occur, run `claude --agent auth-route-debugger` to diagnose

**Sources:** [README.md:187-188]()

### code-architecture-reviewer and plan-reviewer

Preventative agents that catch issues before implementation:

- **code-architecture-reviewer**: Checks layer separation, dependency flow, pattern adherence
- **plan-reviewer**: Validates development plans for completeness, identifies risks

**Use before:**
- Merging feature branches
- Starting complex multi-file changes
- Refactoring core systems

**Sources:** [README.md:179](), [README.md:184]()

### refactor-planner and code-refactor-master

Two-phase refactoring workflow:

1. **refactor-planner**: Analyze code, create strategy, identify risks
2. **code-refactor-master**: Execute plan with verification steps

**Sequential usage:**
```bash
# Phase 1: Planning
claude --agent refactor-planner

# Review generated plan, make adjustments

# Phase 2: Execution
claude --agent code-refactor-master
```

**Sources:** [README.md:180](), [README.md:185]()

### documentation-architect

Generates comprehensive system documentation.

**Outputs:**
- Architecture overviews
- Component interaction diagrams
- Data flow documentation
- API reference (if applicable)

**Best for:** New features, legacy systems, onboarding materials

**Sources:** [README.md:181]()

### web-research-specialist

Uses MCP web search to investigate technical issues.

**Common uses:**
- Library version compatibility
- Error message investigation
- Best practice research
- Framework update guidance

**Requires:** MCP server with web search capability configured in `settings.json`

**Sources:** [README.md:186]()

---

## Summary

Agents are specialized task executors that handle complex workflows requiring multiple steps, validation, and decision-making. Unlike skills (which provide reference) and hooks (which automate responses), agents are explicitly invoked to perform focused work.

**Key takeaways:**

1. **10 production-tested agents** covering review, error resolution, testing, and documentation
2. **Standalone design**: Copy agent files, minimal customization needed
3. **Integration options**: Manual invocation or hook-triggered (e.g., `auto-error-resolver`)
4. **Complementary to skills**: Skills provide patterns, agents execute tasks
5. **Time-efficient**: ~5 minutes to integrate, saves hours on complex operations

**Next steps:**
- For detailed error resolution workflow, see [Error Detection and Resolution Workflow](#9)
- For agent-specific deep dive, see [auto-error-resolver](#5.1) and [Other Agents](#5.2)
- For integration instructions, see [Integration Guide](#7)

**Sources:** [README.md:56-65](), [README.md:173-190](), [README.md:286-289](), All high-level system diagrams

---

# Page: auto-error-resolver

# auto-error-resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/auto-error-resolver.md](.claude/agents/auto-error-resolver.md)

</details>



The `auto-error-resolver` agent is a specialized TypeScript error resolution system that fixes compilation errors by reading cached error data from `~/.claude/tsc-cache/[session_id]/`, categorizing errors by TypeScript error codes (TS2304, TS2339, TS2345, etc.), and applying fixes using Claude's `Edit` and `MultiEdit` tools.

For information about other agents in the system, see [Other Agents](#5.2). For details on the hooks that populate the error cache, see [tsc-check](#3.2.1) and [trigger-build-resolver](#3.2.2).

## Purpose and Activation

The agent is defined in `.claude/agents/auto-error-resolver.md` and operates as a standalone agent invoked by `trigger-build-resolver.sh` when TypeScript compilation errors are detected. It does not require the hooks system to function—it can be manually invoked at any time.

**Activation Methods:**

| Method | Command | When to Use |
|--------|---------|-------------|
| Automatic | Invoked by `trigger-build-resolver.sh` hook | When Stop event detects TypeScript errors and uncommitted changes exist |
| Manual | `@auto-error-resolver` in chat | When manually debugging TypeScript errors |

**Available Tools:**

The agent has access to these Claude Code tools as specified in the agent metadata:

```yaml
tools: Read, Write, Edit, MultiEdit, Bash
```

**Key Characteristics:**

| Characteristic | Implementation Detail |
|----------------|----------------------|
| Cache location | `~/.claude/tsc-cache/[session_id]/` with files `last-errors.txt`, `affected-repos.txt`, `tsc-commands.txt` |
| Error prioritization | Missing imports (TS2304, TS2307) → Type mismatches (TS2345, TS2322) → Property errors (TS2339, TS2551) |
| Fix application | Uses `MultiEdit` for similar errors across files, `Edit` for single-file fixes |
| Verification | Executes repository-specific `tsc` commands from `tsc-commands.txt` cache |
| Scope constraint | TypeScript compilation errors only; no refactoring, no business logic changes |

Sources: [.claude/agents/auto-error-resolver.md:1-5](), [.claude/agents/auto-error-resolver.md:55-61]()

## Cache Structure and Data Sources

The agent reads cached data written by `post-tool-use-tracker.sh` (PostToolUse event) and `tsc-check.sh` (Stop event). The cache directory is `~/.claude/tsc-cache/[session_id]/` where `session_id` is a UUID generated by Claude Code.

### Cache Directory Structure and File Purposes

**Cache Directory Structure:**

```mermaid
graph TB
    SessionCache["~/.claude/tsc-cache/[session_id]/"]
    
    SessionCache --> LastErrors["last-errors.txt<br/>(written by tsc-check.sh)"]
    SessionCache --> AffectedRepos["affected-repos.txt<br/>(written by post-tool-use-tracker.sh)"]
    SessionCache --> TscCommands["tsc-commands.txt<br/>(written by post-tool-use-tracker.sh)"]
    SessionCache --> ModifiedFiles["modified_files.txt<br/>(written by post-tool-use-tracker.sh)"]
    SessionCache --> BuildCommands["build_commands.txt<br/>(written by post-tool-use-tracker.sh)"]
    
    LastErrors --> ErrorFormat["Format: file.ts(line,col): error TS#### message"]
    AffectedRepos --> RepoFormat["Format: One repo name per line<br/>Example: frontend, users, projects"]
    TscCommands --> CmdFormat["Format: cd ./repo && npx tsc [flags] --noEmit"]
    ModifiedFiles --> FileFormat["Format: One file path per line"]
    BuildCommands --> BuildFormat["Format: cd ./repo && npm|pnpm|yarn build"]
```

**Agent Read Order:**

The agent reads cache files in this sequence (as defined in [.claude/agents/auto-error-resolver.md:11-14]()):

1. `last-errors.txt` - Full TypeScript error output
2. `affected-repos.txt` - List of repositories with changes
3. `tsc-commands.txt` - Repository-specific TypeScript compilation commands

Sources: [.claude/agents/auto-error-resolver.md:11-14]()

### Cache File Contents and Parsing

**last-errors.txt Format:**

TypeScript compiler output in standard format:

```
src/components/Button.tsx(10,5): error TS2339: Property 'onClick' does not exist on type 'ButtonProps'.
src/services/UserService.ts(45,12): error TS2345: Argument of type 'number' is not assignable to parameter of type 'string'.
src/utils/helpers.ts(8,1): error TS2304: Cannot find name 'UserType'.
```

**affected-repos.txt Format:**

Newline-separated repository names:

```
frontend
users
projects
```

**tsc-commands.txt Format:**

Full command strings including directory change:

```
cd ./frontend && npx tsc --project tsconfig.app.json --noEmit
cd ./users && npx tsc --noEmit
cd ./projects && npx tsc --noEmit
```

The agent parses `last-errors.txt` to extract:
- File path (e.g., `src/components/Button.tsx`)
- Line and column numbers (e.g., `10,5`)
- Error code (e.g., `TS2339`)
- Error message (e.g., `Property 'onClick' does not exist on type 'ButtonProps'`)

Sources: [.claude/agents/auto-error-resolver.md:11-14](), [.claude/agents/auto-error-resolver.md:66-83]()

## Error Categorization System

The agent categorizes errors by TypeScript error code and applies code-specific fix strategies as defined in [.claude/agents/auto-error-resolver.md:38-53]().

### TypeScript Error Code Classification

**Error Category Mapping:**

```mermaid
graph TB
    LastErrors["last-errors.txt<br/>TypeScript compiler output"]
    
    LastErrors --> ParseErrors["Parse error lines:<br/>Extract TS#### error codes"]
    
    ParseErrors --> TS2304["TS2304: Cannot find name"]
    ParseErrors --> TS2307["TS2307: Cannot find module"]
    ParseErrors --> TS2345["TS2345: Argument type mismatch"]
    ParseErrors --> TS2322["TS2322: Type not assignable"]
    ParseErrors --> TS2339["TS2339: Property does not exist"]
    ParseErrors --> TS2551["TS2551: Property does not exist, did you mean"]
    ParseErrors --> OtherCodes["Other TS#### codes"]
    
    TS2304 --> Cat1["CATEGORY 1: Missing Imports<br/>Priority: Highest"]
    TS2307 --> Cat1
    
    TS2345 --> Cat2["CATEGORY 2: Type Mismatches<br/>Priority: Medium"]
    TS2322 --> Cat2
    
    TS2339 --> Cat3["CATEGORY 3: Property Errors<br/>Priority: Low"]
    TS2551 --> Cat3
    
    OtherCodes --> Cat4["CATEGORY 4: Other Errors<br/>Priority: Lowest"]
    
    Cat1 --> Fix1["Fix using Read + Edit:<br/>1. Read file with Read tool<br/>2. Add import statement<br/>3. Write with Edit tool"]
    Cat2 --> Fix2["Fix using Read + Edit:<br/>1. Read interface definition<br/>2. Update type annotation<br/>3. Write with Edit tool"]
    Cat3 --> Fix3["Fix using Read + Edit:<br/>1. Read interface/type<br/>2. Add missing property<br/>3. Write with Edit tool"]
    Cat4 --> Fix4["Fix using Read + Edit:<br/>1. Analyze error message<br/>2. Apply minimal fix<br/>3. Avoid @ts-ignore"]
```

Sources: [.claude/agents/auto-error-resolver.md:22-24](), [.claude/agents/auto-error-resolver.md:38-53]()

### Error Prioritization Logic and Cascading Resolution

The agent sorts errors by priority to maximize cascading resolution as described in [.claude/agents/auto-error-resolver.md:22-24]().

**Priority Ordering:**

| Priority | Error Codes | Fix Strategy Reference | Cascade Effect |
|----------|------------|------------------------|----------------|
| 1 (Highest) | TS2304, TS2307 | [.claude/agents/auto-error-resolver.md:40-43]() | Fixing missing imports resolves downstream type inference errors |
| 2 | TS2345, TS2322 | [.claude/agents/auto-error-resolver.md:45-48]() | Fixing type mismatches resolves property access errors |
| 3 (Lowest) | TS2339, TS2551 | [.claude/agents/auto-error-resolver.md:50-53]() | Isolated fixes, minimal cascade |

**Example Cascading Resolution:**

```typescript
// File: src/services/UserService.ts
// Error 1 (Priority 1): TS2304: Cannot find name 'UserType'
const user: UserType = getUser();

// Error 2 (Priority 3): TS2339: Property 'name' does not exist on type 'any'
// (Occurs because UserType is unknown, so user is inferred as 'any')
console.log(user.name);

// Agent applies fix for Error 1:
import { UserType } from '../types/User';

// Error 2 automatically resolves because user now has correct type
```

This prioritization is implemented in step 3 of the agent's process: "Analyze the errors systematically: Group errors by type (missing imports, type mismatches, etc.), Prioritize errors that might cascade (like missing type definitions)" ([.claude/agents/auto-error-resolver.md:22-25]()).

Sources: [.claude/agents/auto-error-resolver.md:22-25]()

## Agent Workflow Process

### Complete Fix-Verify Loop

The workflow follows the process defined in [.claude/agents/auto-error-resolver.md:9-36]().

**Agent Execution Flow:**

```mermaid
sequenceDiagram
    participant TriggerHook as trigger-build-resolver.sh
    participant Agent as auto-error-resolver.md<br/>(Agent Instructions)
    participant ReadTool as Read Tool
    participant Cache as ~/.claude/tsc-cache/[session_id]/
    participant EditTool as Edit/MultiEdit Tools
    participant BashTool as Bash Tool
    participant TSC as npx tsc
    
    TriggerHook->>Agent: Invoke agent via Claude Code API
    
    Agent->>ReadTool: Read ~/.claude/tsc-cache/*/last-errors.txt
    ReadTool->>Cache: Read last-errors.txt
    Cache-->>ReadTool: "src/components/Button.tsx(10,5): error TS2339..."
    ReadTool-->>Agent: Error content
    
    Agent->>ReadTool: Read ~/.claude/tsc-cache/*/tsc-commands.txt
    ReadTool->>Cache: Read tsc-commands.txt
    Cache-->>ReadTool: "cd ./frontend && npx tsc --project tsconfig.app.json --noEmit"
    ReadTool-->>Agent: TSC commands
    
    Agent->>Agent: Parse errors by TS code:<br/>TS2304: 3 errors<br/>TS2339: 5 errors<br/>TS2345: 2 errors
    
    Agent->>Agent: Sort by priority:<br/>1. TS2304 (missing imports)<br/>2. TS2345 (type mismatches)<br/>3. TS2339 (property errors)
    
    loop For each error in priority order
        Agent->>ReadTool: Read affected file
        ReadTool-->>Agent: File content
        
        Agent->>Agent: Determine fix:<br/>Add import | Fix type | Add property
        
        alt Similar errors in multiple files
            Agent->>EditTool: MultiEdit [file1, file2, file3]<br/>Apply same fix pattern
        else Single file error
            Agent->>EditTool: Edit file<br/>Apply specific fix
        end
        
        EditTool-->>Agent: Files modified
        
        Note over Agent,TSC: Verification Step (Step 5)
        
        Agent->>BashTool: Execute: cd ./frontend && npx tsc --project tsconfig.app.json --noEmit
        BashTool->>TSC: Run TypeScript compiler
        TSC-->>BashTool: Exit code + stdout/stderr
        BashTool-->>Agent: Compilation result
        
        alt Exit code > 0
            Agent->>Agent: Parse remaining errors<br/>Continue to next error
        else Exit code = 0
            Agent->>Agent: All errors resolved<br/>Break loop
        end
    end
    
    Agent->>Agent: Report completion:<br/>"Fixed 10 errors across 4 files"
```

Sources: [.claude/agents/auto-error-resolver.md:9-36](), [.claude/agents/auto-error-resolver.md:63-96]()

### Tool Usage for Fix Application

The agent uses different Claude Code tools based on error patterns, as specified in [.claude/agents/auto-error-resolver.md:27-31]().

**Tool Selection Logic:**

| Error Pattern | Tool Used | Example Scenario |
|--------------|-----------|------------------|
| Single file, single error | `Edit` | One missing import in `src/services/UserService.ts` |
| Multiple files, same error pattern | `MultiEdit` | Missing React import in 5 component files |
| Multiple files, different errors | `Edit` (multiple invocations) | Different type errors in different services |

**Single File Fix with Edit Tool:**

```typescript
// File: src/components/Button.tsx
// Error: TS2339: Property 'onClick' does not exist on type 'ButtonProps'

// Agent uses Edit tool to modify ButtonProps interface:
interface ButtonProps {
  label: string;
  onClick: () => void;  // Added by agent
}
```

**Multi-File Fix with MultiEdit Tool:**

```typescript
// Pattern detected: TS2304: Cannot find name 'React' in 5 files
// Files: Button.tsx, Input.tsx, Modal.tsx, Card.tsx, Alert.tsx

// Agent uses MultiEdit to apply same fix to all files:
import React from 'react';  // Added to all 5 files in one operation
```

The agent uses `MultiEdit` when it identifies "similar issues across multiple files" ([.claude/agents/auto-error-resolver.md:31]()), which improves efficiency and ensures consistency.

Sources: [.claude/agents/auto-error-resolver.md:27-31]()

## Verification Process

The agent verifies fixes using repository-specific `tsc` commands from `~/.claude/tsc-cache/[session_id]/tsc-commands.txt`, as described in verification step 5 ([.claude/agents/auto-error-resolver.md:33-36]()).

### Repository-Specific Command Execution

**TSC Command Selection Flow:**

```mermaid
graph TB
    Agent["auto-error-resolver"]
    
    Agent --> ReadCache["Read ~/.claude/tsc-cache/*/tsc-commands.txt"]
    
    ReadCache --> ParseCommands["Parse commands by repository"]
    
    ParseCommands --> ViteFrontend["Vite Frontend Project:<br/>cd ./frontend && npx tsc --project tsconfig.app.json --noEmit"]
    ParseCommands --> NodeBackend["Node.js Backend Service:<br/>cd ./users && npx tsc --noEmit"]
    ParseCommands --> MonorepoPkgs["Monorepo with References:<br/>cd ./packages && npx tsc --build --noEmit"]
    
    ViteFrontend --> ExecuteBash["Execute via Bash tool"]
    NodeBackend --> ExecuteBash
    MonorepoPkgs --> ExecuteBash
    
    ExecuteBash --> CheckExitCode["Check $? (exit code)"]
    
    CheckExitCode --> ExitZero["Exit code = 0<br/>Compilation successful<br/>No TypeScript errors"]
    CheckExitCode --> ExitNonZero["Exit code > 0<br/>Compilation failed<br/>Parse stderr for remaining errors"]
    
    ExitNonZero --> ParseStderr["Parse stderr:<br/>Extract file paths and TS#### codes"]
    ParseStderr --> NextIteration["Return to error categorization<br/>Fix remaining errors"]
    
    ExitZero --> ReportSuccess["Report: 'Fixed X errors across Y files'"]
```

Sources: [.claude/agents/auto-error-resolver.md:33-36](), [.claude/agents/auto-error-resolver.md:85-94]()

### Command Patterns by Project Structure

The agent supports three common TypeScript project patterns, as documented in [.claude/agents/auto-error-resolver.md:85-94]().

**TypeScript Configuration Patterns:**

| Repository Type | TSC Command | Config File | Flag Purpose |
|----------------|-------------|-------------|--------------|
| Vite/React Frontend | `npx tsc --project tsconfig.app.json --noEmit` | `tsconfig.app.json` | `--project`: Use separate app config; `--noEmit`: Type check only, no output |
| Node.js Backend | `npx tsc --noEmit` | `tsconfig.json` | `--noEmit`: Type check only, no JS output |
| Monorepo with References | `npx tsc --build --noEmit` | `tsconfig.json` with `references: []` | `--build`: Compile with project references; `--noEmit`: Check only |

**Configuration File Examples:**

```typescript
// Frontend: tsconfig.app.json
{
  "extends": "./tsconfig.json",
  "include": ["src"],  // Only application code
  "exclude": ["src/**/*.test.tsx"]
}

// Backend: tsconfig.json
{
  "compilerOptions": {
    "target": "ES2020",
    "module": "commonjs"
  }
}

// Monorepo: tsconfig.json
{
  "references": [
    { "path": "./packages/shared" },
    { "path": "./packages/api" }
  ]
}
```

The agent always uses the cached command from `tsc-commands.txt` to ensure it matches the project structure detected by `post-tool-use-tracker.sh`.

Sources: [.claude/agents/auto-error-resolver.md:85-94]()

## Integration with Hooks System

The `auto-error-resolver` agent is part of an integrated error detection and resolution pipeline involving multiple hooks.

### Complete Pipeline from Detection to Resolution

```mermaid
flowchart TD
    Dev["Developer modifies files"]
    
    Dev --> PostToolUse["PostToolUse Event"]
    PostToolUse --> Tracker["post-tool-use-tracker.sh"]
    
    Tracker --> DetectRepos["Detect affected repositories<br/>Example: frontend, users, projects"]
    Tracker --> GenCommands["Generate TSC commands<br/>Example: cd ./frontend && npx tsc --project tsconfig.app.json"]
    
    DetectRepos --> WriteCache1["Write to cache:<br/>affected-repos.txt<br/>tsc-commands.txt<br/>modified_files.txt"]
    GenCommands --> WriteCache1
    
    DevStop["Developer hits Stop button"]
    
    DevStop --> StopEvent["Stop Event"]
    StopEvent --> TscCheck["tsc-check.sh"]
    
    TscCheck --> ReadCache1["Read cache:<br/>affected-repos.txt<br/>tsc-commands.txt"]
    
    ReadCache1 --> RunTsc["Execute TSC for each repo"]
    RunTsc --> CheckErrors{"Errors found?"}
    
    CheckErrors -->|No| Success["Display success message"]
    CheckErrors -->|Yes| WriteCache2["Write to cache:<br/>last-errors.txt"]
    
    WriteCache2 --> DisplaySummary["Display error summary<br/>Recommend auto-error-resolver"]
    
    DisplaySummary --> UserChoice{"User accepts<br/>auto-fix?"}
    
    UserChoice -->|Manual| ManualFix["Developer fixes manually"]
    UserChoice -->|Auto| TriggerResolver["trigger-build-resolver.sh"]
    
    TriggerResolver --> CheckGit["Check git status<br/>for uncommitted changes"]
    CheckGit --> LaunchAgent["Launch: claude --agent<br/>auto-error-resolver"]
    
    LaunchAgent --> AgentBox["auto-error-resolver Agent"]
    
    AgentBox --> ReadCache2["Read from cache:<br/>last-errors.txt<br/>affected-repos.txt<br/>tsc-commands.txt"]
    
    ReadCache2 --> Categorize["Categorize errors by type"]
    Categorize --> Prioritize["Prioritize: imports > types > other"]
    Prioritize --> ApplyFixes["Apply fixes using Edit/MultiEdit"]
    ApplyFixes --> Verify["Verify with TSC command from cache"]
    Verify --> VerifyResult{"All errors<br/>resolved?"}
    
    VerifyResult -->|No| Categorize
    VerifyResult -->|Yes| ReportSuccess["Report success with summary"]
```

Sources: [.claude/agents/auto-error-resolver.md:1-97](), [.claude/hooks/README.md:113-149]()

### Cache File Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Empty: Session starts
    
    Empty --> Populated: post-tool-use-tracker.sh writes<br/>modified_files.txt<br/>affected-repos.txt<br/>tsc-commands.txt
    
    Populated --> WithErrors: tsc-check.sh writes<br/>last-errors.txt<br/>(if errors found)
    
    WithErrors --> BeingFixed: auto-error-resolver reads<br/>all cache files
    
    BeingFixed --> Cleaned: Agent resolves all errors<br/>and clears session cache
    
    Cleaned --> [*]
    
    note right of Populated
        Cache directory:
        ~/.claude/tsc-cache/[session_id]/
    end note
    
    note right of WithErrors
        Triggers automatic
        agent launch option
    end note
```

Sources: [.claude/agents/auto-error-resolver.md:11-14](), [.claude/hooks/CONFIG.md:306-324]()

## PM2 Service Log Integration

The agent supports PM2 process manager integration for checking runtime errors after TypeScript compilation succeeds, as described in [.claude/agents/auto-error-resolver.md:16-20]().

### PM2 Command Reference

**Available PM2 Commands:**

| Command | Bash Invocation | Output | Use Case |
|---------|----------------|--------|----------|
| Real-time logs | `pm2 logs [service-name]` | Streaming log output | Debugging active errors |
| Recent logs | `pm2 logs [service-name] --lines 100` | Last 100 log lines | Checking recent activity |
| Error log file | `tail -n 50 [service]/logs/[service]-error.log` | Last 50 error lines | PM2 buffer overflow |

**Hardcoded Service Names:**

The agent references these specific service names (from line 20):

```
frontend, form, email, users, projects, uploads
```

**Typical Workflow:**

```bash
# Step 1: Agent fixes TypeScript errors using tsc-commands.txt
cd ./users && npx tsc --noEmit
# Exit code: 0 (success)

# Step 2: If runtime errors exist, check PM2 logs
pm2 logs users --lines 100

# Step 3: Check error log file if needed
tail -n 50 users/logs/users-error.log
```

Note: PM2 integration is **optional**. The agent's primary function is TypeScript compilation error resolution. PM2 commands are used only when step 2 instructs: "Check service logs if PM2 is running" ([.claude/agents/auto-error-resolver.md:16]()).

Sources: [.claude/agents/auto-error-resolver.md:16-20]()

## Guidelines and Constraints

The agent operates under strict constraints defined in [.claude/agents/auto-error-resolver.md:55-61]().

### Mandatory Guidelines

**Fix Quality Requirements:**

| Guideline | Enforcement | Reference |
|-----------|------------|-----------|
| Always verify fixes by running tsc command from cache | Required for each fix iteration | [.claude/agents/auto-error-resolver.md:57]() |
| Prefer fixing root cause over adding `@ts-ignore` | Strong preference, exceptions rare | [.claude/agents/auto-error-resolver.md:58]() |
| If type definition is missing, create it properly | Required to prevent cascading errors | [.claude/agents/auto-error-resolver.md:59]() |
| Keep fixes minimal and focused on errors | Required scope constraint | [.claude/agents/auto-error-resolver.md:60]() |
| Don't refactor unrelated code | Explicit prohibition | [.claude/agents/auto-error-resolver.md:61]() |

### Scope Boundaries

**What the Agent Does:**

- Fix TypeScript compilation errors (TS####)
- Add missing imports
- Fix type annotations
- Add missing properties to interfaces
- Verify fixes with `npx tsc --noEmit`

**What the Agent Does NOT Do:**

| Out of Scope | Alternative Agent |
|--------------|------------------|
| Refactor code for style or performance | `code-architecture-reviewer` |
| Modify business logic | Manual review required |
| Change architecture | `code-architecture-reviewer` |
| Update npm dependencies | Manual `npm install` required |
| Fix ESLint/Prettier errors | Not addressed by agents |
| Fix runtime errors (non-TypeScript) | `frontend-error-fixer` or manual debugging |

The agent's sole purpose is TypeScript compilation error resolution as stated in line 7: "Your primary job is to fix TypeScript compilation errors quickly and efficiently."

Sources: [.claude/agents/auto-error-resolver.md:7](), [.claude/agents/auto-error-resolver.md:55-61]()

## Code Entity Reference

This section maps natural language concepts to concrete code entities in the codebase.

### Key Files and Their Roles

| File Path | Role | Key Contents |
|-----------|------|--------------|
| [.claude/agents/auto-error-resolver.md:1-97]() | Agent definition | Agent instructions, process steps, error patterns |
| [.claude/hooks/trigger-build-resolver.sh]() | Agent launcher | Launches agent when errors detected |
| [.claude/hooks/tsc-check.sh]() | Error detector | Populates `last-errors.txt` cache |
| [.claude/hooks/post-tool-use-tracker.sh]() | Context builder | Populates `tsc-commands.txt` and `affected-repos.txt` |
| `~/.claude/tsc-cache/[session_id]/last-errors.txt` | Error cache | Full TypeScript error output |
| `~/.claude/tsc-cache/[session_id]/tsc-commands.txt` | Command cache | Repository-specific TSC commands |
| `~/.claude/tsc-cache/[session_id]/affected-repos.txt` | Repository cache | List of repos with modifications |

### Functions and Utilities Referenced

The agent's markdown file references these key operations:

| Operation | Location | Purpose |
|-----------|----------|---------|
| Error categorization | [.claude/agents/auto-error-resolver.md:22-24]() | Groups errors by type (imports, types, properties) |
| Priority sorting | [.claude/agents/auto-error-resolver.md:24]() | Orders fixes by cascading impact |
| Fix application | [.claude/agents/auto-error-resolver.md:27-31]() | Uses Edit/MultiEdit tools |
| Verification | [.claude/agents/auto-error-resolver.md:33-36]() | Runs tsc commands from cache |
| PM2 log checking | [.claude/agents/auto-error-resolver.md:16-20]() | Views service runtime logs |

### Cache File Path Patterns

```typescript
// Session ID is dynamically generated by Claude Code
const sessionId = "[generated-uuid]";

// Cache directory structure
const cacheDir = `~/.claude/tsc-cache/${sessionId}/`;

// Cache files
const errorCache = `${cacheDir}last-errors.txt`;
const repoCache = `${cacheDir}affected-repos.txt`;
const commandCache = `${cacheDir}tsc-commands.txt`;
const fileCache = `${cacheDir}modified_files.txt`;
```

Sources: [.claude/agents/auto-error-resolver.md:11-14](), [.claude/hooks/CONFIG.md:306-324]()

---

# Page: Other Agents

# Other Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the nine specialized agents available in the showcase beyond `auto-error-resolver` (covered in [5.1](#5.1)). These agents are standalone task executors that can be copied directly into projects without modification. For an overview of the agents system and how agents differ from skills and hooks, see [5](#5).

## Purpose and Categories

Agents are specialized AI assistants configured for specific complex tasks. Unlike skills (which provide development guidelines) and hooks (which automate workflows), agents are invoked directly via `claude --agent <agent-name>` to execute focused operations like code review, refactoring planning, or debugging.

The nine agents documented here fall into five functional categories:

| Category | Agents | Primary Use Case |
|----------|--------|-----------------|
| **Review** | `code-architecture-reviewer`, `plan-reviewer` | Validate architectural consistency and development plans |
| **Refactoring** | `refactor-planner`, `code-refactor-master` | Design and execute code refactoring strategies |
| **Documentation** | `documentation-architect` | Generate comprehensive technical documentation |
| **Error/Debug** | `frontend-error-fixer` | Diagnose and fix frontend-specific errors |
| **Testing** | `auth-route-tester`, `auth-route-debugger` | Test and debug authenticated API endpoints |
| **Research** | `web-research-specialist` | Investigate technical issues and patterns |

**Sources:** [README.md:173-189](), [README.md:56-64]()

---

## Agent Taxonomy and File Structure

```mermaid
graph TB
    subgraph "Agent Categories"
        Review["Review Agents"]
        Refactor["Refactoring Agents"]
        Docs["Documentation Agents"]
        ErrorDebug["Error/Debug Agents"]
        Testing["Testing Agents"]
        Research["Research Agents"]
    end
    
    subgraph "Review"
        CAR["code-architecture-reviewer.md<br/>Architectural consistency checks"]
        PR["plan-reviewer.md<br/>Development plan validation"]
    end
    
    subgraph "Refactor"
        RP["refactor-planner.md<br/>Refactoring strategy design"]
        CRM["code-refactor-master.md<br/>Refactoring execution"]
    end
    
    subgraph "Docs"
        DA["documentation-architect.md<br/>Technical doc generation"]
    end
    
    subgraph "ErrorDebug"
        FEF["frontend-error-fixer.md<br/>Frontend error resolution"]
    end
    
    subgraph "Testing"
        ART["auth-route-tester.md<br/>Authenticated endpoint testing"]
        ARD["auth-route-debugger.md<br/>Auth issue debugging"]
    end
    
    subgraph "Research"
        WRS["web-research-specialist.md<br/>Technical research"]
    end
    
    Review --> CAR
    Review --> PR
    Refactor --> RP
    Refactor --> CRM
    Docs --> DA
    ErrorDebug --> FEF
    Testing --> ART
    Testing --> ARD
    Research --> WRS
    
    subgraph "File Location"
        AgentDir[".claude/agents/"]
        AgentDir -.-> CAR
        AgentDir -.-> PR
        AgentDir -.-> RP
        AgentDir -.-> CRM
        AgentDir -.-> DA
        AgentDir -.-> FEF
        AgentDir -.-> ART
        AgentDir -.-> ARD
        AgentDir -.-> WRS
    end
```

**Agent Taxonomy Diagram:** Shows the nine agents organized by functional category and their file locations in `.claude/agents/`.

**Sources:** [README.md:173-189](), [README.md:126-131]()

---

## Review Agents

### code-architecture-reviewer

**Purpose:** Validates code changes against established architectural patterns to ensure consistency across the codebase.

**File:** `.claude/agents/code-architecture-reviewer.md`

**When to Use:**
- Before merging feature branches
- After major refactoring work
- When onboarding new team members
- To validate adherence to layered architecture patterns

**Typical Invocation:**
```bash
claude --agent code-architecture-reviewer
```

**What It Reviews:**
- Layer separation (routes → controllers → services → repositories)
- Dependency flow direction
- Error handling consistency
- Naming conventions
- Module organization

**Sources:** [README.md:179]()

---

### plan-reviewer

**Purpose:** Reviews development plans for completeness, feasibility, and alignment with project architecture before implementation begins.

**File:** `.claude/agents/plan-reviewer.md`

**When to Use:**
- Before starting complex features
- When planning multi-service changes
- To validate refactoring strategies
- Before breaking changes

**Review Criteria:**
- Task breakdown completeness
- Dependency ordering
- Risk identification
- Testing strategy
- Rollback procedures

**Sources:** [README.md:183]()

---

## Refactoring Agents

### refactor-planner

**Purpose:** Creates detailed refactoring strategies for complex code changes, identifying dependencies, risks, and step-by-step execution plans.

**File:** `.claude/agents/refactor-planner.md`

**When to Use:**
- Before major architectural changes
- When extracting shared functionality
- To plan database schema migrations
- Before breaking API changes

**Output Structure:**
- Current state analysis
- Target state definition
- Step-by-step migration plan
- Risk assessment
- Rollback strategy

**Sources:** [README.md:184]()

---

### code-refactor-master

**Purpose:** Executes refactoring plans created by `refactor-planner` or implements refactoring strategies with step-by-step guidance.

**File:** `.claude/agents/code-refactor-master.md`

**When to Use:**
- After `refactor-planner` creates a strategy
- To execute complex code transformations
- When refactoring spans multiple files
- To maintain consistency during refactoring

**Workflow Pattern:**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Planner as "refactor-planner"
    participant Master as "code-refactor-master"
    participant Codebase as "Codebase"
    
    Dev->>Planner: "Plan extraction of auth logic"
    Planner->>Planner: "Analyze dependencies"
    Planner->>Planner: "Identify risks"
    Planner->>Dev: "Return strategy document"
    
    Dev->>Master: "Execute refactoring plan"
    Master->>Codebase: "Step 1: Extract interface"
    Master->>Codebase: "Step 2: Update imports"
    Master->>Codebase: "Step 3: Migrate consumers"
    Master->>Dev: "Verify each step"
```

**Refactoring Agent Workflow:** Shows the collaboration between `refactor-planner` (strategy creation) and `code-refactor-master` (execution).

**Sources:** [README.md:180]()

---

## Documentation Agents

### documentation-architect

**Purpose:** Generates comprehensive technical documentation from code analysis, including architecture overviews, API references, and integration guides.

**File:** `.claude/agents/documentation-architect.md`

**When to Use:**
- Before major releases
- When onboarding new team members
- To document complex subsystems
- For API documentation generation

**Documentation Types Generated:**
- Architecture decision records (ADRs)
- API endpoint documentation
- Database schema documentation
- Integration guides
- Component hierarchy diagrams

**Output Format:** Typically generates markdown files with embedded mermaid diagrams suitable for wikis or documentation sites.

**Sources:** [README.md:181]()

---

## Error and Debug Agents

### frontend-error-fixer

**Purpose:** Specializes in diagnosing and fixing frontend-specific errors including React component issues, state management problems, and UI framework errors.

**File:** `.claude/agents/frontend-error-fixer.md`

**When to Use:**
- React component rendering errors
- State management bugs (Redux, Context API)
- Material-UI (MUI) v7 styling issues
- TypeScript type errors in frontend code
- Data grid integration problems

**Error Categories Handled:**

| Error Type | Examples | Typical Resolution |
|------------|----------|-------------------|
| **Component Lifecycle** | useEffect dependencies, unmounted setState | Cleanup functions, dependency arrays |
| **State Management** | Stale closures, race conditions | State updater functions, refs |
| **Type Errors** | Props mismatches, generic constraints | Interface refinement, type guards |
| **Styling Issues** | MUI theme conflicts, CSS specificity | Theme customization, sx prop usage |
| **Data Grid** | Column definitions, row rendering | Column config, virtualization settings |

**Sources:** [README.md:182]()

---

## Testing Agents

### auth-route-tester

**Purpose:** Tests authenticated API endpoints by generating appropriate request payloads, authentication tokens, and validating responses.

**File:** `.claude/agents/auth-route-tester.md`

**When to Use:**
- Testing new API endpoints
- Validating authentication flows
- Verifying authorization rules
- Testing multi-tenant route isolation

**Test Scenarios Generated:**
- Valid authentication with correct permissions
- Invalid or expired tokens
- Missing required fields
- Boundary conditions
- Error response validation

**Relationship to `route-tester` Skill:** This agent complements the `route-tester` skill (see [4.2](#4.2)), which provides testing patterns and guidelines. The agent executes tests while the skill teaches testing methodology.

**Sources:** [README.md:187]()

---

### auth-route-debugger

**Purpose:** Debugs authentication and authorization issues in API routes by tracing token validation, permission checks, and middleware execution.

**File:** `.claude/agents/auth-route-debugger.md`

**When to Use:**
- 401 Unauthorized errors without clear cause
- Inconsistent permission enforcement
- Token validation failures
- Middleware execution order issues
- SSO integration problems

**Debug Workflow:**
```mermaid
flowchart TD
    Start["Authentication Error"]
    
    Start --> CheckToken["Check Token Presence"]
    CheckToken --> TokenExists{"Token Present?"}
    
    TokenExists -->|No| MissingToken["Check request headers<br/>Verify client sends token"]
    TokenExists -->|Yes| ValidateToken["Validate Token Structure"]
    
    ValidateToken --> TokenValid{"Token Valid?"}
    TokenValid -->|No| InvalidToken["Check token format<br/>Verify signature<br/>Check expiration"]
    TokenValid -->|Yes| CheckPerms["Check Permissions"]
    
    CheckPerms --> HasPerms{"Has Required Perms?"}
    HasPerms -->|No| PermIssue["Review permission config<br/>Check role assignments<br/>Verify permission checks"]
    HasPerms -->|Yes| CheckMiddleware["Check Middleware Order"]
    
    CheckMiddleware --> OrderOK{"Order Correct?"}
    OrderOK -->|No| FixOrder["Reorder middleware<br/>Auth before authz<br/>Error handler last"]
    OrderOK -->|Yes| DeepInspect["Inspect SSO Integration"]
    
    DeepInspect --> Solution["Identify Root Cause"]
```

**Authentication Debug Flowchart:** Shows the systematic approach `auth-route-debugger` uses to isolate authentication issues.

**Sources:** [README.md:188]()

---

## Research Agents

### web-research-specialist

**Purpose:** Conducts technical research on patterns, libraries, and solutions using web search capabilities to inform implementation decisions.

**File:** `.claude/agents/web-research-specialist.md`

**When to Use:**
- Evaluating new libraries or frameworks
- Researching best practices for unfamiliar domains
- Investigating error messages or stack traces
- Comparing technical approaches
- Finding up-to-date documentation

**Research Deliverables:**
- Library comparison matrices
- Implementation pattern analysis
- Security consideration summaries
- Performance benchmark findings
- Migration path recommendations

**Integration Note:** Requires MCP (Model Context Protocol) server configuration for web search. May not work without appropriate search providers configured in Claude Desktop settings.

**Sources:** [README.md:185]()

---

## Agent Invocation Patterns

### Standalone Usage

All agents are invoked directly via the `claude` CLI:

```bash
# Review architecture
claude --agent code-architecture-reviewer

# Plan refactoring
claude --agent refactor-planner

# Debug authentication
claude --agent auth-route-debugger
```

### Hook-Triggered Usage

Some agents integrate with hooks for automatic invocation. See [auto-error-resolver](#5.1) for an example where `trigger-build-resolver.sh` automatically launches the agent:

```bash
# From trigger-build-resolver.sh
claude --agent build-error-resolver
```

**Sources:** [README.md:173-189]()

---

## Agent vs Skill vs Hook Comparison

```mermaid
graph LR
    subgraph "When to Use Each Component"
        UseCase["Development Need"]
    end
    
    subgraph "Skills"
        SkillUse["Provide development<br/>guidelines and patterns"]
        SkillEx["Example: backend-dev-guidelines<br/>teaches layered architecture"]
    end
    
    subgraph "Agents"
        AgentUse["Execute specific<br/>complex tasks"]
        AgentEx["Example: code-architecture-reviewer<br/>validates architecture"]
    end
    
    subgraph "Hooks"
        HookUse["Automate workflows<br/>based on events"]
        HookEx["Example: post-tool-use-tracker<br/>detects modified files"]
    end
    
    UseCase -->|"Need guidance?"| SkillUse
    UseCase -->|"Need task execution?"| AgentUse
    UseCase -->|"Need automation?"| HookUse
    
    SkillUse --> SkillEx
    AgentUse --> AgentEx
    HookUse --> HookEx
```

**Component Type Decision Diagram:** Illustrates when to use agents versus skills or hooks based on development needs.

| Aspect | Skills | Agents | Hooks |
|--------|--------|--------|-------|
| **Purpose** | Teach patterns | Execute tasks | Automate workflows |
| **Activation** | Auto via hooks or manual | Manual invocation | Event-triggered |
| **Context** | Persistent in session | Separate session | Runs between sessions |
| **Customization** | Path patterns only | Usually none | Varies by hook |
| **Example** | `backend-dev-guidelines` | `code-architecture-reviewer` | `skill-activation-prompt` |

**Sources:** [README.md:56-64](), [README.md:173-189](), [README.md:160-168]()

---

## Integration Guide

### Step 1: Copy Agent Files

Agents are standalone markdown files in `.claude/agents/`:

```bash
# Copy single agent
cp showcase/.claude/agents/plan-reviewer.md myproject/.claude/agents/

# Copy multiple agents
cp showcase/.claude/agents/{plan-reviewer,refactor-planner,code-architecture-reviewer}.md \
   myproject/.claude/agents/
```

### Step 2: Verify Agent Availability

List available agents:

```bash
claude --list-agents
```

### Step 3: Invoke Agent

```bash
claude --agent plan-reviewer
```

### Step 4: Customize (If Needed)

Most agents require no customization. However, some may reference specific:
- File paths in examples
- Service names
- Technology stack assumptions

Review the agent file and update examples to match your project if needed.

**Sources:** [README.md:7](), [README.md:175]()

---

## Agent Composition Patterns

### Sequential Agent Workflow

Agents can be used in sequence to accomplish complex workflows:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Planner as "refactor-planner"
    participant Reviewer as "plan-reviewer"
    participant Master as "code-refactor-master"
    participant Validator as "code-architecture-reviewer"
    
    Dev->>Planner: "Plan service extraction"
    Planner-->>Dev: "Refactoring strategy"
    
    Dev->>Reviewer: "Review this plan"
    Reviewer-->>Dev: "Plan validation report"
    
    Note over Dev: "Address plan issues"
    
    Dev->>Master: "Execute refactoring"
    Master-->>Dev: "Code changes applied"
    
    Dev->>Validator: "Validate architecture"
    Validator-->>Dev: "Architecture compliance report"
```

**Sequential Agent Workflow:** Demonstrates chaining agents for complex refactoring operations.

### Parallel Agent Usage

Different agents for different concerns:

```bash
# Terminal 1: Review architecture
claude --agent code-architecture-reviewer

# Terminal 2: Simultaneously debug auth
claude --agent auth-route-debugger

# Terminal 3: Research solutions
claude --agent web-research-specialist
```

**Sources:** [README.md:173-189]()

---

## Agents Directory Structure

```
.claude/agents/
├── code-architecture-reviewer.md     # Architectural validation
├── code-refactor-master.md           # Refactoring execution
├── plan-reviewer.md                  # Plan validation
├── refactor-planner.md               # Refactoring strategy
├── documentation-architect.md        # Doc generation
├── frontend-error-fixer.md           # Frontend debugging
├── auth-route-tester.md              # Auth endpoint testing
├── auth-route-debugger.md            # Auth issue debugging
├── web-research-specialist.md        # Technical research
└── auto-error-resolver.md            # TypeScript error fixing (see 5.1)
```

**File Organization:** All agents are individual markdown files directly in `.claude/agents/` with descriptive names indicating their purpose.

**Sources:** [README.md:126-131]()

---

## Key Differences from auto-error-resolver

The `auto-error-resolver` agent (documented in [5.1](#5.1)) is unique among agents because:

1. **Hook Integration:** Automatically triggered by `trigger-build-resolver.sh` hook
2. **Cache Interaction:** Reads from `.claude/tsc-cache/` directory structure
3. **Iterative Verification:** Runs `tsc` in a loop until errors resolve
4. **Heavy Customization:** Requires monorepo structure and service name configuration

The nine agents documented here:
- Are invoked manually via `claude --agent <name>`
- Do not require cache directories
- Work standalone without hook integration
- Require minimal to no customization

**Sources:** [README.md:188-189](), [README.md:160-168]()

---

## Best Practices

### When to Use Agents

| Scenario | Recommended Agent | Alternative Approach |
|----------|------------------|---------------------|
| Before implementing complex feature | `plan-reviewer` | Manual review checklist |
| After architectural changes | `code-architecture-reviewer` | Manual code review |
| Planning major refactor | `refactor-planner` | Whiteboard session |
| Debugging 401 errors | `auth-route-debugger` | Manual log inspection |
| Generating documentation | `documentation-architect` | Manual writing |
| Testing authenticated endpoints | `auth-route-tester` | Manual Postman tests |

### Agent Selection Workflow

```mermaid
flowchart TD
    Need["Development Need"]
    
    Need --> Type{"Task Type?"}
    
    Type -->|"Review/Validate"| ReviewChoice{"What to review?"}
    Type -->|"Plan/Design"| PlanChoice{"What to plan?"}
    Type -->|"Fix/Debug"| FixChoice{"What to fix?"}
    Type -->|"Test"| TestChoice{"What to test?"}
    Type -->|"Document"| DocAgent["documentation-architect"]
    Type -->|"Research"| ResearchAgent["web-research-specialist"]
    
    ReviewChoice -->|"Architecture"| CAR["code-architecture-reviewer"]
    ReviewChoice -->|"Dev Plan"| PR["plan-reviewer"]
    
    PlanChoice -->|"Refactoring"| RP["refactor-planner"]
    PlanChoice -->|"Implementation"| CRM["code-refactor-master"]
    
    FixChoice -->|"Frontend Errors"| FEF["frontend-error-fixer"]
    FixChoice -->|"TypeScript Errors"| AER["auto-error-resolver<br/>see 5.1"]
    FixChoice -->|"Auth Issues"| ARD["auth-route-debugger"]
    
    TestChoice -->|"Auth Routes"| ART["auth-route-tester"]
```

**Agent Selection Decision Tree:** Helps choose the appropriate agent based on development task type.

**Sources:** [README.md:173-189]()

---

## Summary

The nine agents documented here provide specialized task execution capabilities for:
- **Review:** Validating architecture and plans before implementation
- **Refactoring:** Planning and executing complex code transformations
- **Documentation:** Generating comprehensive technical documentation
- **Debugging:** Diagnosing frontend errors and authentication issues
- **Testing:** Validating authenticated endpoints
- **Research:** Investigating technical solutions and patterns

These agents complement the `auto-error-resolver` agent (see [5.1](#5.1)) and work alongside skills (see [4](#4)) and hooks (see [3](#3)) to form a complete development infrastructure. All agents are standalone, require minimal customization, and can be copied directly into projects.

**Sources:** [README.md:56-64](), [README.md:173-189](), [README.md:126-131]()

---

# Page: Commands System

# Commands System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The Commands System provides three user-invoked slash commands for documentation generation and project context management. These commands address the "context reset loses project knowledge" problem by creating persistent file-based documentation that survives conversation resets.

For detailed information about how the Dev Docs Pattern works and its three-file structure, see [Dev Docs Pattern](#2.4). For information about how commands integrate with the overall auto-activation system, see [Core Concepts](#2).

**Sources:** [README.md:192-198](), [README.md:225-235]()

---

## Command Types and Purpose

The system provides three specialized commands, each serving a distinct role in documentation and context management:

| Command | Invocation | Primary Purpose | Output Location | When to Use |
|---------|-----------|-----------------|-----------------|-------------|
| `/dev-docs` | User types in chat | Generate initial task documentation structure | `dev/active/[task-name]/` | At task start before development work |
| `/dev-docs-update` | User types in chat | Update documentation before context reset | Updates existing files in `dev/active/[task-name]/` | Before conversation becomes too long |
| `/route-research-for-testing` | User types in chat | Research and document API routes for testing | Generated markdown file | When preparing to test API endpoints |

**Sources:** [README.md:192-198](), [README.md:131-133]()

---

## Command Architecture

### System Overview Diagram

```mermaid
graph TB
    subgraph "User Interaction"
        UserChat["User types command in chat"]
        UserDev["User performs development work"]
    end
    
    subgraph "Commands (.claude/commands/)"
        DevDocsCmd["/dev-docs<br/>dev-docs.md<br/>Generate structure"]
        DevDocsUpdateCmd["/dev-docs-update<br/>Update existing files"]
        RouteResearchCmd["/route-research-for-testing<br/>Research routes"]
    end
    
    subgraph "File System Output"
        DevActiveDir["dev/active/[task-name]/<br/>Persistent directory"]
        PlanFile["[task-name]-plan.md<br/>Strategic overview"]
        ContextFile["[task-name]-context.md<br/>Key decisions & files"]
        TasksFile["[task-name]-tasks.md<br/>Checklist format"]
        RouteDoc["API route documentation<br/>Testing reference"]
    end
    
    subgraph "Context Reset Event"
        BeforeReset["Before: Conversation history"]
        AfterReset["After: History lost<br/>Files persist"]
    end
    
    UserChat --> DevDocsCmd
    UserChat --> DevDocsUpdateCmd
    UserChat --> RouteResearchCmd
    
    DevDocsCmd --> DevActiveDir
    DevActiveDir --> PlanFile
    DevActiveDir --> ContextFile
    DevActiveDir --> TasksFile
    
    DevDocsUpdateCmd --> ContextFile
    DevDocsUpdateCmd --> TasksFile
    
    RouteResearchCmd --> RouteDoc
    
    UserDev --> DevDocsUpdateCmd
    DevDocsUpdateCmd --> BeforeReset
    BeforeReset -.->|"Context reset"| AfterReset
    AfterReset --> PlanFile
    AfterReset --> ContextFile
    AfterReset --> TasksFile
```

**Sources:** [README.md:225-235](), [README.md:135-138]()

---

## /dev-docs Command

### Purpose

The `/dev-docs` command generates the initial three-file documentation structure for a new development task. This establishes the foundation for persistent project context that survives conversation resets.

### Generated File Structure

```mermaid
graph LR
    DevDocsCmd["/dev-docs command"]
    
    subgraph "dev/active/[task-name]/"
        PlanFile["[task-name]-plan.md<br/>📋 Strategic Plan"]
        ContextFile["[task-name]-context.md<br/>📝 Key Decisions"]
        TasksFile["[task-name]-tasks.md<br/>☑️ Checklist"]
    end
    
    DevDocsCmd --> PlanFile
    DevDocsCmd --> ContextFile
    DevDocsCmd --> TasksFile
    
    PlanFile --> PlanContent["• Why this task exists<br/>• What needs to be achieved<br/>• Architecture decisions<br/>• High-level approach"]
    
    ContextFile --> ContextContent["• How implementation works<br/>• Where code is located<br/>• Design rationale<br/>• Key file paths<br/>• Important decisions"]
    
    TasksFile --> TasksContent["• Concrete action items<br/>• Checkbox format<br/>• Progress tracking<br/>• Subtask breakdown"]
```

### File Content Structure

**[task-name]-plan.md Format:**
- **Why:** Business justification and problem statement
- **What:** Goals and deliverables
- **Architecture:** High-level technical decisions
- **Approach:** Strategy and methodology

**[task-name]-context.md Format:**
- **Implementation Details:** Technical specifics
- **File Locations:** Paths to relevant code
- **Design Decisions:** Why specific approaches were chosen
- **Dependencies:** Related systems and files

**[task-name]-tasks.md Format:**
- Checkbox list of concrete actions
- Hierarchical subtask structure
- Progress tracking via checked/unchecked items

### Usage Example

```
User: /dev-docs

Claude: I'll create the dev docs structure. What task are you working on?

User: Adding user authentication to the API

Claude: [Creates files:]
- dev/active/user-authentication/user-authentication-plan.md
- dev/active/user-authentication/user-authentication-context.md
- dev/active/user-authentication/user-authentication-tasks.md
```

**Sources:** [README.md:192-198](), [README.md:225-235]()

---

## /dev-docs-update Command

### Purpose

The `/dev-docs-update` command updates existing context and task files to reflect current project state before a context reset. This ensures that when a new conversation begins, Claude can reconstruct understanding from the files.

### Update Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant ContextFile as "[task]-context.md"
    participant TasksFile as "[task]-tasks.md"
    participant Reset as "Context Reset"
    participant NewSession as "New Conversation"
    
    Note over User,TasksFile: Development Work Period
    User->>Claude: Perform development work
    Claude->>ContextFile: Make changes, track decisions
    Claude->>TasksFile: Complete tasks, add new ones
    
    Note over User,TasksFile: Before Reset
    User->>Claude: /dev-docs-update
    Claude->>ContextFile: Update with recent changes
    Claude->>ContextFile: Document new file locations
    Claude->>ContextFile: Record design decisions
    Claude->>TasksFile: Check completed items
    Claude->>TasksFile: Add discovered subtasks
    Claude->>User: Documentation updated
    
    Note over Reset: Context Limit Reached
    Reset-->>NewSession: Conversation history lost
    Note over NewSession: Files persist on disk
    
    Note over User,NewSession: After Reset
    User->>NewSession: Continue working on task
    NewSession->>ContextFile: Read current state
    NewSession->>TasksFile: Read progress
    NewSession->>User: Resume work with full context
```

### What Gets Updated

| File | Updated Information | Examples |
|------|---------------------|----------|
| `[task]-context.md` | • New file paths<br/>• Recent design decisions<br/>• Implementation notes<br/>• Changed dependencies | • "Added UserRepository at backend/repositories/user.ts"<br/>• "Decision: Use bcrypt for password hashing"<br/>• "Authentication middleware in middleware/auth.ts" |
| `[task]-tasks.md` | • Checked completed items<br/>• Added new discovered tasks<br/>• Updated subtask breakdown | • ✅ Create User model<br/>• ✅ Add password hashing<br/>• ⬜ Add JWT token generation<br/>• ⬜ Create login endpoint |

**Note:** The `-plan.md` file is typically NOT updated, as the strategic plan remains stable throughout the task.

### Usage Pattern

```
User: /dev-docs-update

Claude: I'll update the dev docs with our recent progress.
[Reviews conversation history]
[Updates context.md with new files and decisions]
[Checks off completed tasks in tasks.md]
[Adds newly discovered subtasks]

Updated:
- user-authentication-context.md (3 new file paths, 2 design decisions)
- user-authentication-tasks.md (4 tasks completed, 2 new subtasks added)
```

**Sources:** [README.md:192-198](), [README.md:225-235]()

---

## /route-research-for-testing Command

### Purpose

The `/route-research-for-testing` command analyzes the codebase to document API routes and their testing requirements. It generates reference documentation used by testing agents and skills.

### Research Output Structure

```mermaid
graph TB
    RouteResearchCmd["/route-research-for-testing"]
    
    subgraph "Codebase Analysis"
        RouteFiles["Route definition files<br/>(routes/*.ts, *.route.ts)"]
        Controllers["Controller implementations"]
        Middleware["Authentication middleware"]
        Schemas["Request/response schemas"]
    end
    
    subgraph "Generated Documentation"
        RouteDoc["API route documentation"]
        
        RouteInfo["Route Information:<br/>• HTTP method<br/>• Path pattern<br/>• Authentication required<br/>• Request body schema<br/>• Response format"]
        
        TestRequirements["Testing Requirements:<br/>• Required headers<br/>• JWT token format<br/>• Request examples<br/>• Expected responses"]
    end
    
    RouteResearchCmd --> RouteFiles
    RouteResearchCmd --> Controllers
    RouteResearchCmd --> Middleware
    RouteResearchCmd --> Schemas
    
    RouteFiles --> RouteDoc
    Controllers --> RouteDoc
    Middleware --> RouteDoc
    Schemas --> RouteDoc
    
    RouteDoc --> RouteInfo
    RouteDoc --> TestRequirements
    
    RouteDoc -.->|"Used by"| RouteTesterSkill["route-tester skill"]
    RouteDoc -.->|"Used by"| AuthTesterAgent["auth-route-tester agent"]
```

### Integration with Testing Components

The documentation generated by this command is consumed by:

| Component | Type | Usage |
|-----------|------|-------|
| `route-tester` | Skill | Uses route documentation to test authenticated endpoints |
| `auth-route-tester` | Agent | Uses route patterns to debug authentication issues |
| `auth-route-debugger` | Agent | References route structure for JWT debugging |

### Output Format

The command generates markdown documentation containing:

1. **Route Inventory:** List of all API routes with methods
2. **Authentication Requirements:** Which routes require JWT tokens
3. **Request Formats:** Expected body/query/param structures
4. **Response Schemas:** Expected response structures
5. **Testing Notes:** Special considerations for testing

### Usage Example

```
User: /route-research-for-testing

Claude: I'll research the API routes in your codebase.
[Scans route files]
[Analyzes authentication patterns]
[Documents request/response formats]

Generated: api-routes-documentation.md
- Found 24 routes across 5 controllers
- 18 routes require authentication
- Documented JWT token requirements
- Listed test scenarios for each endpoint
```

**Sources:** [README.md:192-198](), [README.md:45-63]()

---

## Command Location and Files

### Directory Structure

```
.claude/
└── commands/
    ├── dev-docs.md                      # /dev-docs command definition
    ├── dev-docs-update.md               # /dev-docs-update command definition
    └── route-research-for-testing.md    # Route research command definition
```

### Command File Format

Each command file is a markdown document containing:
- **Command Syntax:** How users invoke the command
- **Purpose:** What the command accomplishes
- **Instructions:** Step-by-step logic for Claude to follow
- **Output Format:** Structure of generated files
- **Examples:** Reference implementations

**Sources:** [README.md:131-133]()

---

## Integration with Dev Docs Pattern

### Lifecycle Integration Diagram

```mermaid
graph TB
    subgraph "Task Lifecycle"
        Start["Start new task"]
        DevWork["Development work"]
        ContextGrowth["Context accumulates"]
        PreReset["Approaching limit"]
        Reset["Context reset"]
        Resume["Resume work"]
        Complete["Task complete"]
    end
    
    subgraph "Command Usage"
        DevDocsInit["/dev-docs<br/>Initialize structure"]
        DevDocsUpdate["/dev-docs-update<br/>Capture state"]
    end
    
    subgraph "File State"
        FilesCreated["Files created:<br/>plan.md<br/>context.md<br/>tasks.md"]
        FilesUpdated["Files updated:<br/>context.md (current state)<br/>tasks.md (progress)"]
        FilesPersist["Files persist<br/>across reset"]
        FilesRead["Files provide<br/>context restoration"]
    end
    
    Start --> DevDocsInit
    DevDocsInit --> FilesCreated
    FilesCreated --> DevWork
    
    DevWork --> ContextGrowth
    ContextGrowth --> PreReset
    PreReset --> DevDocsUpdate
    DevDocsUpdate --> FilesUpdated
    FilesUpdated --> Reset
    
    Reset --> FilesPersist
    FilesPersist --> Resume
    Resume --> FilesRead
    FilesRead --> DevWork
    
    DevWork --> Complete
```

### Directory Structure Example

```
dev/
└── active/
    ├── user-authentication/              # Task 1
    │   ├── user-authentication-plan.md
    │   ├── user-authentication-context.md
    │   └── user-authentication-tasks.md
    ├── api-refactoring/                  # Task 2
    │   ├── api-refactoring-plan.md
    │   ├── api-refactoring-context.md
    │   └── api-refactoring-tasks.md
    └── public-infrastructure-repo/       # Meta-documentation
        ├── public-infrastructure-repo-plan.md
        ├── public-infrastructure-repo-context.md
        └── public-infrastructure-repo-tasks.md
```

**Note:** The `public-infrastructure-repo` directory in the repository demonstrates the Dev Docs Pattern being used to document the infrastructure showcase project itself.

**Sources:** [README.md:135-138](), [README.md:225-235]()

---

## Command vs Agent vs Hook Comparison

Understanding when to use commands versus other component types:

| Component Type | Activation | Persistence | Use Case |
|----------------|------------|-------------|----------|
| **Commands** | User types `/command` | Creates/updates files | Documentation generation, context management |
| **Hooks** | Automatic on events | Injects suggestions into conversation | Auto-activation of skills, file tracking |
| **Agents** | User @mentions agent | Conversation-only (unless creates files) | Complex tasks requiring specialized logic |
| **Skills** | Suggested by hooks or user-requested | Loaded into context | Development guidelines, patterns, best practices |

### Why Commands for Documentation?

Commands are ideal for documentation because:
1. **User Control:** Developer decides when to generate/update docs
2. **File Persistence:** Output survives context resets
3. **Explicit Invocation:** Clear intent to perform documentation task
4. **No Automation Needed:** Documentation timing varies by workflow

**Sources:** [README.md:192-198](), [README.md:114-133]()

---

## Usage Best Practices

### When to Use Each Command

| Scenario | Recommended Command | Timing |
|----------|---------------------|--------|
| Starting a new feature or bug fix | `/dev-docs` | Before writing any code |
| About to hit context limit | `/dev-docs-update` | When conversation has 50+ messages |
| Preparing to test API endpoints | `/route-research-for-testing` | Before invoking route-tester skill |
| Resuming work after break | (read existing files) | At start of new session |
| Switching between tasks | `/dev-docs-update` on current task | Before context switch |

### Command Invocation Patterns

**Pattern 1: New Task Workflow**
```
1. User: /dev-docs
2. Create plan/context/tasks files
3. Perform development work
4. Update files incrementally during conversation
5. User: /dev-docs-update before context limit
```

**Pattern 2: Testing Workflow**
```
1. User: /route-research-for-testing
2. Generate route documentation
3. Use documentation with route-tester skill
4. Reference for auth-route-tester agent
```

**Pattern 3: Context Reset Recovery**
```
1. Context reset occurs
2. New conversation starts
3. Claude reads dev/active/[task]/ files
4. Resume work with restored context
5. Continue updating files as needed
```

**Sources:** [README.md:225-235](), [README.md:264-289]()

---

## Example: Real Usage in Infrastructure Repo

The infrastructure showcase repository itself uses the Dev Docs Pattern to document its own development:

```
dev/
└── active/
    └── public-infrastructure-repo/
        ├── public-infrastructure-repo-plan.md
        ├── public-infrastructure-repo-context.md
        └── public-infrastructure-repo-tasks.md
```

This demonstrates:
- **Meta-documentation:** Using the pattern to document the pattern
- **Real-world structure:** Three files tracking the showcase project itself
- **Living example:** Files updated as the project evolves

**Sources:** [README.md:135-138]()

---

## Technical Implementation Notes

### Command Definition Format

Commands are defined as markdown files in `.claude/commands/` that Claude reads when invoked. Each command file contains:

1. **Header:** Command name and syntax
2. **Purpose Statement:** What problem it solves
3. **Step-by-Step Instructions:** Procedural logic for Claude
4. **Output Specifications:** File structure and format requirements
5. **Examples:** Reference implementations

### File Naming Convention

Generated files follow strict naming patterns:
- Format: `[task-name]-[type].md`
- Types: `plan`, `context`, `tasks`
- Example: `user-authentication-plan.md`

This convention ensures:
- Consistent structure across projects
- Easy identification of file purpose
- Clear association with task name

### Integration with Skills

Commands work synergistically with skills:

| Skill | Uses Command Output | Purpose |
|-------|---------------------|---------|
| `skill-developer` | Reads dev docs files | Understands project context when creating new skills |
| `route-tester` | Uses `/route-research-for-testing` output | Knows which routes to test and how |
| `backend-dev-guidelines` | References dev docs structure | Provides patterns for documenting new features |

**Sources:** [README.md:131-133](), [README.md:144-157]()

---

## Summary

The Commands System provides three user-invoked slash commands that solve the context reset problem through file-based documentation:

1. **`/dev-docs`:** Initialize task documentation structure (plan/context/tasks)
2. **`/dev-docs-update`:** Capture current state before context reset
3. **`/route-research-for-testing`:** Generate API route documentation for testing

Key characteristics:
- **User-controlled activation** via slash syntax
- **File persistence** that survives context resets
- **Structured output** following consistent patterns
- **Integration with other systems** (skills, agents, hooks)

For detailed information about the Dev Docs Pattern these commands implement, see [Dev Docs Pattern](#2.4). For the complete integration workflow including commands setup, see [Integration Guide](#7).

**Sources:** [README.md:192-198](), [README.md:225-235](), [README.md:131-133]()

---

# Page: Integration Guide

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



**Purpose:** This document provides the complete integration workflow for adding Claude Code Infrastructure components to your project. It covers the recommended 30-minute phased setup, tech stack compatibility verification, and adaptation strategies for different frameworks.

**Scope:** This guide focuses on the practical integration process. For component-specific documentation, see:
- Auto-activation system internals: [Auto-Activation Pipeline](#2.1)
- Individual hook implementations: [Hooks System](#3)
- Skill structure and content: [Skills System](#4)
- Standalone agents: [Agents System](#5)

---

## Integration Overview

The integration process follows a phased approach that prioritizes essential functionality first, then adds optional enhancements. The goal is to establish working auto-activation within 30 minutes.

### Four-Phase Integration Model

```mermaid
graph LR
    Start["New Project"] --> Phase1["Phase 1:<br/>Essential Hooks<br/>(15 min)"]
    Phase1 --> Phase2["Phase 2:<br/>First Skill<br/>(10 min)"]
    Phase2 --> Phase3["Phase 3:<br/>Verification<br/>(5 min)"]
    Phase3 --> Decision{"Works?"}
    Decision -->|"Yes"| Phase4["Phase 4:<br/>Optional<br/>Components"]
    Decision -->|"No"| Troubleshoot["Troubleshoot"]
    Troubleshoot --> Phase3
    Phase4 --> Complete["Integrated<br/>System"]
```

**Integration Decision Points**

| Phase | Required | Output | Can Skip If... |
|-------|----------|--------|----------------|
| Phase 1 | ✅ Essential | Auto-activation enabled | Never - this is the foundation |
| Phase 2 | ✅ Essential | One working skill | Never - need at least one skill |
| Phase 3 | ✅ Essential | Verified functionality | Never - must validate |
| Phase 4 | ⚠️ Optional | Enhanced features | Simple project, basic needs met |

**Sources:** [README.md:264-290](), [CLAUDE_INTEGRATION_GUIDE.md:76-87]()

---

## Phase 1: Essential Hooks Setup (15 Minutes)

Essential hooks enable the auto-activation system. These two hooks work universally across all project structures with zero customization required.

### Components to Install

```mermaid
graph TB
    subgraph "Essential Hooks Installation"
        SAP["skill-activation-prompt.sh<br/>+ skill-activation-prompt.ts"]
        PTU["post-tool-use-tracker.sh"]
        Settings["settings.json<br/>(UserPromptSubmit + PostToolUse)"]
        Deps["node_modules/<br/>(if TypeScript hook used)"]
        
        SAP --> Settings
        PTU --> Settings
        SAP -.->|"requires"| Deps
    end
    
    subgraph "Event Mappings"
        UserPrompt["UserPromptSubmit event"] --> SAP
        PostTool["PostToolUse event<br/>(Edit|MultiEdit|Write)"] --> PTU
    end
```

**Sources:** [README.md:159-171](), [CLAUDE_INTEGRATION_GUIDE.md:351-432]()

### Step-by-Step Installation

#### 1. Copy Hook Files

Copy both essential hook files to your project:

```bash
# Copy skill-activation-prompt hook (shell + TypeScript)
cp .claude/hooks/skill-activation-prompt.sh $CLAUDE_PROJECT_DIR/.claude/hooks/
cp .claude/hooks/skill-activation-prompt.ts $CLAUDE_PROJECT_DIR/.claude/hooks/

# Copy post-tool-use-tracker hook
cp .claude/hooks/post-tool-use-tracker.sh $CLAUDE_PROJECT_DIR/.claude/hooks/

# Make executable
chmod +x $CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh
chmod +x $CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh
```

**File References:**
- [.claude/hooks/skill-activation-prompt.sh]()
- [.claude/hooks/skill-activation-prompt.ts]()
- [.claude/hooks/post-tool-use-tracker.sh]()

#### 2. Install Dependencies

If the TypeScript hook is present, install its dependencies:

```bash
# Copy package.json if it exists
cp .claude/hooks/package.json $CLAUDE_PROJECT_DIR/.claude/hooks/

# Install dependencies
cd $CLAUDE_PROJECT_DIR/.claude/hooks && npm install
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:369-375]()

#### 3. Configure settings.json

Add hook configurations to `settings.json`. If the file doesn't exist, create it. If it exists, merge these sections with your existing configuration.

**settings.json Hook Configuration:**

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

**Configuration Keys:**
- `hooks.UserPromptSubmit[]` - Triggered when user submits a prompt
- `hooks.PostToolUse[]` - Triggered after file edit operations
- `matcher: "Edit|MultiEdit|Write"` - Regex pattern matching tool names

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:378-429]()

### Why These Hooks Are Essential

**skill-activation-prompt Hook Behavior:**

```mermaid
sequenceDiagram
    participant User
    participant Hook as "skill-activation-prompt.sh/.ts"
    participant Rules as "skill-rules.json"
    participant Claude
    
    User->>Claude: "Submit prompt"
    Claude->>Hook: "UserPromptSubmit event"
    Hook->>Rules: "Read skill patterns"
    Hook->>Hook: "Parse prompt + file context"
    Hook->>Hook: "Match patterns"
    Hook->>Claude: "Inject skill suggestions"
    Claude->>User: "Display suggested skills"
```

**post-tool-use-tracker Hook Behavior:**

```mermaid
sequenceDiagram
    participant Claude
    participant Hook as "post-tool-use-tracker.sh"
    participant Cache as ".claude/tsc-cache/*"
    participant Rules as "skill-rules.json"
    
    Claude->>Hook: "PostToolUse: Edit file"
    Hook->>Hook: "detect_repo() function"
    Hook->>Hook: "get_build_command()"
    Hook->>Cache: "Write session data"
    Hook->>Rules: "Check pathPatterns"
    Hook->>Claude: "Trigger skill if matched"
```

**Sources:** [README.md:204-213](), [CLAUDE_INTEGRATION_GUIDE.md:353-432]()

---

## Phase 2: First Skill Integration (10 Minutes)

After essential hooks are installed, add one skill that matches your primary development work.

### Skill Selection Decision Tree

```mermaid
graph TD
    Start["Choose First Skill"] --> Question1{"Primary<br/>development<br/>work?"}
    
    Question1 -->|"Backend API"| Backend{"Tech stack?"}
    Question1 -->|"Frontend UI"| Frontend{"Tech stack?"}
    Question1 -->|"Creating skills"| SkillDev["skill-developer"]
    Question1 -->|"API testing"| RouteTester["route-tester"]
    Question1 -->|"Error monitoring"| ErrorTrack["error-tracking"]
    
    Backend -->|"Express + Prisma"| BackendDirect["Copy backend-dev-guidelines"]
    Backend -->|"Different stack"| BackendAdapt["Adapt backend-dev-guidelines<br/>OR extract patterns"]
    
    Frontend -->|"React + MUI v7"| FrontendDirect["Copy frontend-dev-guidelines"]
    Frontend -->|"Different stack"| FrontendAdapt["Adapt frontend-dev-guidelines<br/>OR extract patterns"]
```

**Skill Directory Structure:**

```
.claude/skills/
├── backend-dev-guidelines/
│   ├── SKILL.md                    # Main file (304 lines)
│   └── resources/
│       ├── architecture-overview.md
│       ├── async-and-errors.md
│       ├── database-patterns.md
│       └── ... (12 resource files total)
├── frontend-dev-guidelines/
│   ├── SKILL.md                    # Main file (398 lines)
│   └── resources/
│       └── ... (11 resource files)
└── skill-rules.json                # Activation configuration
```

**Sources:** [README.md:144-156](), [CLAUDE_INTEGRATION_GUIDE.md:90-220]()

### Step-by-Step Skill Integration

#### 1. Copy Skill Directory

```bash
# Example: Copying backend-dev-guidelines
cp -r .claude/skills/backend-dev-guidelines $CLAUDE_PROJECT_DIR/.claude/skills/
```

#### 2. Create or Update skill-rules.json

The `skill-rules.json` file defines when skills activate. Each skill has two trigger types: file-based (`pathPatterns`) and prompt-based (`keywords`).

**skill-rules.json Structure:**

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.ts",
        "backend/**/*.ts"
      ]
    },
    "promptKeywords": {
      "keywords": [
        "controller",
        "service",
        "repository",
        "API",
        "endpoint",
        "route",
        "prisma",
        "database"
      ]
    }
  }
}
```

**Configuration Fields:**

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `fileTriggers.pathPatterns[]` | Glob patterns | Match file paths for auto-activation | `"src/**/*.ts"` |
| `promptKeywords.keywords[]` | String array | Match prompt content | `"controller"`, `"API"` |

**Sources:** [README.md:204-213](), [CLAUDE_INTEGRATION_GUIDE.md:110-183]()

#### 3. Customize Path Patterns for Project Structure

**Critical:** Update `pathPatterns` to match your actual project structure. The example patterns may not match your layout.

**Pattern Customization by Project Type:**

```mermaid
graph TB
    ProjectType["Determine Project Type"]
    
    ProjectType --> Monorepo["Monorepo<br/>(multiple packages/apps)"]
    ProjectType --> Single["Single Application"]
    ProjectType --> MultiService["Multi-Service<br/>(independent services)"]
    
    Monorepo --> MonoPattern["pathPatterns:<br/>packages/*/src/**/*.ts<br/>apps/*/src/**/*.tsx"]
    Single --> SinglePattern["pathPatterns:<br/>src/**/*.ts<br/>backend/**/*.ts"]
    MultiService --> ServicePattern["pathPatterns:<br/>services/api/**/*.ts<br/>services/auth/**/*.ts"]
```

**Example Configurations:**

| Project Type | Directory Structure | pathPatterns Example |
|--------------|---------------------|---------------------|
| Yarn Workspaces | `packages/api/`, `packages/web/` | `["packages/*/src/**/*.ts"]` |
| Nx Monorepo | `apps/api/`, `libs/shared/` | `["apps/*/src/**/*.ts", "libs/*/src/**/*.ts"]` |
| Single Backend | `src/api/`, `src/services/` | `["src/**/*.ts"]` |
| Multi-Service | `email-service/`, `user-service/` | `["*-service/src/**/*.ts"]` |
| Generic (safe) | Unknown structure | `["**/*.ts", "src/**/*.ts"]` |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:128-169](), [CLAUDE_INTEGRATION_GUIDE.md:552-595]()

---

## Phase 3: Verification (5 Minutes)

Validate that the integration works correctly before proceeding.

### Verification Checklist

**File System Checks:**

```bash
# 1. Verify hooks are executable
ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/*.sh
# Expected output: -rwxr-xr-x permissions

# 2. Verify skill directory exists
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/[skill-name]/

# 3. Validate skill-rules.json syntax
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq .
# Should parse without errors

# 4. Validate settings.json syntax
cat $CLAUDE_PROJECT_DIR/.claude/settings.json | jq .
# Should parse without errors

# 5. Check hook dependencies (if applicable)
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:627-648]()

### Functional Testing

**Test File-Based Activation:**

```mermaid
sequenceDiagram
    participant User
    participant File as "Matching File<br/>(e.g., src/api/users.ts)"
    participant PTU as "post-tool-use-tracker.sh"
    participant Rules as "skill-rules.json"
    participant Skill as "Skill SKILL.md"
    
    User->>File: "Edit file"
    File->>PTU: "PostToolUse event"
    PTU->>Rules: "Match pathPatterns"
    Rules->>Skill: "Pattern matches"
    Skill->>User: "Skill activates automatically"
```

**Test Steps:**
1. Edit a file in a path matching your `pathPatterns`
2. Observe skill activation in Claude's interface
3. If skill doesn't activate, check path pattern matching

**Test Prompt-Based Activation:**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SAP as "skill-activation-prompt"
    participant Rules as "skill-rules.json"
    participant Skill
    
    User->>Claude: "How do I structure an API endpoint?"
    Claude->>SAP: "UserPromptSubmit event"
    SAP->>Rules: "Match keywords: 'API', 'endpoint'"
    Rules->>Skill: "Keywords match"
    Skill->>Claude: "Suggest skill"
    Claude->>User: "I can help with backend-dev-guidelines"
```

**Test Steps:**
1. Ask a question using keywords from `promptKeywords.keywords[]`
2. Observe skill suggestion
3. If skill doesn't suggest, check keyword matching

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:649-653]()

### Common Integration Issues

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| Hook doesn't run | Not executable | `chmod +x .claude/hooks/*.sh` |
| Skill doesn't activate on file edit | Path pattern mismatch | Update `pathPatterns` in skill-rules.json |
| Skill doesn't suggest on prompt | Keyword mismatch | Add relevant keywords to `promptKeywords.keywords[]` |
| JSON parse error | Invalid JSON syntax | Run `jq .` to identify syntax errors |
| TypeScript hook fails | Missing dependencies | Run `npm install` in `.claude/hooks/` |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:656-681]()

---

## Phase 4: Optional Components

After verifying essential functionality, optionally add advanced components based on project needs.

### Optional Component Categories

```mermaid
graph TB
    Optional["Phase 4: Optional Components"]
    
    Optional --> MoreSkills["Additional Skills"]
    Optional --> Agents["Standalone Agents"]
    Optional --> Commands["Slash Commands"]
    Optional --> StopHooks["Stop Hooks<br/>(⚠️ Advanced)"]
    
    MoreSkills --> MS1["frontend-dev-guidelines"]
    MoreSkills --> MS2["route-tester"]
    MoreSkills --> MS3["error-tracking"]
    MoreSkills --> MS4["skill-developer"]
    
    Agents --> A1["auto-error-resolver"]
    Agents --> A2["code-architecture-reviewer"]
    Agents --> A3["auth-route-tester"]
    
    Commands --> C1["/dev-docs"]
    Commands --> C2["/dev-docs-update"]
    Commands --> C3["/route-research-for-testing"]
    
    StopHooks --> SH1["tsc-check.sh<br/>(TypeScript validation)"]
    StopHooks --> SH2["trigger-build-resolver.sh<br/>(Build orchestration)"]
```

**Sources:** [README.md:285-289](), [CLAUDE_INTEGRATION_GUIDE.md:483-548]()

### Adding Additional Skills

Follow the same process as Phase 2:
1. Copy skill directory
2. Add entry to skill-rules.json
3. Customize pathPatterns
4. Test activation

**Skill-rules.json with Multiple Skills:**

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["src/api/**/*.ts"]
    },
    "promptKeywords": {
      "keywords": ["controller", "service", "API"]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["src/components/**/*.tsx"]
    },
    "promptKeywords": {
      "keywords": ["component", "React", "MUI"]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:113-127]()

### Adding Agents

Agents are standalone and require no configuration:

```bash
# Copy agent file
cp .claude/agents/auto-error-resolver.md $CLAUDE_PROJECT_DIR/.claude/agents/
```

Agents work immediately without integration with the hook system. Invoke via the Task tool with `subagent_type: "[agent-name]"`.

**Available Agents:**
- `auto-error-resolver` - Fix TypeScript errors automatically
- `code-architecture-reviewer` - Review architectural consistency
- `auth-route-tester` - Test authenticated endpoints
- `frontend-error-fixer` - Debug frontend errors
- Additional agents in [.claude/agents/]()

**Sources:** [README.md:173-190](), [CLAUDE_INTEGRATION_GUIDE.md:483-525]()

### Adding Slash Commands

```bash
# Copy command file
cp .claude/commands/dev-docs.md $CLAUDE_PROJECT_DIR/.claude/commands/
```

Commands may reference default paths. Update path references to match your project:
- Default: `dev/active/[task-name]/`
- Update to your preferred documentation location

**Sources:** [README.md:192-198](), [CLAUDE_INTEGRATION_GUIDE.md:527-548]()

### Stop Hooks (Advanced - Use Cautiously)

**Warning:** Stop hooks are optional and require heavy customization. Only add if you have a multi-service monorepo and need automated validation.

#### tsc-check.sh

Runs TypeScript validation on Stop event. Blocks Stop if errors found.

**Customization Required:**
- Update `detect_repo()` function with your service names
- Update `get_tsc_command()` for your project structure
- Test manually before adding to settings.json

**Example Customization in tsc-check.sh:**

```bash
# Original (line ~30-40 in tsc-check.sh)
case "$repo" in
    email|exports|form|frontend|projects|uploads|users|utilities|events|database)
        echo "$repo"
        return 0
        ;;
esac

# Customize to your services
case "$repo" in
    api|web|auth|payments|notifications)  # Your service names
        echo "$repo"
        return 0
        ;;
esac
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:435-480]()

#### trigger-build-resolver.sh

Orchestrates build checks across multiple services. Invokes `auto-error-resolver` agent if errors found.

**Customization Required:**
- Update service list to match your monorepo
- Update build command patterns
- Configure agent invocation paths

**When to Skip Stop Hooks:**
- Single-service projects (overkill)
- Different build systems (requires rewrite)
- Non-TypeScript projects (tsc-check irrelevant)

**Sources:** [README.md:163-167](), [CLAUDE_INTEGRATION_GUIDE.md:435-480]()

---

## Tech Stack Adaptation Strategies

When your tech stack differs from skill requirements, choose from three adaptation strategies.

### Skill Tech Stack Requirements

**Tech-Specific Skills:**

| Skill | Required Tech Stack |
|-------|---------------------|
| `backend-dev-guidelines` | Node.js, Express, TypeScript, Prisma, Sentry |
| `frontend-dev-guidelines` | React 18+, MUI v7, TanStack Query, TanStack Router, TypeScript |
| `route-tester` | JWT cookie-based authentication (framework-agnostic) |
| `error-tracking` | Sentry (works with most backends) |

**Tech-Agnostic Skills:**

| Skill | Requirements |
|-------|--------------|
| `skill-developer` | None - meta-skill works for any tech stack |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:20-73]()

### Adaptation Decision Tree

```mermaid
graph TD
    Start["Skill Required Tech<br/>vs Your Tech"] --> Match{"Tech stack<br/>matches?"}
    
    Match -->|"Yes"| CopyDirect["Option 0:<br/>Copy Directly"]
    Match -->|"No"| Similar{"Conceptually<br/>similar?"}
    
    Similar -->|"Yes"| Adapt["Option 1:<br/>Adapt Existing Skill"]
    Similar -->|"Somewhat"| Extract["Option 2:<br/>Extract Patterns"]
    Similar -->|"No"| Reference["Option 3:<br/>Use as Reference"]
    
    Adapt --> Examples["Replace framework-specific code<br/>Keep architecture patterns"]
    Extract --> Patterns["Extract framework-agnostic patterns<br/>Create minimal skill"]
    Reference --> Scratch["Browse existing skill<br/>Create new skill from scratch"]
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:222-346]()

### Option 1: Adapt Existing Skill

**When to use:** Your tech stack is similar but uses different frameworks/libraries.

**Process:**
1. Copy skill as starting point
2. Identify framework-specific vs framework-agnostic content
3. Replace framework-specific code examples
4. Keep architectural patterns and principles
5. Update skill name and triggers

**Adaptation Example: React → Vue**

| Aspect | Original (React) | Adapted (Vue) | Keep or Replace? |
|--------|------------------|---------------|------------------|
| Component definition | `React.FC<Props>` | `defineComponent<Props>` | Replace |
| Component library | MUI v7 | Vuetify / PrimeVue | Replace |
| Data fetching | TanStack Query | Vue composables | Replace |
| File organization | `features/` pattern | `features/` pattern | Keep |
| Performance principles | Memoization, lazy loading | Memoization, lazy loading | Keep |
| TypeScript standards | Type safety, interfaces | Type safety, interfaces | Keep |

**What Usually Transfers:**

```mermaid
graph LR
    subgraph "Framework-Agnostic (Keep)"
        Arch["Layered Architecture"]
        FileOrg["File Organization"]
        Perf["Performance Principles"]
        Testing["Testing Strategies"]
        TS["TypeScript Standards"]
    end
    
    subgraph "Framework-Specific (Replace)"
        Components["Component Syntax"]
        APIs["Library APIs"]
        Routing["Routing Patterns"]
        State["State Management"]
        Imports["Import Statements"]
    end
    
    Arch --> NewSkill["Adapted Skill"]
    FileOrg --> NewSkill
    Perf --> NewSkill
    Testing --> NewSkill
    TS --> NewSkill
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:227-270](), [CLAUDE_INTEGRATION_GUIDE.md:311-346]()

### Option 2: Extract Framework-Agnostic Patterns

**When to use:** Tech stacks are very different, but core architectural principles apply.

**Process:**
1. Read through existing skill
2. Identify framework-agnostic patterns
3. Create new skill with only those patterns
4. Add framework-specific examples later as you establish them

**Extractable Patterns from backend-dev-guidelines:**

| Pattern | Framework-Agnostic Principle |
|---------|------------------------------|
| Routes → Controllers → Services → Repositories | Layered architecture works in Django, NestJS, Laravel |
| Separation of concerns | Universal software principle |
| Error handling philosophy | AppError classes translate to any framework |
| Input validation importance | Zod → Joi, Yup, class-validator |
| Repository pattern | Data access abstraction works anywhere |
| Async/await patterns | Node.js, Python asyncio, etc. |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:272-299]()

### Option 3: Use as Reference Only

**When to use:** Stacks are completely different, but you want structural inspiration.

**Process:**
1. Browse existing skill structure
2. Note modular organization (main file + resources)
3. Create new skill from scratch following same structure
4. Use existing skill's section organization as template

**Structural Elements to Copy:**
- Progressive disclosure pattern (< 500 lines per file)
- Resource file organization
- Section structure within SKILL.md
- Navigation approach in main file

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:301-309]()

---

## Project Structure Customization

The `pathPatterns` configuration in skill-rules.json must match your actual project structure. This section provides patterns for common project layouts.

### Path Pattern Syntax

```json
{
  "pathPatterns": [
    "**/*.ts",              // All TypeScript files anywhere
    "src/**/*.ts",          // All TypeScript files under src/
    "backend/**/*.ts",      // All TypeScript files under backend/
    "packages/*/src/**/*.ts", // Glob with wildcard for package names
    "!**/node_modules/**",  // Negation pattern (exclude)
    "!**/*.test.ts"         // Exclude test files
  ]
}
```

**Glob Pattern Reference:**

| Pattern | Meaning | Example Match |
|---------|---------|---------------|
| `*` | Single directory segment | `src/*/file.ts` matches `src/api/file.ts` |
| `**` | Any number of directory segments | `src/**/*.ts` matches `src/a/b/c/file.ts` |
| `!` | Negation (exclude) | `!**/*.test.ts` excludes test files |
| `{a,b}` | Alternatives | `{src,backend}/**/*.ts` |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:128-169]()

### Common Project Structures

#### Monorepo: Yarn/NPM Workspaces

**Structure:**
```
packages/
├── api/
│   └── src/
├── web/
│   └── src/
└── shared/
    └── src/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/api/src/**/*.ts",
        "packages/shared/src/**/*.ts"
      ]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/web/src/**/*.tsx",
        "packages/web/src/**/*.ts"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:132-144](), [CLAUDE_INTEGRATION_GUIDE.md:566-575]()

#### Monorepo: Nx Structure

**Structure:**
```
apps/
├── api/
│   └── src/
└── web/
    └── src/
libs/
├── shared/
│   └── src/
└── ui/
    └── src/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "apps/api/src/**/*.ts",
        "libs/shared/src/**/*.ts"
      ]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "apps/web/src/**/*.tsx",
        "libs/ui/src/**/*.tsx"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:576-584]()

#### Multi-Service (Independent Services)

**Structure:**
```
services/
├── email-service/
│   └── src/
├── user-service/
│   └── src/
└── auth-service/
    └── src/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "services/*/src/**/*.ts",
        "services/*-service/src/**/*.ts"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:552-595]()

#### Single Application

**Structure:**
```
src/
├── api/
├── services/
├── repositories/
└── utils/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.ts"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:146-158](), [CLAUDE_INTEGRATION_GUIDE.md:585-594]()

#### Safe Generic Patterns (When Structure Unknown)

When project structure is uncertain or highly variable:

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "**/*.ts",
        "src/**/*.ts",
        "backend/**/*.ts",
        "server/**/*.ts",
        "api/**/*.ts"
      ]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "**/*.tsx",
        "src/**/*.tsx",
        "frontend/**/*.tsx",
        "web/**/*.tsx",
        "client/**/*.tsx"
      ]
    }
  }
}
```

**Warning:** Broad patterns may cause skills to activate in unexpected contexts. Prefer specific patterns when possible.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:160-169]()

---

## Configuration File Reference

### skill-rules.json Schema

Complete structure of skill-rules.json:

```json
{
  "[skill-name]": {
    "fileTriggers": {
      "pathPatterns": [
        "glob/pattern/**/*.ts"
      ]
    },
    "promptKeywords": {
      "keywords": [
        "keyword1",
        "keyword2"
      ]
    }
  }
}
```

**Field Descriptions:**

| Field Path | Type | Required | Purpose |
|------------|------|----------|---------|
| `[skill-name]` | Object key | Yes | Must match skill directory name |
| `fileTriggers` | Object | Optional | File-based activation rules |
| `fileTriggers.pathPatterns[]` | String array | Optional | Glob patterns for file paths |
| `promptKeywords` | Object | Optional | Prompt-based activation rules |
| `promptKeywords.keywords[]` | String array | Optional | Keywords to match in prompts |

**Sources:** [README.md:204-213](), [CLAUDE_INTEGRATION_GUIDE.md:110-127]()

### settings.json Hook Configuration

Hook configuration structure within settings.json:

```json
{
  "hooks": {
    "[EventType]": [
      {
        "matcher": "optional-regex-pattern",
        "hooks": [
          {
            "type": "command",
            "command": "path/to/hook-script.sh"
          }
        ]
      }
    ]
  }
}
```

**Event Types:**

| Event Type | When Triggered | Used By |
|------------|----------------|---------|
| `UserPromptSubmit` | User submits a prompt | skill-activation-prompt |
| `PostToolUse` | After Edit/Write/MultiEdit | post-tool-use-tracker |
| `Stop` | User clicks Stop button | tsc-check, trigger-build-resolver |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:378-429](), [CLAUDE_INTEGRATION_GUIDE.md:596-624]()

### settings.json Merging Strategy

**Critical:** Never replace existing settings.json. Always merge configurations.

```mermaid
graph TD
    Check{"settings.json<br/>exists?"}
    
    Check -->|"No"| Create["Create new file<br/>with hook configurations"]
    Check -->|"Yes"| Read["Read existing file"]
    
    Read --> Parse["Parse JSON"]
    Parse --> Merge["Merge hook configurations<br/>Preserve existing config"]
    Merge --> Validate["Validate JSON syntax"]
    Validate --> Write["Write merged file"]
```

**Example Merge:**

```json
// Original settings.json
{
  "mcpServers": { /* ... */ },
  "hooks": {
    "Stop": [ /* existing stop hooks */ ]
  }
}

// After merge (preserves existing, adds new)
{
  "mcpServers": { /* ... */ },  // Preserved
  "hooks": {
    "Stop": [ /* existing stop hooks */ ],  // Preserved
    "UserPromptSubmit": [ /* NEW */ ],       // Added
    "PostToolUse": [ /* NEW */ ]              // Added
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:598-624]()

---

## Troubleshooting Integration Issues

### Diagnostic Commands

**File System Verification:**

```bash
# Check hook permissions
ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/
# Must show -rwxr-xr-x (executable)

# Validate JSON syntax
jq . $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json
jq . $CLAUDE_PROJECT_DIR/.claude/settings.json

# Check hook dependencies
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/

# Test hook manually
$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:627-648]()

### Common Issues and Solutions

**Issue: Hook Doesn't Execute**

```mermaid
graph TD
    Issue["Hook doesn't execute"] --> Check1{"Executable<br/>permission?"}
    Check1 -->|"No"| Fix1["chmod +x hook.sh"]
    Check1 -->|"Yes"| Check2{"Correct path<br/>in settings.json?"}
    Check2 -->|"No"| Fix2["Update command path<br/>Use $CLAUDE_PROJECT_DIR"]
    Check2 -->|"Yes"| Check3{"Dependencies<br/>installed?"}
    Check3 -->|"No"| Fix3["npm install in .claude/hooks/"]
    Check3 -->|"Yes"| Check4["Check hook logs<br/>for error output"]
```

**Issue: Skill Doesn't Activate on File Edit**

| Diagnostic Step | Command | Expected Result |
|-----------------|---------|-----------------|
| 1. Verify hook runs | Check Claude output | Should see hook execution |
| 2. Check path matching | Review file path vs patterns | Path must match glob pattern |
| 3. Validate skill-rules.json | `jq . skill-rules.json` | Must parse without errors |
| 4. Check skill directory | `ls .claude/skills/[name]` | SKILL.md must exist |

**Fix:** Update `pathPatterns` to match your actual file locations.

**Issue: Skill Doesn't Suggest on Prompt**

| Diagnostic Step | Action |
|-----------------|--------|
| 1. Check keywords | Ensure prompt contains keywords from `promptKeywords.keywords[]` |
| 2. Verify hook execution | Check if skill-activation-prompt hook runs |
| 3. Test with explicit keyword | Ask "help with [exact-keyword-from-config]" |

**Fix:** Add relevant keywords to `promptKeywords.keywords[]` array.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:656-681]()

### Integration Validation Matrix

**Post-Integration Checklist:**

| Component | Validation Method | Success Criteria |
|-----------|-------------------|------------------|
| Essential Hooks | Edit file, check activation | Skill activates automatically |
| Essential Hooks | Ask keyword question | Skill suggestion appears |
| skill-rules.json | `jq . skill-rules.json` | Parses without error |
| settings.json | `jq . settings.json` | Parses without error |
| Hook permissions | `ls -la .claude/hooks/` | Shows `-rwxr-xr-x` |
| Hook dependencies | `ls .claude/hooks/node_modules/` | Shows installed packages |
| Skill files | `ls .claude/skills/[name]/` | Shows SKILL.md + resources/ |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:627-653]()

---

## Next Steps After Integration

Once integration is verified, proceed based on your needs:

### Immediate Next Steps

1. **Test with real development work** - Use the integrated skill during actual coding tasks
2. **Refine pathPatterns** - Adjust patterns based on which files should trigger skills
3. **Add relevant keywords** - Expand `promptKeywords.keywords[]` as you discover common terms

### Expansion Options

**Add More Skills:**
- Repeat Phase 2 process for additional skills
- Ensure skill-rules.json patterns don't overlap inappropriately

**Integrate Agents:**
- Copy relevant agent files to `.claude/agents/`
- Invoke via Task tool as needed

**Add Dev Docs Commands:**
- Copy command files to `.claude/commands/`
- Use `/dev-docs` before starting complex tasks

**Consider Stop Hooks (Advanced):**
- Only if you have multi-service monorepo
- Requires significant customization
- Test thoroughly before enabling

**Sources:** [README.md:285-289]()

### Learning Resources

For deeper understanding of components:
- Auto-activation internals: [Auto-Activation Pipeline](#2.1)
- Hook implementation details: [Essential Hooks](#3.1)
- Skill content and structure: [Skills System](#4)
- Agent usage patterns: [Agents System](#5)

---

**Integration complete.** The auto-activation system is now operational. Skills will suggest themselves based on your file edits and prompts.

---

# Page: Phase 1: Essential Hooks

# Phase 1: Essential Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)

</details>



## Purpose and Scope

This page provides step-by-step instructions for integrating the two essential hooks that enable skill auto-activation in your project. This phase takes approximately 15 minutes and requires no customization of the hook code itself. The essential hooks work universally across any project structure and are safe to integrate immediately.

For information about optional hooks that require customization, see [Optional Hooks](#3.2). For the complete integration workflow including skills and agents, see [Integration Guide](#7).

---

## Overview of Essential Hooks

The essential hooks consist of two components that work together to enable automatic skill activation:

| Hook Name | Event Type | Purpose | Customization Required |
|-----------|-----------|---------|----------------------|
| `skill-activation-prompt` | `UserPromptSubmit` | Analyzes user prompts and file context to suggest relevant skills | None |
| `post-tool-use-tracker` | `PostToolUse` | Tracks modified files and generates build/TypeScript commands for later validation | None |

Both hooks are considered "essential" because they:
- Work out of the box without modification
- Auto-detect project structure
- Provide immediate value
- Have no dependencies on specific frameworks or monorepo layouts
- Cannot break or block Claude Code functionality

**Sources:** [.claude/hooks/README.md:19-110](), [CLAUDE_INTEGRATION_GUIDE.md:349-432]()

---

## Prerequisites

Before beginning integration, ensure:

1. You have write access to `$CLAUDE_PROJECT_DIR/.claude/` directory
2. Node.js and npm are installed (for TypeScript hook dependencies)
3. You have permission to modify `.claude/settings.json`
4. Basic familiarity with JSON syntax for configuration

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:1-17]()

---

## File Structure Overview

**Diagram: Essential Hooks File Locations**

```mermaid
graph TB
    subgraph "Showcase Repository"
        ShowcaseHooks["showcase/.claude/hooks/"]
        SAP_SH["skill-activation-prompt.sh"]
        SAP_TS["skill-activation-prompt.ts"]
        PKG["package.json"]
        PTUT["post-tool-use-tracker.sh"]
        
        ShowcaseHooks --> SAP_SH
        ShowcaseHooks --> SAP_TS
        ShowcaseHooks --> PKG
        ShowcaseHooks --> PTUT
    end
    
    subgraph "Your Project"
        ProjectDir["$CLAUDE_PROJECT_DIR/.claude/"]
        HooksDir["hooks/"]
        SettingsFile["settings.json"]
        
        ProjectDir --> HooksDir
        ProjectDir --> SettingsFile
        
        HooksDir --> SAP_SH_Copy["skill-activation-prompt.sh"]
        HooksDir --> SAP_TS_Copy["skill-activation-prompt.ts"]
        HooksDir --> PKG_Copy["package.json"]
        HooksDir --> PTUT_Copy["post-tool-use-tracker.sh"]
        HooksDir --> NodeModules["node_modules/"]
    end
    
    SAP_SH -.->|"cp"| SAP_SH_Copy
    SAP_TS -.->|"cp"| SAP_TS_Copy
    PKG -.->|"cp"| PKG_Copy
    PTUT -.->|"cp"| PTUT_Copy
    PKG_Copy -.->|"npm install"| NodeModules
```

This diagram shows the file copy operations from the showcase repository to your project. The `skill-activation-prompt` hook consists of two files (`.sh` and `.ts`), while `post-tool-use-tracker` is a single shell script.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:356-375](), [CLAUDE_INTEGRATION_GUIDE.md:396-431]()

---

## Step 1: Copy skill-activation-prompt Hook

The `skill-activation-prompt` hook consists of a shell script wrapper and a TypeScript implementation.

### Copy Files

```bash
# Copy both hook files
cp showcase/.claude/hooks/skill-activation-prompt.sh \
   $CLAUDE_PROJECT_DIR/.claude/hooks/

cp showcase/.claude/hooks/skill-activation-prompt.ts \
   $CLAUDE_PROJECT_DIR/.claude/hooks/

# Make shell script executable
chmod +x $CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh
```

### Install Dependencies

```bash
# Copy package.json if it exists
if [ -f "showcase/.claude/hooks/package.json" ]; then
  cp showcase/.claude/hooks/package.json \
     $CLAUDE_PROJECT_DIR/.claude/hooks/
  cd $CLAUDE_PROJECT_DIR/.claude/hooks && npm install
fi
```

The TypeScript hook requires dependencies for JSON parsing and file system operations. The `npm install` command installs these automatically from the provided `package.json`.

**Sources:** [.claude/hooks/README.md:34-66](), [CLAUDE_INTEGRATION_GUIDE.md:356-375]()

---

## Step 2: Copy post-tool-use-tracker Hook

The `post-tool-use-tracker` hook is a standalone shell script with no external dependencies.

### Copy File

```bash
# Copy hook file
cp showcase/.claude/hooks/post-tool-use-tracker.sh \
   $CLAUDE_PROJECT_DIR/.claude/hooks/

# Make executable
chmod +x $CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh
```

**Sources:** [.claude/hooks/README.md:82-110](), [CLAUDE_INTEGRATION_GUIDE.md:398-431]()

---

## Step 3: Configure settings.json

The hooks must be registered in `.claude/settings.json` to be triggered by Claude Code events.

**Diagram: Hook Registration and Event Flow**

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant Settings as "settings.json"
    participant SAPHook as "skill-activation-prompt.sh"
    participant PTUTHook as "post-tool-use-tracker.sh"
    
    User->>ClaudeCode: "Types prompt"
    ClaudeCode->>Settings: "Check UserPromptSubmit hooks"
    Settings-->>ClaudeCode: "skill-activation-prompt.sh"
    ClaudeCode->>SAPHook: "Execute with prompt text"
    SAPHook-->>ClaudeCode: "Skill suggestions"
    ClaudeCode->>User: "Display suggestions"
    
    User->>ClaudeCode: "Claude makes file edits"
    ClaudeCode->>Settings: "Check PostToolUse hooks"
    Settings-->>ClaudeCode: "post-tool-use-tracker.sh"
    ClaudeCode->>PTUTHook: "Execute with file paths"
    PTUTHook-->>ClaudeCode: "Cache updated"
```

This diagram illustrates how `settings.json` maps Claude Code events to hook scripts. The `UserPromptSubmit` event triggers `skill-activation-prompt`, while `PostToolUse` events trigger `post-tool-use-tracker`.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:377-393](), [CLAUDE_INTEGRATION_GUIDE.md:412-429]()

### Check for Existing settings.json

```bash
ls $CLAUDE_PROJECT_DIR/.claude/settings.json
```

### If settings.json Does Not Exist

Create a new file with the hook configurations:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

### If settings.json Already Exists

Read the existing file and merge the hook configurations:

```bash
# Read existing settings
cat $CLAUDE_PROJECT_DIR/.claude/settings.json
```

Add the `UserPromptSubmit` and `PostToolUse` sections to the existing `hooks` object, preserving any other configuration already present.

**Critical:** Do not overwrite existing hooks. Add the new hooks alongside existing ones.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:596-624]()

---

## Configuration Details

### UserPromptSubmit Hook Configuration

| Field | Value | Purpose |
|-------|-------|---------|
| `type` | `"command"` | Indicates this hook executes a shell command |
| `command` | `"$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"` | Path to the hook script (`skill-activation-prompt.sh` wrapper) |

The `UserPromptSubmit` event fires every time the user submits a prompt in Claude Code. The hook analyzes the prompt text and current file context to suggest relevant skills. The shell wrapper [.claude/hooks/skill-activation-prompt.sh:1-15]() executes the TypeScript implementation [.claude/hooks/skill-activation-prompt.ts:1-200]().

### PostToolUse Hook Configuration

| Field | Value | Purpose |
|-------|-------|---------|
| `matcher` | `"Edit\|MultiEdit\|Write"` | Regular expression matching tool names that modify files |
| `type` | `"command"` | Indicates this hook executes a shell command |
| `command` | `"$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"` | Path to the hook script |

The `matcher` field ensures the hook only runs for file modification tools (Edit, MultiEdit, Write), not for read-only operations like Read or BashCommand. This prevents unnecessary executions on file reads.

**Sources:** [.claude/hooks/README.md:47-62](), [.claude/hooks/README.md:90-106](), [CLAUDE_INTEGRATION_GUIDE.md:377-393](), [CLAUDE_INTEGRATION_GUIDE.md:412-429]()

---

## Verification Steps

After completing the integration, verify the hooks are properly installed.

**Diagram: Verification Workflow**

```mermaid
flowchart TD
    Start["Start Verification"]
    
    CheckExec["Check hook executables:<br/>ls -la .claude/hooks/*.sh"]
    ExecOK{"Permissions<br/>-rwxr-xr-x?"}
    FixPerms["chmod +x .claude/hooks/*.sh"]
    
    CheckJSON["Validate settings.json:<br/>cat .claude/settings.json | jq ."]
    JSONOK{"Valid JSON?"}
    FixJSON["Fix JSON syntax errors"]
    
    CheckDeps["Check dependencies:<br/>ls .claude/hooks/node_modules/"]
    DepsOK{"node_modules/<br/>exists?"}
    InstallDeps["cd .claude/hooks && npm install"]
    
    TestSAP["Manual test:<br/>Ask Claude a question"]
    TestPTUT["Manual test:<br/>Claude edits a file"]
    
    Success["✅ Integration Complete"]
    
    Start --> CheckExec
    CheckExec --> ExecOK
    ExecOK -->|No| FixPerms
    ExecOK -->|Yes| CheckJSON
    FixPerms --> CheckJSON
    
    CheckJSON --> JSONOK
    JSONOK -->|No| FixJSON
    JSONOK -->|Yes| CheckDeps
    FixJSON --> CheckDeps
    
    CheckDeps --> DepsOK
    DepsOK -->|No| InstallDeps
    DepsOK -->|Yes| TestSAP
    InstallDeps --> TestSAP
    
    TestSAP --> TestPTUT
    TestPTUT --> Success
```

This diagram shows the complete verification process, including automated checks and manual tests.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:628-653]()

### Automated Checks

```bash
# 1. Verify hooks are executable
ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/*.sh
# Expected output: -rwxr-xr-x ... skill-activation-prompt.sh
# Expected output: -rwxr-xr-x ... post-tool-use-tracker.sh

# 2. Validate settings.json syntax
cat $CLAUDE_PROJECT_DIR/.claude/settings.json | jq .
# Should parse without errors

# 3. Check TypeScript hook dependencies
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/
# Should show installed packages if package.json exists

# 4. Verify all required files exist
ls $CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh
ls $CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.ts
ls $CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh
```

### Manual Tests

1. **Test skill-activation-prompt:**
   - Type a prompt in Claude Code related to your tech stack (e.g., "help me create a new API endpoint")
   - The hook should analyze your prompt and suggest relevant skills if they match

2. **Test post-tool-use-tracker:**
   - Ask Claude Code to edit a file in your project
   - The hook should execute after the edit completes
   - Check `.claude/tsc-cache/` directory for cached data (created automatically)

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:628-653]()

---

## What Happens After Integration

### skill-activation-prompt Behavior

When you submit a prompt, the hook:

1. Reads `.claude/skills/skill-rules.json` to load skill trigger patterns
2. Analyzes your prompt text for keyword matches via TypeScript implementation
3. Checks the current file path against `pathPatterns` in skill rules
4. Calculates relevance scores for matching skills
5. Injects skill suggestions into Claude's context
6. Displays suggestions to you in the UI

**Note:** This hook requires skills to be configured in `skill-rules.json`. Without skills, the hook runs but has nothing to suggest. See [Phase 2: First Skill](#7.2) for adding skills.

**Implementation:** Shell wrapper [.claude/hooks/skill-activation-prompt.sh:1-15]() invokes TypeScript analyzer [.claude/hooks/skill-activation-prompt.ts:1-200]().

### post-tool-use-tracker Behavior

When Claude Code edits files, the hook:

1. Detects the repository/service from the modified file path using `detect_repo()` function
2. Generates appropriate build commands via `get_build_command()` based on project structure
3. Generates TypeScript validation commands via `get_tsc_command()` (`npx tsc --noEmit`)
4. Writes this information to `.claude/tsc-cache/[session_id]/` directory
5. Creates cache files: `modified_files.txt`, `build_commands.txt`, `tsc_commands.txt`, `affected-repos.txt`, `commands.txt`

The cached data is used by optional validation hooks (see [Optional Hooks](#3.2)) but does not affect functionality if those hooks are not installed.

**Implementation:** Single shell script [.claude/hooks/post-tool-use-tracker.sh:1-300]() with functions `detect_repo()`, `get_build_command()`, and `get_tsc_command()`.

**Sources:** [.claude/hooks/README.md:22-31](), [.claude/hooks/README.md:72-79](), [CLAUDE_INTEGRATION_GUIDE.md:354-395](), [CLAUDE_INTEGRATION_GUIDE.md:397-431]()

---

## Cache Directory Structure

The `post-tool-use-tracker` hook creates a cache directory structure:

```
.claude/
└── tsc-cache/
    └── [session_id]/
        ├── modified_files.txt      # List of files Claude edited
        ├── build_commands.txt      # Generated by get_build_command()
        ├── tsc_commands.txt        # Generated by get_tsc_command()
        ├── affected-repos.txt      # Detected by detect_repo()
        └── commands.txt            # Combined command list
```

**Diagram: Cache File Generation Flow**

```mermaid
graph TB
    EditEvent["PostToolUse Event<br/>Edit|MultiEdit|Write"]
    Tracker["post-tool-use-tracker.sh"]
    
    subgraph "Functions"
        DetectRepo["detect_repo()<br/>Parses file path"]
        GetBuild["get_build_command()<br/>Generates build cmd"]
        GetTsc["get_tsc_command()<br/>Generates tsc cmd"]
    end
    
    subgraph "Cache Files in .claude/tsc-cache/[session_id]/"
        ModFiles["modified_files.txt"]
        AffRepos["affected-repos.txt"]
        BuildCmds["build_commands.txt"]
        TscCmds["tsc_commands.txt"]
        Combined["commands.txt"]
    end
    
    EditEvent --> Tracker
    Tracker --> DetectRepo
    Tracker --> GetBuild
    Tracker --> GetTsc
    
    DetectRepo --> AffRepos
    GetBuild --> BuildCmds
    GetTsc --> TscCmds
    Tracker --> ModFiles
    Tracker --> Combined
```

This cache enables coordination between hooks and agents without requiring inter-process communication. The session ID prevents cache collisions between parallel Claude Code sessions. Optional Stop hooks (see [Optional Hooks](#3.2)) read from this cache to perform validation.

**Sources:** [.claude/hooks/README.md:72-79](), [.claude/hooks/CONFIG.md:306-320](), [CLAUDE_INTEGRATION_GUIDE.md:397-431]()

---

## Troubleshooting

| Issue | Symptom | Solution | Check |
|-------|---------|----------|-------|
| Hook not executing | No skill suggestions appear | Verify `settings.json` syntax with `jq` | `jq . .claude/settings.json` |
| Permission denied | Error when hook tries to run | Run `chmod +x` on all `.sh` files | `ls -la .claude/hooks/*.sh` should show `-rwxr-xr-x` |
| TypeScript errors | `skill-activation-prompt.ts` crashes | Run `npm install` in `.claude/hooks/` | Check `node_modules/` exists |
| Cache not created | No `.claude/tsc-cache/` directory | Ensure `post-tool-use-tracker.sh` is executable | `chmod +x .claude/hooks/post-tool-use-tracker.sh` |
| Skills not suggested | Hook runs but suggests nothing | Add skills and `skill-rules.json` | See [Phase 2](#7.2) |
| `detect_repo()` fails | No repositories detected | Check file paths match expected patterns | View hook debug output |

**Sources:** [.claude/hooks/README.md:158-163](), [.claude/hooks/CONFIG.md:327-379](), [CLAUDE_INTEGRATION_GUIDE.md:654-680]()

---

## Next Steps

After completing Phase 1, you have:
- ✅ skill-activation-prompt hook installed and registered
- ✅ post-tool-use-tracker hook installed and registered
- ✅ Both hooks verified and working
- ✅ Cache directory structure created

**Next:** Proceed to [Phase 2: First Skill](#7.2) to add your first skill and enable automatic skill activation based on your prompts and file context.

**Sources:** [README.md:266-289](), [CLAUDE_INTEGRATION_GUIDE.md:1-17]()

---

# Page: Phase 2: First Skill

# Phase 2: First Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the 10-minute process of integrating your first skill into the project after completing Phase 1 hook setup. The process involves selecting one relevant skill, copying its files, and configuring `skill-rules.json` with `pathPatterns` that match your project structure.

**Prerequisites:** Phase 1 (Essential Hooks) must be completed. See [Phase 1: Essential Hooks](#7.1) for hook installation instructions.

**Related pages:** For tech stack compatibility and adaptation strategies, see [Tech Stack Adaptation](#7.5). For detailed `pathPattern` examples across different project types, see [Project Structure Customization](#7.6).

---

## Skill Selection Decision Tree

The first step is choosing one skill that matches your tech stack and development focus. Starting with a single skill prevents overwhelming the context and allows validation before adding more.

**Diagram: Skill Selection Process**

```mermaid
graph TD
    Start["Phase 2: Select First Skill"]
    
    TechCheck{"What tech stack<br/>do you use?"}
    
    Start --> TechCheck
    
    TechCheck -->|"Node.js + Express<br/>+ Prisma + TypeScript"| Backend["backend-dev-guidelines<br/>304 lines + 12 resources<br/>SKILL.md"]
    TechCheck -->|"React 18+<br/>+ MUI v7 + TypeScript"| Frontend["frontend-dev-guidelines<br/>398 lines + 11 resources<br/>SKILL.md"]
    TechCheck -->|"Creating new skills<br/>or customizing existing"| SkillDev["skill-developer<br/>426 lines + 7 resources<br/>SKILL.md"]
    TechCheck -->|"JWT cookie auth<br/>API testing needed"| RouteTester["route-tester<br/>389 lines<br/>SKILL.md"]
    TechCheck -->|"Sentry integration<br/>Error monitoring"| ErrorTrack["error-tracking<br/>~250 lines<br/>SKILL.md"]
    TechCheck -->|"Different stack"| Adapt["See Tech Stack Adaptation<br/>section 7.5"]
    
    Backend --> Copy["Copy to<br/>.claude/skills/"]
    Frontend --> Copy
    SkillDev --> Copy
    RouteTester --> Copy
    ErrorTrack --> Copy
    Adapt --> Copy
    
    Copy --> SkillRules["Configure<br/>skill-rules.json"]
    SkillRules --> PathPatterns["Customize<br/>pathPatterns"]
    PathPatterns --> Verify["Verification<br/>Phase 3"]
```

Sources: [README.md:42-52](), [CLAUDE_INTEGRATION_GUIDE.md:21-76](), [README.md:144-157]()

---

## Skill Catalog and Requirements

Each skill has specific tech stack requirements and customization needs:

| Skill Name | Tech Requirements | File Count | Customization Level | Best For |
|------------|------------------|------------|---------------------|----------|
| `backend-dev-guidelines` | Express, Prisma, Node.js, TypeScript, Sentry | 1 + 12 resources | ⚠️ Moderate (paths + tech check) | Backend API development |
| `frontend-dev-guidelines` | React 18+, MUI v7, TanStack Query/Router, TypeScript | 1 + 11 resources | ⚠️⚠️ Heavy (paths + framework check) | React frontend development |
| `skill-developer` | None | 1 + 7 resources | ✅ None | Creating/managing skills (meta) |
| `route-tester` | JWT cookie authentication | 1 file | ⚠️ Moderate (auth + paths) | API endpoint testing |
| `error-tracking` | Sentry | 1 file | ⚠️ Moderate (paths) | Error monitoring integration |

**Tech-agnostic skills** (`skill-developer`, `route-tester`, `error-tracking`) can be copied as-is. **Framework-specific skills** (`backend-dev-guidelines`, `frontend-dev-guidelines`) require tech stack validation before integration.

Sources: [README.md:144-157](), [CLAUDE_INTEGRATION_GUIDE.md:834-845]()

---

## File Operations: Copying Skill Files

Skills follow a modular directory structure with a main `SKILL.md` file and optional `resources/` subdirectory.

**Diagram: Skill Directory Structure**

```mermaid
graph TB
    subgraph TargetProject[".claude/skills/ in Target Project"]
        SkillDir["skill-name/"]
        SkillMD["SKILL.md<br/>&lt;500 lines<br/>High-level guide"]
        ResourcesDir["resources/"]
        Resource1["topic-1.md<br/>&lt;500 lines"]
        Resource2["topic-2.md<br/>&lt;500 lines"]
        Resource3["topic-N.md<br/>&lt;500 lines"]
        
        SkillDir --> SkillMD
        SkillDir --> ResourcesDir
        ResourcesDir --> Resource1
        ResourcesDir --> Resource2
        ResourcesDir --> Resource3
    end
    
    subgraph ShowcaseRepo["Showcase Repository"]
        Source[".claude/skills/backend-dev-guidelines/"]
        SourceSKILL["SKILL.md"]
        SourceRes["resources/"]
        
        Source --> SourceSKILL
        Source --> SourceRes
    end
    
    Source -.->|"Copy operation"| SkillDir
    
    SkillRulesJSON["skill-rules.json<br/>Activation configuration"]
    
    SkillDir -.->|"Referenced by"| SkillRulesJSON
```

### Copy Commands

```bash
# Copy entire skill directory
cp -r /path/to/showcase/.claude/skills/backend-dev-guidelines \
      $CLAUDE_PROJECT_DIR/.claude/skills/

# Verify copy succeeded
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/backend-dev-guidelines/
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/backend-dev-guidelines/resources/
```

The skill directory must be placed at `.claude/skills/[skill-name]/` relative to project root for the `skill-activation-prompt` hook to discover it.

Sources: [CLAUDE_INTEGRATION_GUIDE.md:105-109](), [README.md:96-107]()

---

## Configuration: skill-rules.json Structure

The `skill-rules.json` file maps skills to activation patterns. The `skill-activation-prompt.sh` hook reads this file to determine when to suggest skills.

**Diagram: skill-rules.json Activation Flow**

```mermaid
graph LR
    UserPrompt["User types prompt<br/>or edits file"]
    
    Hook["skill-activation-prompt.sh<br/>UserPromptSubmit hook"]
    
    SkillRulesFile["skill-rules.json"]
    
    PatternMatch{"Pattern match?"}
    
    SkillFile["SKILL.md"]
    
    Suggest["Inject skill suggestion<br/>into Claude context"]
    
    UserPrompt --> Hook
    Hook --> SkillRulesFile
    SkillRulesFile --> PatternMatch
    
    PatternMatch -->|"pathPatterns match"| SkillFile
    PatternMatch -->|"keywordPatterns match"| SkillFile
    PatternMatch -->|"No match"| Skip["No suggestion"]
    
    SkillFile --> Suggest
```

### skill-rules.json Schema

The file structure defines two trigger mechanisms per skill:

```json
{
  "skill-name": {
    "fileTriggers": {
      "pathPatterns": [
        "backend/**/*.ts",
        "src/api/**/*.ts"
      ]
    },
    "promptTriggers": {
      "keywordPatterns": [
        "controller",
        "service",
        "API",
        "endpoint"
      ],
      "contextPatterns": [
        "Express",
        "Prisma",
        "database"
      ]
    }
  }
}
```

**Field definitions:**
- `pathPatterns`: Glob patterns matched against edited file paths via `PostToolUse` event
- `keywordPatterns`: Terms matched against user prompts (case-insensitive)
- `contextPatterns`: Terms matched against file context when user edits files

Sources: [README.md:204-213](), [CLAUDE_INTEGRATION_GUIDE.md:111-170]()

---

## Creating or Updating skill-rules.json

Two scenarios exist: creating a new file or adding to an existing configuration.

**Diagram: skill-rules.json Integration Decision**

```mermaid
graph TD
    Start["Configure skill-rules.json"]
    
    Check{"Does file exist?<br/>$CLAUDE_PROJECT_DIR/<br/>.claude/skills/<br/>skill-rules.json"}
    
    Start --> Check
    
    Check -->|"No"| CreateNew["Copy template from showcase<br/>Remove unused skills<br/>Customize pathPatterns"]
    Check -->|"Yes"| ReadExisting["Read existing configuration<br/>jq . skill-rules.json"]
    
    ReadExisting --> Merge["Add new skill entry<br/>Preserve existing skills<br/>Avoid pattern conflicts"]
    
    CreateNew --> Validate["Validate JSON syntax<br/>jq . skill-rules.json"]
    Merge --> Validate
    
    Validate -->|"Valid"| Done["Ready for Phase 3"]
    Validate -->|"Invalid"| Fix["Fix JSON syntax errors"]
    Fix --> Validate
```

### Initial Creation Example

When creating `skill-rules.json` for the first time, copy from showcase and customize:

```bash
# Copy template
cp /path/to/showcase/.claude/skills/skill-rules.json \
   $CLAUDE_PROJECT_DIR/.claude/skills/

# Validate syntax
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq .
```

Remove skills not being integrated and update `pathPatterns` to match project structure.

### Adding to Existing File

When `skill-rules.json` already exists (e.g., from previous skill installations):

```bash
# Read current configuration
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json

# Add new skill entry manually or via JSON merge
jq '. + {"new-skill-name": {...}}' skill-rules.json > temp.json
mv temp.json skill-rules.json
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:111-127](), [CLAUDE_INTEGRATION_GUIDE.md:173-182]()

---

## Customizing pathPatterns for Project Structure

The `pathPatterns` array determines when the `post-tool-use-tracker.sh` hook triggers skill activation based on edited file paths. Patterns must match the target project's directory structure.

**Diagram: Project Structure to pathPatterns Mapping**

```mermaid
graph TB
    subgraph ProjectTypes["Project Structure Types"]
        Monorepo["Monorepo<br/>packages/workspaces"]
        NxMono["Nx Monorepo<br/>apps/ + libs/"]
        MultiService["Multi-Service<br/>Separate service dirs"]
        SingleApp["Single Application<br/>src/ directory"]
    end
    
    subgraph PathPatterns["pathPatterns Configuration"]
        MonoPattern["packages/api/src/**/*.ts<br/>packages/server/src/**/*.ts<br/>apps/backend/**/*.ts"]
        NxPattern["apps/api/src/**/*.ts<br/>libs/*/src/**/*.ts"]
        MultiPattern["api-service/**/*.ts<br/>auth-service/**/*.ts<br/>payment-service/**/*.ts"]
        SinglePattern["src/**/*.ts<br/>backend/**/*.ts"]
    end
    
    subgraph Generic["Safe Generic Patterns"]
        GenericPattern["**/*.ts<br/>src/**/*.ts<br/>backend/**/*.ts"]
        GenericNote["Use when structure unknown<br/>May activate too broadly"]
    end
    
    Monorepo --> MonoPattern
    NxMono --> NxPattern
    MultiService --> MultiPattern
    SingleApp --> SinglePattern
    
    MonoPattern -.-> SkillRulesJSON["skill-rules.json<br/>fileTriggers.pathPatterns"]
    NxPattern -.-> SkillRulesJSON
    MultiPattern -.-> SkillRulesJSON
    SinglePattern -.-> SkillRulesJSON
    GenericPattern -.-> SkillRulesJSON
```

### pathPatterns Examples by Project Type

**Monorepo with workspaces:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/api/src/**/*.ts",
        "packages/server/src/**/*.ts",
        "apps/backend/**/*.ts"
      ]
    }
  }
}
```

**Nx monorepo structure:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "apps/api/src/**/*.ts",
        "libs/*/src/**/*.ts"
      ]
    }
  }
}
```

**Multi-service architecture:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "api-service/**/*.ts",
        "auth-service/**/*.ts",
        "payment-service/**/*.ts"
      ]
    }
  }
}
```

**Single application:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.ts",
        "backend/**/*.ts"
      ]
    }
  }
}
```

**Generic fallback (when structure unknown):**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "**/*.ts",
        "src/**/*.ts",
        "backend/**/*.ts"
      ]
    }
  }
}
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:128-170](), [CLAUDE_INTEGRATION_GUIDE.md:551-595]()

---

## Complete Integration Example

End-to-end example integrating `backend-dev-guidelines` into a single-app project.

**Diagram: Complete Phase 2 Workflow**

```mermaid
sequenceDiagram
    participant User
    participant FS as "File System"
    participant SkillRules as "skill-rules.json"
    
    Note over User,SkillRules: Step 1: Copy Skill
    User->>FS: cp -r showcase/.claude/skills/backend-dev-guidelines<br/>$CLAUDE_PROJECT_DIR/.claude/skills/
    FS-->>User: Directory copied
    
    Note over User,SkillRules: Step 2: Verify Copy
    User->>FS: ls -la .claude/skills/backend-dev-guidelines/
    FS-->>User: SKILL.md<br/>resources/ (12 files)
    
    Note over User,SkillRules: Step 3: Check skill-rules.json
    User->>FS: ls .claude/skills/skill-rules.json
    FS-->>User: File does not exist
    
    Note over User,SkillRules: Step 4: Create Configuration
    User->>FS: cp showcase/.claude/skills/skill-rules.json<br/>.claude/skills/
    FS-->>User: Template copied
    
    Note over User,SkillRules: Step 5: Customize pathPatterns
    User->>SkillRules: Edit skill-rules.json<br/>Set pathPatterns: ["src/api/**/*.ts"]
    SkillRules-->>User: Updated
    
    Note over User,SkillRules: Step 6: Validate
    User->>SkillRules: jq . skill-rules.json
    SkillRules-->>User: Valid JSON
    
    Note over User,SkillRules: Step 7: Ready for Phase 3
    User->>User: Proceed to verification
```

### Command Sequence

```bash
# 1. Copy skill directory
cp -r /path/to/showcase/.claude/skills/backend-dev-guidelines \
      $CLAUDE_PROJECT_DIR/.claude/skills/

# 2. Verify copy
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/backend-dev-guidelines/
# Expected output: SKILL.md, resources/

ls -la $CLAUDE_PROJECT_DIR/.claude/skills/backend-dev-guidelines/resources/
# Expected output: 12 .md files

# 3. Check for existing skill-rules.json
ls $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json
# If not exists, proceed to step 4

# 4. Copy template configuration
cp /path/to/showcase/.claude/skills/skill-rules.json \
   $CLAUDE_PROJECT_DIR/.claude/skills/

# 5. Edit skill-rules.json
# Update pathPatterns for your project structure
# For single app with src/api/ directory:
# "pathPatterns": ["src/api/**/*.ts"]

# 6. Validate JSON syntax
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq .
# Should parse without errors

# 7. Ready for Phase 3 verification
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:686-716](), [README.md:264-289]()

---

## Key Decision Points

Critical questions that determine configuration:

| Decision Point | Question | Impact on Configuration |
|---------------|----------|------------------------|
| Tech Stack Match | Does skill match your frameworks? | If no, see [Tech Stack Adaptation](#7.5) |
| Project Structure | Monorepo or single app? | Determines `pathPatterns` format |
| Backend Location | Where is backend code? | Sets specific paths in `pathPatterns` |
| Frontend Location | Where is frontend code? | Sets specific paths in `pathPatterns` |
| Multi-Service | Multiple independent services? | Requires multiple `pathPatterns` entries |
| Existing Config | Does `skill-rules.json` exist? | Merge vs. create new |

**Critical:** Always ask about project structure before assuming paths. What works for showcase repository will not work for target project.

Sources: [CLAUDE_INTEGRATION_GUIDE.md:96-103](), [CLAUDE_INTEGRATION_GUIDE.md:551-563]()

---

## Common Mistakes to Avoid

| Mistake | Why It Fails | Correct Approach |
|---------|--------------|------------------|
| Copy `skill-rules.json` as-is | Paths reference showcase structure (e.g., `backend/`, `frontend/`) | Customize `pathPatterns` for target project |
| Use example service names | Target project doesn't have `blog-api`, `auth-service` | Replace with actual project paths |
| Add multiple skills at once | Difficult to debug if activation fails | Start with one skill, verify, then add more |
| Skip JSON validation | Syntax errors prevent skill activation | Always run `jq . skill-rules.json` |
| Assume monorepo structure | Most projects are single-app | Ask about structure first |
| Generic `**/*.ts` pattern | May activate skill too broadly | Use specific paths when possible |

Sources: [CLAUDE_INTEGRATION_GUIDE.md:656-681](), [CLAUDE_INTEGRATION_GUIDE.md:129-170]()

---

## Post-Integration Checklist

Before proceeding to Phase 3, verify:

```bash
# 1. Skill directory exists with all files
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/backend-dev-guidelines/
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/backend-dev-guidelines/resources/

# 2. skill-rules.json exists and is valid JSON
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq .

# 3. pathPatterns match your project structure
# Review the patterns in skill-rules.json
# Confirm they match where your code actually lives

# 4. No other skills are enabled (for first integration)
# skill-rules.json should contain only the one skill you integrated
```

**Expected state after Phase 2:**
- ✅ One skill directory in `.claude/skills/[skill-name]/`
- ✅ Valid `skill-rules.json` with customized `pathPatterns`
- ✅ Hooks installed from Phase 1 still present
- ✅ Ready to test activation in Phase 3

**Next steps:** Proceed to [Phase 3: Verification](#7.3) to test file-based and prompt-based skill activation.

Sources: [CLAUDE_INTEGRATION_GUIDE.md:628-649](), [README.md:280-283]()

---

# Page: Phase 3: Verification

# Phase 3: Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)

</details>



## Purpose and Scope

Phase 3 validates that the essential hooks (Phase 1) and first skill (Phase 2) are correctly integrated and functional. This phase takes approximately 5 minutes and involves checking file permissions, validating JSON syntax, and performing manual activation tests.

For integration instructions, see [Phase 1: Essential Hooks](#7.1) and [Phase 2: First Skill](#7.2). For adding optional components after verification succeeds, see [Phase 4: Optional Components](#7.4).

## Verification Workflow

The verification process validates three categories: file system state, configuration syntax, and runtime behavior.

### Overview Diagram

```mermaid
flowchart TD
    Start["Phase 3: Verification"]
    
    Start --> Cat1["Category 1:<br/>File System State"]
    Start --> Cat2["Category 2:<br/>Configuration Syntax"]
    Start --> Cat3["Category 3:<br/>Runtime Behavior"]
    
    Cat1 --> Check1["Check hook executability"]
    Cat1 --> Check2["Check directory structure"]
    Cat1 --> Check3["Check dependencies installed"]
    
    Cat2 --> Check4["Validate settings.json"]
    Cat2 --> Check5["Validate skill-rules.json"]
    
    Cat3 --> Check6["Test skill activation by file"]
    Cat3 --> Check7["Test skill activation by prompt"]
    
    Check1 --> V1{".sh files<br/>executable?"}
    Check2 --> V2{"Directories<br/>exist?"}
    Check3 --> V3{"node_modules/<br/>present?"}
    Check4 --> V4{"settings.json<br/>valid JSON?"}
    Check5 --> V5{"skill-rules.json<br/>valid JSON?"}
    Check6 --> V6{"Skill activates<br/>in context?"}
    Check7 --> V7{"Skill suggested<br/>by hook?"}
    
    V1 -->|No| Fix1["chmod +x *.sh"]
    V2 -->|No| Fix2["Re-run Phase 1/2"]
    V3 -->|No| Fix3["cd .claude/hooks && npm install"]
    V4 -->|No| Fix4["Fix JSON syntax errors"]
    V5 -->|No| Fix5["Fix JSON syntax errors"]
    V6 -->|No| Fix6["Check pathPatterns"]
    V7 -->|No| Fix7["Check promptKeywords"]
    
    V1 -->|Yes| Pass
    V2 -->|Yes| Pass
    V3 -->|Yes| Pass
    V4 -->|Yes| Pass
    V5 -->|Yes| Pass
    V6 -->|Yes| Pass
    V7 -->|Yes| Pass
    
    Fix1 --> Retry1["Re-test"]
    Fix2 --> Retry1
    Fix3 --> Retry1
    Fix4 --> Retry1
    Fix5 --> Retry1
    Fix6 --> Retry1
    Fix7 --> Retry1
    
    Pass["All checks passed"]
    Pass --> Done["✅ Ready for Phase 4"]
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:627-653]()

## File System State Checks

These commands verify correct file installation and permissions.

### Verification Commands

```bash
# 1. Check hook files are executable
ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/*.sh

# Expected output: -rwxr-xr-x (execute bit set)
# If missing: chmod +x $CLAUDE_PROJECT_DIR/.claude/hooks/*.sh

# 2. Check skill directory structure
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/

# Expected: skill directories and skill-rules.json

# 3. Check TypeScript hook dependencies
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/

# Expected: packages listed if package.json exists
# If missing: cd $CLAUDE_PROJECT_DIR/.claude/hooks && npm install
```

### File System State Diagram

```mermaid
graph TB
    Root["$CLAUDE_PROJECT_DIR/.claude/"]
    
    Root --> Hooks["hooks/"]
    Root --> Skills["skills/"]
    Root --> Settings["settings.json"]
    
    Hooks --> H1["skill-activation-prompt.sh<br/>-rwxr-xr-x"]
    Hooks --> H2["skill-activation-prompt.ts<br/>-rw-r--r--"]
    Hooks --> H3["post-tool-use-tracker.sh<br/>-rwxr-xr-x"]
    Hooks --> H4["package.json<br/>-rw-r--r--"]
    Hooks --> H5["node_modules/<br/>typescript, glob, etc"]
    
    Skills --> SR["skill-rules.json<br/>-rw-r--r--"]
    Skills --> S1["backend-dev-guidelines/<br/>or first skill"]
    
    S1 --> SM["SKILL.md"]
    S1 --> Res["resources/"]
    
    Settings --> Config["UserPromptSubmit hook<br/>PostToolUse hook"]
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:632-648]()

### File Permission Check Table

| File | Required Permission | Check Command | Fix Command |
|------|-------------------|---------------|-------------|
| `skill-activation-prompt.sh` | `-rwxr-xr-x` | `ls -la .claude/hooks/skill-activation-prompt.sh` | `chmod +x .claude/hooks/skill-activation-prompt.sh` |
| `post-tool-use-tracker.sh` | `-rwxr-xr-x` | `ls -la .claude/hooks/post-tool-use-tracker.sh` | `chmod +x .claude/hooks/post-tool-use-tracker.sh` |
| `skill-activation-prompt.ts` | `-rw-r--r--` | `ls -la .claude/hooks/skill-activation-prompt.ts` | Not required |
| `node_modules/` | Directory exists | `ls .claude/hooks/node_modules/` | `cd .claude/hooks && npm install` |

Sources: [CLAUDE_INTEGRATION_GUIDE.md:632-648]()

## JSON Syntax Validation

Both configuration files must be valid JSON or hooks will fail silently.

### Validation Commands

```bash
# Validate settings.json
cat $CLAUDE_PROJECT_DIR/.claude/settings.json | jq .

# Expected: Formatted JSON output
# If error: Fix syntax (missing commas, quotes, brackets)

# Validate skill-rules.json
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq .

# Expected: Formatted JSON output
# If error: Fix syntax errors in skill definitions
```

### Common JSON Syntax Errors

| Error Pattern | Symptom | Fix |
|--------------|---------|-----|
| Trailing comma | `jq` parse error at line N | Remove comma after last array/object element |
| Missing quote | `jq` parse error "expected string" | Add closing quote around string values |
| Unescaped path | `jq` parse error with backslash | Use forward slashes in paths or escape backslashes |
| Missing bracket | `jq` parse error "unexpected end" | Add closing `]` or `}` |
| Duplicate key | Silent failure, last value wins | Remove duplicate skill name in `skill-rules.json` |

Sources: [CLAUDE_INTEGRATION_GUIDE.md:637-640](), [CLAUDE_INTEGRATION_GUIDE.md:646-647]()

### JSON Structure Validation Diagram

```mermaid
graph LR
    subgraph "settings.json Structure"
        SettingsRoot["{ }"]
        SettingsRoot --> HooksKey["hooks: { }"]
        HooksKey --> UPS["UserPromptSubmit: [ ]"]
        HooksKey --> PTU["PostToolUse: [ ]"]
        
        UPS --> UPSHook["{ hooks: [ ]<br/>type: 'command'<br/>command: '...' }"]
        PTU --> PTUMatcher["{ matcher: 'Edit|MultiEdit|Write'<br/>hooks: [ ] }"]
        PTUMatcher --> PTUHook["{ type: 'command'<br/>command: '...' }"]
    end
    
    subgraph "skill-rules.json Structure"
        SkillRoot["{ }"]
        SkillRoot --> SkillName["'skill-name': { }"]
        SkillName --> FT["fileTriggers: { }"]
        SkillName --> PT["promptKeywords: [ ]"]
        
        FT --> PP["pathPatterns: [ ]"]
        PP --> Pattern1["'src/**/*.ts'"]
        PP --> Pattern2["'backend/**/*.ts'"]
        
        PT --> KW1["'controller'"]
        PT --> KW2["'service'"]
    end
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:377-428]()

## Manual Activation Testing

Manual tests verify the auto-activation pipeline functions correctly.

### Test 1: File Context Activation

This test verifies `skill-activation-prompt` detects file context and suggests the skill.

```bash
# 1. Open a file matching pathPatterns in skill-rules.json
# Example: If pathPatterns includes "src/**/*.ts"
# Open: $CLAUDE_PROJECT_DIR/src/api/userController.ts

# 2. Edit the file (any change)

# 3. Expected behavior:
# - Claude detects file matches pathPattern
# - skill-activation-prompt.sh executes on next prompt
# - Skill suggestion appears in Claude's response
```

**Test sequence diagram:**

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant Hook as "skill-activation-prompt.sh"
    participant SkillRules as "skill-rules.json"
    
    User->>ClaudeCode: "Edit src/api/userController.ts"
    ClaudeCode->>ClaudeCode: "Tool: Edit completes"
    
    User->>ClaudeCode: "Any prompt"
    ClaudeCode->>Hook: "UserPromptSubmit event"
    
    Hook->>Hook: "Get current file path:<br/>src/api/userController.ts"
    Hook->>SkillRules: "Load pathPatterns"
    SkillRules-->>Hook: "['src/**/*.ts', 'backend/**/*.ts']"
    
    Hook->>Hook: "Match 'src/api/userController.ts'<br/>against 'src/**/*.ts'<br/>✅ Match found"
    
    Hook->>ClaudeCode: "Inject: 'Relevant skill:<br/>backend-dev-guidelines'"
    ClaudeCode->>User: "💡 backend-dev-guidelines activated"
    
    Note over User,ClaudeCode: "✅ Test passed"
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:649-653]()

### Test 2: Prompt Keyword Activation

This test verifies `skill-activation-prompt` detects keyword matches in user prompts.

```bash
# 1. Ask a question containing promptKeywords from skill-rules.json
# Example: If promptKeywords includes ["controller", "service"]
# Prompt: "Help me create a new controller for users"

# 2. Expected behavior:
# - skill-activation-prompt.sh analyzes prompt text
# - Finds keyword "controller"
# - Suggests backend-dev-guidelines skill
```

**Keyword matching logic:**

```mermaid
flowchart TD
    Prompt["User prompt:<br/>'Help me create a new controller'"]
    
    Prompt --> Hook["skill-activation-prompt.sh"]
    Hook --> Parse["Parse prompt text<br/>Extract words"]
    
    Parse --> Load["Load skill-rules.json"]
    Load --> Loop["For each skill"]
    
    Loop --> Keywords["Get promptKeywords array"]
    Keywords --> Match{{"Match any keyword<br/>in prompt?"}}
    
    Match -->|Yes| Score["Increase relevance score"]
    Match -->|No| Next["Try next skill"]
    
    Score --> FileCheck{{"Also check<br/>file context?"}}
    FileCheck -->|Yes| Higher["Higher score:<br/>Both match"]
    FileCheck -->|No| Lower["Lower score:<br/>Prompt only"]
    
    Higher --> Suggest["Suggest skill to Claude"]
    Lower --> Suggest
    Next --> Loop
    
    Suggest --> Display["Claude displays:<br/>'💡 backend-dev-guidelines<br/>activated'"]
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:649-653]()

### Activation Test Matrix

| Test Type | File Context | Prompt Keywords | Expected Result | Verification Method |
|-----------|-------------|-----------------|-----------------|---------------------|
| File only | ✅ Matches `pathPatterns` | ❌ No keywords | Skill suggested with lower priority | Edit file, ask generic question |
| Keyword only | ❌ Wrong path | ✅ Contains keyword | Skill suggested with lower priority | Edit unrelated file, ask specific question |
| Both match | ✅ Matches `pathPatterns` | ✅ Contains keyword | Skill suggested with high priority | Edit target file, ask relevant question |
| Neither | ❌ Wrong path | ❌ No keywords | No skill suggestion | Edit unrelated file, ask unrelated question |

Sources: [CLAUDE_INTEGRATION_GUIDE.md:649-653]()

## Troubleshooting Common Failures

### Hook Not Executing

**Symptom:** No skill suggestion appears, no errors visible.

**Diagnosis:**
```bash
# Check if hook is registered in settings.json
cat $CLAUDE_PROJECT_DIR/.claude/settings.json | jq '.hooks.UserPromptSubmit'

# Check if hook file exists and is executable
ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh

# Manually execute hook to see errors
cd $CLAUDE_PROJECT_DIR
./.claude/hooks/skill-activation-prompt.sh
```

**Common causes:**
1. Hook not added to `settings.json`
2. Hook file not executable (`chmod +x` not run)
3. TypeScript dependencies not installed (`npm install` not run)
4. Wrong path in `settings.json` (doesn't start with `$CLAUDE_PROJECT_DIR`)

**Fix priority:**
1. Check `settings.json` has `UserPromptSubmit` entry
2. Run `chmod +x .claude/hooks/*.sh`
3. Run `cd .claude/hooks && npm install`
4. Restart Claude Code to reload `settings.json`

Sources: [CLAUDE_INTEGRATION_GUIDE.md:656-680]()

### Skill Not Activating

**Symptom:** Hook executes but skill not suggested.

**Diagnosis:**
```bash
# Check skill-rules.json contains the skill
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq 'keys'

# Check pathPatterns for the skill
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | \
  jq '."backend-dev-guidelines".fileTriggers.pathPatterns'

# Check current file path
pwd
# Compare against pathPatterns - does it match?
```

**Common causes:**
1. `pathPatterns` don't match user's project structure
2. Skill name in `skill-rules.json` doesn't match skill directory name
3. No `promptKeywords` defined for keyword-based activation
4. `skill-rules.json` has syntax error (silently fails)

**Fix procedure:**
```bash
# 1. Validate JSON
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq .

# 2. Check file path vs pathPatterns
# If user's code is in packages/api/src/
# But pathPatterns say "src/**/*.ts"
# Update to: "packages/api/src/**/*.ts"

# 3. Restart Claude Code to reload skill-rules.json
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:127-182]()

### Dependencies Missing

**Symptom:** Hook exists, is executable, but silently fails.

**Diagnosis:**
```bash
# Check if package.json exists
ls $CLAUDE_PROJECT_DIR/.claude/hooks/package.json

# Check if node_modules installed
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/

# Check specific dependencies
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/typescript
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/glob
```

**Fix:**
```bash
cd $CLAUDE_PROJECT_DIR/.claude/hooks
npm install

# Verify installation
ls node_modules/
# Should show: typescript, glob, and other dependencies
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:369-375](), [CLAUDE_INTEGRATION_GUIDE.md:642-643]()

### Troubleshooting Decision Tree

```mermaid
flowchart TD
    Problem["Skill not activating"]
    
    Problem --> Q1{{"Hook registered<br/>in settings.json?"}}
    Q1 -->|No| F1["Add UserPromptSubmit hook<br/>to settings.json"]
    Q1 -->|Yes| Q2{{"Hook file<br/>executable?"}}
    
    Q2 -->|No| F2["chmod +x .claude/hooks/*.sh"]
    Q2 -->|Yes| Q3{{"node_modules/<br/>exists?"}}
    
    Q3 -->|No| F3["cd .claude/hooks<br/>npm install"]
    Q3 -->|Yes| Q4{{"skill-rules.json<br/>valid JSON?"}}
    
    Q4 -->|No| F4["Fix JSON syntax:<br/>jq . shows error"]
    Q4 -->|Yes| Q5{{"File path matches<br/>pathPatterns?"}}
    
    Q5 -->|No| F5["Update pathPatterns<br/>in skill-rules.json"]
    Q5 -->|Yes| Q6{{"Prompt contains<br/>promptKeywords?"}}
    
    Q6 -->|No| F6["Add keywords to<br/>skill-rules.json"]
    Q6 -->|Yes| Q7{{"Skill directory<br/>exists?"}}
    
    Q7 -->|No| F7["Re-run Phase 2:<br/>Copy skill directory"]
    Q7 -->|Yes| Advanced["Advanced debugging:<br/>Check hook logs"]
    
    F1 --> Restart["Restart Claude Code"]
    F2 --> Restart
    F3 --> Restart
    F4 --> Restart
    F5 --> Restart
    F6 --> Restart
    F7 --> Restart
    
    Restart --> Retest["Re-run manual tests"]
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:656-680]()

## Success Criteria

The integration is verified when all criteria pass.

### Verification Checklist

```bash
# ✅ File System State
[ ] .claude/hooks/skill-activation-prompt.sh exists and is executable
[ ] .claude/hooks/skill-activation-prompt.ts exists
[ ] .claude/hooks/post-tool-use-tracker.sh exists and is executable
[ ] .claude/hooks/node_modules/ exists with dependencies
[ ] .claude/skills/[skill-name]/ directory exists
[ ] .claude/skills/[skill-name]/SKILL.md exists
[ ] .claude/skills/skill-rules.json exists

# ✅ Configuration Syntax
[ ] settings.json validates: cat .claude/settings.json | jq .
[ ] skill-rules.json validates: cat .claude/skills/skill-rules.json | jq .
[ ] UserPromptSubmit hook registered in settings.json
[ ] PostToolUse hook registered in settings.json

# ✅ Runtime Behavior
[ ] Editing file in target path triggers skill suggestion
[ ] Asking question with keywords triggers skill suggestion
[ ] Skill appears in Claude's context when activated
[ ] No error messages in Claude Code console
```

### Success Output Examples

**Successful file validation:**
```bash
$ ls -la .claude/hooks/*.sh
-rwxr-xr-x  1 user  staff  1234 Jan 15 10:00 skill-activation-prompt.sh
-rwxr-xr-x  1 user  staff  5678 Jan 15 10:00 post-tool-use-tracker.sh
```

**Successful JSON validation:**
```bash
$ cat .claude/settings.json | jq .
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [...]
  }
}
```

**Successful skill activation:**
```
User: "Help me create a new controller"
Claude: "💡 The backend-dev-guidelines skill is relevant to this task.
I can help you create a controller following the layered architecture pattern..."
```

Sources: [CLAUDE_INTEGRATION_GUIDE.md:627-653]()

## Next Steps

After all verification checks pass, proceed to [Phase 4: Optional Components](#7.4) to add agents, commands, or Stop hooks based on project needs.

If verification fails, consult [Customization Reference](#7.6) for detailed configuration options and [Tech Stack Adaptation](#7.5) if the skill's tech stack doesn't match the project.

Sources: [CLAUDE_INTEGRATION_GUIDE.md:1-883]()

---

# Page: Phase 4: Optional Components

# Phase 4: Optional Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the optional enhancement components that can be added after completing the essential integration phases ([Phase 1](#7.1), [Phase 2](#7.2), and [Phase 3](#7.3)). These components provide additional automation and tooling but are not required for core functionality.

Optional components include:
- **Agents** - Specialized task executors for complex operations
- **Commands** - Slash commands for workflow helpers
- **Stop Hooks** - Advanced validation hooks that require heavy customization

Unlike essential hooks and skills, these components have varying integration complexity and customization requirements. For detailed customization strategies across all components, see [Customization Reference](#7.6).

---

## Component Categories and Integration Complexity

The optional components differ significantly in their integration requirements and risk profiles:

### Integration Complexity Matrix

| Component Type | Files Required | Customization Level | Risk of Breaking | Integration Time |
|---------------|----------------|---------------------|------------------|------------------|
| **Agents** | 1 file per agent | Minimal (path checks) | Low | 2-5 minutes |
| **Commands** | 1 file per command | Moderate (paths) | Low | 5-10 minutes |
| **Stop Hooks** | 1-2 shell scripts | Heavy (service names) | **High - Blocks Stop** | 20-30 minutes |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:483-525](), [CLAUDE_INTEGRATION_GUIDE.md:435-480]()

---

## Adding Agents

### Overview

Agents are standalone AI-powered task executors stored in `.claude/agents/`. They require no hook configuration and work immediately after copying, making them the easiest optional component to integrate.

### Available Agents

The repository provides 10 production-tested agents:

| Agent File | Purpose | Tech Requirements |
|-----------|---------|-------------------|
| `code-architecture-reviewer.md` | Review code for architectural patterns | None |
| `refactor-planner.md` | Create refactoring strategies | None |
| `plan-reviewer.md` | Review development plans | None |
| `documentation-architect.md` | Generate comprehensive docs | None |
| `auto-error-resolver.md` | Auto-fix TypeScript errors | TypeScript |
| `frontend-error-fixer.md` | Debug frontend errors with screenshots | React/Frontend |
| `auth-route-tester.md` | Test authenticated endpoints | JWT cookie auth |
| `auth-route-debugger.md` | Debug authentication issues | JWT cookie auth |
| `web-research-specialist.md` | Research technical issues | None |
| `code-refactor-master.md` | Execute refactoring plans | None |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:483-525](), [README.md:173-189]()

### Integration Process

#### Agent Invocation Flow

```mermaid
graph TB
    User["User Initiates Task"]
    Claude["Claude Code"]
    AgentFile[".claude/agents/agent-name.md"]
    Cache[".claude/tsc-cache/"]
    Project["Project Files"]
    
    User -->|"Run Task tool"| Claude
    Claude -->|"subagent_type: agent-name"| AgentFile
    AgentFile -->|"Read instructions"| Claude
    
    Claude -->|"May read from"| Cache
    Claude -->|"Analyze/modify"| Project
    Claude -->|"Report results"| User
    
    subgraph "Agent Execution Context"
        AgentFile
        Cache
        Project
    end
```

**Diagram: Agent execution workflow showing standalone operation without hook dependencies**

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:483-494]()

#### Step 1: Copy Agent File

```bash
# Copy the agent file to your project
cp showcase/.claude/agents/[agent-name].md \
   $CLAUDE_PROJECT_DIR/.claude/agents/
```

No additional configuration is required. Agents are immediately available after copying.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:489-493]()

#### Step 2: Check for Hardcoded Paths

Before using an agent, verify it doesn't contain hardcoded paths from the original project:

```bash
# Check for absolute paths
grep -n "~/git/" .claude/agents/[agent-name].md
grep -n "/root/git/" .claude/agents/[agent-name].md

# Check for old project references
grep -n "old-project" .claude/agents/[agent-name].md
```

Common patterns to replace:

| Old Pattern | Replacement | Context |
|------------|-------------|---------|
| `~/git/old-project/` | `$CLAUDE_PROJECT_DIR` or `.` | Root directory references |
| `/root/git/project/` | `$CLAUDE_PROJECT_DIR` or `.` | Absolute path references |
| Hardcoded screenshot paths | User-specified location | Frontend error fixer |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:497-522]()

#### Step 3: Agent-Specific Considerations

**auth-route-tester and auth-route-debugger:**

These agents require JWT cookie-based authentication in the target project:

```markdown
# Before integrating, verify:
- Do you use JWT cookies for authentication?
- Are cookies named consistently with the agent expectations?
- Do you have test routes to validate against?
```

If authentication differs, either adapt the agent or skip it.

**frontend-error-fixer:**

This agent may reference screenshot storage paths:

```markdown
# Ask user:
- Where should error screenshots be saved?
- Update screenshot references in the agent file
```

**auto-error-resolver:**

This agent reads from `.claude/tsc-cache/` created by `post-tool-use-tracker.sh` hook:

```bash
# Requires these cache files:
.claude/tsc-cache/session_id/
├── last-errors.txt
├── affected-repos.txt
└── tsc-commands.txt
```

The agent will not function without the essential hook infrastructure from [Phase 1](#7.1).

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:513-522](), [.claude/agents/README.md]()

### Agent-to-Code Mapping

```mermaid
graph LR
    subgraph "Agent Files"
        AER["auto-error-resolver.md"]
        FEF["frontend-error-fixer.md"]
        ART["auth-route-tester.md"]
        CAR["code-architecture-reviewer.md"]
    end
    
    subgraph "Cache Dependencies"
        TSCCache[".claude/tsc-cache/session_id/"]
        LastErrors["last-errors.txt"]
        AffectedRepos["affected-repos.txt"]
        TSCCommands["tsc-commands.txt"]
    end
    
    subgraph "Code Targets"
        TSFiles["*.ts files"]
        TSXFiles["*.tsx files"]
        Routes["Route definitions"]
        Components["React components"]
    end
    
    AER -->|"Reads"| TSCCache
    TSCCache --> LastErrors
    TSCCache --> AffectedRepos
    TSCCache --> TSCCommands
    
    AER -->|"Fixes"| TSFiles
    FEF -->|"Analyzes"| Components
    FEF -->|"Fixes"| TSXFiles
    ART -->|"Tests"| Routes
    CAR -->|"Reviews"| TSFiles
    CAR -->|"Reviews"| TSXFiles
```

**Diagram: Agent file dependencies and code entity relationships**

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:513-522](), [.claude/hooks/post-tool-use-tracker.sh]()

---

## Adding Slash Commands

### Overview

Slash commands provide workflow helpers for common development tasks. They are stored in `.claude/commands/` and require moderate path customization.

### Available Commands

| Command File | Purpose | Customization Required |
|-------------|---------|----------------------|
| `dev-docs.md` | Create structured dev documentation | Dev docs path |
| `dev-docs-update.md` | Update docs before context reset | Dev docs path |
| `route-research-for-testing.md` | Research route patterns for testing | Service paths |

**Sources:** [README.md:192-198](), [CLAUDE_INTEGRATION_GUIDE.md:527-548]()

### Integration Process

#### Step 1: Copy Command File

```bash
# Copy command to your project
cp showcase/.claude/commands/[command-name].md \
   $CLAUDE_PROJECT_DIR/.claude/commands/
```

#### Step 2: Customize Paths

**dev-docs and dev-docs-update commands:**

These commands reference a dev documentation directory. Update path references:

```bash
# Find references to dev docs directory
grep -n "dev/active/" .claude/commands/dev-docs.md
grep -n "dev/active/" .claude/commands/dev-docs-update.md
```

Ask the user where they want dev documentation stored:

```markdown
# Example paths:
- docs/development/
- dev/
- .claude/dev-docs/
- project-docs/
```

Update all references in the command files to match the user's chosen location.

**route-research-for-testing command:**

This command may reference specific API service structures:

```bash
# Check for service path references
grep -n "services/" .claude/commands/route-research-for-testing.md
grep -n "api/" .claude/commands/route-research-for-testing.md
```

Update paths to match the user's API structure.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:536-548]()

### Command File Structure

```mermaid
graph TB
    User["User types /dev-docs"]
    Claude["Claude Code"]
    CmdFile[".claude/commands/dev-docs.md"]
    Template["Command Template"]
    DevDocs["dev/active/project-name/"]
    
    User -->|"Slash command"| Claude
    Claude -->|"Loads"| CmdFile
    CmdFile -->|"Contains"| Template
    Claude -->|"Executes template"| Template
    Template -->|"Creates files in"| DevDocs
    
    DevDocs --> Plan["task-plan.md"]
    DevDocs --> Context["task-context.md"]
    DevDocs --> Tasks["task-tasks.md"]
    
    subgraph "Dev Docs Pattern"
        Plan
        Context
        Tasks
    end
```

**Diagram: Slash command execution flow and file structure creation**

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:527-548](), [README.md:228-235]()

---

## Adding Stop Hooks (Advanced)

### ⚠️ Critical Warning

Stop hooks are the **highest-risk optional component**:

1. **They can block the Stop event** if they fail or take too long to execute
2. **They require heavy customization** for specific project structures
3. **They are designed for monorepos** and may not apply to single-service projects
4. **Failed Stop hooks prevent Claude from stopping**, requiring manual intervention

**Only integrate Stop hooks if:**
- You have a multi-service monorepo with TypeScript
- You understand shell scripting and can debug failures
- You can test thoroughly before adding to `settings.json`
- You accept the risk of blocking Stop events

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:435-480](), [CLAUDE_INTEGRATION_GUIDE.md:656-680]()

### Available Stop Hooks

| Hook File | Purpose | Requires |
|----------|---------|----------|
| `tsc-check.sh` | Validate TypeScript across services | Service name list, tsconfig locations |
| `trigger-build-resolver.sh` | Auto-launch error resolver agent | Git status, service directories |

Both hooks work together in the error detection and resolution workflow documented in [Error Detection and Resolution Workflow](#9).

**Sources:** [.claude/hooks/tsc-check.sh](), [.claude/hooks/trigger-build-resolver.sh]()

### Stop Hook Validation Flow

```mermaid
graph TB
    StopEvent["User Hits Stop"]
    TSCCheck["tsc-check.sh"]
    Cache[".claude/tsc-cache/session_id/"]
    ReadCache["Read: modified_files.txt<br/>tsc_commands.txt<br/>affected-repos.txt"]
    
    ValidateRepos["detect_repo_from_path()<br/>Validate service names"]
    RunTSC["Execute tsc for each repo"]
    Errors["Errors Found?"]
    
    SaveErrors["Write: last-errors.txt<br/>affected-repos.txt"]
    Success["Display success message"]
    
    TriggerResolver["trigger-build-resolver.sh"]
    GitCheck["Check git status<br/>in service directories"]
    LaunchAgent["claude --agent<br/>build-error-resolver"]
    
    StopEvent --> TSCCheck
    TSCCheck --> Cache
    Cache --> ReadCache
    ReadCache --> ValidateRepos
    ValidateRepos --> RunTSC
    RunTSC --> Errors
    
    Errors -->|"Yes"| SaveErrors
    Errors -->|"No"| Success
    SaveErrors --> TriggerResolver
    TriggerResolver --> GitCheck
    GitCheck -->|"Uncommitted changes"| LaunchAgent
    GitCheck -->|"No changes"| Success
    
    subgraph "Critical: Must complete quickly"
        ValidateRepos
        RunTSC
    end
    
    subgraph "Service Name Hardcoding"
        ValidateRepos
    end
```

**Diagram: Stop hook execution flow showing validation and error detection stages**

**Sources:** [.claude/hooks/tsc-check.sh](), [.claude/hooks/trigger-build-resolver.sh]()

### Integration Process

#### Step 1: Assess Project Structure

Before attempting Stop hook integration, verify the project structure matches requirements:

```markdown
# Required structure for Stop hooks:
- Multi-service monorepo
- Each service has tsconfig.json
- Services in consistent directory structure
- TypeScript compilation commands per service
```

**For single-service projects:** Skip Stop hooks entirely. Use `npm run tsc` or `npx tsc --noEmit` manually instead.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:442-450]()

#### Step 2: Identify Service Names

The `tsc-check.sh` hook contains hardcoded service names that must be updated:

```bash
# Example from showcase (DO NOT USE AS-IS)
# File: .claude/hooks/tsc-check.sh

detect_repo_from_path() {
    local file_path="$1"
    local repo=$(echo "$file_path" | awk -F'/' '{print $2}')
    
    case "$repo" in
        email|exports|form|frontend|projects|uploads|users|utilities|events|database)
            echo "$repo"
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}
```

This function must be customized with the user's actual service names.

**Sources:** [.claude/hooks/tsc-check.sh:1-50]()

#### Step 3: Map User's Service Structure

```mermaid
graph TB
    subgraph "User Project Structure"
        Root["Root directory"]
        Services["services/ or packages/"]
        
        Root --> Services
        
        Services --> API["api/"]
        Services --> Web["web/"]
        Services --> Auth["auth/"]
        Services --> Payments["payments/"]
        
        API --> APISrc["src/**/*.ts"]
        API --> APIConfig["tsconfig.json"]
        
        Web --> WebSrc["src/**/*.tsx"]
        Web --> WebConfig["tsconfig.json"]
    end
    
    subgraph "detect_repo_from_path() Mapping"
        PathInput["file_path input"]
        Extract["Extract service name<br/>from path segment"]
        CaseMatch["case statement:<br/>api|web|auth|payments"]
        Return["Return service name"]
        
        PathInput --> Extract
        Extract --> CaseMatch
        CaseMatch --> Return
    end
    
    APISrc -.->|"Example: services/api/src/file.ts"| PathInput
    CaseMatch -.->|"Must match user's<br/>service names"| API
```

**Diagram: Service name extraction logic requiring customization for user's project**

**Sources:** [.claude/hooks/tsc-check.sh:1-100]()

#### Step 4: Customize tsc-check.sh

Required modifications:

**1. Update service name list:**

```bash
# Replace this section with user's service names:
case "$repo" in
    api|web|auth|payments|notifications)  # ← User's services
        echo "$repo"
        return 0
        ;;
    *)
        return 1
        ;;
esac
```

**2. Verify path extraction logic:**

Ensure the path parsing matches the user's directory structure:

```bash
# For structure: services/api/src/file.ts
local repo=$(echo "$file_path" | awk -F'/' '{print $2}')

# For structure: packages/api/src/file.ts (same logic)
local repo=$(echo "$file_path" | awk -F'/' '{print $2}')

# For structure: apps/api/src/file.ts (Nx monorepo)
local repo=$(echo "$file_path" | awk -F'/' '{print $2}')
```

**3. Update tsconfig paths if needed:**

```bash
# If tsconfig.json is not in service root:
tsc --project services/$repo/src/tsconfig.json --noEmit
```

**Sources:** [.claude/hooks/tsc-check.sh:1-150](), [CLAUDE_INTEGRATION_GUIDE.md:451-478]()

#### Step 5: Test Manually Before Hook Registration

**Never add Stop hooks to settings.json without testing:**

```bash
# Test 1: Run manually with no changes
./.claude/hooks/tsc-check.sh
# Expected: Should complete without errors

# Test 2: Make a TypeScript error
echo "const x: number = 'string';" >> services/api/src/test.ts
git add services/api/src/test.ts

# Edit the file with Claude to trigger post-tool-use-tracker
# Then run:
./.claude/hooks/tsc-check.sh
# Expected: Should detect error and save to cache

# Test 3: Verify cache contents
cat .claude/tsc-cache/$(ls -t .claude/tsc-cache/ | head -1)/last-errors.txt
# Expected: Should show TypeScript error details

# Test 4: Clean up
git checkout services/api/src/test.ts
```

If any test fails, debug the script before proceeding.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:474-478]()

#### Step 6: Add to settings.json (If Tests Pass)

Only after successful manual testing, add to `settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh",
            "timeout": 30000
          }
        ]
      }
    ]
  }
}
```

**Timeout considerations:**
- Set `timeout` to prevent infinite blocking
- 30 seconds (30000ms) is recommended
- Adjust based on project size and tsc execution time

**Sources:** [.claude/settings.json:1-100](), [CLAUDE_INTEGRATION_GUIDE.md:435-480]()

### Stop Hook Risk Mitigation

```mermaid
graph TB
    Risk1["Risk: Script fails"]
    Risk2["Risk: Script hangs"]
    Risk3["Risk: Wrong service names"]
    Risk4["Risk: Path mismatch"]
    
    Mit1["Mitigation: Timeout in settings.json"]
    Mit2["Mitigation: Error handling in script"]
    Mit3["Mitigation: Manual testing first"]
    Mit4["Mitigation: Validate before registration"]
    
    Outcome["Stop Event Blocked"]
    Recovery["Recovery: Kill Claude process<br/>Remove hook from settings.json<br/>Restart Claude"]
    
    Risk1 --> Outcome
    Risk2 --> Outcome
    Risk3 --> Outcome
    Risk4 --> Outcome
    
    Outcome --> Recovery
    
    Mit1 -.->|"Prevents"| Risk2
    Mit2 -.->|"Prevents"| Risk1
    Mit3 -.->|"Prevents"| Risk3
    Mit4 -.->|"Prevents"| Risk4
```

**Diagram: Stop hook risks and mitigation strategies**

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:656-680]()

---

## Integration Order Recommendation

When adding optional components, follow this order to minimize risk:

### Recommended Order

```mermaid
graph LR
    Start["Phase 3 Complete:<br/>Essential hooks + skill verified"]
    
    Agents["Add Agents<br/>(2-5 min each)<br/>Low risk"]
    
    Commands["Add Commands<br/>(5-10 min each)<br/>Low risk"]
    
    Decision{"Need monorepo<br/>TypeScript validation?"}
    
    StopHooks["Add Stop Hooks<br/>(20-30 min)<br/>HIGH RISK"]
    
    Done["Integration Complete"]
    
    Start --> Agents
    Agents --> Commands
    Commands --> Decision
    Decision -->|"Yes"| StopHooks
    Decision -->|"No"| Done
    StopHooks --> Done
```

**Diagram: Recommended integration order from lowest to highest risk**

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:435-480](), [README.md:285-289]()

### Component Selection Matrix

| Project Type | Add Agents? | Add Commands? | Add Stop Hooks? |
|-------------|-------------|---------------|-----------------|
| Single-service | ✅ Yes | ✅ Yes | ❌ No - Overkill |
| Monorepo (2-3 services) | ✅ Yes | ✅ Yes | ⚠️ Maybe - Consider overhead |
| Monorepo (4+ services) | ✅ Yes | ✅ Yes | ✅ Yes - If team has shell expertise |
| Non-TypeScript | ✅ Yes | ✅ Yes | ❌ No - tsc-check requires TypeScript |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:442-450]()

### Time Estimates by Component

| Component Category | Setup Time | Risk Level | Maintenance Burden |
|-------------------|------------|------------|-------------------|
| All agents (10) | 20-30 minutes | Low | None |
| All commands (3) | 15-20 minutes | Low | Update paths when structure changes |
| Stop hooks (2) | 20-30 minutes + testing | High | Update when adding/removing services |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:1-883]()

---

## Verification After Adding Optional Components

After integrating optional components, verify they work correctly:

### Agent Verification

```bash
# Verify agent files exist and are readable
ls -la .claude/agents/
cat .claude/agents/code-architecture-reviewer.md | head -20

# Test agent invocation (use Claude Code Task tool)
# subagent_type: "code-architecture-reviewer"
# prompt: "Review this file for architectural issues"
```

Expected: Agent should execute and provide feedback.

### Command Verification

```bash
# Verify command files exist
ls -la .claude/commands/

# Test command (type in Claude Code)
/dev-docs

# Expected: Should prompt for dev docs creation
```

### Stop Hook Verification

```bash
# Verify hooks are executable
ls -la .claude/hooks/tsc-check.sh
ls -la .claude/hooks/trigger-build-resolver.sh

# Manual test
./.claude/hooks/tsc-check.sh

# Expected: Should complete without blocking
# Expected: Should create/update cache files

# Test with Claude Code
# 1. Make a code change
# 2. Hit Stop
# Expected: Hook should run, complete quickly
# Expected: Should not block Stop indefinitely
```

If Stop hooks block, remove them from `settings.json` immediately and debug offline.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:628-653]()

---

## Summary

Phase 4 optional components provide enhanced automation but require careful assessment:

**Agents (Always Safe):**
- Copy and use immediately
- Check for hardcoded paths
- No configuration needed

**Commands (Usually Safe):**
- Customize dev docs paths
- Update service references
- Low maintenance burden

**Stop Hooks (High Risk):**
- Only for multi-service monorepos
- Requires shell script customization
- Can block Stop events if misconfigured
- Test exhaustively before registration

Proceed to [Tech Stack Adaptation](#7.5) for strategies when the user's technology stack differs from the showcase examples.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:1-883](), [README.md:285-289]()

---

# Page: Tech Stack Adaptation

# Tech Stack Adaptation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)

</details>



## Purpose and Scope

This page provides strategies for adapting showcase components when your project's tech stack differs from the reference implementations. It covers tech stack compatibility checks, adaptation approaches, and a framework for deciding what can be transferred versus what must be replaced.

For step-by-step integration instructions, see [Phase 2: First Skill](#7.2). For the complete list of customization points, see [Customization Reference](#7.6).

## Tech Stack Compatibility Matrix

The showcase contains skills designed for specific tech stacks. Before integration, verify compatibility to determine whether direct copy, adaptation, or skipping is appropriate.

### Skill Requirements

| Skill | Tech Requirements | Adaptation Complexity | Universally Applicable |
|-------|------------------|----------------------|----------------------|
| `skill-developer` | None | ✅ None | Yes - meta skill |
| `route-tester` | JWT cookie auth | ⚠️ Low | Framework agnostic |
| `error-tracking` | Sentry | ⚠️ Low | Principles transfer |
| `backend-dev-guidelines` | Express + Prisma + Node.js | ⚠️⚠️ Medium | Architecture transfers |
| `frontend-dev-guidelines` | React 18+ + MUI v7 + TanStack | ⚠️⚠️⚠️ High | Organization transfers |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:20-73]()

### Pre-Integration Compatibility Check

Before copying any skill, the system must verify tech stack alignment. The integration guide specifies mandatory questions:

**Frontend Skills Check:**
```
"Do you use React with MUI v7?"
```

**Backend Skills Check:**
```
"Do you use Node.js with Express and Prisma?"
```

If the answer is "No", three options are presented:
1. Adapt the skill for their stack using it as a template
2. Extract framework-agnostic patterns only
3. Skip the skill entirely

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:20-66]()

## Adaptation Strategy Decision Tree

The following diagram maps the decision process for handling tech stack mismatches:

**Diagram: Tech Stack Adaptation Decision Flow**

```mermaid
flowchart TD
    Start["User requests skill integration"]
    
    Start --> CheckTech{"Tech stack<br/>matches skill<br/>requirements?"}
    
    CheckTech -->|"Yes: React+MUI or<br/>Express+Prisma"| DirectCopy["Direct Copy<br/>Update pathPatterns only"]
    
    CheckTech -->|"No: Different stack"| AskIntent{"What does<br/>user need?"}
    
    AskIntent -->|"Similar guidelines<br/>for their stack"| Option1["Option 1:<br/>Adapt Existing Skill"]
    AskIntent -->|"Core principles only"| Option2["Option 2:<br/>Extract Agnostic Patterns"]
    AskIntent -->|"Inspiration/reference"| Option3["Option 3:<br/>Use as Reference"]
    
    Option1 --> Identify["Identify what needs changing:<br/>- Framework code examples<br/>- Library APIs<br/>- Import statements<br/>- Component patterns"]
    
    Identify --> Keep["Keep what transfers:<br/>- File organization<br/>- Performance principles<br/>- TypeScript standards<br/>- Architecture patterns"]
    
    Keep --> Replace["Replace systematically:<br/>- React.FC → Vue defineComponent<br/>- MUI → Vuetify/PrimeVue<br/>- Prisma → SQLAlchemy/Django ORM<br/>- Express middleware → FastAPI deps"]
    
    Replace --> UpdateRules["Update skill-rules.json:<br/>- New skill name<br/>- Framework-specific triggers<br/>- File extension patterns"]
    
    Option2 --> Extract["Create new skill with:<br/>- Layered architecture<br/>- Separation of concerns<br/>- Error handling philosophy<br/>- Testing strategies"]
    
    Extract --> UserExamples["User adds framework-specific<br/>examples over time"]
    
    Option3 --> Browse["User browses existing skill"]
    Browse --> NewSkill["Create new skill from scratch<br/>using structure as template"]
    
    DirectCopy --> Test["Test activation"]
    UpdateRules --> Test
    UserExamples --> Test
    NewSkill --> Test
    
    style CheckTech fill:#f9f9f9
    style AskIntent fill:#f9f9f9
    style DirectCopy fill:#e8f5e9
    style Option1 fill:#fff3e0
    style Option2 fill:#e3f2fd
    style Option3 fill:#f3e5f5
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:223-346]()

## Transferable vs Framework-Specific Elements

When adapting skills across tech stacks, certain patterns transfer universally while framework-specific code must be replaced. Understanding this distinction is critical for efficient adaptation.

### Architecture & Organization (Universally Transferable)

These patterns work across all tech stacks:

| Pattern | Backend Example | Frontend Example | Why It Transfers |
|---------|----------------|------------------|------------------|
| Layered architecture | Routes → Controllers → Services → Repositories | Routes → Pages → Features → API | Separation of concerns is universal |
| Repository pattern | `UserRepository` abstracts Prisma | `useUserApi()` abstracts fetch | Data access abstraction applies everywhere |
| Features-based organization | `backend/features/users/` | `frontend/features/users/` | Domain-driven structure is framework-agnostic |
| Progressive disclosure | `SKILL.md` + `resources/*.md` | Same pattern | Context management principle applies universally |
| Error handling philosophy | Custom `AppError` types | Error boundaries + error states | Structured error handling transcends frameworks |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:311-326]()

### Framework-Specific Code (Must Replace)

These elements are tightly coupled to specific frameworks and require complete replacement:

```mermaid
graph TB
    subgraph "Frontend Framework-Specific"
        React["React-specific:<br/>- React.FC components<br/>- useSuspenseQuery hook<br/>- useRouter from TanStack<br/>- MUI components (Button, Box, etc.)"]
        
        Vue["Vue equivalent:<br/>- defineComponent<br/>- Vue composables<br/>- Vue Router<br/>- Vuetify/PrimeVue components"]
        
        Angular["Angular equivalent:<br/>- @Component decorators<br/>- RxJS Observables<br/>- Angular Router<br/>- Angular Material"]
    end
    
    subgraph "Backend Framework-Specific"
        Express["Express-specific:<br/>- app.get() route definitions<br/>- req/res parameters<br/>- Express middleware pattern<br/>- Prisma client calls"]
        
        FastAPI["FastAPI equivalent:<br/>- @app.get() decorators<br/>- Dependency injection<br/>- FastAPI middleware<br/>- SQLAlchemy queries"]
        
        Django["Django equivalent:<br/>- Class-based views<br/>- request objects<br/>- Django middleware<br/>- Django ORM queries"]
    end
    
    React -.->|"Cannot transfer"| Vue
    React -.->|"Cannot transfer"| Angular
    Express -.->|"Cannot transfer"| FastAPI
    Express -.->|"Cannot transfer"| Django
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:327-332]()

### Code Entity Examples: What Changes vs What Stays

**Diagram: Pattern Transfer Mapping Between Frameworks**

```mermaid
graph LR
    subgraph "Transferable Patterns"
        Pattern1["Layered Architecture:<br/>ROUTES → CONTROLLERS → SERVICES → REPOSITORIES"]
        Pattern2["Error Handling:<br/>try/catch → Custom Error Types → Global Handler"]
        Pattern3["File Organization:<br/>features/users/UserController.ts<br/>features/users/UserService.ts<br/>features/users/UserRepository.ts"]
    end
    
    subgraph "Express Implementation"
        ExpressRoute["userRoutes.ts:<br/>router.get('/users', controller.getUsers)"]
        ExpressCtrl["UserController.ts:<br/>async getUsers(req, res, next)"]
        ExpressService["UserService.ts:<br/>async findAll(): Promise<User[]>"]
        ExpressRepo["UserRepository.ts:<br/>await prisma.user.findMany()"]
    end
    
    subgraph "FastAPI Implementation"
        FastAPIRoute["user_routes.py:<br/>@app.get('/users')"]
        FastAPICtrl["user_controller.py:<br/>async def get_users()"]
        FastAPIService["user_service.py:<br/>async def find_all() -> List[User]"]
        FastAPIRepo["user_repository.py:<br/>await db.execute(select(User))"]
    end
    
    Pattern1 --> ExpressRoute
    Pattern1 --> FastAPIRoute
    Pattern2 --> ExpressCtrl
    Pattern2 --> FastAPICtrl
    Pattern3 --> ExpressService
    Pattern3 --> FastAPIService
    
    ExpressRepo -.->|"ORM syntax changes"| FastAPIRepo
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:311-332](), [.claude/skills/backend-dev-guidelines/SKILL.md:1-500](), [.claude/skills/backend-dev-guidelines/resources/complete-examples.md:1-400]()

## Adaptation Strategy Implementations

### Option 1: Adapt Existing Skill

This approach copies the skill structure and systematically replaces framework-specific code while preserving architecture patterns.

**Process for `frontend-dev-guidelines` (React) → `vue-dev-guidelines`:**

1. **Copy skill as starting point:**
```bash
cp -r .claude/skills/frontend-dev-guidelines \
      .claude/skills/vue-dev-guidelines
```

2. **Map framework equivalents:**

| React + MUI v7 (Original) | Vue 3 + Vuetify (Target) | File Location |
|---------------------------|-------------------------|---------------|
| `React.FC<Props>` | `defineComponent()` | All component examples |
| `useSuspenseQuery()` | `useQuery()` composable | Data fetching examples |
| `useRouter()` | `useRouter()` from Vue Router | Navigation examples |
| `<Button variant="contained">` | `<v-btn color="primary">` | Component examples |
| `<Box sx={{ ... }}>` | `<v-container>` | Layout examples |

3. **Preserve these patterns (no changes needed):**
- File organization: `features/users/` structure
- Progressive disclosure: `SKILL.md` + `resources/` pattern
- Performance optimization principles
- TypeScript configuration standards
- Loading/error state management philosophy

4. **Update `skill-rules.json` triggers:**
```json
{
  "vue-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "**/*.vue",
        "frontend/**/*.vue",
        "src/**/*.vue"
      ]
    },
    "promptTriggers": {
      "keywords": ["vue", "component", "composable", "vuetify"]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:227-269](), [CLAUDE_INTEGRATION_GUIDE.md:777-826]()

### Option 2: Extract Framework-Agnostic Patterns

This approach creates a minimal skill containing only universal principles, allowing the user to add framework-specific examples later.

**Process for `backend-dev-guidelines` (Express/Prisma) → `backend-architecture-patterns`:**

1. **Identify transferable content from original skill:**

From [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md]():
- Layered architecture pattern (Routes → Controllers → Services → Repositories)
- Separation of concerns principles
- Dependency injection concepts
- Error handling philosophy

From [.claude/skills/backend-dev-guidelines/resources/async-and-errors.md]():
- Async/await pattern importance
- Error type hierarchies
- Global error handling strategies

2. **Create new skill structure:**
```
backend-architecture-patterns/
├── SKILL.md                    # High-level architecture principles
└── resources/
    ├── layered-architecture.md # Routes/Controllers/Services/Repos
    ├── error-handling.md       # Error philosophy (no framework code)
    └── testing-strategies.md   # Testing pyramid, no specific tools
```

3. **Remove all framework-specific code:**
- ❌ No Express middleware examples
- ❌ No Prisma query syntax
- ❌ No specific library imports
- ✅ Keep conceptual diagrams
- ✅ Keep architectural principles
- ✅ Keep responsibility definitions

4. **User adds framework examples incrementally:**
```markdown
## Service Layer Example

[Placeholder: Add your framework's service implementation here]

**Responsibilities:**
- Business logic execution
- Transaction coordination
- Cross-cutting concerns (caching, logging)

**Principles:**
- Framework-agnostic business rules
- Testable without database
- Returns domain objects, not framework types
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:271-299]()

### Option 3: Use as Reference Only

When stacks are incompatible but user wants inspiration, they browse the skill and you help create a new one from scratch using the structure as a template.

**Process:**
1. User reads existing skill (e.g., `frontend-dev-guidelines`)
2. Identifies useful organizational patterns (features/, progressive disclosure)
3. You create new skill with their framework's examples
4. Follow modular pattern: main `SKILL.md` + topic-specific `resources/` files

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:301-309]()

## Tech Stack-Specific Adaptation Examples

### Frontend: React + MUI v7 → Vue 3 + Vuetify

**Code Entity Mapping:**

```mermaid
graph TB
    subgraph "React + MUI v7 (Original)"
        ReactComp["UserList.tsx:<br/>const UserList: React.FC = () => {...}"]
        ReactQuery["useSuspenseQuery({<br/>  queryKey: ['users'],<br/>  queryFn: fetchUsers<br/>})"]
        MUIButton["<Button<br/>  variant='contained'<br/>  color='primary'>"]
        MUIBox["<Box sx={{ display: 'flex' }}>"]
        TSRouter["import { useRouter } from<br/>'@tanstack/react-router'"]
    end
    
    subgraph "Vue 3 + Vuetify (Adapted)"
        VueComp["UserList.vue:<br/>defineComponent({<br/>  setup() {...}<br/>})"]
        VueQuery["const { data } = useQuery({<br/>  queryKey: ['users'],<br/>  queryFn: fetchUsers<br/>})"]
        VuetifyBtn["<v-btn<br/>  color='primary'<br/>  variant='elevated'>"]
        VuetifyContainer["<v-container<br/>  class='d-flex'>"]
        VueRouter["import { useRouter } from<br/>'vue-router'"]
    end
    
    ReactComp -.->|"Component syntax changes"| VueComp
    ReactQuery -.->|"Similar API, different import"| VueQuery
    MUIButton -.->|"Different component, same purpose"| VuetifyBtn
    MUIBox -.->|"Different layout system"| VuetifyContainer
    TSRouter -.->|"Router API differs"| VueRouter
    
    subgraph "Preserved Patterns"
        FileOrg["File Organization:<br/>features/users/UserList.vue<br/>features/users/useUserApi.ts"]
        LoadState["Loading State Pattern:<br/>if (isLoading) → skeleton<br/>if (error) → error display"]
        TypeScript["TypeScript Standards:<br/>interface User { id: string }<br/>type Props = { ... }"]
    end
    
    ReactComp --> FileOrg
    VueComp --> FileOrg
    ReactQuery --> LoadState
    VueQuery --> LoadState
```

**Actual Adaptation Steps:**

1. **Component Definition:**
```typescript
// Original (React + MUI)
const UserList: React.FC = () => {
  const { data: users } = useSuspenseQuery({
    queryKey: ['users'],
    queryFn: fetchUsers
  });
  // ...
}

// Adapted (Vue 3 + Vuetify)
defineComponent({
  setup() {
    const { data: users } = useQuery({
      queryKey: ['users'],
      queryFn: fetchUsers
    });
    // ...
  }
})
```

2. **Component Library:**
```tsx
// Original (MUI v7)
<Button variant="contained" color="primary" onClick={handleClick}>
  Submit
</Button>

// Adapted (Vuetify)
<v-btn color="primary" variant="elevated" @click="handleClick">
  Submit
</v-btn>
```

3. **Update skill-rules.json pathPatterns:**
```json
{
  "pathPatterns": [
    "**/*.vue",        // Vue files instead of *.tsx
    "frontend/**/*.ts"  // Keep TypeScript utilities
  ]
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:777-826](), [.claude/skills/frontend-dev-guidelines/SKILL.md:1-500]()

### Backend: Express + Prisma → FastAPI + SQLAlchemy

**Code Entity Mapping:**

```mermaid
graph TB
    subgraph "Express + Prisma (Original)"
        ExpressRoute["userRoutes.ts:<br/>router.get('/api/users',<br/>  asyncErrorWrapper(controller.getUsers))"]
        ExpressCtrl["UserController.ts:<br/>async getUsers(req: Request, res: Response)"]
        PrismaRepo["UserRepository.ts:<br/>await this.prisma.user.findMany({<br/>  include: { profile: true }<br/>})"]
        ExpressError["asyncErrorWrapper:<br/>Catches errors, calls next(error)"]
    end
    
    subgraph "FastAPI + SQLAlchemy (Adapted)"
        FastAPIRoute["user_routes.py:<br/>@app.get('/api/users',<br/>  response_model=List[User])"]
        FastAPICtrl["user_controller.py:<br/>async def get_users(<br/>  db: Session = Depends(get_db))"]
        SQLARepo["user_repository.py:<br/>await db.execute(<br/>  select(User).options(<br/>    joinedload(User.profile)))"]
        FastAPIError["@app.exception_handler:<br/>Catches HTTPException"]
    end
    
    ExpressRoute -.->|"Decorator pattern instead of router"| FastAPIRoute
    ExpressCtrl -.->|"Dependency injection instead of req/res"| FastAPICtrl
    PrismaRepo -.->|"ORM query syntax differs"| SQLARepo
    ExpressError -.->|"Different error handling mechanism"| FastAPIError
    
    subgraph "Preserved Patterns"
        Layered["Layered Architecture:<br/>Routes → Controllers → Services → Repositories"]
        ErrorTypes["Error Type Hierarchy:<br/>BaseError → NotFoundError → ValidationError"]
        Transactions["Transaction Management:<br/>Atomic operations, rollback on error"]
    end
    
    ExpressRoute --> Layered
    FastAPIRoute --> Layered
    PrismaRepo --> Transactions
    SQLARepo --> Transactions
```

**Actual Adaptation Steps:**

1. **Route Definition:**
```typescript
// Original (Express)
router.get('/api/users', asyncErrorWrapper(async (req, res) => {
  const users = await userService.findAll();
  res.json(users);
}));

// Adapted (FastAPI)
@app.get("/api/users", response_model=List[User])
async def get_users(db: Session = Depends(get_db)):
    users = await user_service.find_all(db)
    return users
```

2. **Repository Pattern:**
```typescript
// Original (Prisma)
class UserRepository {
  async findById(id: string): Promise<User | null> {
    return await this.prisma.user.findUnique({
      where: { id },
      include: { profile: true }
    });
  }
}

// Adapted (SQLAlchemy)
class UserRepository:
    async def find_by_id(self, db: Session, id: str) -> Optional[User]:
        result = await db.execute(
            select(User)
            .where(User.id == id)
            .options(joinedload(User.profile))
        )
        return result.scalar_one_or_none()
```

3. **Error Handling:**
```typescript
// Original (Express)
class AppError extends Error {
  statusCode: number;
  constructor(message: string, statusCode: number) {
    super(message);
    this.statusCode = statusCode;
  }
}

// Adapted (FastAPI)
class AppError(HTTPException):
    def __init__(self, message: str, status_code: int):
        super().__init__(status_code=status_code, detail=message)
```

4. **Update skill-rules.json:**
```json
{
  "pathPatterns": [
    "**/*.py",           // Python files instead of *.ts
    "backend/**/*.py",
    "api/**/*.py"
  ],
  "promptTriggers": {
    "keywords": ["fastapi", "sqlalchemy", "pydantic", "async def"]
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:186-215](), [.claude/skills/backend-dev-guidelines/resources/architecture-overview.md:1-500](), [.claude/skills/backend-dev-guidelines/resources/database-patterns.md:1-500]()

## Adaptation Decision Framework

Use this framework to determine the appropriate adaptation strategy:

**Diagram: Adaptation Complexity Assessment**

```mermaid
flowchart TD
    Start["Assess tech stack difference"]
    
    Start --> Q1{"Same language?<br/>(e.g., TypeScript → TypeScript)"}
    
    Q1 -->|"Yes"| Q2{"Similar framework paradigm?<br/>(e.g., React → Vue, both component-based)"}
    Q1 -->|"No"| HighComplex["High Complexity<br/>Recommend Option 2:<br/>Extract patterns only"]
    
    Q2 -->|"Yes"| LowComplex["Low Complexity<br/>Recommend Option 1:<br/>Adapt existing skill"]
    Q2 -->|"No"| MedComplex["Medium Complexity<br/>Assess user's needs"]
    
    MedComplex --> Q3{"User wants<br/>comprehensive guidelines?"}
    
    Q3 -->|"Yes"| Adapt["Option 1:<br/>Adapt with significant effort<br/>Expected time: 2-4 hours"]
    Q3 -->|"No"| Extract["Option 2:<br/>Extract patterns<br/>Expected time: 30 minutes"]
    
    LowComplex --> Examples["Adaptation examples:<br/>- React → Vue<br/>- Express → NestJS<br/>- Prisma → TypeORM"]
    
    HighComplex --> Examples2["Extraction examples:<br/>- TypeScript → Python<br/>- React → Flutter<br/>- Node.js → Go"]
    
    Examples --> TimeEst1["Expected time: 1-2 hours"]
    Examples2 --> TimeEst2["Expected time: 30 minutes"]
    Adapt --> TimeEst3["High effort, evaluate ROI"]
    Extract --> TimeEst4["Low effort, high value"]
```

**Decision Criteria Table:**

| Factor | Direct Copy | Adapt (Option 1) | Extract (Option 2) | Skip |
|--------|-------------|------------------|-------------------|------|
| Same language | ✅ | ✅ | ⚠️ | ❌ |
| Same framework paradigm | ✅ | ✅ | ⚠️ | ❌ |
| User has time for adaptation | N/A | ✅ Required | ❌ | ❌ |
| User wants comprehensive examples | N/A | ✅ | ❌ | ❌ |
| Architecture patterns apply | ✅ | ✅ | ✅ | Depends |
| Framework code differs significantly | ❌ | ⚠️ High effort | ✅ | Consider |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:334-346]()

## Customization Points Summary

When adapting skills, these are the primary customization points:

| File/Location | What to Customize | Example |
|--------------|------------------|---------|
| `skill-rules.json` | `pathPatterns` to match new file types | `"**/*.vue"` instead of `"**/*.tsx"` |
| `skill-rules.json` | `keywords` to match new framework terms | `["fastapi", "pydantic"]` instead of `["express", "prisma"]` |
| `SKILL.md` | Framework names and terminology | "Vue 3 with Composition API" instead of "React with Hooks" |
| `resources/*.md` | All code examples | Replace framework-specific syntax |
| `resources/*.md` | Import statements | Update package names and paths |
| `resources/*.md` | API references | Replace library-specific APIs |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:127-169](), [.claude/skills/skill-rules.json:1-200]()

---

# Page: Project Structure Customization

# Project Structure Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)

</details>



## Purpose and Scope

This page provides concrete `pathPatterns` examples for customizing skill activation rules based on different project structures. When integrating skills from this repository (see [Phase 2: First Skill](#7.2)), the `pathPatterns` field in `skill-rules.json` must be updated to match your project's directory layout. This ensures skills activate automatically when editing relevant files.

For general integration workflow, see [Integration Guide](#7). For tech stack adaptation (framework-specific code changes), see [Tech Stack Adaptation](#7.5).

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:1-883]()

---

## Understanding pathPatterns in skill-rules.json

The `pathPatterns` array in `skill-rules.json` defines which file paths trigger skill activation. When the `post-tool-use-tracker.sh` hook detects file changes, it matches the file path against these patterns using glob syntax.

### Pattern Matching Flow

```mermaid
flowchart LR
    FileEdit["User edits file:<br/>packages/api/src/user.ts"]
    PostHook["post-tool-use-tracker.sh<br/>PostToolUse event"]
    SkillRules["skill-rules.json<br/>pathPatterns array"]
    Match{"Pattern match?"}
    Activate["Skill activates"]
    NoAction["No activation"]
    
    FileEdit --> PostHook
    PostHook --> SkillRules
    SkillRules --> Match
    Match -->|"matches<br/>packages/*/src/**/*.ts"| Activate
    Match -->|"no match"| NoAction
```

**Configuration location:** `.claude/skills/skill-rules.json`

### skill-rules.json Structure

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/api/src/**/*.ts",
        "apps/backend/**/*.ts"
      ]
    },
    "promptKeywords": ["controller", "service", "API"]
  }
}
```

The `pathPatterns` use glob syntax:
- `**` - matches any directory depth
- `*` - matches any single directory or filename segment
- `*.ts` - matches any TypeScript file

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:111-180](), [CLAUDE_INTEGRATION_GUIDE.md:552-594]()

---

## Project Structure Types

### Monorepo with Workspaces

Monorepos using npm/yarn/pnpm workspaces typically organize code in `packages/` or `apps/` directories, with each package containing its own `src/` directory.

**Common structures:**
```
project/
├── packages/
│   ├── api/src/
│   ├── web/src/
│   └── shared/src/
└── apps/
    ├── backend/src/
    └── frontend/src/
```

**Backend pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/api/src/**/*.ts",
        "packages/server/src/**/*.ts",
        "apps/backend/**/*.ts"
      ]
    }
  }
}
```

**Frontend pathPatterns:**
```json
{
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/web/src/**/*.tsx",
        "packages/web/src/**/*.ts",
        "apps/frontend/**/*.tsx"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:131-144](), [CLAUDE_INTEGRATION_GUIDE.md:567-574]()

---

### Nx Monorepo

Nx monorepos use `apps/` for applications and `libs/` for shared libraries, with a stricter separation between application and library code.

**Common structure:**
```
project/
├── apps/
│   ├── api/src/
│   └── web/src/
└── libs/
    ├── shared/data-access/src/
    ├── shared/ui/src/
    └── api/feature-users/src/
```

**Backend pathPatterns (API applications + backend libraries):**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "apps/api/src/**/*.ts",
        "libs/api/**/*.ts",
        "libs/shared/data-access/**/*.ts"
      ]
    }
  }
}
```

**Frontend pathPatterns:**
```json
{
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "apps/web/src/**/*.tsx",
        "apps/web/src/**/*.ts",
        "libs/shared/ui/**/*.tsx",
        "libs/*/ui/**/*.tsx"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:575-584]()

---

### Multi-Service Monorepo

Projects with multiple independent services organized by service name, common in microservices architectures.

**Common structure:**
```
project/
├── backend/
│   ├── email/src/
│   ├── users/src/
│   └── projects/src/
└── frontend/
    └── web/src/
```

**Backend pathPatterns (all services):**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "backend/*/src/**/*.ts",
        "backend/**/*.ts",
        "email/**/*.ts",
        "users/**/*.ts",
        "projects/**/*.ts"
      ]
    }
  }
}
```

**Service-specific pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "backend/email/**/*.ts",
        "backend/users/**/*.ts"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:127-169]()

---

### Single Application

Simple projects with a single application and straightforward directory structure.

**Common structures:**
```
project/src/             or    project/
├── controllers/               ├── backend/
├── services/                  └── frontend/
└── routes/
```

**Backend pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.ts",
        "backend/**/*.ts"
      ]
    }
  }
}
```

**Frontend pathPatterns:**
```json
{
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.tsx",
        "src/**/*.ts",
        "frontend/**/*.tsx"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:146-158](), [CLAUDE_INTEGRATION_GUIDE.md:585-594]()

---

### Safe Generic Fallbacks

When the exact project structure is unclear, use broad patterns that match common conventions.

**Generic patterns (use with caution):**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "**/*.ts",
        "src/**/*.ts",
        "backend/**/*.ts",
        "api/**/*.ts",
        "server/**/*.ts"
      ]
    }
  }
}
```

**Frontend generic patterns:**
```json
{
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.tsx",
        "src/**/*.ts",
        "frontend/**/*.tsx",
        "web/**/*.tsx",
        "client/**/*.tsx"
      ]
    }
  }
}
```

⚠️ **Warning:** `"**/*.ts"` matches ALL TypeScript files in the project, which may cause unwanted skill activations. Use more specific patterns when possible.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:160-169]()

---

## Customization Workflow

### Pattern Matching Decision Tree

```mermaid
flowchart TD
    Start["Integrating skill:<br/>backend-dev-guidelines"]
    AskStructure["Ask: What's your<br/>project structure?"]
    
    Monorepo{"Monorepo?"}
    NxType{"Nx workspace?"}
    MultiService{"Multiple<br/>services?"}
    
    UseNx["Use Nx patterns:<br/>apps/api/src/**/*.ts<br/>libs/api/**/*.ts"]
    UseWorkspaces["Use workspace patterns:<br/>packages/api/src/**/*.ts<br/>apps/backend/**/*.ts"]
    UseMulti["Use service patterns:<br/>backend/*/src/**/*.ts<br/>service-name/**/*.ts"]
    UseSingle["Use single app patterns:<br/>src/**/*.ts<br/>backend/**/*.ts"]
    
    TestPattern["Test: Edit file<br/>in target directory"]
    Verify{"Skill activates?"}
    Done["✓ Configuration complete"]
    Debug["Debug pathPattern:<br/>Check glob syntax<br/>Verify file path"]
    
    Start --> AskStructure
    AskStructure --> Monorepo
    Monorepo -->|Yes| NxType
    Monorepo -->|No| MultiService
    
    NxType -->|Yes| UseNx
    NxType -->|No| UseWorkspaces
    
    MultiService -->|Yes| UseMulti
    MultiService -->|No| UseSingle
    
    UseNx --> TestPattern
    UseWorkspaces --> TestPattern
    UseMulti --> TestPattern
    UseSingle --> TestPattern
    
    TestPattern --> Verify
    Verify -->|Yes| Done
    Verify -->|No| Debug
    Debug --> TestPattern
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:96-102](), [CLAUDE_INTEGRATION_GUIDE.md:552-562]()

---

### Questions to Ask Users

When customizing pathPatterns, gather information about the project structure by asking:

| Question | Purpose | Example Answers |
|----------|---------|-----------------|
| "What's your project structure?" | Determine pattern type | "Monorepo", "Single app", "Multi-service" |
| "Do you use workspaces or Nx?" | Identify monorepo type | "npm workspaces", "Nx", "Yarn workspaces" |
| "Where is your backend code?" | Target specific directories | "packages/api/src", "backend/", "src/" |
| "Where is your frontend code?" | Target specific directories | "apps/web/src", "frontend/", "client/" |
| "Do you have multiple services?" | Determine if multi-service | "Yes: email, users, projects" |

### Testing pathPatterns

After updating `skill-rules.json`, verify patterns work correctly:

```bash
# 1. Validate JSON syntax
cat .claude/skills/skill-rules.json | jq .

# 2. Edit a file in the target directory
# (manually or with a test edit)

# 3. Observe skill activation in Claude
# The skill should appear in context or be suggested
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:171-180](), [CLAUDE_INTEGRATION_GUIDE.md:552-562]()

---

## Common Patterns by Tech Stack

### Backend Patterns

| Project Type | Example pathPatterns |
|-------------|---------------------|
| **Express + Prisma single app** | `"src/**/*.ts"`, `"backend/**/*.ts"` |
| **Express + Prisma monorepo** | `"packages/api/src/**/*.ts"`, `"backend/*/src/**/*.ts"` |
| **NestJS single app** | `"src/**/*.ts"`, `"src/modules/**/*.ts"` |
| **NestJS monorepo** | `"apps/api/src/**/*.ts"`, `"libs/*/src/**/*.ts"` |
| **Multiple microservices** | `"email/**/*.ts"`, `"users/**/*.ts"`, `"projects/**/*.ts"` |

### Frontend Patterns

| Project Type | Example pathPatterns |
|-------------|---------------------|
| **React single app** | `"src/**/*.tsx"`, `"src/**/*.ts"` |
| **React monorepo** | `"packages/web/src/**/*.tsx"`, `"apps/frontend/**/*.tsx"` |
| **Vue single app** | `"src/**/*.vue"`, `"src/**/*.ts"` |
| **Vue monorepo** | `"packages/web/src/**/*.vue"`, `"apps/web/**/*.vue"` |
| **Nx React apps** | `"apps/web/src/**/*.tsx"`, `"libs/shared/ui/**/*.tsx"` |

### Full-Stack Patterns

For projects with both backend and frontend in the same repository:

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "backend/**/*.ts",
        "api/**/*.ts",
        "server/**/*.ts"
      ]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "frontend/**/*.tsx",
        "client/**/*.tsx",
        "web/**/*.tsx"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:127-169](), [CLAUDE_INTEGRATION_GUIDE.md:186-220]()

---

## Real-World Example: Multi-Service Monorepo

The showcase repository's configuration demonstrates patterns for a 10-service monorepo.

### Original Structure

```
project/
├── backend/
│   ├── email/src/
│   ├── users/src/
│   ├── projects/src/
│   ├── form/src/
│   ├── uploads/src/
│   ├── exports/src/
│   ├── utilities/src/
│   ├── events/src/
│   └── database/src/
└── frontend/
    └── src/
```

### Corresponding pathPatterns

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "backend/**/*.ts",
        "backend/email/**/*.ts",
        "backend/users/**/*.ts",
        "backend/projects/**/*.ts",
        "backend/form/**/*.ts",
        "backend/uploads/**/*.ts",
        "backend/exports/**/*.ts",
        "backend/utilities/**/*.ts",
        "backend/events/**/*.ts",
        "backend/database/**/*.ts"
      ]
    }
  }
}
```

**Note:** The pattern `"backend/**/*.ts"` alone would match all services. Individual service patterns provide redundancy but can be omitted.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:127-144]()

---

## Troubleshooting

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| **Skill never activates** | pathPattern doesn't match file path | Verify pattern with `ls` matching your glob |
| **Skill activates too broadly** | Pattern too generic (`**/*.ts`) | Add more specific directory prefixes |
| **JSON syntax error** | Invalid skill-rules.json | Run `jq . skill-rules.json` to validate |
| **Pattern works in shell but not Claude** | Glob syntax differences | Use standard glob syntax, avoid shell-specific features |

### Debugging pathPatterns

```bash
# Test if a pattern matches your files
# (Note: This is conceptual; actual glob testing varies by shell)

# List files matching a pattern
find . -path "./packages/api/src/**/*.ts" -type f

# Check if specific file would match
# Edit the file and observe if skill activates

# Validate skill-rules.json
cat .claude/skills/skill-rules.json | jq '.["backend-dev-guidelines"].fileTriggers.pathPatterns'
```

### Pattern Priority

When multiple patterns could match, all matching skills may activate. To avoid conflicts:

1. Use mutually exclusive patterns for different skills
2. Make backend and frontend patterns clearly distinct
3. Test with files from different directories

Example of conflicting patterns:
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["**/*.ts"]  // Too broad
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["**/*.ts"]  // Conflicts with backend
    }
  }
}
```

Better approach:
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["backend/**/*.ts", "api/**/*.ts"]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["frontend/**/*.tsx", "web/**/*.tsx"]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:160-169](), [CLAUDE_INTEGRATION_GUIDE.md:628-648]()

---

## Integration Checklist

When customizing pathPatterns for a new project:

- [ ] Ask user about project structure (monorepo, single app, multi-service)
- [ ] Identify target directories for each skill
- [ ] Update `skill-rules.json` with specific pathPatterns
- [ ] Validate JSON syntax: `jq . .claude/skills/skill-rules.json`
- [ ] Test by editing a file in the target directory
- [ ] Verify skill activates in Claude interface
- [ ] Document custom patterns for team reference

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:628-653]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the two core configuration files that control the Claude Code Infrastructure Showcase system: `settings.json` and `skill-rules.json`. These files enable hook registration, event-based automation, and skill auto-activation.

`settings.json` registers hooks with Claude Code's event system, defining which scripts execute at specific lifecycle events. `skill-rules.json` defines pattern-matching rules that determine when skills should be suggested to users. 

For details about implementing individual hooks, see [Essential Hooks](#3.1) and [Optional Hooks](#3.2). For skill structure and organization, see [Skills System](#4).

**Sources:** [README.md:1-360](), [.claude/hooks/README.md:1-164]()

---

## settings.json Structure

The `settings.json` file resides at `.claude/settings.json` in your project root and registers hooks with Claude Code's event system. This file uses a nested structure mapping event types to hook configurations.

### Configuration File Location and Format

```mermaid
graph TB
    ProjectRoot[".claude/"]
    SettingsFile["settings.json"]
    SkillRulesFile["skill-rules.json"]
    HooksDir["hooks/"]
    SkillsDir["skills/"]
    
    ProjectRoot --> SettingsFile
    ProjectRoot --> SkillRulesFile
    ProjectRoot --> HooksDir
    ProjectRoot --> SkillsDir
    
    SettingsFile --> EventConfig["Event Type Mappings"]
    EventConfig --> UserPromptSubmit["UserPromptSubmit"]
    EventConfig --> PostToolUse["PostToolUse"]
    EventConfig --> Stop["Stop"]
    EventConfig --> PreToolUse["PreToolUse"]
    
    SkillRulesFile --> RulesList["Array of Skill Rules"]
    RulesList --> PatternMatch["Pattern Matching Config"]
```

**Sources:** [.claude/hooks/CONFIG.md:1-70](), [.claude/hooks/README.md:47-63]()

### Event Types

Claude Code provides four event types where hooks can be registered. Each event fires at a specific point in the development workflow:

| Event Type | Trigger Point | Typical Use Cases | Hook Access |
|------------|---------------|-------------------|-------------|
| `UserPromptSubmit` | User submits a prompt | Skill activation, context injection | Prompt text, file context |
| `PreToolUse` | Before tool execution | Validation, guards, pre-checks | Tool name, arguments |
| `PostToolUse` | After tool completes | File tracking, cache management | Tool name, modified files |
| `Stop` | User hits stop button | Validation, cleanup, error checking | Session state, file list |

**Sources:** [.claude/hooks/README.md:8-14](), [.claude/hooks/CONFIG.md:12-54]()

### Hook Registration Format

The `settings.json` structure follows this schema:

```json
{
  "hooks": {
    "<EventType>": [
      {
        "matcher": "<optional-tool-pattern>",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/<script-name>.sh"
          }
        ]
      }
    ]
  }
}
```

#### Essential Hook Registration Example

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

**Sources:** [.claude/hooks/README.md:47-107](), [.claude/hooks/CONFIG.md:12-55]()

### Matcher Patterns

The `matcher` field filters which tool invocations trigger a hook. This field is optional for most events but critical for `PostToolUse` to avoid triggering on every tool call.

#### Matcher Syntax and Examples

| Matcher Pattern | Matches | Example Use Case |
|----------------|---------|------------------|
| `"Edit"` | Edit tool only | Track single-file modifications |
| `"Edit\|MultiEdit\|Write"` | Multiple tools | Track all file changes |
| `"Bash"` | Bash tool only | Guard dangerous shell commands |
| No matcher | All tool calls | Universal preprocessing |

The matcher uses regex-style pipe (`|`) syntax for multiple values.

**Sources:** [.claude/hooks/README.md:96-106](), [.claude/hooks/CONFIG.md:24-34]()

### Hook Execution Order

When multiple hooks register for the same event, they execute sequentially in the order defined in `settings.json`:

```mermaid
sequenceDiagram
    participant User
    participant Claude["Claude Code"]
    participant Hook1["Hook 1"]
    participant Hook2["Hook 2"]
    participant Hook3["Hook 3"]
    
    User->>Claude: "Trigger Stop Event"
    Claude->>Hook1: "Execute (blocking)"
    Hook1-->>Claude: "Exit code 0"
    Claude->>Hook2: "Execute (blocking)"
    Hook2-->>Claude: "Exit code 0"
    Claude->>Hook3: "Execute (blocking)"
    Hook3-->>Claude: "Exit code 0"
    Claude->>User: "All hooks complete"
```

**Important:** Hooks execute synchronously. A slow or hanging hook blocks subsequent hooks and the user interface.

**Sources:** [.claude/hooks/CONFIG.md:201-219]()

### Environment Variables

Hooks receive these environment variables from Claude Code:

| Variable | Event Types | Content | Example Value |
|----------|-------------|---------|---------------|
| `$CLAUDE_PROJECT_DIR` | All | Absolute project root path | `/home/user/my-project` |
| `$CLAUDE_CONTEXT_FILE` | UserPromptSubmit | Path to JSON with prompt data | `/tmp/claude-prompt-123.json` |
| `$CLAUDE_TOOL_NAME` | PostToolUse, PreToolUse | Name of tool being used | `Edit`, `Bash`, `Write` |
| `$CLAUDE_SESSION_ID` | All | Unique session identifier | `abc123def456` |

**Sources:** [.claude/hooks/CONFIG.md:178-198]()

---

## skill-rules.json Structure

The `skill-rules.json` file resides at `.claude/skill-rules.json` and defines pattern-matching rules for skill auto-activation. The `skill-activation-prompt` hook reads this file to determine which skills to suggest based on prompt content and file context.

### File Location and Relationship to Hooks

```mermaid
graph LR
    UserPrompt["User Submits Prompt"]
    Hook["skill-activation-prompt.sh"]
    TS["skill-activation-prompt.ts"]
    SkillRules["skill-rules.json"]
    Skills[".claude/skills/"]
    
    UserPrompt --> Hook
    Hook --> TS
    TS --> SkillRules
    SkillRules --> Match["Pattern Matching Logic"]
    Match --> Skills
    Skills --> Suggestion["Inject Skill Suggestion"]
    Suggestion --> UserPrompt
```

**Sources:** [.claude/hooks/README.md:20-34](), [README.md:73-80]()

### Trigger Rules Format

Each rule in `skill-rules.json` defines conditions under which a skill should activate:

```json
{
  "skills": [
    {
      "name": "skill-directory-name",
      "triggers": {
        "keywords": ["keyword1", "keyword2", "keyword3"],
        "pathPatterns": ["glob/pattern/**/*.ext", "another/pattern/*"]
      }
    }
  ]
}
```

#### Field Definitions

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `name` | string | Skill directory name in `.claude/skills/` | `"backend-dev-guidelines"` |
| `triggers.keywords` | string[] | Words/phrases to match in user prompts | `["error handling", "async", "routes"]` |
| `triggers.pathPatterns` | string[] | Glob patterns matching file paths | `["backend/**/*.ts", "src/services/**"]` |

**Sources:** [.claude/hooks/README.md:26-29]()

### Pattern Matching Logic

The `skill-activation-prompt.ts` script implements a two-phase matching algorithm:

#### Phase 1: Keyword Matching

```mermaid
flowchart TD
    Prompt["User Prompt Text"]
    Keywords["skill.triggers.keywords"]
    
    Prompt --> Normalize1["Normalize: toLowerCase()"]
    Keywords --> Normalize2["Normalize: toLowerCase()"]
    
    Normalize1 --> Check["Check each keyword"]
    Normalize2 --> Check
    
    Check --> Match1{["Prompt includes keyword?"]}
    Match1 -->|Yes| Score1["Increment keyword score"]
    Match1 -->|No| Next["Try next keyword"]
    
    Score1 --> Phase2["Proceed to Phase 2"]
    Next --> Phase2
```

#### Phase 2: Path Pattern Matching

```mermaid
flowchart TD
    Context["Current File Path"]
    Patterns["skill.triggers.pathPatterns"]
    
    Context --> Files["Get file context"]
    Files --> Compare["For each pattern"]
    Patterns --> Compare
    
    Compare --> Glob["Glob match using minimatch"]
    Glob --> Match2{["Pattern matches file?"]}
    
    Match2 -->|Yes| Score2["Increment path score"]
    Match2 -->|No| NextPattern["Try next pattern"]
    
    Score2 --> Combine["Combine scores"]
    NextPattern --> Combine
    
    Combine --> Threshold{["Total score > threshold?"]}
    Threshold -->|Yes| Suggest["Suggest skill"]
    Threshold -->|No| Skip["Skip skill"]
```

**Sources:** [.claude/hooks/README.md:26-29](), [README.md:207-212]()

### Complete Example: Backend Skill Configuration

```json
{
  "skills": [
    {
      "name": "backend-dev-guidelines",
      "triggers": {
        "keywords": [
          "backend",
          "api",
          "routes",
          "controllers",
          "services",
          "repository",
          "middleware",
          "error handling",
          "async",
          "prisma",
          "database",
          "validation"
        ],
        "pathPatterns": [
          "backend/**/*.ts",
          "services/**/*.ts",
          "src/api/**/*.ts",
          "src/controllers/**/*.ts",
          "src/routes/**/*.ts"
        ]
      }
    }
  ]
}
```

**Key considerations:**
- Keywords should be lowercase for case-insensitive matching
- Path patterns use glob syntax (`**` for recursive, `*` for single level)
- More keywords increase activation sensitivity
- More specific path patterns reduce false positives

**Sources:** [README.md:73-80](), [.claude/hooks/README.md:26-34]()

---

## Common Configuration Patterns

### Monorepo Path Pattern Customization

For monorepo structures, path patterns must match the actual directory layout:

#### Packages-based Monorepo

```json
{
  "pathPatterns": [
    "packages/*/src/**/*.ts",
    "packages/api/src/**/*.ts",
    "packages/web/src/**/*.tsx"
  ]
}
```

#### Apps-based Monorepo (Nx/Turborepo)

```json
{
  "pathPatterns": [
    "apps/*/src/**/*.ts",
    "apps/backend/src/**/*.ts",
    "libs/shared/src/**/*.ts"
  ]
}
```

#### Flat Services Structure

```json
{
  "pathPatterns": [
    "frontend/src/**/*.tsx",
    "backend/src/**/*.ts",
    "api/src/**/*.ts"
  ]
}
```

**Sources:** [README.md:267-289](), [.claude/hooks/CONFIG.md:72-80]()

### Selective Hook Registration

Not all projects need all hooks. Common configurations:

#### Minimal Configuration (Skill Activation Only)

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ]
  }
}
```

**Use when:** You only want skill auto-activation without validation or tracking.

#### Standard Configuration (Activation + Tracking)

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

**Use when:** You want skill activation plus file change tracking for context management.

#### Full Configuration (All Features)

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/trigger-build-resolver.sh"
          }
        ]
      }
    ]
  }
}
```

**⚠️ Warning:** Stop hooks require heavy customization for service names and monorepo structure. See [Optional Hooks](#3.2).

**Sources:** [.claude/hooks/CONFIG.md:221-302](), [README.md:238-261]()

---

## Configuration Integration Flow

The following diagram shows how both configuration files integrate with the hook and skill systems:

```mermaid
graph TB
    subgraph "Configuration Files"
        SettingsJSON["settings.json"]
        SkillRulesJSON["skill-rules.json"]
    end
    
    subgraph "Runtime Events"
        UserPrompt["UserPromptSubmit Event"]
        PostTool["PostToolUse Event"]
        StopEvent["Stop Event"]
    end
    
    subgraph "Hook Scripts"
        SAP["skill-activation-prompt.sh"]
        SAPTS["skill-activation-prompt.ts"]
        PTUT["post-tool-use-tracker.sh"]
        TSC["tsc-check.sh"]
        TBR["trigger-build-resolver.sh"]
    end
    
    subgraph "Skills Directory"
        BackendSkill["backend-dev-guidelines/"]
        FrontendSkill["frontend-dev-guidelines/"]
        OtherSkills["Other Skills..."]
    end
    
    subgraph "Cache System"
        TscCache[".claude/tsc-cache/"]
    end
    
    SettingsJSON --> UserPrompt
    SettingsJSON --> PostTool
    SettingsJSON --> StopEvent
    
    UserPrompt --> SAP
    SAP --> SAPTS
    SAPTS --> SkillRulesJSON
    SkillRulesJSON --> BackendSkill
    SkillRulesJSON --> FrontendSkill
    SkillRulesJSON --> OtherSkills
    
    PostTool --> PTUT
    PTUT --> TscCache
    
    StopEvent --> TSC
    StopEvent --> TBR
    TSC --> TscCache
    TBR --> TscCache
```

**Key integration points:**

1. **settings.json** registers hooks with event types
2. **skill-rules.json** is read by `skill-activation-prompt.ts` at runtime
3. **PostToolUse hooks** write to cache for Stop hooks to read
4. **Stop hooks** read cache to determine what to validate

**Sources:** [.claude/hooks/README.md:1-164](), [README.md:204-212]()

---

## Validation and Troubleshooting

### JSON Schema Validation

Both configuration files must be valid JSON. Common syntax errors:

| Error | Cause | Fix |
|-------|-------|-----|
| `Unexpected token }` | Trailing comma in array/object | Remove last comma before `}` or `]` |
| `Unexpected token "` | Unescaped backslash in path | Use forward slashes or escape: `\\` |
| `Expected property name` | Missing quotes around key | Add quotes: `"hooks"` not `hooks` |
| `Unexpected end of JSON` | Missing closing brace | Add missing `}` or `]` |

### Hook Registration Validation

Verify hooks are registered correctly:

```bash
# Check settings.json syntax
cat .claude/settings.json | python -m json.tool

# Verify hook scripts exist and are executable
ls -la .claude/hooks/*.sh | grep rwx

# Test hook execution manually
.claude/hooks/skill-activation-prompt.sh
```

**Sources:** [.claude/hooks/README.md:156-162](), [.claude/hooks/CONFIG.md:327-334]()

### Skill Rules Validation

Common issues with `skill-rules.json`:

#### Issue: Skills Never Activate

**Diagnosis:**
```bash
# Check if skill directory exists
ls -la .claude/skills/

# Verify skill name matches directory name
cat .claude/skill-rules.json | grep "name"
```

**Common causes:**
- Skill `name` doesn't match directory name
- Path patterns don't match actual file structure
- Keywords too specific (user never types them)

#### Issue: Skills Activate Too Often

**Solution:** Make path patterns more specific

```json
{
  "pathPatterns": [
    "backend/**/*.ts",           // TOO BROAD
    "backend/src/services/**/*.ts"  // MORE SPECIFIC
  ]
}
```

**Sources:** [.claude/hooks/CONFIG.md:335-378]()

### Path Pattern Testing

Test path patterns match correctly:

```bash
# Install minimatch for pattern testing
npm install -g minimatch

# Test a pattern
minimatch-cli "backend/src/services/userService.ts" "backend/**/*.ts"
# Output: true

# Test multiple patterns
for pattern in "backend/**/*.ts" "src/**/*.ts"; do
  minimatch-cli "backend/src/userService.ts" "$pattern"
done
```

**Sources:** [README.md:267-289]()

### Hook Execution Debugging

Add debug output to hooks for troubleshooting:

```bash
# In any hook script, add at the top:
set -x  # Enable bash debug mode

# Or add specific debug lines:
echo "DEBUG: CLAUDE_PROJECT_DIR=$CLAUDE_PROJECT_DIR" >&2
echo "DEBUG: Current file: $file_path" >&2
```

View debug output in Claude Code's console/logs.

**Sources:** [.claude/hooks/CONFIG.md:366-380]()

---

## Configuration File Relationships

```mermaid
graph TB
    User["Developer"]
    
    subgraph "Project Root"
        Settings[".claude/settings.json"]
        SkillRules[".claude/skill-rules.json"]
    end
    
    subgraph "Hooks System"
        HookScripts[".claude/hooks/*.sh"]
        HookTS[".claude/hooks/*.ts"]
    end
    
    subgraph "Skills System"
        SkillDirs[".claude/skills/*/"]
        SkillMD["SKILL.md files"]
        Resources["resources/*.md files"]
    end
    
    User -->|"Configures"| Settings
    User -->|"Customizes"| SkillRules
    
    Settings -->|"Registers"| HookScripts
    HookScripts -->|"Executes"| HookTS
    HookTS -->|"Reads"| SkillRules
    SkillRules -->|"References"| SkillDirs
    SkillDirs --> SkillMD
    SkillDirs --> Resources
    
    HookTS -->|"Suggests"| SkillMD
    User -->|"Loads when needed"| Resources
```

**Configuration hierarchy:**
1. `settings.json` defines *when* hooks run
2. Hooks execute and read `skill-rules.json`
3. `skill-rules.json` defines *which* skills to suggest
4. Skills are loaded from `.claude/skills/` directory

**Sources:** [README.md:1-360](), [.claude/hooks/README.md:1-164]()

---

# Page: Error Detection and Resolution Workflow

# Error Detection and Resolution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/auto-error-resolver.md](.claude/agents/auto-error-resolver.md)
- [.claude/hooks/post-tool-use-tracker.sh](.claude/hooks/post-tool-use-tracker.sh)
- [.claude/hooks/trigger-build-resolver.sh](.claude/hooks/trigger-build-resolver.sh)
- [.claude/hooks/tsc-check.sh](.claude/hooks/tsc-check.sh)

</details>



## Purpose and Scope

This document describes the complete error detection and resolution pipeline that runs automatically when files are edited in the Claude Code Infrastructure. The workflow consists of four sequential phases: (1) file tracking via `post-tool-use-tracker`, (2) TypeScript validation via `tsc-check`, (3) build error detection via `trigger-build-resolver`, and (4) automatic fixing via `auto-error-resolver` agent. This system ensures that TypeScript errors are caught immediately and resolved systematically.

For information about the hook system architecture and event types, see [Hooks System](#3). For details on individual hooks, see [Essential Hooks](#3.1) and [Optional Hooks](#3.2). For agent-specific documentation, see [Agents System](#5).

---

## Sequential Workflow Overview

**Diagram: Complete Error Detection and Resolution Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant PostTool as post-tool-use-tracker.sh
    participant Cache as .claude/tsc-cache/
    participant TscCheck as tsc-check.sh
    participant BuildRes as trigger-build-resolver.sh
    participant AutoErr as auto-error-resolver
    
    rect rgb(240, 240, 240)
        Note over User,Cache: PHASE 1: File Tracking (PostToolUse Event)
        User->>Claude: Edit files in backend/api/users.ts
        Claude->>PostTool: PostToolUse event triggered
        PostTool->>PostTool: detect_repo() extracts "backend"
        PostTool->>PostTool: get_tsc_command() determines "npx tsc --noEmit"
        PostTool->>PostTool: get_build_command() determines "npm run build"
        PostTool->>Cache: Write edited-files.log
        PostTool->>Cache: Write affected-repos.txt
        PostTool->>Cache: Write commands.txt
    end
    
    rect rgb(240, 240, 240)
        Note over User,Cache: PHASE 2: TypeScript Validation (Stop Event)
        User->>Claude: Click Stop button
        Claude->>TscCheck: Stop event triggered
        TscCheck->>Cache: Read affected-repos.txt
        TscCheck->>TscCheck: get_tsc_command() for each repo
        TscCheck->>TscCheck: Run "npx tsc --noEmit"
        alt Errors Found
            TscCheck->>Cache: Write last-errors.txt
            TscCheck->>Cache: Write tsc-commands.txt
            TscCheck->>Claude: Exit code 1 (blocks Stop)
            Claude->>User: Display error preview
        else No Errors
            TscCheck->>Claude: Exit code 0 (allows Stop)
        end
    end
    
    rect rgb(240, 240, 240)
        Note over User,BuildRes: PHASE 3: Build Error Detection (Stop Event)
        Claude->>BuildRes: Stop event triggered (parallel)
        BuildRes->>BuildRes: Check git status in 10 services
        BuildRes->>BuildRes: Detect changed services
        alt Changes Detected
            BuildRes->>AutoErr: Invoke build-error-resolver agent
        else No Changes
            BuildRes->>Claude: Skip (no action needed)
        end
    end
    
    rect rgb(240, 240, 240)
        Note over AutoErr,Cache: PHASE 4: Automatic Resolution
        AutoErr->>Cache: Read last-errors.txt
        AutoErr->>Cache: Read tsc-commands.txt
        AutoErr->>AutoErr: Analyze error patterns
        AutoErr->>AutoErr: Group by type (imports, types, etc.)
        loop Fix Errors
            AutoErr->>Claude: Edit/MultiEdit to fix issues
            AutoErr->>AutoErr: Run tsc command for verification
            alt Errors Remain
                AutoErr->>AutoErr: Continue fixing
            else All Fixed
                AutoErr->>User: Report success
            end
        end
    end
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/tsc-check.sh:1-173](), [.claude/hooks/trigger-build-resolver.sh:1-79](), [.claude/agents/auto-error-resolver.md:1-97]()

---

## Phase 1: Post-Tool File Tracking

The `post-tool-use-tracker.sh` hook executes after every `Edit`, `MultiEdit`, or `Write` tool operation. It builds a session cache that later phases use for validation and error resolution.

### Trigger Conditions

The hook processes only file modification tools and skips markdown files:

```
- Triggered by: Edit, MultiEdit, Write tools
- Skipped: Markdown files (.md, .markdown)
- Event type: PostToolUse
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:18-26]()

### Repository Detection

The `detect_repo()` function extracts the repository identifier from the file path:

**Diagram: Repository Detection Logic**

```mermaid
flowchart TD
    FilePath["File Path<br/>(e.g., backend/api/users.ts)"]
    RemoveRoot["Remove project root"]
    ExtractFirst["Extract first directory"]
    
    FilePath --> RemoveRoot
    RemoveRoot --> ExtractFirst
    
    ExtractFirst --> CheckPattern{Match Pattern?}
    
    CheckPattern -->|"frontend|client|web|app|ui"| ReturnFrontend["Return repo name"]
    CheckPattern -->|"backend|server|api|src|services"| ReturnBackend["Return repo name"]
    CheckPattern -->|"database|prisma|migrations"| ReturnDB["Return repo name"]
    CheckPattern -->|"packages"| ExtractPackage["Extract packages/{name}"]
    CheckPattern -->|"examples"| ExtractExample["Extract examples/{name}"]
    CheckPattern -->|"Root file"| ReturnRoot["Return 'root'"]
    CheckPattern -->|"Other"| ReturnUnknown["Return 'unknown'"]
    
    ExtractPackage --> ReturnPackage["Return 'packages/package-name'"]
    ExtractExample --> ReturnExample["Return 'examples/example-name'"]
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:32-85]()

### Build Command Discovery

The hook automatically determines build commands by inspecting project structure:

| Detection Method | Command Output | Precedence |
|-----------------|----------------|------------|
| Check `package.json` for `"build"` script | `cd {repo} && {pm} build` | Primary |
| Check for lock files | pnpm (pnpm-lock.yaml) > npm (package-lock.json) > yarn (yarn.lock) | Package manager |
| Check for Prisma schema | `cd {repo} && npx prisma generate` | Database repos |
| No build script found | Empty string | Fallback |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:87-120]()

### TSC Command Discovery

The `get_tsc_command()` function determines the TypeScript compilation command:

**Diagram: TSC Command Detection Flow**

```mermaid
flowchart TD
    Start["Check repository"]
    CheckTsconfig{tsconfig.json<br/>exists?}
    
    Start --> CheckTsconfig
    
    CheckTsconfig -->|Yes| CheckApp{tsconfig.app.json<br/>exists?}
    CheckTsconfig -->|No| ReturnEmpty["Return empty string"]
    
    CheckApp -->|Yes| ReturnApp["npx tsc --project tsconfig.app.json --noEmit"]
    CheckApp -->|No| ReturnStandard["npx tsc --noEmit"]
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:122-141]()

### Cache Structure

The hook creates a session-specific cache directory at `.claude/tsc-cache/{session_id}/`:

| File | Format | Purpose |
|------|--------|---------|
| `edited-files.log` | `{timestamp}:{file_path}:{repo}` | Log of all edited files |
| `affected-repos.txt` | One repo per line | Unique list of changed repos |
| `commands.txt` | `{repo}:build:{command}` or `{repo}:tsc:{command}` | Cached build/tsc commands |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:28-175]()

---

## Phase 2: TypeScript Validation

The `tsc-check.sh` hook runs on Stop events and validates TypeScript compilation for all affected repositories.

### Execution Context

```
Event: Stop (user clicks stop button)
Priority: Runs before trigger-build-resolver
Behavior: Can BLOCK the Stop event with exit code 1
```

**Sources:** [.claude/hooks/tsc-check.sh:1-10]()

### Repository Identification

The hook extracts repository names from file paths using patterns specific to the project structure:

**Diagram: Repo Identification in tsc-check**

```mermaid
flowchart LR
    ToolInput["Tool Input<br/>(Write/Edit/MultiEdit)"]
    ExtractPaths["Extract file_path(s)"]
    FilterTS["Filter .ts/.tsx/.js/.jsx files"]
    
    ToolInput --> ExtractPaths
    ExtractPaths --> FilterTS
    
    FilterTS --> GetRepo["get_repo_for_file()"]
    
    GetRepo --> CheckMatch{Matches known<br/>repo pattern?}
    
    CheckMatch -->|Yes| KnownRepos["email, exports, form,<br/>frontend, projects,<br/>uploads, users,<br/>utilities, events,<br/>database"]
    CheckMatch -->|No| Skip["Skip (empty string)"]
    
    KnownRepos --> Collect["Collect unique repos<br/>for validation"]
```

**Sources:** [.claude/hooks/tsc-check.sh:18-34](), [.claude/hooks/tsc-check.sh:83-101]()

### TSC Command Detection

The `get_tsc_command()` function determines the correct TypeScript configuration:

| Configuration File | Command | Use Case |
|-------------------|---------|----------|
| `tsconfig.app.json` | `npx tsc --project tsconfig.app.json --noEmit` | Vite/React projects |
| `tsconfig.build.json` | `npx tsc --project tsconfig.build.json --noEmit` | Build-specific config |
| `tsconfig.json` with references | `npx tsc --build --noEmit` | Project references setup |
| `tsconfig.json` (standard) | `npx tsc --noEmit` | Default TypeScript projects |

**Sources:** [.claude/hooks/tsc-check.sh:36-60]()

### Validation Loop

**Diagram: TypeScript Validation Process**

```mermaid
flowchart TD
    Start["tsc-check triggered"]
    CollectRepos["Collect repos from modified TS/JS files"]
    
    Start --> CollectRepos
    CollectRepos --> HasRepos{Repos to check?}
    
    HasRepos -->|No| Exit0["Exit 0 (allow Stop)"]
    HasRepos -->|Yes| Loop["For each repo"]
    
    Loop --> GetCmd["Get or cache TSC command"]
    GetCmd --> RunTsc["Run TSC command"]
    
    RunTsc --> CheckErrors{Exit code != 0<br/>OR contains<br/>'error TS'?}
    
    CheckErrors -->|Yes| RecordError["Increment ERROR_COUNT<br/>Append to ERROR_OUTPUT<br/>Add to FAILED_REPOS"]
    CheckErrors -->|No| OutputOK["Output ✅ OK"]
    
    RecordError --> NextRepo{More repos?}
    OutputOK --> NextRepo
    
    NextRepo -->|Yes| Loop
    NextRepo -->|No| CheckCount{ERROR_COUNT > 0?}
    
    CheckCount -->|Yes| SaveCache["Save to cache:<br/>- last-errors.txt<br/>- affected-repos.txt<br/>- tsc-commands.txt"]
    CheckCount -->|No| Exit0b["Exit 0 (allow Stop)"]
    
    SaveCache --> OutputError["Output error preview to stderr"]
    OutputError --> Exit1["Exit 1 (BLOCK Stop)"]
```

**Sources:** [.claude/hooks/tsc-check.sh:62-166]()

### Error Caching

When TypeScript errors are detected, the hook saves detailed information for the auto-error-resolver agent:

**Cache Files Written:**

| File | Content | Purpose |
|------|---------|---------|
| `last-errors.txt` | Full TSC output with error messages | Complete error context |
| `affected-repos.txt` | Space-separated list of failed repos | Target repositories |
| `tsc-commands.txt` | `{repo}: {tsc_command}` per line | Verification commands |

**Sources:** [.claude/hooks/tsc-check.sh:133-143]()

### Blocking Behavior

The hook uses exit code 1 to make errors visible and prevent the Stop event from completing:

```
Exit 0: TypeScript validation passed → Stop event continues
Exit 1: TypeScript errors found → Stop event BLOCKED → stderr output visible
```

The stderr output includes:
- Error count and affected repos
- Instruction to use `auto-error-resolver` agent
- Preview of first 10 errors
- "WE DO NOT LEAVE A MESS BEHIND" message

**Sources:** [.claude/hooks/tsc-check.sh:145-164]()

---

## Phase 3: Build Error Detection

The `trigger-build-resolver.sh` hook runs on Stop events in parallel with `tsc-check` and monitors git status for changes in specific service directories.

### Service Directory Configuration

The hook checks a hardcoded list of 10 service directories:

```bash
services_dirs=("email" "exports" "form" "frontend" "projects" 
               "uploads" "users" "utilities" "events" "database")
```

This configuration is **monorepo-specific** and requires customization for other project structures.

**Sources:** [.claude/hooks/trigger-build-resolver.sh:12-13]()

### Git Status Monitoring

**Diagram: Service Change Detection**

```mermaid
flowchart TD
    Start["trigger-build-resolver.sh triggered"]
    InitArray["Initialize services_with_changes[]"]
    
    Start --> InitArray
    InitArray --> Loop["For each service in services_dirs"]
    
    Loop --> CheckDir{Directory exists<br/>AND .git exists?}
    
    CheckDir -->|No| SkipService["Log: Not a git repo<br/>Continue to next"]
    CheckDir -->|Yes| ChangeDir["cd into service directory"]
    
    ChangeDir --> GitStatus["Run: git status --porcelain"]
    
    GitStatus --> HasChanges{Output<br/>non-empty?}
    
    HasChanges -->|Yes| AddService["Add service to<br/>services_with_changes[]"]
    HasChanges -->|No| LogNoChanges["Log: No changes"]
    
    AddService --> NextService{More services?}
    LogNoChanges --> NextService
    SkipService --> NextService
    
    NextService -->|Yes| Loop
    NextService -->|No| CheckArray{services_with_changes<br/>count > 0?}
    
    CheckArray -->|Yes| InvokeAgent["Invoke build-error-resolver agent<br/>with service list"]
    CheckArray -->|No| Exit0["Log: No changes<br/>Exit 0"]
    
    InvokeAgent --> TryCommand["Try: claude --agent build-error-resolver"]
    TryCommand --> CheckSuccess{Success?}
    
    CheckSuccess -->|No| AltCommand["Try: claude chat with agent instruction"]
    CheckSuccess -->|Yes| Exit0b["Exit 0"]
    AltCommand --> Exit0b
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:17-76]()

### Agent Invocation

The hook attempts to invoke the `build-error-resolver` agent using the Claude CLI:

```bash
# Primary attempt: Direct agent invocation
claude --agent build-error-resolver <<EOF
Build and fix errors in these specific services only: ${services_list}

Focus on these services in the monorepo structure. 
Each service has its own build process.
EOF

# Fallback: Alternative syntax
claude chat "Use the build-error-resolver agent to build and fix errors in: ${services_list}"
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:54-71]()

### Debug Logging

All execution details are logged to `/tmp/claude-hook-debug.log`:

```
- Hook trigger timestamp
- Arguments and stdin content
- CLAUDE_PROJECT_DIR value
- Each service directory check result
- Git status output for changed services
- Agent invocation attempts and exit codes
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:2-78]()

---

## Phase 4: Automatic Error Resolution

The `auto-error-resolver` agent reads cached error information and systematically fixes TypeScript compilation errors.

### Agent Configuration

```yaml
name: auto-error-resolver
description: Automatically fix TypeScript compilation errors
tools: Read, Write, Edit, MultiEdit, Bash
```

**Sources:** [.claude/agents/auto-error-resolver.md:1-5]()

### Cache Reading

The agent reads three key files from the tsc-cache directory:

**Diagram: Cache File Usage**

```mermaid
flowchart LR
    Agent["auto-error-resolver agent"]
    
    Agent --> ReadErrors["Read: ~/.claude/tsc-cache/{session_id}/<br/>last-errors.txt"]
    Agent --> ReadRepos["Read: ~/.claude/tsc-cache/{session_id}/<br/>affected-repos.txt"]
    Agent --> ReadCommands["Read: ~/.claude/tsc-cache/{session_id}/<br/>tsc-commands.txt"]
    
    ReadErrors --> ErrorInfo["Full TypeScript error output<br/>with file paths and line numbers"]
    ReadRepos --> RepoList["List of repositories<br/>that failed validation"]
    ReadCommands --> CmdMap["TSC command per repository<br/>for verification"]
    
    ErrorInfo --> Analyze["Analyze errors"]
    RepoList --> Analyze
    CmdMap --> Verify["Verify fixes"]
```

**Sources:** [.claude/agents/auto-error-resolver.md:11-14]()

### Error Analysis Strategy

The agent groups errors by type and prioritizes based on cascading effects:

| Priority | Error Type | Rationale |
|----------|-----------|-----------|
| 1 | Missing imports | May cause type resolution failures |
| 2 | Missing dependencies | Required for import resolution |
| 3 | Type mismatches | Core TypeScript errors |
| 4 | Property errors | Often caused by incorrect types |
| 5 | Other issues | Remaining problems |

**Sources:** [.claude/agents/auto-error-resolver.md:22-31]()

### Fix Patterns

**Common Error Patterns and Resolutions:**

| Error Pattern | Fix Strategy | Example |
|--------------|--------------|---------|
| `Cannot find module` | Verify import path, check module existence, install missing packages | Correct relative paths, add to package.json |
| `Type 'X' is not assignable to type 'Y'` | Check function signatures, verify interface implementations, add type annotations | Update type definitions |
| `Property 'X' does not exist on type 'Y'` | Check for typos, verify object structure, add missing properties to interfaces | Extend interface or correct property name |

**Sources:** [.claude/agents/auto-error-resolver.md:38-54]()

### Verification Loop

**Diagram: Fix and Verify Cycle**

```mermaid
flowchart TD
    Start["Agent reads error cache"]
    GroupErrors["Group errors by type:<br/>1. Imports<br/>2. Dependencies<br/>3. Type mismatches<br/>4. Property errors"]
    
    Start --> GroupErrors
    GroupErrors --> SelectError["Select next error to fix"]
    
    SelectError --> AnalyzeError["Analyze error:<br/>- File path and line number<br/>- Error message<br/>- Context"]
    
    AnalyzeError --> DetermineStrategy["Determine fix strategy"]
    
    DetermineStrategy --> ApplyFix["Apply fix:<br/>- Edit for single file<br/>- MultiEdit for similar issues<br/>across multiple files"]
    
    ApplyFix --> GetTscCmd["Get TSC command from<br/>tsc-commands.txt"]
    
    GetTscCmd --> RunVerify["Run TSC command for verification"]
    
    RunVerify --> CheckResult{TypeScript<br/>errors remain?}
    
    CheckResult -->|Yes| MoreErrors{Different<br/>errors than before?}
    CheckResult -->|No| AllFixed{More errors<br/>in queue?}
    
    MoreErrors -->|Yes| ProgressMade["Log progress<br/>Continue fixing"]
    MoreErrors -->|No| InvestigateIssue["Investigate why fix didn't work"]
    
    ProgressMade --> SelectError
    InvestigateIssue --> SelectError
    
    AllFixed -->|Yes| SelectError
    AllFixed -->|No| ReportSuccess["Report completion:<br/>Summary of fixes applied"]
```

**Sources:** [.claude/agents/auto-error-resolver.md:8-36](), [.claude/agents/auto-error-resolver.md:63-96]()

### Service Log Integration

For projects using PM2 process management, the agent can check runtime logs:

```bash
# Real-time logs
pm2 logs [service-name]

# Last 100 lines
pm2 logs [service-name] --lines 100

# Error logs
tail -n 50 [service]/logs/[service]-error.log
```

Monitored services: `frontend`, `form`, `email`, `users`, `projects`, `uploads`

**Sources:** [.claude/agents/auto-error-resolver.md:16-20]()

### Guidelines for Quality Fixes

The agent follows strict principles:

```
✓ ALWAYS verify fixes by running the correct TSC command
✓ Fix the root cause over adding @ts-ignore
✓ Create proper type definitions when types are missing
✓ Keep fixes minimal and focused on the errors
✗ Don't refactor unrelated code
```

**Sources:** [.claude/agents/auto-error-resolver.md:56-61]()

---

## Cache Directory Structure

The complete cache structure created by the workflow:

```
$HOME/.claude/tsc-cache/
└── {session_id}/
    ├── edited-files.log              # Created by: post-tool-use-tracker
    │   Format: {timestamp}:{file_path}:{repo}
    │
    ├── affected-repos.txt            # Created by: post-tool-use-tracker & tsc-check
    │   Format: One repo per line
    │
    ├── commands.txt                  # Created by: post-tool-use-tracker
    │   Format: {repo}:build:{command} or {repo}:tsc:{command}
    │
    ├── last-errors.txt              # Created by: tsc-check
    │   Format: Full TypeScript error output
    │
    ├── tsc-commands.txt             # Created by: tsc-check
    │   Format: {repo}: {tsc_command}
    │
    └── {repo}-tsc-cmd.cache         # Created by: tsc-check (one per repo)
        Format: Single line with cached TSC command
```

**Cleanup:** Cache directories older than 7 days are automatically removed.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:28-175](), [.claude/hooks/tsc-check.sh:9-171](), [.claude/agents/auto-error-resolver.md:11-14]()

---

## Integration with Hook System

### Event Mapping in settings.json

The workflow hooks are mapped to specific events:

```json
{
  "hooks": {
    "UserPromptSubmit": [".claude/hooks/skill-activation-prompt.sh"],
    "PostToolUse": [".claude/hooks/post-tool-use-tracker.sh"],
    "Stop": [
      ".claude/hooks/tsc-check.sh",
      ".claude/hooks/trigger-build-resolver.sh"
    ]
  }
}
```

**Execution order on Stop event:**
1. `tsc-check.sh` runs first (can block with exit code 1)
2. `trigger-build-resolver.sh` runs in parallel
3. Both complete before Stop event proceeds (unless blocked)

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-5](), [.claude/hooks/tsc-check.sh:1-10](), [.claude/hooks/trigger-build-resolver.sh:1-6]()

### Customization Requirements

| Component | Customization Level | Reason |
|-----------|-------------------|--------|
| `post-tool-use-tracker.sh` | Minimal | Generic repository patterns work for most projects |
| `tsc-check.sh` | Moderate | May need to adjust known repo list at lines 26-29 |
| `trigger-build-resolver.sh` | Heavy | Hardcoded service list (line 13) is monorepo-specific |
| `auto-error-resolver.md` | None | Reads cache files generically |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:43-84](), [.claude/hooks/tsc-check.sh:25-30](), [.claude/hooks/trigger-build-resolver.sh:12-13]()

---

## Example Workflow Execution

**Complete workflow for a file edit:**

| Step | Component | Action | Output |
|------|-----------|--------|--------|
| 1 | User | Edit `backend/api/users.ts` | File modified |
| 2 | `post-tool-use-tracker.sh` | Detect repo: `backend` | Cache updated |
| 3 | `post-tool-use-tracker.sh` | Determine TSC: `npx tsc --noEmit` | `commands.txt` written |
| 4 | User | Click Stop button | Stop event triggered |
| 5 | `tsc-check.sh` | Read cache, run `npx tsc --noEmit` | Find 3 errors in `backend` |
| 6 | `tsc-check.sh` | Save errors to `last-errors.txt` | Exit code 1 (BLOCKED) |
| 7 | Claude | Display error preview in UI | User sees errors |
| 8 | `trigger-build-resolver.sh` | Check git status in 10 services | Detect changes in `backend` |
| 9 | `trigger-build-resolver.sh` | Invoke `build-error-resolver` agent | Agent starts |
| 10 | `auto-error-resolver` | Read `last-errors.txt` | Parse 3 TypeScript errors |
| 11 | `auto-error-resolver` | Fix missing import | Edit file |
| 12 | `auto-error-resolver` | Fix type mismatch | Edit file |
| 13 | `auto-error-resolver` | Fix property error | Edit file |
| 14 | `auto-error-resolver` | Run `npx tsc --noEmit` for verification | No errors found |
| 15 | `auto-error-resolver` | Report success | Workflow complete |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/tsc-check.sh:1-173](), [.claude/hooks/trigger-build-resolver.sh:1-79](), [.claude/agents/auto-error-resolver.md:1-97]()