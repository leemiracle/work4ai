<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 2 Core Concepts · fetched 2026-11-19 -->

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

