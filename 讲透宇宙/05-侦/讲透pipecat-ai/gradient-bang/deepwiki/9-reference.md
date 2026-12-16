<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 9 Reference · fetched 2026-11-25 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/app/src/GameContext.tsx](client/app/src/GameContext.tsx)
- [client/app/src/stores/game.ts](client/app/src/stores/game.ts)
- [client/app/src/stories/panels.stories.tsx](client/app/src/stories/panels.stories.tsx)
- [client/app/src/types/actions.ts](client/app/src/types/actions.ts)
- [client/app/src/types/global.d.ts](client/app/src/types/global.d.ts)
- [client/app/src/types/messages.ts](client/app/src/types/messages.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)

</details>



This section provides detailed technical reference documentation for Gradient Bang's APIs, data structures, events, database schema, and configuration. It is intended as a lookup resource for developers working with the codebase, AI agents integrating with the API, or anyone debugging system behavior.

## Scope and Organization

This reference covers five major areas:

- **Event Catalog** ([Event Catalog](#9.1)): Complete listing of all WebSocket/HTTP event types with payloads and recipient rules
- **RPC Methods** ([RPC Methods Reference](#9.2)): API endpoints exposed by Supabase Edge Functions, including parameters and responses
- **Database Schema** ([Database Tables Reference](#9.3)): Table structures, column types, indexes, and relationships
- **Configuration** ([Configuration & Environment Variables](#9.4)): Environment variables, deployment settings, and runtime configuration
- **AI Tool Schema** ([AI Tool Schema](#9.5)): Tool definitions available to LLM agents with parameter specifications

For architectural context about how these components fit together, see [Architecture Overview](#3). For development workflows and testing, see [Development](#8).

---

## Event System Reference

The event system is the primary mechanism for state changes and real-time updates. All game actions emit events that are delivered to relevant characters based on visibility rules.

### Event Flow Architecture

```mermaid
graph TB
    subgraph "Edge Functions"
        [move/index.ts]
        [trade/index.ts]
        [combat_action/index.ts]
        [join/index.ts]
    end
    
    subgraph "Event Emission Layer"
        ["record_event_with_recipients()"]
        ["pgEmitCharacterEvent()"]
        ["pgEmitMovementObservers()"]
        ["buildEventSource()"]
    end
    
    subgraph "Visibility & Recipients"
        ["pgComputeCorpMemberRecipients()"]
        ["dedupeRecipientSnapshots()"]
        ["visibility.ts"]
    end
    
    subgraph "Database Storage"
        ["events table"]
        ["event_recipients table"]
        ["record_event_with_recipients RPC"]
    end
    
    subgraph "Event Delivery"
        ["events_since/index.ts"]
        ["AsyncGameClient._poll_events()"]
        ["Web/Bot Clients"]
    end
    
    [move/index.ts] -->|"builds source"| ["buildEventSource()"]
    [trade/index.ts] -->|"builds source"| ["buildEventSource()"]
    [combat_action/index.ts] -->|"builds source"| ["buildEventSource()"]
    [join/index.ts] -->|"builds source"| ["buildEventSource()"]
    
    ["buildEventSource()"] --> ["pgEmitCharacterEvent()"]
    ["buildEventSource()"] --> ["pgEmitMovementObservers()"]
    
    ["pgEmitCharacterEvent()"] --> ["record_event_with_recipients()"]
    ["pgEmitMovementObservers()"] -->|"computes recipients"| ["pgComputeCorpMemberRecipients()"]
    ["pgComputeCorpMemberRecipients()"] --> ["dedupeRecipientSnapshots()"]
    ["dedupeRecipientSnapshots()"] --> ["record_event_with_recipients()"]
    
    ["visibility.ts"] -->|"used by"| ["pgComputeCorpMemberRecipients()"]
    
    ["record_event_with_recipients()"] -->|"calls"| ["record_event_with_recipients RPC"]
    ["record_event_with_recipients RPC"] -->|"inserts"| ["events table"]
    ["record_event_with_recipients RPC"] -->|"inserts rows"| ["event_recipients table"]
    
    ["event_recipients table"] -->|"queried by"| ["events_since/index.ts"]
    ["events table"] -->|"queried by"| ["events_since/index.ts"]
    
    ["events_since/index.ts"] -->|"delivers to"| ["AsyncGameClient._poll_events()"]
    ["AsyncGameClient._poll_events()"] --> ["Web/Bot Clients"]
```

**Sources:** [deployment/supabase/functions/_shared/events.ts:1-329](), [deployment/supabase/functions/_shared/pg_queries.ts:400-415](), [deployment/supabase/functions/move/index.ts:185-235](), [deployment/supabase/functions/join/index.ts:190-210]()

### Event Metadata Structure

All events include a standard `source` object that tracks the originating RPC call, defined in `ServerMessagePayload`:

```typescript
interface EventSource {
  type: string;          // e.g., "rpc"
  method: string;        // e.g., "move", "trade"
  request_id: string;    // Unique request identifier
  timestamp: string;     // ISO-8601 timestamp
}
```

**Sources:** [client/app/src/types/messages.ts:18-24](), [deployment/supabase/functions/_shared/events.ts:19-24]()

### Event Scopes

Events are categorized by visibility scope:

| Scope | Recipients | Use Case |
|-------|-----------|----------|
| `direct` | Single character | Private confirmations, tool responses |
| `sector` | All in sector | Movement arrivals/departures, port updates |
| `corp` | Corporation members | Corp ship actions, shared discoveries |
| `broadcast` | All connected clients | Server announcements |

**Sources:** [deployment/supabase/functions/_shared/events.ts:9-17](), [deployment/supabase/functions/_shared/observers.ts:111-149]()

---

## RPC Method Mapping

Edge functions are deployed as serverless endpoints under `/functions/v1/`. Each function corresponds to a TypeScript file in `deployment/supabase/functions/`.

### Core Gameplay Endpoints

```mermaid
graph LR
    subgraph "Movement"
        ["/functions/v1/move"]
        ["/functions/v1/join"]
    end
    
    subgraph "Trading"
        ["/functions/v1/trade"]
        ["/functions/v1/list_user_ships"]
    end
    
    subgraph "Event System"
        ["/functions/v1/events_since"]
    end
    
    subgraph "Implementation Files"
        ["move/index.ts"]
        ["join/index.ts"]
        ["trade/index.ts"]
        ["list_user_ships/index.ts"]
        ["events_since/index.ts"]
    end
    
    ["/functions/v1/move"] -.->|"implemented in"| ["move/index.ts"]
    ["/functions/v1/join"] -.->|"implemented in"| ["join/index.ts"]
    ["/functions/v1/trade"] -.->|"implemented in"| ["trade/index.ts"]
    ["/functions/v1/list_user_ships"] -.->|"implemented in"| ["list_user_ships/index.ts"]
    ["/functions/v1/events_since"] -.->|"implemented in"| ["events_since/index.ts"]
```

**Sources:** [deployment/supabase/functions/move/index.ts:75](), [deployment/supabase/functions/join/index.ts:57](), [deployment/supabase/functions/list_user_ships/index.ts:1]()

### Request/Response Pattern

All RPC endpoints follow a standard pattern:

1. **Token Validation**: `validateApiToken(req)` checks `EDGE_API_TOKEN`. [deployment/supabase/functions/move/index.ts:76-78]()
2. **Request Parsing**: `parseJsonRequest(req)` extracts parameters. [deployment/supabase/functions/move/index.ts:91]()
3. **Rate Limiting**: `pgEnforceRateLimit()` enforces per-endpoint limits. [deployment/supabase/functions/_shared/pg_queries.ts:154-174]()
4. **Actor Authorization**: `pgEnsureActorAuthorization()` validates control permissions. [deployment/supabase/functions/join/index.ts:149-154]()
5. **Business Logic**: Implementation in endpoint `handleX` functions. [deployment/supabase/functions/move/index.ts:164]()
6. **Event Emission**: `pgEmitCharacterEvent()` or `recordEventWithRecipients()`. [deployment/supabase/functions/_shared/pg_queries.ts:400-415]()
7. **Response**: Returns `successResponse` with `request_id`. [deployment/supabase/functions/move/index.ts:157]()

---

## Database Schema Reference

The database uses PostgreSQL via Supabase. Core logic is increasingly moving to direct PG queries for performance.

### Primary Data Entities

The game state is primarily defined by `characters`, `ship_instances`, and `universe_structure`.

| Entity | Interface | Source |
|--------|-----------|--------|
| **Character** | `CharacterRow` | [deployment/supabase/functions/_shared/pg_queries.ts:180-209]() |
| **Ship** | `ShipRow` | [deployment/supabase/functions/_shared/pg_queries.ts:211-236]() |
| **Sector** | `Sector` | [client/app/src/types/global.d.ts:151-165]() |
| **Port** | `PortData` | [deployment/supabase/functions/_shared/trading.ts:13-19]() |

### Data Access Patterns

The codebase uses two database access patterns:

1. **Direct PostgreSQL** (`pg_queries.ts`): Uses `QueryClient` from `deno-postgres` for high-performance operations like movement and trading. [deployment/supabase/functions/_shared/pg_queries.ts:1-4]()
2. **Supabase Client**: Used for administrative tasks and complex joins where SQL overhead is acceptable. [deployment/supabase/functions/move/index.ts:80]()

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-236](), [deployment/supabase/functions/_shared/pg.ts:1-30]()

---

## Configuration Reference

### Environment Variables

| Variable | Purpose | Default | Source |
|----------|---------|---------|--------|
| `EDGE_API_TOKEN` | API authentication token | - | [deployment/supabase/functions/move/index.ts:104]() |
| `MOVE_DELAY_SECONDS_PER_TURN` | Base hyperspace time | `0.67` | [deployment/supabase/functions/move/index.ts:68-70]() |
| `TASK_AGENT_TIMEOUT` | Timeout for task agent lifecycle | `0` (None) | [src/gradientbang/pipecat_server/subagents/voice_agent.py:116-117]() |

### Rate Limiting

Limits are enforced per-endpoint to prevent bot flooding using the `check_and_increment_rate_limit` Postgres function.

```typescript
// Shared logic for checking limits in PostgreSQL
const allowed = result.rows[0]?.[0]; 
if (allowed !== true) {
  throw new RateLimitError();
}
```

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:154-174]()

---

## Data Structures Reference

### Core Types

The following TypeScript definitions represent the system's "Source of Truth" for game objects:

#### Player and Corporation
```typescript
type PlayerType = "human" | "npc" | "corporation_ship"

interface PlayerSelf extends PlayerBase {
  credits_in_bank: number
  total_sectors_known: number
  universe_size: number
}
```
**Sources:** [client/app/src/types/global.d.ts:4-20]()

#### Ship and Cargo
```typescript
interface ShipSelf extends Ship {
  cargo: Record<Resource, number>
  warp_power: number
  warp_power_capacity: number
  turns_per_warp: number
}
```
**Sources:** [client/app/src/types/global.d.ts:97-105]()

---

## AI Tool Integration

AI agents (VoiceAgent and TaskAgent) use a tool calling pattern to interact with the Supabase backend.

### Request Correlation

AI agents track async operations using `request_id`. When a tool like `move` is called, the agent tracks the request to correlate future events.

```mermaid
sequenceDiagram
    participant Agent as "VoiceAgent/TaskAgent"
    participant Client as "AsyncGameClient"
    participant Edge as "Supabase Move"
    
    Agent->>Client: move(to_sector=42)
    Client->>Edge: POST /move {request_id: "uuid-1"}
    Edge-->>Client: 200 OK {request_id: "uuid-1"}
    Client-->>Agent: Tool Success
    
    Note over Agent,Edge: Hyperspace Travel...
    
    Client->>Edge: Poll /events_since
    Edge-->>Client: [CharacterMovedEvent {source: {request_id: "uuid-1"}}]
    Client->>Agent: Dispatch event via AgentBus
    Note over Agent: Task Progresses
```

**Sources:** [src/gradientbang/pipecat_server/subagents/voice_agent.py:122-124](), [client/app/src/types/messages.ts:18-24](), [src/gradientbang/tools/schemas.py:11-21]()

---

## Further Reading

For detailed listings of individual events, endpoints, and schema definitions, see the child pages:

- [Event Catalog](#9.1): Full event payload specifications and recipient logic.
- [RPC Methods Reference](#9.2): Parameter and response details for all Edge Functions.
- [Database Tables Reference](#9.3): Complete schema with constraints and triggers.
- [Configuration & Environment Variables](#9.4): Detailed setup guide for all components.
- [AI Tool Schema](#9.5): Tool definitions for LLM function calling.

---

