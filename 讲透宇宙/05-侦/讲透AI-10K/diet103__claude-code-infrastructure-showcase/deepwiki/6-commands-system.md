<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 6 Commands System · fetched 2026-11-19 -->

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

