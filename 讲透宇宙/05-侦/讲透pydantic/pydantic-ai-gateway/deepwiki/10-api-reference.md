<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 10 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gateway/limits-schema.sql](gateway/limits-schema.sql)
- [gateway/src/db.ts](gateway/src/db.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document provides a complete TypeScript API reference for the Pydantic AI Gateway. It covers all exported types, interfaces, classes, and functions that developers need when working with the gateway codebase or extending its functionality.

The API is organized into three main areas:
- **Core Types** ([#10.1](#10.1)) - Data structures for API keys, providers, and OpenTelemetry configuration
- **Gateway Functions** ([#10.2](#10.2)) - Request handling and authentication functions
- **Database APIs** ([#10.3](#10.3)) - Abstractions for API key management and spending limit enforcement

For architectural context and how these APIs fit into the overall system, see [Architecture Overview](#1.1). For practical usage examples, see [Getting Started](#2).

---

## Module Organization

The gateway's API is exported from three primary source files:

```mermaid
graph TB
    subgraph "gateway/src/"
        Types["types.ts<br/>Core Types & Interfaces"]
        DB["db.ts<br/>Database Abstractions"]
        Gateway["gateway.ts<br/>Request Handlers"]
    end
    
    subgraph "Exported Types"
        ApiKeyInfo["ApiKeyInfo<br/>API key metadata"]
        ProviderProxy["ProviderProxy<br/>Provider configuration"]
        KeyStatus["KeyStatus<br/>Key state enum"]
        OtelSettings["OtelSettings<br/>Observability config"]
        ProviderID["ProviderID<br/>Provider identifier"]
    end
    
    subgraph "Exported Classes"
        KeysDb["KeysDb<br/>Abstract base"]
        KeysDbD1["KeysDbD1<br/>D1 implementation"]
        LimitDb["LimitDb<br/>Abstract base"]
        LimitDbD1["LimitDbD1<br/>D1 implementation"]
    end
    
    subgraph "Exported Functions"
        gatewayFetch["gatewayFetch()<br/>Main entry point"]
        apiKeyAuth["apiKeyAuth()<br/>Authentication"]
        getProviderProxies["getProviderProxies()<br/>Provider selection"]
    end
    
    Types --> ApiKeyInfo
    Types --> ProviderProxy
    Types --> KeyStatus
    Types --> OtelSettings
    Types --> ProviderID
    
    DB --> KeysDb
    DB --> KeysDbD1
    DB --> LimitDb
    DB --> LimitDbD1
    
    Gateway --> gatewayFetch
    Gateway --> apiKeyAuth
    Gateway --> getProviderProxies
    
    style Types fill:#f9f9f9
    style DB fill:#f9f9f9
    style Gateway fill:#f9f9f9
```

**Sources:** [gateway/src/types.ts](), [gateway/src/db.ts]()

---

## Core Type System

The gateway's type system defines the data structures used throughout the request lifecycle. These types enforce compile-time safety and provide clear contracts for extension developers.

### Type Hierarchy and Relationships

```mermaid
graph TB
    subgraph "API Key Authentication"
        ApiKeyInfo["ApiKeyInfo&lt;ProviderKey&gt;<br/>lines 11-39"]
        KeyStatus["KeyStatus<br/>lines 3-8"]
        
        ApiKeyInfo -->|"status: KeyStatus"| KeyStatus
        ApiKeyInfo -->|"providers: Array"| ProviderProxy
        ApiKeyInfo -->|"routingGroups: Record"| RoutingGroup["Routing Group Entry<br/>lines 37"]
        ApiKeyInfo -->|"otelSettings?: OtelSettings"| OtelSettings
    end
    
    subgraph "Provider Configuration"
        ProviderProxy["ProviderProxy<br/>lines 59-81"]
        ProviderID["ProviderID<br/>line 41"]
        
        ProviderProxy -->|"providerId: ProviderID"| ProviderID
    end
    
    subgraph "Observability"
        OtelSettings["OtelSettings<br/>lines 83-95"]
    end
    
    subgraph "Spending Limits"
        SpendingLimits["Spending Limit Fields<br/>lines 21-32"]
        ApiKeyInfo -.->|"contains"| SpendingLimits
    end
    
    subgraph "Utility Types"
        SubFetch["SubFetch<br/>line 1"]
    end
```

**Sources:** [gateway/src/types.ts:1-96]()

### KeyStatus Enumeration

The `KeyStatus` type defines the possible states of an API key:

| Status | Description | Line Reference |
|--------|-------------|----------------|
| `active` | Key is functioning normally | [gateway/src/types.ts:4]() |
| `expired` | Key has reached its expiration date | [gateway/src/types.ts:5]() |
| `limit-exceeded` | Key has exceeded spending limits | [gateway/src/types.ts:6]() |
| `disabled` | Manually disabled by user | [gateway/src/types.ts:7]() |
| `blocked` | Blocked due to unparseable response | [gateway/src/types.ts:8]() |

**Sources:** [gateway/src/types.ts:3-8]()

### ProviderID Type

The `ProviderID` type is a union of supported provider identifiers:

```typescript
type ProviderID = 'groq' | 'openai' | 'google-vertex' | 'anthropic' | 'test' | 'bedrock'
```

Available utility functions:
- `guardProviderID(id: string): id is ProviderID` - Type guard for runtime validation ([gateway/src/types.ts:55-57]())
- `providerIdsArray` - Array of all valid provider IDs ([gateway/src/types.ts:53]())

**Sources:** [gateway/src/types.ts:41-57]()

---

## Database API Architecture

The gateway uses abstract base classes to define database operations, with concrete implementations for Cloudflare D1.

### Database Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        KeysDb["KeysDb<br/>lines 3-7"]
        LimitDb["LimitDb<br/>lines 92-103"]
    end
    
    subgraph "D1 Implementations"
        KeysDbD1["KeysDbD1 extends KeysDb<br/>lines 9-46"]
        LimitDbD1["LimitDbD1 extends LimitDb<br/>lines 105-245"]
    end
    
    subgraph "KeysDb Methods"
        getApiKey["getApiKey(key: string)<br/>Promise&lt;ApiKeyInfo | null&gt;<br/>line 4"]
        disableKey["disableKey(id, reason, newStatus, expirationTtl)<br/>Promise&lt;void&gt;<br/>line 6"]
        getDbKeyStatus["getDbKeyStatus(keyId: number)<br/>Promise&lt;KeyStatus | undefined&gt;<br/>lines 17-23"]
    end
    
    subgraph "LimitDb Methods"
        incrementSpend["incrementSpend(spendScopes, spend)<br/>Promise&lt;ExceededScope[]&gt;<br/>line 94"]
        updateProjectLimits["updateProjectLimits(projectId, update)<br/>Promise&lt;void&gt;<br/>line 96"]
        updateUserLimits["updateUserLimits(userId, update)<br/>Promise&lt;void&gt;<br/>line 98"]
        updateKeyLimits["updateKeyLimits(keyId, update)<br/>Promise&lt;void&gt;<br/>line 100"]
        spendStatus["spendStatus(entityType, entityId?)<br/>Promise&lt;SpendStatus[]&gt;<br/>line 102"]
    end
    
    KeysDb --> getApiKey
    KeysDb --> disableKey
    KeysDbD1 --> getDbKeyStatus
    
    LimitDb --> incrementSpend
    LimitDb --> updateProjectLimits
    LimitDb --> updateUserLimits
    LimitDb --> updateKeyLimits
    LimitDb --> spendStatus
    
    KeysDb -.extends.-> KeysDbD1
    LimitDb -.extends.-> LimitDbD1
    
    KeysDbD1 -->|"uses"| D1Database["D1Database<br/>Cloudflare"]
    LimitDbD1 -->|"uses"| D1Database
```

**Sources:** [gateway/src/db.ts:3-245]()

### Spending Limit Types

The spending limit system uses several supporting types:

```mermaid
graph LR
    subgraph "Entity Types"
        EntityType["EntityType<br/>lines 48"]
        entityTypeLookup["entityTypeLookup<br/>line 50"]
        reverseEntityTypeLookup["reverseEntityTypeLookup<br/>line 51"]
    end
    
    subgraph "Scope Types"
        Scope["Scope<br/>line 53"]
        scopeLookup["scopeLookup<br/>line 55"]
        reverseScopeLookup["reverseScopeLookup<br/>line 56"]
    end
    
    subgraph "Spend Tracking"
        SpendScope["SpendScope<br/>lines 58-66"]
        ExceededScope["ExceededScope<br/>lines 68-71"]
        SpendStatus["SpendStatus<br/>lines 84-90"]
    end
    
    subgraph "Limit Updates"
        LimitUpdate["LimitUpdate<br/>lines 73-78"]
        KeyLimitUpdate["KeyLimitUpdate<br/>line 80"]
    end
    
    EntityType -->|"project | user | key"| entityTypeLookup
    Scope -->|"daily | weekly | monthly | total"| scopeLookup
    
    SpendScope -->|"uses"| EntityType
    SpendScope -->|"uses"| Scope
    ExceededScope -->|"uses"| EntityType
    ExceededScope -->|"uses"| Scope
    SpendStatus -->|"uses"| Scope
    
    LimitUpdate -.extends.-> KeyLimitUpdate
```

**Sources:** [gateway/src/db.ts:48-90]()

#### EntityType and Scope Lookups

The gateway uses integer encoding for efficient database storage:

| Type | Values | Integer Mapping |
|------|--------|-----------------|
| `EntityType` | `project`, `user`, `key` | 1, 2, 3 |
| `Scope` | `daily`, `weekly`, `monthly`, `total` | 1, 2, 3, 4 |

Lookup objects provide bidirectional mapping:
- `entityTypeLookup`: `Record<EntityType, number>` ([gateway/src/db.ts:50]())
- `reverseEntityTypeLookup`: `Record<1 | 2 | 3, EntityType>` ([gateway/src/db.ts:51]())
- `scopeLookup`: `Record<Scope, number>` ([gateway/src/db.ts:55]())
- `reverseScopeLookup`: `Record<1 | 2 | 3 | 4, Scope>` ([gateway/src/db.ts:56]())

**Sources:** [gateway/src/db.ts:48-56]()

---

## Database Schema Constants

The database implementation uses several constants for interval calculations:

| Constant | Value | Purpose | Line Reference |
|----------|-------|---------|----------------|
| `DISTANT_FUTURE` | 65536 | Represents "total" scope (2149-06-07) | [gateway/src/db.ts:82]() |
| `MS_PER_DAY` | 86400000 | Milliseconds per day for date conversion | [gateway/src/db.ts:261]() |

**Sources:** [gateway/src/db.ts:82-291]()

### Date Utility Functions

```mermaid
graph LR
    subgraph "Date Conversion"
        dateAsInt["dateAsInt(date: Date)<br/>number<br/>lines 262-264"]
        intAsDate["intAsDate(days: number)<br/>Date<br/>lines 266-268"]
    end
    
    subgraph "Interval Calculation"
        endOfWeek["endOfWeek(date: Date)<br/>Date<br/>lines 271-283"]
        endOfMonth["endOfMonth(date: Date)<br/>Date<br/>lines 286-291"]
        currentScopeIntervals["currentScopeIntervals()<br/>ScopeIntervals<br/>lines 254-259"]
    end
    
    currentScopeIntervals -->|"uses"| dateAsInt
    currentScopeIntervals -->|"uses"| endOfWeek
    currentScopeIntervals -->|"uses"| endOfMonth
    
    ScopeIntervals["ScopeIntervals<br/>{ day, eow, eom }<br/>lines 247-251"]
    currentScopeIntervals -->|"returns"| ScopeIntervals
```

**Sources:** [gateway/src/db.ts:247-291]()

---

## Type Interfaces Reference

### ApiKeyInfo Interface

The central data structure containing all information about an authenticated API key:

```typescript
interface ApiKeyInfo<ProviderKey extends string = string> {
  id: number
  user?: number
  project: number
  org: string
  orgLimit?: number
  key: string
  status: KeyStatus
  
  // Key-level spending limits
  keySpendingLimitDaily?: number
  keySpendingLimitWeekly?: number
  keySpendingLimitMonthly?: number
  keySpendingLimitTotal?: number
  
  // Project-level spending limits
  projectSpendingLimitDaily?: number
  projectSpendingLimitWeekly?: number
  projectSpendingLimitMonthly?: number
  
  // User-level spending limits
  userSpendingLimitDaily?: number
  userSpendingLimitWeekly?: number
  userSpendingLimitMonthly?: number
  
  providers: (ProviderProxy & { key: ProviderKey })[]
  routingGroups: Record<string, { key: ProviderKey; priority?: number; weight?: number }[]>
  otelSettings?: OtelSettings
}
```

**Sources:** [gateway/src/types.ts:11-39]()

### ProviderProxy Interface

Configuration for a single AI provider endpoint:

| Field | Type | Description | Line Reference |
|-------|------|-------------|----------------|
| `providerId` | `ProviderID` | Provider logic identifier | [gateway/src/types.ts:61]() |
| `baseUrl` | `string` | Target URL for forwarding | [gateway/src/types.ts:64]() |
| `injectCost` | `boolean` | Whether to inject cost in response | [gateway/src/types.ts:67]() |
| `credentials` | `string` | API key or service JSON | [gateway/src/types.ts:71]() |
| `profile` | `string?` | Profile selector for multiple providers | [gateway/src/types.ts:74]() |
| `disableKey` | `boolean?` | Disable key on error (default: true) | [gateway/src/types.ts:77]() |
| `isBuiltIn` | `boolean?` | Platform-managed provider flag | [gateway/src/types.ts:80]() |

**Sources:** [gateway/src/types.ts:59-81]()

### OtelSettings Interface

Configuration for OpenTelemetry exporters:

| Field | Type | Description | Line Reference |
|-------|------|-------------|----------------|
| `writeToken` | `string` | Authentication token for OTel service | [gateway/src/types.ts:86]() |
| `baseUrl` | `string?` | Custom OTel collector URL | [gateway/src/types.ts:91]() |
| `exporterProtocol` | `'http/protobuf' \| 'http/json'?` | Export format (default: protobuf) | [gateway/src/types.ts:94]() |

**Sources:** [gateway/src/types.ts:83-95]()

---

## Detailed Sub-Pages

For comprehensive documentation of each API category:

- **[Core Types](#10.1)** - Complete reference for all type definitions, including detailed field descriptions and usage examples
- **[Gateway Functions](#10.2)** - Documentation of `gatewayFetch`, `apiKeyAuth`, provider routing, and middleware functions
- **[Database APIs](#10.3)** - Full method signatures, SQL implementations, and usage patterns for `KeysDb` and `LimitDb`

**Sources:** [gateway/src/types.ts](), [gateway/src/db.ts]()

---

