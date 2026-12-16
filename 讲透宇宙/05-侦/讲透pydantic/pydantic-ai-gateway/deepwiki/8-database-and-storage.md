<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 8 Database and Storage · fetched 2026-11-25 -->

# Database and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/db.ts](gateway/src/db.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This document describes the database and storage infrastructure of the Pydantic AI Gateway, including the D1 database schema for persistent data, the KV store for high-performance caching, and the abstraction layers (`KeysDb` and `LimitDb`) that provide type-safe database access.

**Scope**: This page covers the storage layer architecture, database schemas, and caching strategies. For information about how spending limits are enforced at the request level, see [Rate Limiting and Spending Limits](#4.3). For details on authentication flows that use these storage systems, see [Authentication System](#4.2). For the specific implementation details of database tables and queries, see [D1 Database Schema](#8.1).

---

## Storage Architecture Overview

The gateway uses a two-tier storage architecture combining Cloudflare's D1 (SQLite) database for persistent data with KV (key-value) store for high-performance caching. This hybrid approach balances consistency requirements with performance needs.

### Two-Tier Storage Model

```mermaid
graph TB
    subgraph "Client Request Flow"
        Request["Client Request"]
    end
    
    subgraph "Storage Layer"
        KV["KVNamespace<br/>High-speed cache"]
        D1["D1Database<br/>Persistent SQLite"]
        
        subgraph "Abstraction APIs"
            KeysDb["KeysDb<br/>abstract class"]
            KeysDbD1["KeysDbD1<br/>extends KeysDb"]
            LimitDb["LimitDb<br/>abstract class"]
            LimitDbD1["LimitDbD1<br/>extends LimitDb"]
        end
    end
    
    subgraph "Data Types"
        APIKeysCache["API Key Info<br/>apiKeyAuth:v:key"]
        ProjectState["Project State<br/>projectState:v:id"]
        GCPAuthCache["GCP OAuth Tokens<br/>gcp-auth:hash"]
        
        SpendTable["spend table<br/>Cost tracking"]
        KeyStatusTable["keyStatus table<br/>Key state"]
    end
    
    Request --> KeysDb
    Request --> LimitDb
    
    KeysDb --> KeysDbD1
    KeysDbD1 --> D1
    KeysDbD1 -.reads.-> KV
    
    LimitDb --> LimitDbD1
    LimitDbD1 --> D1
    
    KV --> APIKeysCache
    KV --> ProjectState
    KV --> GCPAuthCache
    
    D1 --> SpendTable
    D1 --> KeyStatusTable
```

**Sources**: [gateway/src/db.ts:1-292](), [gateway/src/auth.ts:1-128](), [gateway/limits-schema.sql:1-25]()

### Storage Responsibilities

| Component | Storage System | Purpose | Consistency |
|-----------|---------------|---------|-------------|
| API Key Information | KV Cache + D1 | Cache authenticated API key data with project state validation | Eventually consistent (30-day TTL) |
| Spending Limits | D1 | Track and enforce hierarchical spending limits across projects, users, and keys | Strongly consistent |
| Key Status | D1 | Store temporary key state changes (disabled, rate-limited) with expiration | Strongly consistent |
| Project State | KV | Invalidation token for project-level cache busting | Eventually consistent |
| GCP OAuth Tokens | KV | Cache Google Cloud Platform access tokens | Eventually consistent (50-minute TTL) |

**Sources**: [gateway/src/auth.ts:6-88](), [gateway/src/db.ts:1-46](), [gateway/src/providers/google/auth.ts:1-113]()

---

## Database Abstraction Layer

The gateway defines abstract base classes (`KeysDb` and `LimitDb`) that provide a clean interface for database operations, with concrete implementations (`KeysDbD1` and `LimitDbD1`) for Cloudflare D1.

### KeysDb Architecture

```mermaid
graph TB
    subgraph "Abstract Layer"
        KeysDb["KeysDb<br/>abstract class"]
        getApiKey["getApiKey(key: string)<br/>Promise&lt;ApiKeyInfo | null&gt;"]
        disableKey["disableKey(id, reason,<br/>newStatus, expirationTtl)<br/>Promise&lt;void&gt;"]
    end
    
    subgraph "D1 Implementation"
        KeysDbD1["KeysDbD1<br/>extends KeysDb"]
        constructor["constructor(db: D1Database)"]
        getDbKeyStatus["getDbKeyStatus(keyId)<br/>Promise&lt;KeyStatus | undefined&gt;"]
        disableKeyImpl["disableKey implementation<br/>INSERT INTO keyStatus"]
    end
    
    subgraph "Database"
        D1DB["D1Database instance"]
        keyStatusTable["keyStatus table<br/>(id, status, expiresAt)"]
    end
    
    KeysDb --> getApiKey
    KeysDb --> disableKey
    
    KeysDbD1 --> KeysDb
    KeysDbD1 --> constructor
    KeysDbD1 --> getDbKeyStatus
    KeysDbD1 --> disableKeyImpl
    
    constructor --> D1DB
    getDbKeyStatus --> D1DB
    disableKeyImpl --> D1DB
    D1DB --> keyStatusTable
```

**Sources**: [gateway/src/db.ts:3-46]()

The `KeysDb` abstract class defines two core operations:

- **`getApiKey(key: string)`**: Retrieves complete API key information including project, user, status, and spending limits. This method must be implemented by the concrete database class.
- **`disableKey(id, reason, newStatus, expirationTtl?)`**: Updates a key's status in the database, optionally with a TTL for temporary status changes.

The `KeysDbD1` implementation [gateway/src/db.ts:9-46]() extends this base class and adds a helper method:

- **`getDbKeyStatus(keyId: number)`**: Queries the `keyStatus` table to retrieve a key's current status, filtering out expired entries using `datetime('now')` comparison [gateway/src/db.ts:17-23]().

**Sources**: [gateway/src/db.ts:3-46]()

### LimitDb Architecture

```mermaid
graph TB
    subgraph "Abstract Layer"
        LimitDb["LimitDb<br/>abstract class"]
        incrementSpend["incrementSpend(spendScopes, spend)<br/>Promise&lt;ExceededScope[]&gt;"]
        updateProjectLimits["updateProjectLimits(projectId, update)<br/>Promise&lt;void&gt;"]
        updateUserLimits["updateUserLimits(userId, update)<br/>Promise&lt;void&gt;"]
        updateKeyLimits["updateKeyLimits(keyId, update)<br/>Promise&lt;void&gt;"]
        spendStatus["spendStatus(entityType, entityId?)<br/>Promise&lt;SpendStatus[]&gt;"]
    end
    
    subgraph "D1 Implementation"
        LimitDbD1["LimitDbD1<br/>extends LimitDb"]
        incrementImpl["incrementSpend<br/>INSERT INTO spend<br/>ON CONFLICT UPDATE"]
        updateSpendHelper["updateSpend helper<br/>UPDATE spend SET spendingLimit"]
    end
    
    subgraph "Database"
        D1DB["D1Database instance"]
        spendTable["spend table<br/>(entityType, entityId, scope,<br/>scopeInterval, spendingLimit, spend)"]
    end
    
    subgraph "Type System"
        EntityType["EntityType<br/>'project' | 'user' | 'key'"]
        Scope["Scope<br/>'daily' | 'weekly' | 'monthly' | 'total'"]
        SpendScope["SpendScope<br/>{entityType, entityId, scope,<br/>scopeInterval?, limit?}"]
    end
    
    LimitDb --> incrementSpend
    LimitDb --> updateProjectLimits
    LimitDb --> updateUserLimits
    LimitDb --> updateKeyLimits
    LimitDb --> spendStatus
    
    LimitDbD1 --> LimitDb
    LimitDbD1 --> incrementImpl
    LimitDbD1 --> updateSpendHelper
    
    incrementImpl --> D1DB
    updateSpendHelper --> D1DB
    D1DB --> spendTable
    
    incrementSpend -.uses.-> SpendScope
    SpendScope -.contains.-> EntityType
    SpendScope -.contains.-> Scope
```

**Sources**: [gateway/src/db.ts:92-245]()

The `LimitDb` abstract class provides five core operations:

1. **`incrementSpend(spendScopes: SpendScope[], spend: number)`**: Atomically increments spending across multiple scopes and returns which scopes exceeded their limits [gateway/src/db.ts:94]()
2. **`updateProjectLimits(projectId, update)`**: Updates daily/weekly/monthly spending limits for a project [gateway/src/db.ts:96]()
3. **`updateUserLimits(userId, update)`**: Updates daily/weekly/monthly spending limits for a user [gateway/src/db.ts:98]()
4. **`updateKeyLimits(keyId, update)`**: Updates daily/weekly/monthly/total spending limits for an API key [gateway/src/db.ts:100]()
5. **`spendStatus(entityType, entityId?)`**: Retrieves current spending and limits for all entities of a given type [gateway/src/db.ts:102]()

**Sources**: [gateway/src/db.ts:92-103]()

---

## Entity and Scope Type System

The database uses numeric encodings for entity types and time scopes to optimize storage and indexing performance.

### Type Mappings

```mermaid
graph LR
    subgraph "TypeScript Enums"
        EntityType["EntityType<br/>'project' | 'user' | 'key'"]
        Scope["Scope<br/>'daily' | 'weekly' | 'monthly' | 'total'"]
    end
    
    subgraph "Lookup Tables"
        entityTypeLookup["entityTypeLookup<br/>{project: 1, user: 2, key: 3}"]
        reverseEntityTypeLookup["reverseEntityTypeLookup<br/>{1: 'project', 2: 'user', 3: 'key'}"]
        scopeLookup["scopeLookup<br/>{daily: 1, weekly: 2,<br/>monthly: 3, total: 4}"]
        reverseScopeLookup["reverseScopeLookup<br/>{1: 'daily', 2: 'weekly',<br/>3: 'monthly', 4: 'total'}"]
    end
    
    subgraph "Database Storage"
        D1EntityType["entityType INTEGER<br/>CHECK(entityType IN (1, 2, 3))"]
        D1Scope["scope INTEGER<br/>CHECK(scope IN (1, 2, 3, 4))"]
    end
    
    EntityType --> entityTypeLookup
    entityTypeLookup --> D1EntityType
    D1EntityType --> reverseEntityTypeLookup
    reverseEntityTypeLookup --> EntityType
    
    Scope --> scopeLookup
    scopeLookup --> D1Scope
    D1Scope --> reverseScopeLookup
    reverseScopeLookup --> Scope
```

**Entity Type Encoding**:

| TypeScript Type | Numeric Value | Database Storage |
|-----------------|---------------|------------------|
| `'project'` | `1` | `entityType = 1` |
| `'user'` | `2` | `entityType = 2` |
| `'key'` | `3` | `entityType = 3` |

**Scope Encoding**:

| TypeScript Type | Numeric Value | Database Storage |
|-----------------|---------------|------------------|
| `'daily'` | `1` | `scope = 1` |
| `'weekly'` | `2` | `scope = 2` |
| `'monthly'` | `3` | `scope = 3` |
| `'total'` | `4` | `scope = 4` |

The lookup tables [gateway/src/db.ts:50-56]() provide bidirectional mapping between TypeScript string types and database integers, enabling type-safe queries and results.

**Sources**: [gateway/src/db.ts:48-56](), [gateway/limits-schema.sql:1-16]()

---

## Spending Increment Operations

The `incrementSpend` method atomically updates spending across multiple entity/scope combinations and identifies which scopes exceeded their limits.

### Increment Flow

```mermaid
sequenceDiagram
    participant Gateway as "Gateway Request"
    participant LimitDb as "LimitDbD1"
    participant D1 as "D1Database"
    participant SpendTable as "spend table"
    
    Gateway->>LimitDb: incrementSpend(intervalSpends, spend)
    Note over Gateway,LimitDb: intervalSpends: SpendScope[]<br/>spend: number (cost in dollars)
    
    LimitDb->>LimitDb: Build SQL VALUES clauses
    Note over LimitDb: For each SpendScope:<br/>(entityType, entityId, scope,<br/>scopeInterval, limit, spend)
    
    LimitDb->>D1: INSERT INTO spend<br/>VALUES (...)<br/>ON CONFLICT DO UPDATE<br/>SET spend = spend + EXCLUDED.spend<br/>RETURNING entityType, scope,<br/>spend > spendingLimit as ex
    
    D1->>SpendTable: Insert or update rows
    SpendTable-->>D1: Return exceeded rows (ex=1)
    
    D1-->>LimitDb: results: {entityType, scope, ex}[]
    
    LimitDb->>LimitDb: Filter ex=1 rows<br/>Map to ExceededScope[]
    
    LimitDb-->>Gateway: ExceededScope[]<br/>{entityType, scope}
```

**Implementation Details**:

The `incrementSpend` implementation [gateway/src/db.ts:113-148]() performs the following steps:

1. **Build SQL values**: Constructs a multi-row INSERT statement with placeholders for each `SpendScope` [gateway/src/db.ts:118-130]()
2. **Atomic upsert**: Uses `ON CONFLICT DO UPDATE` to either insert new rows or increment existing spend values [gateway/src/db.ts:134-137]()
3. **Return exceeded scopes**: The SQL query includes `spend > spendingLimit as ex` to identify which rows exceed their limits [gateway/src/db.ts:137]()
4. **Map results**: Converts numeric entity types and scopes back to TypeScript string types [gateway/src/db.ts:142-147]()

**Special handling for `DISTANT_FUTURE`**: For the `'total'` scope which has no time interval, the system uses the constant `DISTANT_FUTURE = 65536` (equivalent to the date 2149-06-07) as the `scopeInterval` value [gateway/src/db.ts:82](), [gateway/src/db.ts:126](). This allows the schema to maintain a NOT NULL constraint on `scopeInterval` while still supporting unlimited time ranges.

**Sources**: [gateway/src/db.ts:113-148](), [gateway/src/db.ts:82]()

---

## KV Cache Strategy

The gateway uses Cloudflare KV store for high-performance caching with a sophisticated invalidation mechanism based on project state tokens.

### Cache Key Structure

```mermaid
graph TB
    subgraph "KV Cache Keys"
        APIKeyCache["apiKeyAuth:&lt;version&gt;:&lt;key&gt;<br/>Value: ApiKeyInfo JSON<br/>Metadata: projectState UUID<br/>TTL: 30 days"]
        
        ProjectStateKey["projectState:&lt;version&gt;:&lt;projectId&gt;<br/>Value: Random UUID<br/>TTL: 30 days"]
        
        GCPAuthCache["gcp-auth:&lt;serviceAccountHash&gt;<br/>Value: OAuth token string<br/>TTL: 50 minutes"]
    end
    
    subgraph "Cache Operations"
        Set["setApiKeyCache()<br/>1. Get current projectState<br/>2. Store ApiKeyInfo with<br/>projectState as metadata"]
        
        Get["apiKeyAuth()<br/>1. Get cached ApiKeyInfo + metadata<br/>2. Get current projectState<br/>3. Compare: cached metadata<br/>== current projectState"]
        
        Invalidate["changeProjectState()<br/>Generate new UUID<br/>for projectState key"]
    end
    
    APIKeyCache -.linked to.-> ProjectStateKey
    Set --> APIKeyCache
    Set --> ProjectStateKey
    Get --> APIKeyCache
    Get --> ProjectStateKey
    Invalidate --> ProjectStateKey
```

**Cache Key Patterns**:

1. **API Key Cache**: `apiKeyAuth:${kvVersion}:${key}`
   - Stores complete `ApiKeyInfo` as JSON
   - Metadata field contains the project's state UUID at cache time
   - 30-day TTL (configurable per key with `expirationTtl` parameter)

2. **Project State**: `projectState:${kvVersion}:${projectId}`
   - Stores a random UUID generated by `crypto.randomUUID()`
   - Changed whenever project configuration updates
   - 30-day TTL

3. **GCP Auth Tokens**: `gcp-auth:${serviceAccountHash}`
   - Caches Google Cloud OAuth2 access tokens
   - Key is SHA-1 hash of service account JSON
   - 50-minute TTL (token lifetime is 60 minutes, cached for 50)

**Sources**: [gateway/src/auth.ts:120-121](), [gateway/src/auth.ts:6](), [gateway/src/providers/google/auth.ts:9-24]()

### Cache Invalidation Mechanism

The project state invalidation mechanism ensures that all API keys belonging to a project are invalidated when project configuration changes.

**Validation Flow** [gateway/src/auth.ts:24-45]():

1. Request arrives with API key
2. KV returns cached `ApiKeyInfo` **with metadata** (the project state UUID from cache time)
3. Gateway fetches current `projectState` from KV
4. Compare cached metadata to current project state:
   - **Match**: Cache is valid, use cached `ApiKeyInfo`
   - **Mismatch or null**: Cache is stale, query D1 and refresh cache

**Invalidation Flow** [gateway/src/auth.ts:85-88]():

```typescript
async function changeProjectState(project: number, options: Pick<GatewayOptions, 'kv' | 'kvVersion'>) {
  const cacheKey = projectStateCacheKey(project, options.kvVersion)
  await options.kv.put(cacheKey, crypto.randomUUID(), { expirationTtl: CACHE_TTL })
}
```

When project configuration changes, calling `changeProjectState()` generates a new UUID for that project's state key. On subsequent requests, the comparison in step 4 above will fail, forcing a fresh database lookup and cache refresh.

**Sources**: [gateway/src/auth.ts:24-45](), [gateway/src/auth.ts:85-88]()

---

## Scope Interval Calculations

Time-based spending scopes use integer encoding to represent dates efficiently.

### Date to Integer Conversion

```mermaid
graph LR
    subgraph "Time Functions"
        currentScopeIntervals["currentScopeIntervals()<br/>{day, eow, eom}"]
        dateAsInt["dateAsInt(date: Date)<br/>floor(timestamp / MS_PER_DAY)"]
        intAsDate["intAsDate(days: number)<br/>new Date(days * MS_PER_DAY)"]
        endOfWeek["endOfWeek(date)<br/>next Sunday at 00:00 UTC"]
        endOfMonth["endOfMonth(date)<br/>last day of month at 00:00 UTC"]
    end
    
    subgraph "Database Storage"
        scopeInterval["scopeInterval INTEGER<br/>Days since 1970-01-01<br/>OR DISTANT_FUTURE (65536)"]
    end
    
    currentScopeIntervals --> dateAsInt
    dateAsInt --> scopeInterval
    scopeInterval --> intAsDate
    
    currentScopeIntervals --> endOfWeek
    currentScopeIntervals --> endOfMonth
    endOfWeek --> dateAsInt
    endOfMonth --> dateAsInt
```

**Conversion Constants**:

- **`MS_PER_DAY = 24 * 60 * 60 * 1000`**: Milliseconds per day [gateway/src/db.ts:261]()
- **`DISTANT_FUTURE = 65536`**: Represents 2149-06-07, used for total scope [gateway/src/db.ts:82]()

**Key Functions** [gateway/src/db.ts:254-291]():

| Function | Purpose | Example |
|----------|---------|---------|
| `dateAsInt(date)` | Converts Date to days since epoch | `dateAsInt(new Date('2024-01-15'))` → `19737` |
| `intAsDate(days)` | Converts integer back to Date | `intAsDate(19737)` → `Date('2024-01-15')` |
| `endOfWeek(date)` | Returns next Sunday at 00:00 UTC | `endOfWeek(new Date('2024-01-15'))` → `Date('2024-01-21')` |
| `endOfMonth(date)` | Returns last day of current month | `endOfMonth(new Date('2024-01-15'))` → `Date('2024-01-31')` |
| `currentScopeIntervals()` | Returns current day, end-of-week, end-of-month | `{day: 19737, eow: 19743, eom: 19753}` |

**Usage in Spending Limits**: When incrementing spend for daily/weekly/monthly scopes, the gateway calls `currentScopeIntervals()` to determine which time intervals are active, then uses these integer values as the `scopeInterval` in database rows.

**Sources**: [gateway/src/db.ts:247-291]()

---

## Limit Update Operations

The `LimitDb` API provides methods to update spending limits for projects, users, and keys.

### Update Flow

```mermaid
sequenceDiagram
    participant Config as "Configuration Update"
    participant LimitDb as "LimitDbD1"
    participant D1 as "D1Database"
    
    Config->>LimitDb: updateProjectLimits(projectId,<br/>{daily: 100, weekly: 500})
    
    LimitDb->>LimitDb: Build batch statements<br/>for each defined limit
    Note over LimitDb: Check undefined (not truthiness)<br/>to distinguish null (remove limit)<br/>from undefined (no change)
    
    LimitDb->>D1: db.batch([<br/>  updateSpend(100, 'project', id, 'daily'),<br/>  updateSpend(500, 'project', id, 'weekly')<br/>])
    
    D1->>D1: Execute batch:<br/>UPDATE spend<br/>SET spendingLimit = ?<br/>WHERE entityType = ?<br/>AND entityId = ?<br/>AND scope = ?
    
    D1-->>LimitDb: Batch complete
    LimitDb-->>Config: Success
```

**Implementation Notes**:

All three update methods (`updateProjectLimits`, `updateUserLimits`, `updateKeyLimits`) follow the same pattern [gateway/src/db.ts:150-200]():

1. **Check for `undefined`**: Only update limits that are explicitly passed (not `undefined`)
2. **Build statements**: Create a `D1PreparedStatement` for each defined limit
3. **Batch execution**: Use `db.batch()` to execute all updates atomically
4. **Handle `null` values**: Passing `null` removes the limit (sets `spendingLimit` to `NULL` in database)

The `updateSpend` helper method [gateway/src/db.ts:235-244]() constructs the SQL UPDATE statement:

```typescript
protected updateSpend(
  limit: number | null,
  entityType: EntityType,
  entityId: number,
  scope: Scope,
): D1PreparedStatement {
  return this.db
    .prepare(`UPDATE spend SET spendingLimit = ? WHERE entityType = ? AND entityId = ? and scope = ?`)
    .bind(limit, entityTypeLookup[entityType], entityId, scopeLookup[scope])
}
```

**Sources**: [gateway/src/db.ts:150-244]()

---

## Spend Status Queries

The `spendStatus` method retrieves current spending and limits for analysis and monitoring.

### Query Pattern

```mermaid
graph TB
    subgraph "Query Input"
        entityType["entityType: EntityType<br/>'project' | 'user' | 'key'"]
        entityId["entityId?: number<br/>Optional filter for specific ID"]
    end
    
    subgraph "SQL Query"
        Select["SELECT entityId, scope,<br/>scopeInterval, spendingLimit, spend<br/>FROM spend<br/>WHERE entityType = ?<br/>[AND entityId = ?]"]
    end
    
    subgraph "Result Mapping"
        Raw["Raw D1 Results<br/>{entityId: number,<br/>scope: 1|2|3|4,<br/>scopeInterval: number,<br/>spendingLimit: number | null,<br/>spend: number}"]
        
        Mapped["SpendStatus[]<br/>{entityId: number,<br/>scope: Scope,<br/>scopeInterval: {date, raw} | null,<br/>limit: number | null,<br/>spend: number}"]
    end
    
    entityType --> Select
    entityId -.optional.-> Select
    Select --> Raw
    Raw --> Mapped
```

**Return Type**: The method returns an array of `SpendStatus` objects [gateway/src/db.ts:84-90]():

```typescript
interface SpendStatus {
  entityId: number
  scope: Scope
  scopeInterval: { date: Date; raw: number } | null
  limit: number | null
  spend: number
}
```

**Special Handling** [gateway/src/db.ts:226-232]():

- **`scopeInterval`**: If the raw value equals `DISTANT_FUTURE` (65536), returns `null` to indicate total scope. Otherwise, converts the integer to a `Date` object using `intAsDate()` and includes both the converted date and raw integer value.
- **`scope`**: Numeric values (1-4) are mapped back to string types ('daily', 'weekly', 'monthly', 'total') using `reverseScopeLookup`.

**Sources**: [gateway/src/db.ts:202-233](), [gateway/src/db.ts:84-90]()

---

## Database Schema Details

For complete information about the D1 database schema including table structures, indexes, and constraints, see [D1 Database Schema](#8.1). For details on the specific implementations of `KeysDbD1` and `LimitDbD1` including query patterns and transaction handling, see [KeysDb and LimitDb APIs](#8.2). For information about KV caching patterns including TTL values and invalidation strategies, see [KV Cache Strategy](#8.3).

**Sources**: [gateway/limits-schema.sql:1-25](), [gateway/src/db.ts:1-292]()

---

