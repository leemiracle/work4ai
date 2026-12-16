<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page Database Patterns · fetched 2026-11-19 -->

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

