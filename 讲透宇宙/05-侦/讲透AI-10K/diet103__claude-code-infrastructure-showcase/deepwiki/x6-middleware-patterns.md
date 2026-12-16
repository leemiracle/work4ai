<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page Middleware Patterns · fetched 2026-11-19 -->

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

