<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page Async and Error Handling · fetched 2026-11-19 -->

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

