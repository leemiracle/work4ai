<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page Complete Examples · fetched 2026-11-19 -->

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

