<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page Sentry and Monitoring · fetched 2026-11-19 -->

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

