<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 4 Backend (Game Server) · fetched 2026-11-25 -->

# Backend (Game Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/auth.ts](deployment/supabase/functions/_shared/auth.ts)
- [deployment/supabase/functions/_shared/email_validation.ts](deployment/supabase/functions/_shared/email_validation.ts)
- [deployment/supabase/functions/_shared/events.ts](deployment/supabase/functions/_shared/events.ts)
- [deployment/supabase/functions/_shared/map.ts](deployment/supabase/functions/_shared/map.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/name_validation.ts](deployment/supabase/functions/_shared/name_validation.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/_shared/rate_limiting.ts](deployment/supabase/functions/_shared/rate_limiting.ts)
- [deployment/supabase/functions/_shared/status.ts](deployment/supabase/functions/_shared/status.ts)
- [deployment/supabase/functions/corporation_rename/index.ts](deployment/supabase/functions/corporation_rename/index.ts)
- [deployment/supabase/functions/deno.json](deployment/supabase/functions/deno.json)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_known_ports/index.ts](deployment/supabase/functions/list_known_ports/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/local_map_region/index.ts](deployment/supabase/functions/local_map_region/index.ts)
- [deployment/supabase/functions/login/index.ts](deployment/supabase/functions/login/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/path_with_region/index.ts](deployment/supabase/functions/path_with_region/index.ts)
- [deployment/supabase/functions/plot_course/index.ts](deployment/supabase/functions/plot_course/index.ts)
- [deployment/supabase/functions/register/index.ts](deployment/supabase/functions/register/index.ts)
- [deployment/supabase/functions/tests/name_validation_test.ts](deployment/supabase/functions/tests/name_validation_test.ts)
- [deployment/supabase/functions/user_character_list/index.ts](deployment/supabase/functions/user_character_list/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



## Purpose and Scope

This page provides an overview of the Gradient Bang backend architecture, which is built on Supabase Edge Functions and PostgreSQL. The backend handles all game logic, state management, and real-time event distribution. 

For frontend architecture, see [Frontend (Web Client)](#6). For AI agent integration, see [AI Agent System](#5). For detailed database schema documentation, see [Database Schema](#4.3).

---

## Technology Stack

The backend runs on the following technologies:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Runtime** | Deno | Serverless edge function execution |
| **Language** | TypeScript | Type-safe edge function logic |
| **Database** | PostgreSQL 15+ | Game state storage and queries |
| **Platform** | Supabase | Managed database, edge functions, auth |
| **HTTP Framework** | Deno Standard Library | Request handling in edge functions |
| **Database Client** | deno-postgres (`v0.17.0`) | Direct SQL connection pooling |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:1-6](), [deployment/supabase/functions/move/index.ts:1-5](), [deployment/supabase/functions/deno.json:1-10]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        WebClient["Web Client<br/>(React)"]
        VoiceBot["Voice Bot<br/>(Python)"]
        TaskAgent["Task Agent<br/>(Python)"]
    end
    
    subgraph "Supabase Edge Functions"
        Gateway["Gateway<br/>validateApiToken()"]
        
        subgraph "Core Endpoints"
            MoveFunc["move/index.ts"]
            JoinFunc["join/index.ts"]
            TradeFunc["trade/index.ts"]
            LocalMapFunc["local_map_region/index.ts"]
            ListPortsFunc["list_known_ports/index.ts"]
        end
        
        subgraph "Shared Modules (_shared/)"
            PgQueries["pg_queries.ts<br/>Direct SQL queries"]
            Events["events.ts<br/>recordEventWithRecipients()"]
            Auth["auth.ts<br/>Token validation"]
            Status["status.ts<br/>loadCharacter(), loadShip()"]
            MapShared["map.ts<br/>buildSectorSnapshot()"]
            Trading["trading.ts<br/>getPortPrices()"]
        end
    end
    
    subgraph "PostgreSQL Database"
        CharTable["characters"]
        ShipTable["ship_instances"]
        UniverseTable["universe_structure"]
        PortsTable["ports"]
        EventsTable["events"]
        EventRecipients["event_recipients"]
    end
    
    subgraph "Event Distribution"
        HTTPPolling["events_since<br/>Cursor-based polling"]
    end
    
    WebClient -->|"POST /functions/v1/move<br/>X-API-Token"| Gateway
    VoiceBot -->|"POST /functions/v1/trade<br/>X-API-Token"| Gateway
    TaskAgent -->|"POST /functions/v1/local_map_region<br/>X-API-Token"| Gateway
    
    Gateway --> MoveFunc
    Gateway --> JoinFunc
    Gateway --> LocalMapFunc
    Gateway --> ListPortsFunc
    
    MoveFunc --> PgQueries
    JoinFunc --> PgQueries
    LocalMapFunc --> MapShared
    ListPortsFunc --> Trading
    
    PgQueries -->|"Direct SQL<br/>pg.queryObject()"| CharTable
    PgQueries -->|"Direct SQL"| ShipTable
    PgQueries -->|"Direct SQL"| UniverseTable
    Status -->|"Supabase REST"| PortsTable
    
    Events -->|"record_event_with_recipients RPC"| EventsTable
    Events --> EventRecipients
    
    MoveFunc --> Events
    JoinFunc --> Events
    
    EventsTable --> HTTPPolling
    EventRecipients --> HTTPPolling
    HTTPPolling -->|"since_event_id param"| WebClient
    HTTPPolling --> VoiceBot
```

**Supabase Backend Architecture**

The backend consists of serverless edge functions deployed to Supabase, each handling a specific game action (move, trade, combat, etc.). All functions share common modules for database access, event emission, and authorization.

**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/_shared/pg_queries.ts:1-50]()

---

## Edge Functions Structure

Edge functions are organized into individual endpoint directories and shared modules:

```
deployment/supabase/functions/
├── _shared/                          # Shared utilities (imported by all endpoints)
│   ├── pg_queries.ts                 # Direct PostgreSQL queries (performance critical)
│   ├── events.ts                     # Event emission logic
│   ├── auth.ts                       # validateApiToken(), token checking
│   ├── status.ts                     # CharacterRow, ShipRow types and loading
│   ├── map.ts                        # SectorSnapshot, MapKnowledge types
│   ├── trading.ts                    # Port prices and trade validation
│   ├── request.ts                    # parseJsonRequest(), type validators
│   ├── client.ts                     # createServiceRoleClient()
│   └── pg.ts                         # acquirePgClient(), connection pooling
│
├── move/index.ts                      # Movement between sectors
├── join/index.ts                      # Character initialization and spawn
├── local_map_region/index.ts          # Spatial map queries
├── list_known_ports/index.ts          # Trading discovery
├── login/index.ts                     # Public auth endpoint
└── ...                                # 35+ more endpoints
```

### Common Endpoint Pattern

All edge functions follow a consistent structure:

1. **Request validation** - `validateApiToken(req)` checks `X-API-Token` header [deployment/supabase/functions/move/index.ts:76-78]().
2. **Payload parsing** - `parseJsonRequest(req)` extracts JSON body [deployment/supabase/functions/move/index.ts:91]().
3. **Rate limiting** - `pgEnforceRateLimit(pg, characterId, endpoint)` enforces per-character limits [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().
4. **Authorization** - `pgEnsureActorAuthorization()` or `pgEnsureActorCanControlShip()` verifies ship ownership [deployment/supabase/functions/join/index.ts:149-154](), [deployment/supabase/functions/move/index.ts:46]().
5. **Business logic** - Core game logic using `pg_queries.ts` or shared modules.
6. **Event emission** - `pgEmitCharacterEvent()` or `recordEventWithRecipients()` publishes state changes [deployment/supabase/functions/_shared/events.ts:47-108]().
7. **Response** - `successResponse()` or `errorResponse()` with JSON payload [deployment/supabase/functions/move/index.ts:7-8]().

**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/join/index.ts:57-110](), [deployment/supabase/functions/_shared/auth.ts:1-10]()

---

## Dual Database Access Pattern

The backend uses two database access methods depending on performance requirements:

| Access Method | Use Case | Example Functions | Latency |
|--------------|----------|-------------------|---------|
| **Direct SQL** (`pg_queries.ts`) | High-frequency, latency-sensitive operations | `pgLoadCharacter()`, `pgEnforceRateLimit()`, `pgUpdateShipState()` | ~5-20ms |
| **Supabase Client** (`_shared/client.ts`) | Complex REST-based operations or legacy logic | `recordEventWithRecipients()` | ~20-100ms |

### Direct SQL (pg_queries.ts)

Performance-critical paths use direct PostgreSQL connections via `deno-postgres`. This module handles type conversion for `BigInt` [deployment/supabase/functions/_shared/pg_queries.ts:29-50]() and provides optimized context loading [deployment/supabase/functions/_shared/pg_queries.ts:180-209]().

The `move` and `join` endpoints use direct SQL to minimize latency. For instance, `join` parallelizes ship state updates, character links, and map knowledge updates [deployment/supabase/functions/join/index.ts:168-182]().

### Supabase Client (REST API)

Lower-frequency operations or those requiring the Supabase Auth context use the standard client [deployment/supabase/functions/_shared/client.ts:1-10]().

For detailed performance analysis and connection pooling, see [Database Access Patterns](#4.2).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-209](), [deployment/supabase/functions/join/index.ts:113-114](), [deployment/supabase/functions/move/index.ts:80-81]()

---

## Event System Overview

All state changes emit events that clients poll via HTTP. Events are stored in the `events` table with recipient fanout to `event_recipients`:

```mermaid
graph LR
    subgraph "Event Emission"
        MoveFunc["move/index.ts<br/>handleMove()"]
        JoinFunc["join/index.ts"]
    end
    
    subgraph "Event Recording"
        EmitFunc["events.ts<br/>recordEventWithRecipients()"]
        RPC["record_event_with_recipients<br/>PostgreSQL RPC"]
    end
    
    subgraph "Database"
        EventsTable["events table<br/>p_event_type, p_payload"]
        RecipientsTable["event_recipients<br/>p_recipients, p_reasons"]
    end
    
    subgraph "Event Delivery"
        PollEndpoint["events_since endpoint"]
        Cursor["Cursor-based<br/>since_event_id param"]
    end
    
    subgraph "Clients"
        WebClient["Web Client<br/>GameProvider polls"]
        VoiceBot["Voice Bot<br/>AsyncGameClient polls"]
    end
    
    MoveFunc -->|"character.moved"| EmitFunc
    JoinFunc -->|"status.snapshot"| EmitFunc
    
    EmitFunc --> RPC
    RPC --> EventsTable
    RPC --> RecipientsTable
    
    EventsTable --> PollEndpoint
    RecipientsTable -->|"Filter by character_id"| PollEndpoint
    PollEndpoint --> Cursor
    
    Cursor --> WebClient
    Cursor --> VoiceBot
```

**Event Distribution Flow**

### Event Types and Scopes

Events have one of several scopes determining recipient calculation:

| Scope | Recipients | Example Event Types |
|-------|-----------|---------------------|
| `direct` | Single character | `status.snapshot`, `error.occurred` |
| `sector` | All characters in sector | `character.moved`, `garrison.character_moved` |
| `corp` | All corporation members | `corporation.created`, `ship.purchased` |

**Sources:** [deployment/supabase/functions/_shared/events.ts:11-19](), [deployment/supabase/functions/_shared/observers.ts:111-149]()

### Recipient Calculation

The `recordEventWithRecipients()` function handles fanout. For sector-wide events, `listSectorObservers()` identifies all characters currently in the sector to populate the recipient list [deployment/supabase/functions/_shared/observers.ts:35-68]().

For detailed event emission patterns, see [Event Emission & Distribution](#4.4).

**Sources:** [deployment/supabase/functions/_shared/observers.ts:111-149](), [deployment/supabase/functions/_shared/events.ts:47-108]()

---

## Request-Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway["Gateway<br/>validateApiToken()"]
    participant MoveFunc["move/index.ts"]
    participant PgQueries["pg_queries.ts"]
    participant PostgreSQL
    participant Events["events.ts"]
    
    Client->>Gateway: POST /functions/v1/move<br/>X-API-Token + JSON payload
    Gateway->>Gateway: Validate token
    Gateway->>MoveFunc: parseJsonRequest(req)
    
    MoveFunc->>PgQueries: pgEnforceRateLimit(pg, characterId, "move")
    PgQueries->>PostgreSQL: check_and_increment_rate_limit(...)
    PostgreSQL-->>PgQueries: allowed = true
    
    MoveFunc->>PgQueries: pgLoadCharacterContext(pg, characterId)
    PgQueries->>PostgreSQL: SELECT FROM characters, ship_instances, etc.
    PostgreSQL-->>PgQueries: Context Data
    
    MoveFunc->>PgQueries: pgStartHyperspace(pg, params)
    PgQueries->>PostgreSQL: UPDATE ship_instances SET in_hyperspace = true
    
    MoveFunc->>Events: recordEventWithRecipients(character.moved)
    Events->>PostgreSQL: record_event_with_recipients RPC
    
    MoveFunc-->>Client: {success: true, request_id: "..."}
```

**Typical Request-Response Cycle**

Key observations:
1. **Connection pooling**: `acquirePgClient()` provides a connection from the pool [deployment/supabase/functions/move/index.ts:81]().
2. **Contextual Loading**: `pgLoadCharacterContext` fetches character, ship, and ship definition in a single optimized query [deployment/supabase/functions/move/index.ts:199]().

**Sources:** [deployment/supabase/functions/move/index.ts:75-162](), [deployment/supabase/functions/_shared/pg_queries.ts:154-174](), [deployment/supabase/functions/_shared/events.ts:47-108]()

---

## Rate Limiting and Concurrency

### Rate Limiting

Rate limits are enforced per-endpoint using the `check_and_increment_rate_limit` PostgreSQL function. If the limit is exceeded, a `RateLimitError` is thrown, returning a `429 Too Many Requests` status [deployment/supabase/functions/_shared/pg_queries.ts:154-174]().

### Actor Authorization

Authorization checks ensure only the authorized actor can command a ship, supporting both personal and corporation ownership [deployment/supabase/functions/join/index.ts:149-154]().

For detailed concurrency patterns, see [Rate Limiting & Concurrency](#4.5).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:147-174](), [deployment/supabase/functions/join/index.ts:149-154]()

---

## Next Steps

- For edge function endpoint details, see [Supabase Edge Functions](#4.1)
- For database access optimization, see [Database Access Patterns](#4.2)
- For complete table schemas, see [Database Schema](#4.3)
- For event recipient calculation, see [Event Emission & Distribution](#4.4)
- For rate limiting configuration, see [Rate Limiting & Concurrency](#4.5)
- For the quest engine logic, see [Quest System](#4.6)

---

