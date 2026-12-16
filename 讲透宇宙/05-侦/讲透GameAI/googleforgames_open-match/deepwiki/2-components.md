<!-- source: DeepWiki mcp.deepwiki.com · repo googleforgames/open-match · page 2 Components · fetched 2026-11-12 -->

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/synchronizer.proto
- internal/app/backend/backend_service.go
- internal/app/backend/synchronizer_client.go
- internal/app/frontend/frontend_service.go
- internal/app/frontend/frontend_service_test.go
- internal/app/synchronizer/evaluator_client.go
- internal/app/synchronizer/synchronizer.go
- internal/app/synchronizer/synchronizer_service.go
- internal/ipb/synchronizer.pb.go
- internal/statestore/backfill.go
- internal/statestore/backfill_test.go
- internal/statestore/instrumented.go
- internal/statestore/public.go
- internal/statestore/redis.go
- internal/statestore/redis_test.go
- internal/statestore/testing/consts.go
- internal/statestore/testing/fake_redis.go
- internal/statestore/testing/fake_redis_test.go
- third_party/google/api/metric.proto

</details>



This page provides an overview of the main components that make up Open Match, their responsibilities, and how they interact to provide matchmaking capabilities. For information about the core concepts behind Open Match, see [Core Concepts](#1.1), and for detailed architecture information, see [System Architecture](#1.2).

## Component Overview

Open Match is structured as a set of microservices, each with specific responsibilities in the matchmaking process. These components are designed to be loosely coupled, allowing for independent scaling and customization.

```mermaid
graph TD
    subgraph "Core Services"
        FE["Frontend Service"]
        BE["Backend Service"]
        SY["Synchronizer Service"]
    end
    
    subgraph "State Storage"
        SS["Redis State Store"]
    end
    
    subgraph "Customizable Components"
        MMF["Match Function"]
        EVAL["Evaluator"]
    end
    
    Client["Game Client"] --> FE
    FE --> SS
    
    GameServer["Game Server"] --> BE
    BE --> SS
    BE --> MMF
    BE --> SY
    
    SY --> EVAL
    SY --> SS
    
    MMF --> SS
```

Sources:
- [internal/app/frontend/frontend_service.go]()
- [internal/app/backend/backend_service.go]()
- [internal/app/synchronizer/synchronizer_service.go]()
- [internal/statestore/redis.go]()

## Frontend Service

The Frontend Service is the entry point for game clients to interact with Open Match. It provides interfaces for ticket management and assignment delivery.

### Key Responsibilities

- Creating and managing tickets (player requests to be matched)
- Creating and updating backfills (for filling partially filled matches)
- Streaming assignment updates to clients when matches are found
- Deleting tickets when they are no longer needed

### API Methods

| Method | Description |
|--------|-------------|
| `CreateTicket` | Creates a new ticket with a unique ID for matchmaking |
| `GetTicket` | Retrieves ticket details by ID |
| `DeleteTicket` | Removes a ticket from matchmaking |
| `WatchAssignments` | Streams assignment updates back to clients |
| `CreateBackfill` | Creates a backfill for partially filled matches |
| `UpdateBackfill` | Updates an existing backfill with new data |
| `AcknowledgeBackfill` | Updates a backfill's last acknowledged time |

### Implementation

The Frontend Service is implemented as a gRPC service in the `frontendService` struct. When creating a ticket, it generates a unique ID, sets creation timestamp, stores the ticket in Redis, and indexes its searchable fields to make it available for matching.

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant FE as "frontendService"
    participant SS as "redisBackend"
    
    Client->>FE: "CreateTicket(request)"
    FE->>FE: "Generate ticket ID"
    FE->>SS: "CreateTicket(ctx, ticket)"
    FE->>SS: "IndexTicket(ctx, ticket)"
    FE-->>Client: "Return ticket"
    
    Client->>FE: "WatchAssignments(ticketId)"
    loop "Until match found"
        FE->>SS: "GetAssignments(ctx, id, callback)"
        SS-->>FE: "Assignment updates"
        FE-->>Client: "Assignment stream response"
    end
```

Sources:
- [internal/app/frontend/frontend_service.go:34-39]()
- [internal/app/frontend/frontend_service.go:48-95]()
- [internal/app/frontend/frontend_service.go:278-316]()

## Backend Service

The Backend Service handles the execution of Match Functions to generate match proposals and the assignment of tickets to matches.

### Key Responsibilities

- Running Match Functions to generate match proposals
- Coordinating with the Synchronizer for proposal evaluation
- Assigning tickets to accepted matches
- Managing backfills and their lifecycle
- Releasing tickets when needed

### API Methods

| Method | Description |
|--------|-------------|
| `FetchMatches` | Runs Match Functions and processes proposals |
| `AssignTickets` | Assigns tickets to matches with connection details |
| `ReleaseTickets` | Removes tickets from pending release state |
| `ReleaseAllTickets` | Releases all tickets in the system |

### Implementation

The Backend Service (`backendService`) communicates with Match Functions (either via gRPC or HTTP) and the Synchronizer. It passes match profiles to Match Functions, collects proposals, and forwards them to the Synchronizer for evaluation.

```mermaid
graph TD
    subgraph "BackendService.FetchMatches"
        BE["backendService"]
        SC["synchronizerClient"]
        
        MMF_GRPC["callGrpcMmf()"]
        MMF_HTTP["callHttpMmf()"]
        
        SYNC["synchronizerStream"]
    end
    
    BE --> SC
    BE --> |"config.Type == GRPC"| MMF_GRPC
    BE --> |"config.Type == REST"| MMF_HTTP
    
    MMF_GRPC --> |"Match proposals"| SYNC
    MMF_HTTP --> |"Match proposals"| SYNC
    
    SYNC --> |"Selected matches"| BE
    BE --> |"AssignTickets()"| SS["State Store"]
```

Sources:
- [internal/app/backend/backend_service.go:46-52]()
- [internal/app/backend/backend_service.go:62-117]()
- [internal/app/backend/backend_service.go:209-324]()
- [internal/app/backend/backend_service.go:355-369]()

## Synchronizer Service

The Synchronizer coordinates the evaluation of match proposals across multiple Backend instances, ensuring that tickets are not double-assigned.

### Key Responsibilities

- Managing evaluation cycles
- Collecting proposals from multiple Match Functions
- Sending proposals to the Evaluator
- Adding matched tickets to pending release state
- Returning accepted matches to Backend services

### Implementation

The Synchronizer (`synchronizerService`) implements a sophisticated pipeline using channels to manage the flow of data between components:

```mermaid
graph TD
    subgraph "Synchronizer Pipeline"
        REG["Registration Phase"]
        PROP["Proposal Collection"]
        EVAL["Evaluation Phase"]
        RES["Results Distribution"]
    end
    
    BE["Backend Services"] --> |"Synchronize()"| REG
    REG --> |"startMmfs signal"| BE
    BE --> |"Match proposals"| PROP
    PROP --> |"Proposals"| EVAL
    EVAL --> |"Selected matches"| RES
    RES --> |"Match IDs"| BE
    RES --> |"AddTicketsToPendingRelease()"| SS["State Store"]
```

The Synchronizer manages cycle timing with configurable intervals:

| Configuration | Description | Default |
|---------------|-------------|---------|
| `registrationInterval` | Time window for backends to register | 1 second |
| `proposalCollectionInterval` | Maximum time to collect proposals | 10 seconds |

Sources:
- [internal/app/synchronizer/synchronizer_service.go:64-74]()
- [internal/app/synchronizer/synchronizer_service.go:91-162]()
- [internal/app/synchronizer/synchronizer_service.go:210-304]()
- [internal/app/synchronizer/synchronizer.go:52-66]()

## State Store

The State Store is a Redis-based storage system that maintains the state of tickets, backfills, and assignments. It serves as the central data store for all Open Match components.

### Key Responsibilities

- Storing and retrieving tickets and backfills
- Indexing tickets and backfills for efficient querying
- Managing assignment state
- Handling distributed locking for concurrent operations
- Managing ticket lifecycle and backfill expiration

### Interface

The State Store provides a comprehensive interface defined in `statestore.Service`:

```mermaid
classDiagram
    class Service {
        +HealthCheck(ctx) error
        +Close() error
        
        +CreateTicket(ctx, ticket) error
        +GetTicket(ctx, id) *Ticket, error
        +DeleteTicket(ctx, id) error
        +IndexTicket(ctx, ticket) error
        +DeindexTicket(ctx, id) error
        
        +CreateBackfill(ctx, backfill, ticketIDs) error
        +GetBackfill(ctx, id) *Backfill, []string, error
        +UpdateBackfill(ctx, backfill, ticketIDs) error
        +DeleteBackfill(ctx, id) error
        
        +UpdateAssignments(ctx, req) *Response, []*Ticket, error
        +GetAssignments(ctx, id, callback) error
        
        +NewMutex(key) RedisLocker
    }
```

### Redis Implementation

The State Store is implemented as a `redisBackend` that uses various Redis data structures:

- **Key-Value Storage**: For tickets and backfills
- **Sorted Sets**: For managing pending releases and backfill acknowledgments
- **Hash Tables**: For indexing searchable fields
- **Distributed Locks**: For handling concurrent backfill updates

```mermaid
graph TD
    subgraph "Redis Data Structures"
        KV["Key-Value Storage"]
        SZ["Sorted Sets"]
        HASH["Hash Tables"]
        LOCK["Distributed Locks"]
    end
    
    KV --> |"Ticket storage"| TicketID["ticket:{id}"]
    KV --> |"Backfill storage"| BackfillID["backfill:{id}"]
    
    SZ --> |"Pending Release"| PendingRelease["pending_release"]
    SZ --> |"Backfill Acknowledgment"| BackfillAck["backfill_last_ack_time"]
    
    HASH --> |"Indexed Tickets"| AllTickets["allTickets"]
    HASH --> |"Indexed Backfills"| AllBackfills["allBackfills"]
    
    LOCK --> |"Backfill Mutex"| BackfillLock["lock/{id}"]
```

Sources:
- [internal/statestore/public.go:26-120]()
- [internal/statestore/redis.go:58-70]()
- [internal/statestore/backfill.go:46-462]()

## Match Functions and Evaluator

Match Functions and the Evaluator are customizable components where game developers implement their matchmaking logic.

### Match Functions

Match Functions generate match proposals based on tickets in the pool:

- Can be implemented as gRPC or HTTP services
- Take a `MatchProfile` as input
- Return a stream of match proposals

### Evaluator

The Evaluator selects which match proposals to accept when there are conflicts:

- Can be implemented as gRPC or HTTP services
- Takes a stream of match proposals as input
- Returns a stream of selected match IDs

### Integration Pattern

```mermaid
sequenceDiagram
    participant BE as "backendService"
    participant MMF as "MatchFunction"
    participant SY as "synchronizerService"
    participant EVAL as "Evaluator"
    
    BE->>MMF: "Run(matchProfile)"
    MMF-->>BE: "Stream of Proposals"
    BE->>SY: "Synchronize(proposals)"
    SY->>EVAL: "Evaluate(proposals)"
    EVAL-->>SY: "Selected match IDs"
    SY-->>BE: "Selected match IDs"
```

Sources:
- [internal/app/backend/backend_service.go:209-324]()
- [internal/app/synchronizer/evaluator_client.go:42-286]()

## Complete Data Flow

The following diagram shows the end-to-end flow of data through Open Match components:

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant FE as "frontendService"
    participant BE as "backendService"
    participant SY as "synchronizerService"
    participant MMF as "MatchFunction"
    participant EVAL as "Evaluator"
    participant SS as "redisBackend"
    
    Client->>FE: "CreateTicket(ticket)"
    FE->>SS: "CreateTicket(ctx, ticket)"
    FE->>SS: "IndexTicket(ctx, ticket)"
    
    Client->>FE: "WatchAssignments(ticket_id)"
    
    BE->>SY: "Synchronize()"
    SY-->>BE: "StartMMFs signal"
    
    BE->>MMF: "Run(matchProfile)"
    MMF->>SS: "Query tickets matching criteria"
    SS-->>MMF: "Matching tickets"
    MMF->>BE: "Match proposals"
    
    BE->>SY: "Send match proposals"
    SY->>EVAL: "Evaluate(proposals)"
    EVAL-->>SY: "Selected match IDs"
    SY->>SS: "AddTicketsToPendingRelease(ids)"
    SY-->>BE: "Selected match IDs"
    
    BE->>SS: "AssignTickets(tickets, assignment)"
    BE->>SS: "DeindexTicket(id)"
    
    FE->>SS: "GetAssignments(ctx, id, callback)"
    SS-->>FE: "Assignment for ticket"
    FE-->>Client: "Assignment"
```

Sources:
- [internal/app/frontend/frontend_service.go:48-316]()
- [internal/app/backend/backend_service.go:62-117]()
- [internal/app/synchronizer/synchronizer_service.go:91-162]()
- [internal/app/backend/backend_service.go:421-456]()

## Communication Between Components

All core components in Open Match communicate using gRPC. The system uses Protocol Buffers for defining service interfaces and message structures.

### Internal Communication

The Backend Service communicates with the Synchronizer using an internal API defined in the `ipb` package:

```mermaid
graph TD
    BE["backendService"]
    SYNC["synchronizerClient"]
    SY["synchronizerService"]
    
    BE --> |"synchronize(ctx)"| SYNC
    SYNC --> |"SynchronizeRequest"| SY
    SY --> |"SynchronizeResponse"| SYNC
    SYNC --> |"Match IDs"| BE
```

Sources:
- [internal/app/backend/synchronizer_client.go:32-49]()
- [internal/ipb/synchronizer.pb.go:38-155]()
- [internal/api/synchronizer.proto:21-48]()

### Match Function Communication

Backend Service supports two types of communication with Match Functions:

| Type | Interface | Implementation |
|------|-----------|---------------|
| gRPC | `MatchFunctionClient.Run()` | `callGrpcMmf()` |
| HTTP | REST endpoint | `callHttpMmf()` |

Sources:
- [internal/app/backend/backend_service.go:214-324]()

## Configuration Options

Key configuration options for Open Match components:

| Component | Configuration | Description |
|-----------|---------------|-------------|
| State Store | `redis.hostname` | Redis hostname |
| State Store | `redis.port` | Redis port |
| State Store | `redis.pool.maxIdle` | Maximum idle Redis connections |
| State Store | `redis.pool.maxActive` | Maximum active Redis connections |
| State Store | `pendingReleaseTimeout` | Timeout for pending ticket releases |
| State Store | `backfillLockTimeout` | Timeout for backfill locks (default: 1 minute) |
| Synchronizer | `registrationInterval` | Duration of registration window (default: 1 second) |
| Synchronizer | `proposalCollectionInterval` | Max duration for proposal collection (default: 10 seconds) |
| Evaluator | `api.evaluator.hostname` | Evaluator service hostname |
| Evaluator | `api.evaluator.grpcport` | Evaluator service gRPC port |
| Evaluator | `api.evaluator.httpport` | Evaluator service HTTP port |

Sources:
- [internal/statestore/redis.go:81-162]()
- [internal/statestore/backfill.go:465-484]()
- [internal/app/synchronizer/synchronizer_service.go:494-518]()
- [internal/app/synchronizer/evaluator_client.go:48-62]()
- [internal/statestore/testing/consts.go:20-41]()

---

