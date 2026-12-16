<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page Layered Architecture · fetched 2026-11-19 -->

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

