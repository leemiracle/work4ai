<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 4 Skills System · fetched 2026-11-19 -->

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

