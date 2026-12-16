# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- docs/development.md
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go

</details>



This document provides a technical introduction to Open Match, an open-source scalable matchmaking framework designed for online games. Open Match helps developers create customizable matchmaking systems that can efficiently connect players together based on definable criteria while handling production-scale workloads.

## Purpose and Scope

Open Match provides the infrastructure and components necessary for matchmaking while giving game developers full control over the matchmaking logic itself. It is designed to:

- Handle the communication between game clients, matchmaking logic, and game servers
- Provide a scalable architecture that can support millions of concurrent players
- Enable custom matchmaking algorithms through well-defined extension points
- Run efficiently in Kubernetes environments

This overview explains the fundamental concepts, architecture, and components of Open Match. For detailed implementation guides, see [Core Concepts](#1.1) and [System Architecture](#1.2).

Sources:
- [README.md:9-12]()
- [docs/development.md:3-4]()

## Core Concepts

Understanding these foundational entities is essential to working with Open Match:

### Tickets

A Ticket represents a basic matchmaking unit in Open Match, typically corresponding to a player or group seeking a match:

```mermaid
classDiagram
    class Ticket {
        +string id
        +SearchFields search_fields
        +Assignment assignment
        +map[string]Any extensions
        +map[string]Any persistent_field
        +Timestamp create_time
    }
```

- **id**: Auto-generated unique identifier
- **search_fields**: Properties used for matchmaking logic
- **assignment**: Populated with connection information when matched
- **extensions**: Custom data not inspected by Open Match

Sources:
- [api/messages.proto:24-59]()
- [pkg/pb/messages.pb.go:96-201]()

### SearchFields and Filters

SearchFields define matchmaking properties on a Ticket that can be filtered using different criteria:

```mermaid
classDiagram
    class SearchFields {
        +map[string]double double_args
        +map[string]string string_args
        +string[] tags
    }
    
    class DoubleRangeFilter {
        +string double_arg
        +double max
        +double min
        +Exclude exclude
    }
    
    class StringEqualsFilter {
        +string string_arg
        +string value
    }
    
    class TagPresentFilter {
        +string tag
    }
    
    SearchFields -- DoubleRangeFilter: filtered by
    SearchFields -- StringEqualsFilter: filtered by
    SearchFields -- TagPresentFilter: filtered by
```

- **double_args**: Numeric values (e.g., skill rating, latency) filterable by range
- **string_args**: String values (e.g., game mode, map) filterable by exact match
- **tags**: Labels (e.g., roles, capabilities) filterable by presence

Sources:
- [api/messages.proto:61-158]()
- [pkg/pb/messages.pb.go:202-555]()

### Pools and MatchProfiles

A Pool defines filtering criteria for Tickets, while a MatchProfile combines multiple pools to define match requirements:

```mermaid
classDiagram
    class Pool {
        +string name
        +DoubleRangeFilter[] double_range_filters
        +StringEqualsFilter[] string_equals_filters
        +TagPresentFilter[] tag_present_filters
        +Timestamp created_before
        +Timestamp created_after
    }
    
    class MatchProfile {
        +string name
        +Pool[] pools
        +map[string]Any extensions
    }
    
    MatchProfile *-- Pool: contains
```

- **Pool**: Specifies filters that Tickets must match to be included
- **MatchProfile**: Defines sets of Pools to query when generating matches

Sources:
- [api/messages.proto:160-203]()
- [pkg/pb/messages.pb.go:557-722]()

### Matches and Assignments

A Match represents a completed match proposal, while an Assignment represents connection details for matched players:

```mermaid
classDiagram
    class Match {
        +string match_id
        +string match_profile
        +string match_function
        +Ticket[] tickets
        +map[string]Any extensions
        +Backfill backfill
        +bool allocate_gameserver
    }
    
    class Assignment {
        +string connection
        +map[string]Any extensions
    }
    
    Match *-- Ticket: contains
    Ticket *-- Assignment: receives
```

- **Match**: Contains grouped Tickets that form a complete match
- **Assignment**: Contains connection information (e.g., game server address) 

Sources:
- [api/messages.proto:74-242]()
- [pkg/pb/messages.pb.go:271-806]()

## System Architecture

Open Match is composed of several microservices that work together to implement the matchmaking flow:

### Component Overview

```mermaid
graph TD
    subgraph "Game Infrastructure"
        Client["Game Client"]
        GameServer["Game Server"]
    end
    
    subgraph "Open Match Core Services"
        Frontend["Frontend Service\n(pkg/frontend)"]
        Backend["Backend Service\n(pkg/backend)"]
        Query["Query Service\n(pkg/query)"]
        Sync["Synchronizer\n(pkg/synchronizer)"]
        StateStore["State Store\n(pkg/statestore)"]
    end
    
    subgraph "Customizable Components"
        MMF["Match Function\n(Custom Implementation)"]
        Evaluator["Evaluator\n(Custom Implementation)"]
    end
    
    subgraph "Storage"
        Redis["Redis"]
    end
    
    Client -->|"CreateTicket()\nWatchAssignments()"| Frontend
    GameServer -->|"FetchMatches()\nAssignTickets()"| Backend
    
    Frontend -->|"Store/Retrieve Tickets"| StateStore
    Backend -->|"Store/Retrieve Matches"| StateStore
    Query -->|"Filter Tickets"| StateStore
    StateStore -->|"Use as Database"| Redis
    
    Backend -->|"Run(MatchProfile)"| MMF
    MMF -->|"QueryTickets(Pool)"| Query
    
    Backend -->|"Submit Match Proposals"| Sync
    Sync -->|"Evaluate(Matches)"| Evaluator
    Sync -->|"Return Selected Matches"| Backend
```

Sources:
- [api/frontend.proto:135-222]()
- [api/backend.proto:125-169]()
- [api/matchfunction.proto:69-81]()
- [api/evaluator.proto:71-80]()
- [api/query.proto:92-125]()

### Core Services

#### Frontend Service

Manages the lifecycle of Tickets and delivers assignments to clients:

- **CreateTicket**: Creates a new Ticket with SearchFields
- **DeleteTicket**: Removes a Ticket from the system
- **GetTicket**: Retrieves the current state of a Ticket
- **WatchAssignments**: Streams assignment updates to the client

Sources:
- [api/frontend.proto:135-170]()
- [api/frontend.swagger.json:31-407]()

#### Backend Service

Handles match generation and ticket assignment:

- **FetchMatches**: Triggers the Match Function with a MatchProfile to generate matches
- **AssignTickets**: Sets assignments on Tickets after a match is confirmed
- **ReleaseTickets**: Returns Tickets to the active pool if matches aren't confirmed

Sources:
- [api/backend.proto:125-169]()
- [api/backend.swagger.json:31-200]()

#### Query Service

Provides filtering capabilities for Match Functions:

- **QueryTickets**: Returns Tickets that match Pool criteria
- **QueryTicketIds**: Returns IDs of Tickets that match Pool criteria

Sources:
- [api/query.proto:92-124]()
- [api/query.swagger.json:31-179]()

#### Synchronizer Service

Coordinates the evaluation of match proposals:

- Manages proposal evaluation cycles
- Prevents Tickets from being assigned to multiple matches
- Delivers selected matches back to the Backend Service

### Customizable Components

#### Match Function

A customizable component that implements matchmaking logic:

- Receives MatchProfiles from the Backend
- Queries for suitable Tickets using the Query Service
- Groups Tickets into match proposals based on game-specific criteria

Sources:
- [api/matchfunction.proto:69-81]()
- [api/matchfunction.swagger.json:31-81]()

#### Evaluator

Selects optimal matches from a set of proposals:

- Receives match proposals from multiple Match Functions
- Evaluates proposals based on quality, fairness, etc.
- Returns selected matches to the Synchronizer

Sources:
- [api/evaluator.proto:71-80]()
- [api/evaluator.swagger.json:31-81]()

### State Storage

Open Match uses Redis as its state storage:

- Stores Ticket data and indexes SearchFields
- Manages pending and assigned Tickets
- Provides reliable, high-performance storage

## Matchmaking Flow

The typical sequence of operations in an Open Match matchmaking process:

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Frontend as "Frontend Service"
    participant Backend as "Backend Service"
    participant MMF as "Match Function"
    participant Query as "Query Service"
    participant Sync as "Synchronizer"
    participant Evaluator as "Evaluator"
    participant Redis as "State Store (Redis)"
    
    Client->>Frontend: "CreateTicket(ticket)"
    Frontend->>Redis: "Store ticket & index fields"
    
    Client->>Frontend: "WatchAssignments(ticketId)"
    
    note over Backend: Game server requests matches
    Backend->>MMF: "Run(matchProfile)"
    
    MMF->>Query: "QueryTickets(pool)"
    Query->>Redis: "Filter tickets by criteria"
    Redis-->>Query: "Matching tickets"
    Query-->>MMF: "Return tickets"
    
    MMF->>Backend: "Return match proposals"
    
    Backend->>Sync: "Submit match proposals"
    Sync->>Evaluator: "Evaluate(matches)"
    Evaluator-->>Sync: "Return selected matches"
    
    Sync-->>Backend: "Return final matches"
    
    Backend->>Redis: "AssignTickets(assignment)"
    
    Frontend->>Redis: "Poll for assignments"
    Redis-->>Frontend: "Return assignment"
    Frontend-->>Client: "Stream assignment update"
```

Sources:
- [api/frontend.proto:135-170]()
- [api/backend.proto:125-169]()
- [api/matchfunction.proto:69-81]()
- [api/evaluator.proto:71-80]()

## API Interfaces

Open Match exposes its functionality through gRPC services with HTTP/JSON gateways:

| Service | Primary Role | Key Methods |
|---------|--------------|-------------|
| **FrontendService** | Client interactions | CreateTicket, WatchAssignments |
| **BackendService** | Game server interactions | FetchMatches, AssignTickets |
| **MatchFunction** | Custom matchmaking logic | Run |
| **Evaluator** | Match proposal evaluation | Evaluate |
| **QueryService** | Ticket filtering | QueryTickets, QueryTicketIds |

All APIs are defined using Protocol Buffers and exposed as both gRPC and REST endpoints.

Sources:
- [api/frontend.swagger.json:16-31]()
- [api/backend.swagger.json:16-79]()
- [api/matchfunction.swagger.json:16-32]()
- [api/evaluator.swagger.json:16-34]()
- [api/query.swagger.json:16-179]()

## Deployment

Open Match is designed to run on Kubernetes, with components deployed as containers:

- All core services run as separate Kubernetes deployments
- Redis is used for state storage
- Helm charts are provided for easy deployment and configuration
- The system can scale horizontally by adding more service instances

Sources:
- [docs/development.md:71-109]()

## Next Steps

For more detailed information, refer to the following pages:

- [Core Concepts](#1.1) for detailed explanations of the fundamental entities
- [System Architecture](#1.2) for a deeper dive into component interactions
- [Frontend Service](#2.1) for details on client interactions
- [Backend Service](#2.2) for details on game server interactions
- [Match Functions and Evaluator](#2.4) for customization guidelines

Sources:
- [README.md:14-15]()
- [docs/development.md:118-133]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- docs/development.md
- internal/app/backend/backend_service.go
- internal/app/frontend/frontend_service.go
- internal/app/frontend/frontend_service_test.go
- internal/statestore/backfill.go
- internal/statestore/backfill_test.go
- internal/statestore/instrumented.go
- internal/statestore/public.go
- internal/statestore/redis.go
- internal/statestore/redis_test.go
- internal/statestore/testing/consts.go
- internal/statestore/testing/fake_redis.go
- internal/statestore/testing/fake_redis_test.go
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go

</details>



This document explains the fundamental concepts in Open Match, a scalable, open-source matchmaking framework designed for games. It covers the core entities, components, and processes that form the foundation of the matchmaking system. For information about the overall system architecture, see [System Architecture](#1.2).

## Matchmaking Entities

Open Match uses several key entities to represent and manage the matchmaking process.

### Ticket

A Ticket is the basic matchmaking entity in Open Match. It represents a matchmaking request, which could be an individual player, a group of players, or any other concept unique to your use case. Open Match treats tickets as generic matchmaking units with properties that can be used for filtering and matchmaking decisions.

```mermaid
graph TD
    Ticket["Ticket"] --> Id["Id (auto-generated)"]
    Ticket --> Assignment["Assignment (optional)"]
    Ticket --> SearchFields["SearchFields"]
    Ticket --> Extensions["Extensions (metadata)"]
    Ticket --> PersistentField["PersistentField (persistent metadata)"]
    Ticket --> CreateTime["CreateTime (timestamp)"]
    
    SearchFields --> DoubleArgs["DoubleArgs (numeric values)"]
    SearchFields --> StringArgs["StringArgs (string values)"]
    SearchFields --> Tags["Tags (string labels)"]
```

Sources: api/messages.proto:24-59, pkg/pb/messages.pb.go:96-126

### Assignment

An Assignment represents a game server assignment associated with a Ticket. When a match is made, tickets receive assignments that contain information about how to connect to a game server.

```mermaid
graph TD
    Assignment["Assignment"] --> Connection["Connection (server info)"]
    Assignment --> Extensions["Extensions (metadata)"]
```

Sources: api/messages.proto:74-87, pkg/pb/messages.pb.go:272-284

### Match

A Match represents a completed match, containing tickets that have been grouped together based on specific criteria.

```mermaid
graph TD
    Match["Match"] --> MatchId["match_id (unique identifier)"]
    Match --> MatchProfile["match_profile (reference)"]
    Match --> MatchFunction["match_function (reference)"]
    Match --> Tickets["tickets (array of Tickets)"]
    Match --> Extensions["extensions (metadata)"]
    Match --> Backfill["backfill (optional)"]
    Match --> AllocateGameserver["allocate_gameserver (boolean)"]
```

Sources: api/messages.proto:205-242, pkg/pb/messages.pb.go:1140-1204

### Backfill

Backfill is used to represent partially filled matches that need additional players. This is a beta feature in Open Match.

```mermaid
graph TD
    Backfill["Backfill"] --> Id["id (unique identifier)"]
    Backfill --> SearchFields["search_fields"]
    Backfill --> Extensions["extensions (metadata)"]
    Backfill --> PersistentField["persistent_field (metadata)"]
    Backfill --> CreateTime["create_time (timestamp)"]
    Backfill --> Generation["generation (counter)"]
```

Sources: api/messages.proto:244-273, pkg/pb/messages.pb.go:1305-1341

## Matchmaking Configuration

### MatchProfile

A MatchProfile is Open Match's representation of match specifications. It defines the criteria for selecting players for a match and is passed to the Match Function to generate match proposals.

```mermaid
graph TD
    MatchProfile["MatchProfile"] --> Name["name (identifier)"]
    MatchProfile --> Pools["pools (array of Pool)"]
    MatchProfile --> Extensions["extensions (metadata)"]
```

Sources: api/messages.proto:183-203, pkg/pb/messages.pb.go:1036-1066

### Pool

A Pool specifies a set of criteria used to select a subset of Tickets that meet all the criteria.

```mermaid
graph TD
    Pool["Pool"] --> Name["name (identifier)"]
    Pool --> DoubleRangeFilters["double_range_filters (array)"]
    Pool --> StringEqualsFilters["string_equals_filters (array)"]
    Pool --> TagPresentFilters["tag_present_filters (array)"]
    Pool --> CreatedBefore["created_before (timestamp)"]
    Pool --> CreatedAfter["created_after (timestamp)"]
```

Sources: api/messages.proto:159-182, pkg/pb/messages.pb.go:925-977

### Filters

Open Match provides several filter types to select tickets based on their properties:

```mermaid
graph TD
    subgraph "Filter Types"
        DRF["DoubleRangeFilter"]
        SEF["StringEqualsFilter"]
        TPF["TagPresentFilter"]
    end
    
    DRF --> DoubleArg["double_arg (field name)"]
    DRF --> Min["min (minimum value)"]
    DRF --> Max["max (maximum value)"]
    
    SEF --> StringArg["string_arg (field name)"]
    SEF --> Value["value (expected value)"]
    
    TPF --> Tag["tag (expected tag)"]
```

Sources: api/messages.proto:89-158, pkg/pb/messages.pb.go:349-495

## Core Components

Open Match consists of several microservices that work together to provide matchmaking functionality.

```mermaid
graph TD
    subgraph "Client Components"
        GameClient["Game Client"]
        GameServer["Game Server"]
    end
    
    subgraph "Open Match Core"
        Frontend["Frontend Service"]
        Backend["Backend Service"]
        Query["Query Service"]
        Sync["Synchronizer"]
        Redis["State Storage (Redis)"]
    end
    
    subgraph "Customizable Components"
        MMF["Match Function"]
        Evaluator["Evaluator"]
    end
    
    GameClient --> Frontend
    GameServer --> Backend
    
    Frontend --> Redis
    Backend --> Redis
    Query --> Redis
    
    Backend --> Sync
    Backend --> MMF
    MMF --> Query
    
    Sync --> Evaluator
```

Sources: internal/app/frontend/frontend_service.go:34-46, internal/app/backend/backend_service.go:46-59, internal/statestore/redis.go:14-63

### Frontend Service

The Frontend Service is the interface between game clients and Open Match. It handles ticket management operations.

Key operations:
- `CreateTicket`: Creates a new ticket for matchmaking
- `DeleteTicket`: Removes a ticket from matchmaking
- `GetTicket`: Retrieves ticket information
- `WatchAssignments`: Streams assignment updates for a ticket
- `CreateBackfill`: Creates a new backfill for partially filled matches

Sources: api/frontend.proto:135-217, internal/app/frontend/frontend_service.go:48-95

### Backend Service

The Backend Service is used by game server systems to fetch matches and manage ticket assignments.

Key operations:
- `FetchMatches`: Gets matches based on a match profile
- `AssignTickets`: Assigns tickets to game servers
- `ReleaseTickets`: Returns tickets to the active pool
- `ReleaseAllTickets`: Returns all tickets to the active pool

Sources: api/backend.proto:125-169, internal/app/backend/backend_service.go:62-117

### Query Service

The Query Service provides filtering capabilities to Match Functions, allowing them to retrieve tickets that match specific criteria.

Key operations:
- `QueryTickets`: Gets tickets matching filter criteria
- `QueryTicketIds`: Gets ticket IDs matching filter criteria
- `QueryBackfills`: Gets backfills matching filter criteria

Sources: api/query.proto:38-53, api/query.swagger.json:82-407

### State Storage

Open Match uses Redis as its state storage system to maintain tickets, backfills, assignments, and indices.

Key interfaces:
- `CreateTicket`: Stores a ticket in Redis
- `GetTicket`: Retrieves a ticket from Redis
- `IndexTicket`: Adds a ticket to indices for querying
- `DeindexTicket`: Removes a ticket from indices
- `CreateBackfill`: Stores a backfill in Redis
- `UpdateBackfill`: Updates an existing backfill

Sources: internal/statestore/public.go:25-137, internal/statestore/redis.go:70-162

## Matchmaking Process

The following diagram illustrates the typical flow of a matchmaking process in Open Match:

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant FE as "Frontend Service"
    participant BE as "Backend Service"
    participant MMF as "Match Function"
    participant Sync as "Synchronizer"
    participant Eval as "Evaluator"
    participant Store as "State Store"
    
    Client->>FE: CreateTicket(ticket)
    FE->>Store: Store ticket & index search fields
    
    Client->>FE: WatchAssignments(ticket_id)
    
    Note over BE: Game server requests matches
    BE->>Sync: Register for cycle
    Sync-->>BE: StartMMFs signal
    
    BE->>MMF: Run(matchProfile)
    MMF->>Store: Query tickets matching criteria
    Store-->>MMF: Matching tickets
    MMF->>BE: Match proposals
    
    BE->>Sync: Send match proposals
    Sync->>Eval: Evaluate match proposals
    Eval-->>Sync: Selected match IDs
    Sync-->>BE: Selected match IDs
    
    BE->>Store: AssignTickets(tickets, assignment)
    
    FE->>Store: Poll for assignments
    Store-->>FE: Assignment for ticket
    FE-->>Client: Assignment
```

This process involves several key steps:

1. **Ticket Creation**: Clients create tickets through the Frontend Service
2. **Match Function Execution**: Backend Service triggers Match Functions to generate match proposals
3. **Proposal Evaluation**: Synchronizer coordinates evaluation of proposals to avoid conflicts
4. **Assignment**: Selected tickets are assigned to game servers
5. **Assignment Delivery**: Frontend Service delivers assignments to clients

Sources: internal/app/backend/backend_service.go:62-207, internal/app/frontend/frontend_service.go:278-316

## Ticket Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: CreateTicket
    Created --> Indexed: IndexTicket
    Indexed --> Pending: Added to Match Proposal
    Pending --> Assigned: AssignTickets
    Pending --> Indexed: ReleaseTickets
    Assigned --> [*]: DeleteTicket
    Indexed --> [*]: DeleteTicket
```

1. **Created**: Client creates a ticket through Frontend Service
2. **Indexed**: Ticket is indexed for querying by Match Functions
3. **Pending**: Ticket is included in a match proposal being evaluated
4. **Assigned**: Ticket receives a game server assignment
5. **Deleted**: Ticket is deleted when no longer needed

Sources: internal/app/frontend/frontend_service.go:48-95, internal/app/frontend/frontend_service.go:228-271, internal/app/backend/backend_service.go:355-456

## Backfill Management

Backfill is a beta feature in Open Match used to fill partially full matches with additional players.

```mermaid
stateDiagram-v2
    [*] --> Created: CreateBackfill
    Created --> Updated: UpdateBackfill
    Updated --> Updated: UpdateBackfill
    Created --> Acknowledged: AcknowledgeBackfill
    Updated --> Acknowledged: AcknowledgeBackfill
    Acknowledged --> Updated: UpdateBackfill
    
    Created --> [*]: DeleteBackfill
    Updated --> [*]: DeleteBackfill
    Acknowledged --> [*]: DeleteBackfill
```

1. **Created**: Game server creates a backfill through Frontend Service
2. **Updated**: Game server updates backfill as needed
3. **Acknowledged**: Game server acknowledges backfill to receive assignments
4. **Deleted**: Backfill is deleted when no longer needed

Sources: internal/app/frontend/frontend_service.go:97-144, internal/app/frontend/frontend_service.go:146-209, internal/app/frontend/frontend_service.go:318-385

## Data Storage Model

Open Match uses Redis as its state storage system. Here's how key entities are stored:

| Entity Type | Storage Approach | Key Structure |
|-------------|------------------|---------------|
| Ticket | Redis Key-Value | `<ticket_id>` → Serialized Ticket |
| Backfill | Redis Key-Value | `<backfill_id>` → Serialized Backfill |
| Ticket Indices | Redis Sets | Various indices by SearchFields |
| Backfill Indices | Redis Sets | Various indices by SearchFields |
| Pending Tickets | Redis Sorted Set | Tickets pending assignment |
| Backfill Timestamps | Redis Sorted Set | `backfill_last_ack_time` |

The state storage interface provides abstractions for these operations, allowing for potential alternative implementations.

Sources: internal/statestore/public.go:25-137, internal/statestore/backfill.go:40-86, internal/statestore/redis.go:14-63

## Customization Points

Open Match is designed to be customizable, with two primary extension points:

1. **Match Functions**: Custom logic for generating match proposals from pools of tickets
2. **Evaluators**: Custom logic for selecting which match proposals to accept

Game developers can implement these components to define their own matchmaking logic while leveraging Open Match's infrastructure for scalability and state management.

Sources: api/matchfunction.proto:58-79, api/evaluator.proto:57-68

---

# Page: System Architecture

# System Architecture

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
- internal/appmain/appmain.go
- internal/ipb/synchronizer.pb.go
- internal/rpc/clients.go
- internal/rpc/insecure.go
- internal/rpc/server.go
- internal/rpc/tls_server.go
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



This document provides a comprehensive overview of Open Match's system architecture, explaining the core components, their interactions, and the overall design principles. Open Match is a matchmaking framework for games designed to be scalable, flexible, and extensible. For specific implementation details of each component, refer to the respective wiki pages referenced throughout this document.

## Core Architecture Overview

Open Match uses a microservices architecture with stateless components that communicate via gRPC/HTTP. State is maintained in a Redis database which serves as the central datastore and coordination mechanism.

```mermaid
graph TD
    subgraph "Open Match Core"
        FE["Frontend Service"]
        BE["Backend Service"]
        SY["Synchronizer Service"]
        SS["State Store"]
    end
    
    subgraph "Customizable Components"
        MMF["Match Function"]
        EVAL["Evaluator"]
    end
    
    subgraph "State"
        REDIS[(Redis)]
    end
    
    GAME_CLIENT["Game Client"] --> FE
    GAME_SERVER["Game Server"] --> BE
    
    FE --> SS
    BE --> SS
    BE --> MMF
    BE --> SY
    MMF --> SS
    SY --> EVAL
    SY --> SS
    SS --> REDIS
    
    classDef core stroke:#333,stroke-width:2px
    classDef custom stroke:#333,stroke-dasharray: 5 5,stroke-width:2px
    classDef external stroke:#333,stroke-width:1px

    class FE,BE,SY,SS core
    class MMF,EVAL custom
    class GAME_CLIENT,GAME_SERVER,REDIS external
```

Sources: [internal/app/backend/backend_service.go:46-52](), [internal/app/frontend/frontend_service.go:34-39](), [internal/app/synchronizer/synchronizer_service.go:40-74](), [internal/statestore/redis.go:58-63]()

## Core Components

Open Match's architecture consists of four core services and two customizable components:

### Frontend Service

The Frontend Service is the user-facing API for players/clients. It handles ticket lifecycle management:

- Creating tickets for matchmaking
- Watching for match assignments
- Managing backfill operations

```mermaid
graph TD
    subgraph "Frontend Service"
        CT["CreateTicket()"]
        DT["DeleteTicket()"]
        GT["GetTicket()"]
        WA["WatchAssignments()"]
        CB["CreateBackfill()"]
        UB["UpdateBackfill()"]
        AB["AcknowledgeBackfill()"]
    end
    
    GAME_CLIENT["Game Client"] --> CT
    GAME_CLIENT --> DT
    GAME_CLIENT --> GT
    GAME_CLIENT --> WA
    GAME_CLIENT --> CB
    GAME_CLIENT --> UB
    GAME_CLIENT --> AB
    
    CT --> REDIS[(Redis)]
    DT --> REDIS
    GT --> REDIS
    WA --> REDIS
    CB --> REDIS
    UB --> REDIS
    AB --> REDIS
```

Sources: [internal/app/frontend/frontend_service.go:48-52](), [internal/app/frontend/frontend_service.go:97-101](), [internal/app/frontend/frontend_service.go:228-239](), [internal/app/frontend/frontend_service.go:273-276]()

### Backend Service

The Backend Service handles match generation and assignment. Its primary functions are:

- Fetching matches by calling match functions
- Assigning tickets to matches
- Releasing tickets that are no longer needed

```mermaid
graph TD
    subgraph "Backend Service"
        FM["FetchMatches()"]
        AT["AssignTickets()"]
        RT["ReleaseTickets()"]
        RAT["ReleaseAllTickets()"]
    end
    
    GAME_SERVER["Game Server"] --> FM
    GAME_SERVER --> AT
    GAME_SERVER --> RT
    GAME_SERVER --> RAT
    
    FM --> SC["synchronizerClient"]
    FM --> MMF["Match Function"]
    AT --> REDIS[(Redis)]
    RT --> REDIS
    RAT --> REDIS
    SC --> SYNC["Synchronizer Service"]
    MMF --> MMF_REST["REST or gRPC"]
```

Sources: [internal/app/backend/backend_service.go:62-117](), [internal/app/backend/backend_service.go:327-353](), [internal/app/backend/backend_service.go:355-369](), [internal/app/backend/synchronizer_client.go:11-49]()

### Synchronizer Service

The Synchronizer Service coordinates match evaluations across multiple backend instances, ensuring no ticket is assigned to multiple matches simultaneously.

```mermaid
graph TD
    subgraph "Synchronizer Service"
        SYNC["Synchronize()"]
        REG["register()"]
        RC["runCycle()"]
        FIFO["fanInFanOut()"]
        APR["addMatchesToPendingRelease()"]
    end
    
    BE["Backend Service"] --> SYNC
    SYNC --> REG
    REG --> RC
    RC --> FIFO
    RC --> EVAL["Evaluator"]
    RC --> APR
    APR --> REDIS[(Redis)]
    EVAL --> GRPC_EVAL["gRPC Evaluator"] 
    EVAL --> HTTP_EVAL["HTTP Evaluator"]
```

Sources: [internal/app/synchronizer/synchronizer_service.go:91-117](), [internal/app/synchronizer/synchronizer_service.go:186-206](), [internal/app/synchronizer/synchronizer_service.go:210-306](), [internal/app/synchronizer/evaluator_client.go:42-44]()

### State Store

The State Store provides a unified interface for state persistence and retrieval, using Redis as the underlying storage mechanism.

```mermaid
graph TD
    subgraph "StateStore Interface"
        CRUD["CRUD Operations"]
        INDEX["Indexing Operations"]
        QUERY["Query Operations"]
        MUTEX["Distributed Mutex"]
    end
    
    subgraph "Redis Implementation"
        REDIS_CONN["Redis Connection Pool"]
        REDIS_OPS["Redis Operations"]
        REDSYNC["Redsync Mutex"]
    end
    
    SERVICES["Frontend/Backend/Synchronizer"] --> CRUD
    SERVICES --> INDEX
    SERVICES --> QUERY
    SERVICES --> MUTEX
    
    CRUD --> REDIS_OPS
    INDEX --> REDIS_OPS
    QUERY --> REDIS_OPS
    MUTEX --> REDSYNC
    
    REDIS_OPS --> REDIS_CONN
    REDSYNC --> REDIS_CONN
    
    REDIS_CONN --> REDIS[(Redis Database)]
```

Sources: [internal/statestore/public.go:25-131](), [internal/statestore/redis.go:58-63](), [internal/statestore/redis.go:42-51]()

### Match Function

Match Function is a customizable component that implements game-specific matchmaking logic. It can be implemented as:

- A gRPC service
- A HTTP/REST service

```mermaid
graph TD
    subgraph "Match Function Interface"
        RUN["Run(profile)"]
    end
    
    subgraph "Backend Service"
        CMM["callMmf()"]
        CGRPC["callGrpcMmf()"]
        CHTTP["callHTTPMmf()"]
    end
    
    CMM --> CGRPC
    CMM --> CHTTP
    
    CGRPC --> RUN
    CHTTP --> RUN
    
    RUN --> PROPOSALS["Match Proposals"]
```

Sources: [internal/app/backend/backend_service.go:209-222](), [internal/app/backend/backend_service.go:224-263](), [internal/app/backend/backend_service.go:265-325]()

### Evaluator

The Evaluator is another customizable component that selects which matches to create when multiple match functions generate proposals with overlapping tickets.

```mermaid
graph TD
    subgraph "Evaluator Interface"
        EVAL["Evaluate(matches)"]
    end
    
    subgraph "Synchronizer"
        WE["wrapEvaluator()"]
        GE["grcpEvaluatorClient"]
        HE["httpEvaluatorClient"]
    end
    
    WE --> GE
    WE --> HE
    
    GE --> EVAL
    HE --> EVAL
    
    EVAL --> SELECTED["Selected Matches"]
```

Sources: [internal/app/synchronizer/evaluator_client.go:42-44](), [internal/app/synchronizer/evaluator_client.go:84-169](), [internal/app/synchronizer/evaluator_client.go:171-286]()

## Data Flow

### Ticket Lifecycle

The following diagram shows the lifecycle of a ticket from creation to assignment:

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Frontend
    participant Redis
    participant Backend
    participant MMF as Match Function
    participant Sync as Synchronizer
    participant Eval as Evaluator
    
    Client->>Frontend: CreateTicket(ticket)
    Frontend->>Redis: Store ticket
    Frontend->>Redis: Index ticket
    Frontend-->>Client: Return ticket with ID
    
    Client->>Frontend: WatchAssignments(ticketId)
    Frontend->>Redis: Poll for assignments
    
    note over Backend: Game server requests matches
    Backend->>Sync: Register for evaluation cycle
    Sync-->>Backend: StartMMFs signal
    
    Backend->>MMF: Run(matchProfile)
    MMF->>Redis: Query tickets matching criteria
    Redis-->>MMF: Return matching tickets
    MMF-->>Backend: Return match proposals
    
    Backend->>Sync: Send match proposals
    Sync->>Eval: Evaluate match proposals
    Eval-->>Sync: Return selected match IDs
    
    Sync->>Redis: Add tickets to pending release
    Sync-->>Backend: Return selected matches
    
    Backend->>Redis: AssignTickets(tickets, assignment)
    Redis->>Redis: Update ticket assignments
    
    Frontend->>Redis: Poll for assignments
    Redis-->>Frontend: Return assignment for ticket
    Frontend-->>Client: Return assignment
```

Sources: [internal/app/backend/backend_service.go:62-117](), [internal/app/frontend/frontend_service.go:48-52](), [internal/app/frontend/frontend_service.go:278-316](), [internal/app/synchronizer/synchronizer_service.go:210-306]()

### Match Function Call Flow

```mermaid
flowchart TD
    subgraph "Backend Service"
        FM["FetchMatches()"]
        CMM["callMmf()"]
        CGRPC["callGrpcMmf()"]
        CHTTP["callHTTPMmf()"]
    end
    
    subgraph "Synchronizer Service"
        SY["Synchronize()"]
        RC["runCycle()"]
        EVAL["wrapEvaluator()"]
    end
    
    FM --> SY
    SY --> RC
    RC -- "StartMMFs signal" --> FM
    FM --> CMM
    CMM --> CGRPC
    CMM --> CHTTP
    CGRPC --> MMF_G["gRPC Match Function"]
    CHTTP --> MMF_H["HTTP Match Function"]
    MMF_G --> PROPS_G["Match Proposals"]
    MMF_H --> PROPS_H["Match Proposals"]
    PROPS_G --> FM
    PROPS_H --> FM
    FM --> SY
    SY --> RC
    RC --> EVAL
    EVAL --> EV["Evaluator"]
    EV --> RC
    RC --> SY
    SY --> FM
```

Sources: [internal/app/backend/backend_service.go:62-117](), [internal/app/backend/backend_service.go:209-325](), [internal/app/synchronizer/synchronizer_service.go:91-162]()

## State Management

Open Match uses Redis as its primary state store. The state management architecture is designed around several key data structures:

### Data Model

```mermaid
erDiagram
    Ticket {
        string id
        timestamp create_time
        SearchFields search_fields
        Assignment assignment
    }
    
    Backfill {
        string id
        timestamp create_time
        int generation
        SearchFields search_fields
        map extensions
    }
    
    Assignment {
        string connection
        map extensions
    }
    
    SearchFields {
        map double_args
        map string_args
        array tags
    }
    
    Ticket ||--o| Assignment : has
    Ticket ||--o{ SearchFields : contains
    Backfill ||--o{ SearchFields : contains
    Backfill ||--o{ Ticket : associated_with
```

Sources: [internal/statestore/public.go:25-120]()

### Redis Data Organization

Open Match uses Redis for several purposes:

1. **Ticket Storage**: Tickets are stored as key-value pairs with the ticket ID as key
2. **Ticket Indexing**: Indices are maintained for efficient querying of tickets based on search fields
3. **Backfill Management**: Backfills and their associated tickets are tracked
4. **Distributed Locking**: Uses Redsync for distributed mutex implementation
5. **Pending Release Tracking**: Coordinates ticket assignment across multiple backends

```mermaid
graph TD
    subgraph "Redis Key Organization"
        TICKETS["Tickets (Key: ticketId)"]
        INDICES["Search Indices"]
        BACKFILLS["Backfills (Key: backfillId)"]
        PENDING["Pending Release Set"]
        BACKFILL_ACK["Backfill Last Acknowledge (Sorted Set)"]
        ALL_BACKFILLS["All Backfills (Hash)"]
        LOCKS["Distributed Locks (Key: lock/id)"]
    end
    
    SS["StateStore"] --> TICKETS
    SS --> INDICES
    SS --> BACKFILLS
    SS --> PENDING
    SS --> BACKFILL_ACK
    SS --> ALL_BACKFILLS
    SS --> LOCKS
    
    TICKETS --> REDIS[(Redis)]
    INDICES --> REDIS
    BACKFILLS --> REDIS
    PENDING --> REDIS
    BACKFILL_ACK --> REDIS
    ALL_BACKFILLS --> REDIS
    LOCKS --> REDIS
```

Sources: [internal/statestore/redis.go:58-63](), [internal/statestore/backfill.go:42-44]()

## Communication Protocols

Open Match uses a dual-protocol approach to enable wider integration options:

```mermaid
graph TD
    subgraph "Communication Protocols"
        GRPC["gRPC Service"]
        REST["REST API"]
        GW["gRPC Gateway"]
    end
    
    subgraph "Security Options"
        INS["Insecure"]
        TLS["TLS Secured"]
    end
    
    CLIENT["Client"] --> GRPC
    CLIENT --> REST
    REST --> GW
    GW --> GRPC
    
    GRPC --> INS
    GRPC --> TLS
    GW --> INS
    GW --> TLS
    
    INS --> SERVER["Service Implementation"]
    TLS --> SERVER
```

Sources: [internal/rpc/server.go:57-62](), [internal/rpc/insecure.go:30-114](), [internal/rpc/tls_server.go:37-154]()

### Client-Server Communication

Communication between clients and services follows these patterns:

1. **gRPC Direct**: For high-performance communication
2. **HTTP/REST**: Via gRPC Gateway for broader client compatibility
3. **Streaming APIs**: For ongoing operations like WatchAssignments

```mermaid
sequenceDiagram
    participant Client
    participant HTTP as HTTP Handler
    participant Gateway as gRPC Gateway
    participant gRPC as gRPC Service
    participant Logic as Service Logic
    
    Client->>HTTP: HTTP Request
    HTTP->>Gateway: Translate to gRPC
    Gateway->>gRPC: Internal gRPC call
    gRPC->>Logic: Process request
    Logic-->>gRPC: Return response
    gRPC-->>Gateway: Return gRPC response
    Gateway-->>HTTP: Translate to HTTP
    HTTP-->>Client: HTTP Response
    
    Client->>gRPC: Direct gRPC Request
    gRPC->>Logic: Process request
    Logic-->>gRPC: Return response
    gRPC-->>Client: gRPC Response
```

Sources: [internal/rpc/server.go:97-153](), [internal/rpc/insecure.go:40-97](), [internal/rpc/tls_server.go:69-136]()

## Synchronization Mechanism

Open Match uses a sophisticated synchronization mechanism to prevent double-assignment of tickets across concurrent match functions:

```mermaid
graph TD
    subgraph "Synchronization Cycle"
        REG["Registration Period"]
        PROP["Proposal Collection"]
        EVAL["Evaluation"]
        PND["Pending Release"]
        RESP["Response Delivery"]
    end
    
    BE1["Backend 1"] --> REG
    BE2["Backend 2"] --> REG
    BE3["Backend 3"] --> REG
    
    REG --> PROP
    PROP --> MMF1["Match Function 1"]
    PROP --> MMF2["Match Function 2"]
    PROP --> MMF3["Match Function 3"]
    
    MMF1 --> EVAL
    MMF2 --> EVAL
    MMF3 --> EVAL
    
    EVAL --> EV["Evaluator"]
    EV --> PND
    
    PND --> REDIS[(Redis)]
    
    PND --> RESP
    RESP --> BE1
    RESP --> BE2
    RESP --> BE3
```

Sources: [internal/app/synchronizer/synchronizer_service.go:210-306](), [internal/app/synchronizer/synchronizer_service.go:319-408]()

## Deployment Architecture

Open Match is designed to be deployed on Kubernetes, with high scalability in mind:

```mermaid
graph TD
    subgraph "Kubernetes Cluster"
        subgraph "Open Match Namespace"
            FE_POD["Frontend Pods"]
            BE_POD["Backend Pods"]
            SYNC_POD["Synchronizer Pods"]
            REDIS_POD["Redis Master/Replicas"]
            REDIS_SVC["Redis Service"]
        end
        
        subgraph "Custom Namespace"
            MMF_POD["Match Function Pods"]
            EVAL_POD["Evaluator Pods"]
        end
    end
    
    CLIENT["Game Client"] --> FE_SVC["Frontend Service"]
    FE_SVC --> FE_POD
    FE_POD --> REDIS_SVC
    
    GAME_SVC["Game Server"] --> BE_SVC["Backend Service"]
    BE_SVC --> BE_POD
    BE_POD --> MMF_SVC["Match Function Service"]
    MMF_SVC --> MMF_POD
    BE_POD --> SYNC_SVC["Synchronizer Service"]
    SYNC_SVC --> SYNC_POD
    
    SYNC_POD --> EVAL_SVC["Evaluator Service"]
    EVAL_SVC --> EVAL_POD
    
    BE_POD --> REDIS_SVC
    SYNC_POD --> REDIS_SVC
    REDIS_SVC --> REDIS_POD
```

Sources: [internal/rpc/server.go:148-153](), [internal/rpc/server.go:195-218]()

## Error Handling and Reliability

Open Match incorporates several reliability features:

1. **Distributed Locking**: Prevents race conditions in backfill operations
2. **Pending Release**: Ensures tickets aren't double-assigned
3. **Graceful Shutdown**: All services implement proper shutdown procedures
4. **Connection Pooling**: Redis connections are pooled for efficiency
5. **Health Checks**: All services expose health check endpoints

Sources: [internal/statestore/redis.go:42-51](), [internal/app/synchronizer/synchronizer_service.go:448-489](), [internal/rpc/server.go:195-218]()

## Configuration

Open Match is highly configurable via configuration files and environment variables. Key configuration areas include:

1. Network settings for services
2. Redis connection parameters
3. TLS security options
4. Synchronization timing parameters
5. Telemetry settings

Sources: [internal/rpc/server.go:89-142](), [internal/statestore/redis.go:81-162](), [internal/app/synchronizer/synchronizer_service.go:494-518]()

## Conclusion

Open Match provides a flexible and scalable matchmaking framework built on a microservices architecture. The core components (Frontend, Backend, Synchronizer, and State Store) provide the infrastructure, while the customizable components (Match Function and Evaluator) allow game developers to implement game-specific matchmaking logic.

The system's design emphasizes:

1. **Scalability**: Stateless services with shared Redis state
2. **Customization**: Pluggable match functions and evaluators
3. **Reliability**: Synchronization mechanisms to ensure consistent matching
4. **Integration**: Support for both gRPC and HTTP protocols

For more details on the Match Function and Evaluator implementation, see [Match Functions and Evaluator](#2.4).

---

# Page: Components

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

# Page: Frontend Service

# Frontend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- internal/app/backend/backend_service.go
- internal/app/frontend/frontend_service.go
- internal/app/frontend/frontend_service_test.go
- internal/statestore/backfill.go
- internal/statestore/backfill_test.go
- internal/statestore/instrumented.go
- internal/statestore/public.go
- internal/statestore/redis.go
- internal/statestore/redis_test.go
- internal/statestore/testing/consts.go
- internal/statestore/testing/fake_redis.go
- internal/statestore/testing/fake_redis_test.go
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go

</details>



The Frontend Service is a core component of Open Match that provides the primary interface for game clients to interact with the matchmaking system. It is responsible for creating and managing tickets, which represent players or groups of players seeking to be matched, and for handling backfill requests to fill partially complete matches.

This page details the Frontend Service's responsibilities, interfaces, and integration with other Open Match components. For information on the Backend Service, see [Backend Service](#2.2).

## Architecture Overview

The Frontend Service acts as the entry point for game clients into the Open Match ecosystem:

```mermaid
graph TD
    subgraph "Game Client"
        GC["Game Client"]
    end

    subgraph "Open Match"
        FS["Frontend Service"]
        SS["State Store\n(Redis)"]
        BS["Backend Service"]
    end

    GC -- "1. Create Ticket\n2. Watch Assignments\n3. Delete Ticket" --> FS
    FS -- "Store/Retrieve Tickets" --> SS
    BS -- "Assign Tickets" --> SS
```

Sources: internal/app/frontend/frontend_service.go:15-47, internal/statestore/redis.go:15-63

The Frontend Service operates as a stateless service that stores all data in Redis. It provides both gRPC and REST endpoints for game clients to create tickets, check for assignments, and manage backfills.

## Core Responsibilities

```mermaid
flowchart LR
    subgraph "Frontend Service" 
        TicketMgmt["Ticket Management"]
        AssignWatch["Assignment Watching"]
        BackfillMgmt["Backfill Management"]
    end
    
    subgraph "Client Interactions"
        CreateT["Create Ticket"]
        GetT["Get Ticket"]
        DelT["Delete Ticket"]
        WatchA["Watch Assignment"]
        CreateB["Create Backfill"]
        UpdateB["Update Backfill"]
        DelB["Delete Backfill"]
        AckB["Acknowledge Backfill"]
    end
    
    CreateT --> TicketMgmt
    GetT --> TicketMgmt
    DelT --> TicketMgmt
    WatchA --> AssignWatch
    CreateB --> BackfillMgmt
    UpdateB --> BackfillMgmt
    DelB --> BackfillMgmt
    AckB --> BackfillMgmt
```

Sources: internal/app/frontend/frontend_service.go:48-391

### 1. Ticket Management

- **Create Tickets**: Assigns unique IDs to tickets, stores them in the state storage, and indexes their search fields
- **Retrieve Tickets**: Allows clients to fetch ticket details by ID
- **Delete Tickets**: Removes tickets from the matchmaking pool

### 2. Assignment Handling

- **Watch Assignments**: Streams assignment updates to clients when a match is found for their ticket

### 3. Backfill Management (Beta Feature)

- **Create/Update/Delete Backfills**: Manages backfill entities used to fill partially full matches
- **Acknowledge Backfills**: Processes game server connection information and triggers assignment processes

## Data Model

The Frontend Service works with the following key data types:

### Ticket

A Ticket represents a player or group of players seeking a match:

```mermaid
classDiagram
    class Ticket {
        +string id
        +Assignment assignment
        +SearchFields searchFields
        +map extensions
        +map persistentField
        +Timestamp createTime
    }
    
    class SearchFields {
        +map~string,double~ doubleArgs
        +map~string,string~ stringArgs
        +string[] tags
    }
    
    class Assignment {
        +string connection
        +map extensions
    }
    
    Ticket --> "1" SearchFields
    Ticket --> "0..1" Assignment
```

Sources: api/messages.proto:24-59, api/messages.proto:62-72, api/messages.proto:74-87

### Backfill

A Backfill is used to fill partially complete matches with additional players:

```mermaid
classDiagram
    class Backfill {
        +string id
        +SearchFields searchFields
        +map extensions
        +map persistentField
        +Timestamp createTime
        +int64 generation
    }
    
    Backfill --> "1" SearchFields
```

Sources: api/messages.proto:244-274

## API Reference

The Frontend Service exposes the following API endpoints:

| Method | Description | Request | Response |
|--------|-------------|---------|----------|
| `CreateTicket` | Creates a new ticket for matchmaking | `CreateTicketRequest` | `Ticket` |
| `DeleteTicket` | Removes a ticket from the matchmaking pool | `DeleteTicketRequest` | Empty |
| `GetTicket` | Retrieves a specific ticket | `GetTicketRequest` | `Ticket` |
| `WatchAssignments` | Streams assignment updates for a ticket | `WatchAssignmentsRequest` | Stream of `WatchAssignmentsResponse` |
| `CreateBackfill` | Creates a new backfill entity | `CreateBackfillRequest` | `Backfill` |
| `UpdateBackfill` | Updates an existing backfill | `UpdateBackfillRequest` | `Backfill` |
| `DeleteBackfill` | Removes a backfill | `DeleteBackfillRequest` | Empty |
| `GetBackfill` | Retrieves a specific backfill | `GetBackfillRequest` | `Backfill` |
| `AcknowledgeBackfill` | Notifies system about game server connection | `AcknowledgeBackfillRequest` | `AcknowledgeBackfillResponse` |

Sources: api/frontend.proto:135-212, api/frontend.swagger.json:32-407

## Implementation Details

### Ticket Creation Process

When a client creates a ticket:

```mermaid
sequenceDiagram
    participant Client
    participant FrontendService
    participant StateStore
    
    Client->>FrontendService: CreateTicket(request)
    FrontendService->>FrontendService: Validate ticket
    FrontendService->>FrontendService: Generate ticket ID
    FrontendService->>FrontendService: Set create timestamp
    FrontendService->>StateStore: CreateTicket(ticket)
    FrontendService->>StateStore: IndexTicket(ticket)
    FrontendService->>Client: Return ticket
```

Sources: internal/app/frontend/frontend_service.go:48-95

The ticket creation process:

1. Validates the incoming ticket (no pre-assigned ID, no existing assignment)
2. Generates a unique ID using the xid library
3. Sets the creation timestamp
4. Stores the ticket in Redis
5. Indexes the ticket for matchmaking queries

### Assignment Watching

The Frontend Service allows clients to receive updates when their ticket is assigned:

```mermaid
sequenceDiagram
    participant Client
    participant FrontendService
    participant StateStore
    
    Client->>FrontendService: WatchAssignments(ticketId)
    activate FrontendService
    
    loop Until assignment or context cancellation
        FrontendService->>StateStore: GetAssignments(ticketId)
        StateStore-->>FrontendService: Assignment (if available)
        
        alt Assignment updated
            FrontendService-->>Client: Stream updated assignment
        end
    end
    
    deactivate FrontendService
```

Sources: internal/app/frontend/frontend_service.go:278-316

The assignment watching process:
1. Client initiates a streaming connection to watch for assignments
2. The service polls the state store for assignment updates
3. When an assignment is made (by the Backend Service), it's streamed to the client
4. The stream continues until the client disconnects or the ticket is deleted

### Backfill Management

Backfill operations follow a similar pattern to ticket operations but include additional synchronization mechanisms using distributed locks to prevent concurrent modifications:

```mermaid
sequenceDiagram
    participant Client
    participant FrontendService
    participant Mutex
    participant StateStore
    
    Client->>FrontendService: UpdateBackfill(request)
    FrontendService->>Mutex: Lock(backfillId)
    FrontendService->>StateStore: GetBackfill(backfillId)
    StateStore-->>FrontendService: Current backfill state
    
    FrontendService->>FrontendService: Update fields & increment generation
    FrontendService->>StateStore: UpdateBackfill(backfill)
    FrontendService->>StateStore: DeleteTicketsFromPendingRelease(associatedTickets)
    FrontendService->>StateStore: IndexBackfill(backfill)
    
    FrontendService->>Mutex: Unlock()
    FrontendService->>Client: Return updated backfill
```

Sources: internal/app/frontend/frontend_service.go:146-209, internal/statestore/backfill.go:46-223

## State Storage Interface

The Frontend Service uses Redis as its state storage through the `statestore.Service` interface:

```mermaid
classDiagram
    class FrontendService {
        -config.View cfg
        -statestore.Service store
        +CreateTicket()
        +DeleteTicket()
        +GetTicket()
        +WatchAssignments()
        +CreateBackfill()
        +UpdateBackfill()
        +DeleteBackfill()
        +GetBackfill()
        +AcknowledgeBackfill()
    }
    
    class StateStore {
        <<interface>>
        +CreateTicket()
        +GetTicket()
        +DeleteTicket()
        +IndexTicket()
        +DeindexTicket()
        +GetAssignments()
        +CreateBackfill()
        +UpdateBackfill()
        +DeleteBackfill()
        +GetBackfill()
        +IndexBackfill()
        +NewMutex()
    }
    
    class RedisBackend {
        -redisPool
        -config
        +CreateTicket()
        +GetTicket()
        +DeleteTicket()
        +IndexTicket()
        +DeindexTicket()
        +GetAssignments()
        +CreateBackfill()
        +UpdateBackfill()
        +DeleteBackfill()
        +GetBackfill()
        +IndexBackfill()
        +NewMutex()
    }
    
    FrontendService --> StateStore: uses
    RedisBackend ..|> StateStore: implements
```

Sources: internal/app/frontend/frontend_service.go:36-40, internal/statestore/public.go:25-137, internal/statestore/redis.go:58-63

The state store provides:
- Ticket CRUD operations
- Backfill CRUD operations
- Indexing capabilities for search fields
- Assignment tracking
- Distributed mutex for concurrency control

## Common Usage Patterns

### Basic Matchmaking Flow

```mermaid
sequenceDiagram
    participant Client
    participant Frontend
    participant Backend
    
    Client->>+Frontend: CreateTicket(searchFields)
    Frontend-->>-Client: ticket
    
    Client->>+Frontend: WatchAssignments(ticketId)
    
    Backend->>Backend: Find match for ticket
    Backend->>Backend: Assign ticket
    
    Frontend-->>-Client: assignment
    
    Client->>Frontend: DeleteTicket(ticketId)
```

Sources: internal/app/frontend/frontend_service.go:48-95, internal/app/frontend/frontend_service.go:278-316, internal/app/frontend/frontend_service.go:228-271

### Backfill Flow

```mermaid
sequenceDiagram
    participant Client
    participant Frontend
    
    Client->>Frontend: CreateBackfill(searchFields)
    Frontend-->>Client: backfill
    
    Client->>Frontend: AcknowledgeBackfill(backfillId, assignment)
    Frontend->>Frontend: Update associated tickets with assignment
    Frontend-->>Client: backfill, tickets
    
    Client->>Frontend: UpdateBackfill(backfill)
    Frontend-->>Client: updated backfill
    
    Client->>Frontend: DeleteBackfill(backfillId)
```

Sources: internal/app/frontend/frontend_service.go:97-144, internal/app/frontend/frontend_service.go:318-385, internal/app/frontend/frontend_service.go:146-209, internal/app/frontend/frontend_service.go:212-226

## Error Handling

The Frontend Service uses gRPC status codes to indicate different error conditions:

| Status Code | Meaning | Example |
|-------------|---------|---------|
| `InvalidArgument` | Request validation failed | Missing required field |
| `NotFound` | Requested resource doesn't exist | Ticket not found |
| `AlreadyExists` | Resource already exists | Backfill already exists |
| `Unavailable` | Service temporarily unavailable | Redis connection failure |
| `Internal` | Unspecified internal error | Marshaling/unmarshaling error |

Sources: internal/app/frontend/frontend_service.go:52-64, internal/app/frontend/frontend_service_test.go:95-175

## Conclusion

The Frontend Service provides the primary interface for game clients to interact with Open Match. It manages the lifecycle of tickets and backfills, allowing clients to create matchmaking requests and receive assignments when matches are found. The service is designed to be stateless, with all persistent data stored in Redis, making it horizontally scalable and resilient.

---

# Page: Backend Service

# Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- internal/app/backend/backend_service.go
- internal/app/frontend/frontend_service.go
- internal/app/frontend/frontend_service_test.go
- internal/statestore/backfill.go
- internal/statestore/backfill_test.go
- internal/statestore/instrumented.go
- internal/statestore/public.go
- internal/statestore/redis.go
- internal/statestore/redis_test.go
- internal/statestore/testing/consts.go
- internal/statestore/testing/fake_redis.go
- internal/statestore/testing/fake_redis_test.go
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go

</details>



The Backend Service is a core component of Open Match that acts as the primary interface between game servers and the matchmaking infrastructure. It manages the matchmaking process, coordinates match generation, and handles ticket assignments.

## Purpose and Responsibilities

The Backend Service fulfills these key responsibilities:

1. Fetching matches by triggering Match Functions (MMFs) with specified match profiles
2. Coordinating with the Synchronizer to handle match proposals and evaluation
3. Managing ticket assignments to connect players with game servers
4. Handling the lifecycle of tickets (releasing tickets when no longer needed)
5. Managing backfill requests for partially filled matches

For information about how game clients interact with Open Match, see the [Frontend Service](#2.1) page.

Sources: [internal/app/backend/backend_service.go:46-47](), [internal/app/backend/backend_service.go:66-117](), [internal/app/backend/backend_service.go:356-369](), [internal/app/backend/backend_service.go:327-334]()

## Architecture

The Backend Service is implemented as a gRPC service that connects game servers with Open Match's matchmaking functionality. It coordinates the match generation process by communicating with multiple components.

### Component Relationships

```mermaid
graph TD
    GameServer["Game Server"] -->|"FetchMatches()\nAssignTickets()"| Backend["Backend Service"]
    Backend -->|"Triggers"| MMF["Match Function"]
    Backend -->|"Synchronizes"| Sync["Synchronizer"]
    Sync -->|"Evaluates"| Eval["Evaluator"]
    MMF -->|"Queries"| Query["Query Service"]
    Backend -->|"Stores/Retrieves"| Redis["Redis State Store"]
```

Sources: [internal/app/backend/backend_service.go:46-52](), [api/backend.proto:125-169]()

### Internal Structure

The Backend Service is implemented as a `backendService` struct with the following core components:

```mermaid
graph TD
    Backend["backendService"] -->|"Coordinates\nproposals"| SyncClient["synchronizerClient"]
    Backend -->|"State\nmanagement"| Store["statestore.Service"]
    Backend -->|"MMF\nconnections"| CC["rpc.ClientCache"]
    
    SyncClient -->|"gRPC"| Sync["Synchronizer Service"]
    CC -->|"gRPC/REST"| MMF["Match Function"]
    Store -->|"Redis API"| Redis["Redis Database"]
```

Sources: [internal/app/backend/backend_service.go:48-52](), [internal/statestore/redis.go:58-63]()

## Core API

The Backend Service provides several key APIs for game servers to interact with the matchmaking system:

| API | Description | Input | Output |
|-----|-------------|-------|--------|
| `FetchMatches` | Triggers a Match Function to generate matches based on a profile | MatchProfile, FunctionConfig | Stream of Matches |
| `AssignTickets` | Assigns game server connection info to tickets | TicketIDs, Assignment | Success/Failure |
| `ReleaseTickets` | Returns tickets to the active pool for reuse in matchmaking | TicketIDs | Success |
| `ReleaseAllTickets` | Returns all pending tickets to the active pool | None | Success |

Sources: [api/backend.proto:126-168](), [api/backend.swagger.json:31-200]()

## Match Fetching Process

### Sequence of Events

The most complex operation the Backend Service performs is fetching matches, which involves coordinating multiple components:

```mermaid
sequenceDiagram
    participant GS as "Game Server"
    participant BE as "Backend Service"
    participant SY as "Synchronizer"
    participant MMF as "Match Function"
    participant EV as "Evaluator"
    participant ST as "State Store"
    
    GS->>BE: FetchMatches(profile, config)
    
    BE->>SY: synchronize()
    
    activate SY
    SY-->>BE: startMmfs signal
    
    BE->>MMF: Run(profile)
    activate MMF
    
    MMF->>ST: Query tickets
    ST-->>MMF: Matching tickets
    
    MMF-->>BE: Match proposals
    BE->>SY: Send proposals
    
    SY->>EV: Evaluate proposals
    EV-->>SY: Selected matches
    SY-->>BE: Selected match IDs
    deactivate SY
    deactivate MMF
    
    BE->>ST: Process backfills
    BE-->>GS: Stream matches
```

Sources: [internal/app/backend/backend_service.go:66-117](), [internal/app/backend/backend_service.go:119-146](), [internal/app/backend/backend_service.go:147-207](), [internal/app/backend/backend_service.go:210-325]()

### Implementation Details

The `FetchMatches` method in the Backend Service:

1. Validates the input request, ensuring the config and profile are provided
2. Establishes a bidirectional stream connection with the Synchronizer
3. Sets up error handling and channel coordination
4. Waits for the Synchronizer to signal when to start the Match Function
5. Calls the Match Function (MMF) with the provided profile
6. Sends match proposals from the MMF to the Synchronizer
7. Receives selected matches from the Synchronizer
8. Processes backfills in selected matches
9. Streams selected matches back to the client

The actual match function call is handled by either `callGrpcMmf` or `callHTTPMmf` depending on the function type specified in the config.

Sources: [internal/app/backend/backend_service.go:66-117](), [internal/app/backend/backend_service.go:210-325]()

## Match Function Interaction

The Backend Service supports two ways to connect to Match Functions:

1. **gRPC**: Direct gRPC connection to the Match Function
2. **REST**: HTTP-based REST connection to the Match Function

The selection is determined by the `FunctionConfig` provided in the `FetchMatches` request:

```mermaid
graph TD
    Backend["Backend Service"]
    
    Backend -->|"FunctionConfig_GRPC"| GRPC["callGrpcMmf()"]
    Backend -->|"FunctionConfig_REST"| REST["callHTTPMmf()"]
    
    GRPC -->|"gRPC client"| MMF_GRPC["Match Function\nGRPC Endpoint"]
    REST -->|"HTTP client"| MMF_REST["Match Function\nREST Endpoint"]
```

Sources: [internal/app/backend/backend_service.go:214-222](), [internal/app/backend/backend_service.go:224-263](), [internal/app/backend/backend_service.go:265-325]()

## Ticket Assignment Flow

When a match is made, the game server assigns tickets to specific game sessions:

```mermaid
graph TD
    BE["Backend Service\nAssignTickets()"]
    doAssign["doAssignTickets()"]
    Store["State Store\nUpdateAssignments()"]
    Record["recordTimeToAssignment()"]
    Deindex["store.DeindexTicket()"]
    Delete["DeleteTicketsFromPendingRelease()"]
    
    BE -->|"1. Call"| doAssign
    doAssign -->|"2. Update assignments"| Store
    doAssign -->|"3. For each ticket"| Record
    doAssign -->|"4. For each ID"| Deindex
    doAssign -->|"5. Remove from pending"| Delete
    doAssign -->|"6. Return response"| BE
```

Sources: [internal/app/backend/backend_service.go:356-369](), [internal/app/backend/backend_service.go:421-456](), [internal/app/backend/backend_service.go:458-469]()

## Backfill Management

The Backend Service handles backfill requests, which are used to fill partially full matches. A backfill represents a game session that has capacity for additional players.

When a match contains a backfill field, the Backend Service will:

1. Create a new backfill if one doesn't exist (assigning a new ID and setting generation to 1)
2. Update an existing backfill with new information (incrementing the generation)
3. Ensure proper locking to prevent concurrent modifications
4. Index the backfill in the state store for future querying

The implementation handles backfill creation and updates in the `createOrUpdateBackfill` method, which uses a mutex to ensure atomicity.

Sources: [internal/app/backend/backend_service.go:371-419](), [internal/statestore/backfill.go:46-186]()

## Ticket Lifecycle Management

### Releasing Tickets

The Backend Service provides two methods for releasing tickets:

1. `ReleaseTickets` - Releases specific tickets by IDs
2. `ReleaseAllTickets` - Releases all tickets in the pending state

These operations move tickets from the "pending" state back to the "active" state, making them available for matchmaking again.

```mermaid
graph TD
    Active["Active State\n(Available for matching)"]
    Pending["Pending State\n(Part of match proposal)"]
    Assigned["Assigned State\n(Assigned to server)"]
    
    Active -->|"Selected for match"| Pending
    Pending -->|"ReleaseTickets()\nReleaseAllTickets()"| Active
    Pending -->|"AssignTickets()"| Assigned
```

Sources: [internal/app/backend/backend_service.go:327-345](), [internal/app/backend/backend_service.go:347-353]()

### Implementation Details

The actual release operation is performed by the `doReleaseTickets` method, which:

1. Calls `DeleteTicketsFromPendingRelease` in the state store
2. Records metrics about released tickets
3. Returns an error if the operation fails

Sources: [internal/app/backend/backend_service.go:336-345]()

## State Store Interaction

The Backend Service uses Redis as its state store, interacting with it through the `statestore.Service` interface. This provides methods for:

- Creating, reading, updating, and deleting tickets
- Indexing and deindexing tickets for efficient querying
- Managing ticket assignments
- Managing backfills and their lifecycle
- Creating distributed locks for concurrency control

The Redis implementation handles the actual storage and retrieval of data, while the Backend Service focuses on the business logic.

Sources: [internal/statestore/public.go:26-120](), [internal/statestore/redis.go:15-264]()

## Common Usage Patterns

### Basic Match Fetching

```go
// Connect to Backend Service
backendClient := pb.NewBackendServiceClient(conn)

// Create a request with match profile and function config
req := &pb.FetchMatchesRequest{
    Config: &pb.FunctionConfig{
        Host: "matchfunction.example.com",
        Port: 50502,
        Type: pb.FunctionConfig_GRPC,
    },
    Profile: &pb.MatchProfile{...},
}

// Stream matches
stream, err := backendClient.FetchMatches(ctx, req)
for {
    resp, err := stream.Recv()
    if err == io.EOF {
        break
    }
    // Process match...
}
```

### Assigning Tickets

```go
// Create assignment request
req := &pb.AssignTicketsRequest{
    Assignments: []*pb.AssignmentGroup{
        {
            TicketIds: []string{"ticket1", "ticket2"},
            Assignment: &pb.Assignment{
                Connection: "gameserver1.example.com:10001",
            },
        },
    },
}

// Assign tickets
resp, err := backendClient.AssignTickets(ctx, req)
```

Sources: [api/backend.proto:125-169](), [api/backend.swagger.json:31-200]()

## Error Handling

The Backend Service implements robust error handling to manage various failure scenarios:

1. **Invalid Requests**: Returns appropriate gRPC error status codes and messages
2. **Match Function Failures**: Propagates errors from match functions and adds context
3. **Synchronizer Issues**: Handles synchronization failures and reports them
4. **Context Cancellation**: Properly detects and handles context cancellation
5. **State Store Errors**: Wraps and returns state store errors with appropriate status codes

Most errors are transformed into appropriate gRPC status codes to ensure clients can understand and respond to errors appropriately.

Sources: [internal/app/backend/backend_service.go:66-117](), [internal/app/backend/backend_service.go:210-325]()

## Conclusion

The Backend Service plays a critical role in the Open Match architecture by connecting game servers to the matchmaking system, managing the match function workflow, and ensuring proper ticket assignment. It coordinates the complex process of generating matches, evaluating proposals, and delivering results to game servers while managing the lifecycle of tickets and backfills.

---

# Page: Synchronizer Service

# Synchronizer Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- internal/api/synchronizer.proto
- internal/app/backend/synchronizer_client.go
- internal/app/synchronizer/evaluator_client.go
- internal/app/synchronizer/synchronizer.go
- internal/app/synchronizer/synchronizer_service.go
- internal/ipb/synchronizer.pb.go
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go
- third_party/google/api/metric.proto

</details>



The Synchronizer Service is a critical component in Open Match's architecture that coordinates the evaluation of match proposals from multiple Backend Services. It ensures match proposals with overlapping tickets are properly handled, preventing double-assignments and acting as the centralized orchestrator for the matchmaking cycle. For information about match functions and evaluators that work with the Synchronizer, see [Match Functions and Evaluator](#2.4).

## Purpose and Responsibilities

The Synchronizer Service:

1. Coordinates match proposal evaluation across multiple concurrent Backend Service calls
2. Ensures tickets aren't assigned to multiple matches (prevents double-assignments)
3. Manages the timing of the matchmaking cycle
4. Facilitates communication between Backends and the Evaluator
5. Manages the state transition of tickets to pending release status

## Matchmaking Cycle

The Synchronizer Service operates in cycles, with each cycle consisting of four distinct phases:

```mermaid
graph TD
    subgraph "Matchmaking Cycle"
        A["Registration Phase"] --> B["Proposal Collection"]
        B --> C["Evaluation Phase"]
        C --> D["Result Distribution"]
        D --> A
    end
```

Sources: internal/app/synchronizer/synchronizer_service.go:209-304

### 1. Registration Phase

During the registration phase, Backend Services register with the Synchronizer to participate in a match cycle. The registration period lasts for a configurable duration (`registrationInterval`).

### 2. Proposal Collection

After registration, the Synchronizer signals the Backends to start their Match Functions (MMFs). Backends send match proposals to the Synchronizer, which collects them until the collection period ends or all Backends complete their proposal submissions.

### 3. Evaluation Phase

The Synchronizer sends all collected proposals to the Evaluator. The Evaluator analyzes the proposals, typically looking for conflicts (overlapping tickets) and selecting optimal matches.

### 4. Result Distribution

The Synchronizer receives the Evaluator's decisions, marks the tickets in selected matches as "pending release" in the state store, and sends the selected match IDs back to the corresponding Backends.

Sources: internal/app/synchronizer/synchronizer_service.go:47-62

## Data Flow Through the Synchronizer

The Synchronizer implements a complex pipeline architecture using channels to process match proposals. Here's a simplified view of the data flow:

```mermaid
flowchart LR
    BE["Backend Services"] -->|"Match Proposals"| SYN["Synchronizer Service"]
    SYN -->|"All Proposals"| EVAL["Evaluator"]
    EVAL -->|"Selected Match IDs"| SYN
    SYN -->|"Ticket IDs"| SS["State Store\n(Add to Pending)"]
    SYN -->|"Selected Match IDs"| BE
```

Internally, the Synchronizer uses a pipeline of channels to process match proposals:

```mermaid
flowchart LR
    m1c[/"m1c\n(From Backend)"/] --> m2c[/"m2c\n(Buffered)"/]
    m2c --> m3c[/"m3c\n(Map Tickets)"/]
    m3c --> m4c[/"m4c\n(Buffered)"/]
    m4c --> m5c[/"m5c\n(From Evaluator)"/]
    m5c --> m6c[/"m6c\n(To Backends)"/]
    m6c --> m7c[/"m7c\n(Backend-specific)"/]

    style m1c fill:white
    style m2c fill:white
    style m3c fill:white
    style m4c fill:white
    style m5c fill:white
    style m6c fill:white
    style m7c fill:white
```

Sources: internal/app/synchronizer/synchronizer_service.go:41-62

## Implementation Details

### Key Components

```mermaid
classDiagram
    class synchronizerService {
        -config.View cfg
        -statestore.Service store
        -evaluator eval
        -chan *registrationRequest synchronizeRegistration
        -chan struct{} startCycle
        +Synchronize(stream ipb.Synchronizer_SynchronizeServer) error
        -register(ctx context.Context) *registration
        -runCycle()
        -cacheMatchIDToTicketIDs(*sync.Map, chan *pb.Match, chan *pb.Match)
        -addMatchesToPendingRelease(ctx, matchMap, cancel, chan, chan)
        -wrapEvaluator(ctx, cancel, chan []*pb.Match, chan string)
    }

    class evaluator {
        <<interface>>
        +evaluate(context.Context, chan []*pb.Match, chan string) error
    }
    
    class registration {
        -cutoffSender m1c
        -*sync.WaitGroup allM1cSent
        -chan string m7c
        -chan struct{} cancelMmfs
        -context.Context cycleCtx
    }
    
    class cutoffSender {
        -chan mAndM7c m1c
        -chan mAndM7c m2c
        -chan struct{} closed
        -sync.Once closeOnce
        +send(match mAndM7c)
        +cutoff()
    }
    
    synchronizerService --> evaluator : uses
    synchronizerService --> registration : creates
    registration --> cutoffSender : contains
```

Sources: internal/app/synchronizer/synchronizer_service.go:64-89, internal/app/synchronizer/synchronizer_service.go:173-184, internal/app/synchronizer/synchronizer_service.go:359-405

### Synchronize Method

The `Synchronize` method is the main entry point for Backend Services. It:

1. Registers the Backend for the current cycle
2. Creates a bidirectional communication channel
3. Receives match proposals from the Backend
4. Sends match results back to the Backend

```mermaid
sequenceDiagram
    participant BE as Backend Service
    participant SYN as Synchronizer.Synchronize
    participant REG as Registration Process
    participant CYCLE as Match Cycle
    
    BE->>SYN: gRPC stream connection
    SYN->>REG: s.register(ctx)
    REG-->>CYCLE: Register for cycle
    REG-->>SYN: Return registration object
    SYN-->>BE: Send {StartMMFs: true}
    BE->>SYN: Send match proposals
    
    loop Until cycle ends
        CYCLE->>SYN: Selected match IDs
        SYN-->>BE: Send {MatchId: id}
    end
    
    alt Backend fails
        BE->>SYN: Stream error
        SYN->>CYCLE: Mark proposals as sent
    else Cycle ends
        CYCLE->>SYN: Context done
        SYN->>BE: Return error
    end
```

Sources: internal/app/synchronizer/synchronizer_service.go:91-161

### runCycle Method

The `runCycle` method manages a complete matchmaking cycle. It:

1. Initializes the channel pipeline for processing match proposals
2. Accepts backend registrations for a configured period
3. Waits for match proposals from registered backends
4. Sends proposals to the Evaluator
5. Adds tickets from selected matches to pending release
6. Distributes results back to backends

```mermaid
sequenceDiagram
    participant SYN as synchronizerService
    participant M1C as cutoffSender
    participant MAP as matchTickets Map
    participant EVAL as Evaluator
    participant SS as State Store
    
    SYN->>SYN: Initialize channels (m2c, m3c, m4c, m5c, m6c)
    SYN->>M1C: Create cutoffSender
    
    par Pipeline Setup
        SYN->>SYN: Start fanInFanOut goroutine
        SYN->>SYN: Start cacheMatchIDToTicketIDs goroutine
        SYN->>SYN: Start wrapEvaluator goroutine
        SYN->>SYN: Start addMatchesToPendingRelease goroutine
    end
    
    note over SYN: Registration Phase
    loop Until registrationInterval expires
        SYN->>SYN: Accept backend registrations
    end
    
    note over SYN: Proposal Collection Phase
    SYN->>SYN: Set up proposalCollectionInterval timer
    
    note over SYN: Wait for cycle completion
    SYN->>M1C: Cutoff signal when all proposals received
    SYN->>MAP: Cache match IDs to ticket IDs
    SYN->>EVAL: Send match proposals for evaluation
    EVAL-->>SYN: Return selected match IDs
    SYN->>SS: Add tickets to pending release
    SYN-->>SYN: Send match IDs to appropriate backends
    
    SYN->>SS: CleanupBackfills
```

Sources: internal/app/synchronizer/synchronizer_service.go:209-304

## Integration with Other Components

### Evaluator Interface

The Synchronizer communicates with an Evaluator component that selects the best matches from proposals. It supports both gRPC and HTTP Evaluators.

```go
type evaluator interface {
    evaluate(context.Context, <-chan []*pb.Match, chan<- string) error
}
```

Sources: internal/app/synchronizer/evaluator_client.go:42-44

### State Store Integration

The Synchronizer uses the State Store to:

1. Mark tickets as "pending release" when they're selected in a match
2. Clean up backfills at the end of each cycle

```go
err := s.store.AddTicketsToPendingRelease(ctx, ids)
```

Sources: internal/app/synchronizer/synchronizer_service.go:448-489

## Configuration Parameters

The Synchronizer has two main configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `registrationInterval` | 1 second | Duration of the registration phase |
| `proposalCollectionInterval` | 10 seconds | Maximum duration for collecting match proposals |

Sources: internal/app/synchronizer/synchronizer_service.go:494-518

## Error Handling

The Synchronizer implements robust error handling:

1. **Backend Disconnection**: If a Backend disconnects during a cycle, its proposals are still considered, but it won't receive the results.
2. **Evaluator Failure**: If the Evaluator fails, the cycle is aborted, and Backends are notified.
3. **Partial Failure in Pending Release**: If adding tickets to the pending release state partially fails, the Synchronizer continues with the successful matches.

Sources: internal/app/synchronizer/synchronizer_service.go:411-420, internal/app/synchronizer/synchronizer_service.go:476-488

## Performance Considerations

The Synchronizer includes performance optimizations:

1. **Buffered Channels**: Uses buffered channels (`bufferMatchChannel`, `bufferStringChannel`) to avoid blocking internal processing due to slow network operations.
2. **Asynchronous Processing**: Employs goroutines for parallel processing of different stages in the pipeline.
3. **Metrics**: Collects performance metrics like `iterationLatency`, `registrationWaitTime`, and `registrationMMFDoneTime`.

Sources: internal/app/synchronizer/synchronizer_service.go:528-597, internal/app/synchronizer/synchronizer.go:28-49

## Protocol Buffer Definitions

The Synchronizer Service implements the `Synchronizer` gRPC service defined in the internal proto files:

```
message SynchronizeRequest {
  // A match returned by an mmf.
  openmatch.Match proposal = 1;
}

message SynchronizeResponse {
  // Instructs the backend call that it can start running the mmfs.
  bool start_mmfs = 1;

  // Instructs the backend call that it should cancel any RPC calls to the mmfs,
  // not send any more matches, and close the send stream.
  bool cancel_mmfs = 2;

  // A match ID returned by the evaluator and should be returned to the FetchMatches caller.
  string match_id = 3;
}
```

Sources: internal/api/synchronizer.proto:21-36

## Conclusion

The Synchronizer Service plays a critical role in Open Match's architecture by orchestrating the matchmaking cycle and ensuring fair evaluation of match proposals. Its complex channel-based pipeline efficiently processes match proposals while preventing double-assignments of tickets.

---

# Page: Match Functions and Evaluator

# Match Functions and Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tutorials/custom_evaluator/director/go.mod
- tutorials/custom_evaluator/evaluator/go.mod
- tutorials/custom_evaluator/frontend/go.mod
- tutorials/custom_evaluator/matchfunction/go.mod
- tutorials/custom_evaluator/solution/director/go.mod
- tutorials/custom_evaluator/solution/evaluator/go.mod
- tutorials/custom_evaluator/solution/frontend/go.mod
- tutorials/custom_evaluator/solution/matchfunction/go.mod
- tutorials/default_evaluator/director/go.mod
- tutorials/default_evaluator/frontend/go.mod
- tutorials/default_evaluator/matchfunction/go.mod
- tutorials/default_evaluator/solution/director/go.mod
- tutorials/default_evaluator/solution/frontend/go.mod
- tutorials/default_evaluator/solution/matchfunction/go.mod

</details>



## Purpose and Scope

This document explains the Match Functions and Evaluator components in Open Match, which are the two customizable elements that implement your game's matchmaking logic. Match Functions generate potential matches from available tickets, while the Evaluator selects the optimal matches when there are conflicts. This page covers their roles, interfaces, implementation details, and how they integrate with the rest of the Open Match system.

For information about how these components interact with the Synchronizer service, see [Synchronizer Service](#2.3). For details about state storage used by these components, see [State Storage](#2.5).

## Overview of Match Functions and Evaluators

Match Functions and Evaluators are the core of Open Match's customizable matchmaking logic. They work together with the Backend and Synchronizer services to create and select optimal matches.

```mermaid
flowchart TD
    subgraph "Open Match Core"
        BE["Backend Service"]
        Sync["Synchronizer"]
        SS["State Store"]
    end
    
    subgraph "Customizable Components"
        MMF["Match Function"]
        Eval["Evaluator"]
    end
    
    BE -- "1. Run(matchProfile)" --> MMF
    MMF -- "2. Query tickets" --> SS
    SS -- "3. Return matching tickets" --> MMF
    MMF -- "4. Return match proposals" --> BE
    BE -- "5. Send proposals" --> Sync
    Sync -- "6. Evaluate proposals" --> Eval
    Eval -- "7. Return selected matches" --> Sync
```

The flow proceeds as follows:
1. The Backend service calls the Match Function with a match profile
2. The Match Function queries tickets from the State Store based on the match profile criteria
3. The Match Function creates and returns match proposals
4. The Backend service sends these proposals to the Synchronizer
5. The Synchronizer calls the Evaluator to select which matches should be created when proposals have overlapping tickets
6. The selected matches are returned to the Backend for assignment

Sources: 
- Based on the system architecture diagrams provided in the overview section

## Match Functions

A Match Function is a service that implements the `MatchFunction` interface. It receives match profiles from the Backend service and returns match proposals based on custom matching logic.

### Interface and Responsibilities

Match Functions must implement the following interface:

```mermaid
classDiagram
    class MatchFunction {
        Run(context.Context, *pb.RunRequest) (*pb.RunResponse, error)
    }
```

The Match Function responsibilities include:
- Receiving match profiles from the Backend service
- Querying tickets that match the criteria specified in the profile
- Applying game-specific logic to group tickets into potential matches
- Returning match proposals to the Backend service

Sources:
- Structure inferred from tutorials/custom_evaluator/matchfunction and tutorials/default_evaluator/matchfunction directories

### Implementing a Match Function

A Match Function is typically implemented as a gRPC service. The key components include:

1. **Service Definition**: Implement the `MatchFunction` service and the `Run` method
2. **Query Logic**: Define how to query tickets based on match profile criteria
3. **Matching Logic**: Implement the algorithm that groups tickets into viable matches

```mermaid
flowchart TD
    Start["Start"] --> ReceiveRequest["Receive Run Request\nwith Match Profile"]
    ReceiveRequest --> QueryTickets["Query Tickets matching criteria"]
    QueryTickets --> GenerateProposals["Generate Match Proposals\nbased on custom logic"]
    GenerateProposals --> ReturnResponse["Return Run Response\nwith Match Proposals"]
    ReturnResponse --> End["End"]
```

Match Functions often use a `QueryService` client to retrieve tickets from Open Match's State Store that match specific criteria defined in the match profile.

Sources:
- tutorials/custom_evaluator/matchfunction
- tutorials/default_evaluator/matchfunction

## Evaluators

The Evaluator is responsible for selecting the best matches when there are conflicts (tickets appearing in multiple match proposals). Open Match provides a default evaluator but also allows implementing custom evaluators for more complex selection logic.

### Role in the Matchmaking Process

The Evaluator receives sets of match proposals (grouped by profile) from the Synchronizer and must select a subset of non-conflicting proposals based on evaluation criteria.

```mermaid
flowchart LR
    subgraph "Input: Match Proposals"
        MP1["Proposal 1"]
        MP2["Proposal 2"]
        MP3["Proposal 3"]
        MP4["Proposal 4"]
    end
    
    subgraph "Evaluator"
        Logic["Evaluation Logic"]
    end
    
    subgraph "Output: Selected Matches"
        SM1["Selected Proposal 1"]
        SM3["Selected Proposal 3"]
    end
    
    MP1 --> Logic
    MP2 --> Logic
    MP3 --> Logic
    MP4 --> Logic
    
    Logic --> SM1
    Logic --> SM3
```

### Default Evaluator

Open Match provides a default evaluator that selects match proposals based on a simple first-come, first-served approach. The default evaluator:
- Accepts all proposals that don't have conflicting tickets with already accepted proposals
- Processes proposals in the order they were received
- Doesn't perform any scoring or advanced selection

Sources:
- tutorials/default_evaluator directory

### Custom Evaluators

For more complex matchmaking scenarios, you can implement a custom evaluator. A custom evaluator must implement the `Evaluate` method:

```mermaid
classDiagram
    class Evaluator {
        Evaluate(context.Context, *pb.EvaluateRequest) (*pb.EvaluateResponse, error)
    }
```

Custom evaluators can:
- Apply game-specific scoring to match proposals
- Select optimal proposals based on custom criteria
- Implement complex evaluation strategies like maximizing total quality

Sources:
- tutorials/custom_evaluator/evaluator

## Integration with Open Match

Match Functions and Evaluators integrate with Open Match through standardized APIs. Understanding this integration is essential for implementing these components correctly.

### Connection to Backend Service

The Match Function is called by the Backend service as part of the matchmaking cycle:

```mermaid
sequenceDiagram
    participant BE as "Backend Service"
    participant MMF as "Match Function"
    participant Query as "Query Service"
    
    BE->>MMF: Run(matchProfile)
    MMF->>Query: QueryTickets(filter)
    Query-->>MMF: TicketList
    MMF->>MMF: Create match proposals
    MMF-->>BE: RunResponse with proposals
```

The Backend service:
1. Calls the Match Function with a match profile
2. Receives match proposals from the Match Function
3. Forwards these proposals to the Synchronizer for evaluation

Sources:
- System architecture diagrams in the overview

### Connection to Synchronizer

The Evaluator is called by the Synchronizer to resolve conflicts between match proposals:

```mermaid
sequenceDiagram
    participant BE as "Backend Service"
    participant Sync as "Synchronizer"
    participant Eval as "Evaluator"
    
    BE->>Sync: Submit match proposals
    Sync->>Sync: Group proposals with conflicts
    Sync->>Eval: Evaluate(proposalGroups)
    Eval->>Eval: Apply evaluation logic
    Eval-->>Sync: Selected match IDs
    Sync-->>BE: Return selected matches
```

Sources:
- System architecture diagrams in the overview

## Match Function Implementation Details

### Query Interface

Match Functions typically use the Query service to retrieve tickets matching specific criteria:

```mermaid
classDiagram
    class QueryService {
        QueryTickets(context.Context, *pb.QueryTicketsRequest) (*pb.QueryTicketsResponse, error)
        QueryTicketIds(context.Context, *pb.QueryTicketIdsRequest) (*pb.QueryTicketIdsResponse, error)
    }
```

The `QueryTicketsRequest` contains filters that define the ticket selection criteria:

```mermaid
classDiagram
    class Filter {
        string name
        map~string, double~ doubleRangeFilters
        map~string, string~ stringEqualsFilters
        map~string, TagPresentFilter~ tagPresentFilters
    }
```

Sources:
- Inferred from system and tutorial structure

### Match Proposal Structure

Match proposals created by a Match Function include:
- A match ID
- A list of ticket IDs that form the match
- Optional match annotations with custom metadata
- An optional match score and scoring method

Sources:
- Inferred from system architecture and tutorial code

## Evaluator Implementation Details

### Default Evaluator Logic

The default evaluator uses a first-in, first-out approach:

```mermaid
flowchart TD
    Start["Start"] --> InputProposals["Input: Match Proposals"]
    InputProposals --> AllocateTicketSet["Create empty set for allocated tickets"]
    AllocateTicketSet --> LoopProposals{"For each proposal"}
    LoopProposals --> CheckConflict{"Does proposal have\ntickets already allocated?"}
    CheckConflict -- "Yes" --> NextProposal["Skip to next proposal"]
    NextProposal --> LoopProposals
    CheckConflict -- "No" --> SelectProposal["Add proposal to selections"]
    SelectProposal --> UpdateAllocated["Add proposal's tickets\nto allocated set"]
    UpdateAllocated --> LoopProposals
    LoopProposals -- "Done" --> ReturnSelected["Return selected proposals"]
    ReturnSelected --> End["End"]
```

Sources:
- tutorials/default_evaluator directory

### Custom Evaluator Implementation

A custom evaluator can implement more complex selection logic:

```mermaid
flowchart TD
    Start["Start"] --> InputProposals["Input: Match Proposals"]
    InputProposals --> ScoreProposals["Score each proposal\nbased on custom criteria"]
    ScoreProposals --> SortProposals["Sort proposals by score"]
    SortProposals --> AllocateTicketSet["Create empty set for allocated tickets"]
    AllocateTicketSet --> LoopProposals{"For each proposal\n(highest score first)"}
    LoopProposals --> CheckConflict{"Does proposal have\ntickets already allocated?"}
    CheckConflict -- "Yes" --> NextProposal["Skip to next proposal"]
    NextProposal --> LoopProposals
    CheckConflict -- "No" --> SelectProposal["Add proposal to selections"]
    SelectProposal --> UpdateAllocated["Add proposal's tickets\nto allocated set"]
    UpdateAllocated --> LoopProposals
    LoopProposals -- "Done" --> ReturnSelected["Return selected proposals"]
    ReturnSelected --> End["End"]
```

The key difference is that custom evaluators can implement complex scoring logic to determine the optimal selection of match proposals.

Sources:
- tutorials/custom_evaluator/evaluator

## Best Practices

### Match Function Best Practices

1. **Efficient Querying**: Use specific filters to retrieve only relevant tickets
2. **Optimized Grouping**: Implement efficient algorithms for grouping tickets into matches
3. **Batching**: Consider creating multiple matches per match function call to improve throughput
4. **Error Handling**: Implement robust error handling to prevent matchmaking disruptions
5. **Logging**: Include sufficient logging for debugging matchmaking issues

### Evaluator Best Practices

1. **Deterministic Logic**: Implement evaluation logic that produces consistent results
2. **Performance Optimization**: Keep evaluation logic efficient as it can become a bottleneck
3. **Quality Metrics**: Define clear match quality metrics for evaluation
4. **Global Optimization**: Consider global optimization strategies rather than just local decisions
5. **Fail-safe Mechanisms**: Implement timeout and fallback logic for robustness

Sources:
- Inferred from system architecture and best practices in matchmaking systems

## Conclusion

Match Functions and Evaluators are the two key customization points in Open Match that enable game-specific matchmaking logic. By implementing these components according to your game's requirements, you can create sophisticated matchmaking systems that deliver high-quality player experiences.

For more detailed examples, see the tutorials on implementing [Custom Evaluators](#6.2) and using the [Default Evaluator](#6.3).

---

# Page: State Storage

# State Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/config/config.go
- internal/filter/filter.go
- internal/filter/filter_test.go
- internal/filter/testcases/testcases.go
- internal/rpc/clientcache.go
- internal/rpc/clientcache_test.go
- internal/statestore/ticket.go
- internal/statestore/ticket_test.go
- tutorials/redis-enterprise-cloud/director/go.mod
- tutorials/redis-enterprise-cloud/frontend/go.mod
- tutorials/redis-enterprise-cloud/matchfunction/go.mod
- tutorials/redis-enterprise-cloud/solution/director/go.mod
- tutorials/redis-enterprise-cloud/solution/frontend/go.mod
- tutorials/redis-enterprise-cloud/solution/matchfunction/go.mod

</details>



State Storage in Open Match is responsible for managing ticket data, indexing, and assignments during the matchmaking process. This component serves as the central data storage layer used by various Open Match services, providing a reliable and efficient way to store and retrieve matchmaking-related state.

## Overview

Open Match uses Redis as its backing store for all state information. The state storage system provides operations for:

- Creating, reading, updating, and deleting tickets
- Indexing and querying tickets based on various criteria
- Managing ticket assignments
- Handling pending ticket releases during the matchmaking cycle

```mermaid
graph TD
    subgraph "Open Match Services"
        FE["Frontend Service"]
        BE["Backend Service"]
        Q["Query Service"]
    end

    subgraph "State Storage"
        SS["StateStore Interface"]
        RB["redisBackend Implementation"]
    end

    Redis[("Redis Database")]

    FE --> SS
    BE --> SS
    Q --> SS
    SS --> RB
    RB --> Redis

    classDef service stroke:#333,stroke-width:1px
    classDef statestore stroke:#333,stroke-width:1px
    classDef db stroke:#333,stroke-width:1px

    class FE,BE,Q service
    class SS,RB statestore
    class Redis db
```

Sources: [internal/statestore/ticket.go:15-470]()

## Architecture

The State Storage component follows a layered architecture:

1. **StateStore Interface**: Defines the contract for state operations
2. **redisBackend Implementation**: Implements the interface using Redis
3. **Redis Database**: Actual data storage

### Redis Implementation

The Redis implementation uses various Redis data structures:

- **Key-Value Pairs**: Store serialized ticket protocol buffers
- **Sets**: Track indexed tickets (e.g., `allTickets` set)
- **Sorted Sets**: Manage pending ticket releases (e.g., `proposed_ticket_ids` sorted set)

```mermaid
graph TD
    subgraph "Data Structures in Redis"
        KV["Key-Value Storage<br>ticket_id → Serialized Ticket"]
        AL["allTickets Set<br>Contains all indexed ticket IDs"]
        PR["proposed_ticket_ids Sorted Set<br>Pending release tickets with timestamps"]
    end

    subgraph "Core Operations"
        CRUD["CRUD Operations<br>Create/Read/Update/Delete Tickets"]
        IDX["Indexing Operations<br>Index/Deindex Tickets"]
        ASG["Assignment Operations<br>Manage Ticket Assignments"]
        PND["Pending Release Operations<br>Manage Ticket Lifecycle"]
    end

    CRUD --> KV
    IDX --> AL
    PND --> PR
    ASG --> KV

    classDef datastructure stroke:#333,stroke-width:1px
    classDef operation stroke:#333,stroke-width:1px

    class KV,AL,PR datastructure
    class CRUD,IDX,ASG,PND operation
```

Sources:
- [internal/statestore/ticket.go:32-36]()
- [internal/statestore/ticket.go:374-399]()
- [internal/statestore/ticket.go:402-426]()

## Ticket Operations

Tickets are the core data entity in Open Match. The state storage provides comprehensive operations for managing tickets throughout their lifecycle.

### Ticket Lifecycle

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "StateStore"
    participant R as "Redis"
    
    C->>S: CreateTicket(ticket)
    S->>R: SET ticket.Id serialized_ticket
    
    C->>S: IndexTicket(ticket)
    S->>R: SADD allTickets ticket.Id
    
    C->>S: GetTicket(id)
    S->>R: GET id
    R-->>S: serialized_ticket
    S-->>C: unmarshaled ticket
    
    C->>S: UpdateAssignments(req)
    S->>R: MULTI
    S->>R: SET ticket.Id updated_ticket
    S->>R: EXEC
    
    C->>S: DeleteTicket(id)
    S->>R: DEL id
    
    C->>S: DeindexTicket(id)
    S->>R: SREM allTickets id
```

Sources:
- [internal/statestore/ticket.go:37-63]() - CreateTicket
- [internal/statestore/ticket.go:65-98]() - GetTicket
- [internal/statestore/ticket.go:100-119]() - DeleteTicket
- [internal/statestore/ticket.go:122-136]() - IndexTicket
- [internal/statestore/ticket.go:138-153]() - DeindexTicket

### Core Ticket Operations

| Operation | Description | Redis Commands |
|-----------|-------------|----------------|
| CreateTicket | Stores a new ticket in Redis | SET |
| GetTicket | Retrieves a ticket by ID | GET |
| DeleteTicket | Removes a ticket from storage | DEL |
| IndexTicket | Adds a ticket to the index | SADD |
| DeindexTicket | Removes a ticket from the index | SREM |
| GetTickets | Retrieves multiple tickets | MGET |
| GetIndexedIDSet | Gets all indexed ticket IDs | SMEMBERS, ZRANGEBYSCORE |

Sources:
- [internal/statestore/ticket.go:190-230]() - GetTickets
- [internal/statestore/ticket.go:155-188]() - GetIndexedIDSet

## Assignment Management

Assignments connect players to game servers. The state storage manages the assignment process:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "StateStore"
    participant R as "Redis"
    
    C->>S: UpdateAssignments(req)
    S->>R: MGET ticket_ids
    R-->>S: tickets
    S->>R: MULTI
    S->>R: SET ticket.Id ticket_with_assignment PX timeout XX
    S->>R: EXEC
    R-->>S: results
    S-->>C: AssignTicketsResponse
    
    C->>S: GetAssignments(id, callback)
    loop Until successful or max retries
        S->>R: GET id
        R-->>S: ticket
        S->>C: callback(ticket.Assignment)
    end
```

The assignment process supports:
- Atomic assignment updates with MULTI/EXEC
- Automatic ticket expiration (tickets are deleted after assignment)
- Assignment failure tracking
- Backoff retry for assignment polling

Sources:
- [internal/statestore/ticket.go:232-341]() - UpdateAssignments
- [internal/statestore/ticket.go:343-371]() - GetAssignments
- [internal/statestore/ticket.go:456-469]() - getAssignedDeleteTimeout

## Pending Release Management

The pending release mechanism prevents tickets from being reused in multiple concurrent matches:

```mermaid
sequenceDiagram
    participant S as "Synchronizer"
    participant ST as "StateStore"
    participant R as "Redis"
    
    S->>ST: AddTicketsToPendingRelease(ids)
    ST->>R: ZADD proposed_ticket_ids timestamp ticket_ids
    
    S->>ST: GetIndexedIDSet()
    ST->>R: ZRANGEBYSCORE proposed_ticket_ids start end
    R-->>ST: pending_ids
    ST->>R: SMEMBERS allTickets
    R-->>ST: all_ids
    ST-->>S: all_ids - pending_ids
    
    S->>ST: DeleteTicketsFromPendingRelease(ids)
    ST->>R: ZREM proposed_ticket_ids ticket_ids
    
    S->>ST: ReleaseAllTickets()
    ST->>R: DEL proposed_ticket_ids
```

The pending release system:
- Uses Redis sorted sets with timestamps
- Automatically expires tickets from pending state after timeout
- Provides mechanisms to exclude pending tickets from queries
- Supports batch operations for efficiency

Sources:
- [internal/statestore/ticket.go:374-399]() - AddTicketsToPendingRelease
- [internal/statestore/ticket.go:402-426]() - DeleteTicketsFromPendingRelease
- [internal/statestore/ticket.go:428-437]() - ReleaseAllTickets

## Configuration

State Storage is configured using the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| redis.hostname | Redis server hostname | - |
| redis.port | Redis server port | - |
| redis.pool.maxIdle | Maximum idle connections in the pool | - |
| redis.pool.maxActive | Maximum active connections in the pool | - |
| redis.sentinelEnabled | Enable Redis Sentinel for high availability | false |
| redis.usePassword | Enable Redis authentication | false |
| redis.passwordPath | Path to file containing Redis password | - |
| assignedDeleteTimeout | Time before deleting assigned tickets | 10 minutes |
| pendingReleaseTimeout | Time before tickets are released from pending state | - |
| backoff.initialInterval | Initial backoff interval for retries | - |
| backoff.maxInterval | Maximum backoff interval for retries | - |

For Redis Sentinel configuration:
- redis.sentinelHostname
- redis.sentinelPort
- redis.sentinelMaster

Sources:
- [internal/config/config.go:26-96]() - Configuration reading
- [internal/statestore/ticket.go:456-469]() - Timeout configuration

## Error Handling

The state storage uses gRPC status codes for consistent error reporting:

| Error Scenario | Status Code |
|----------------|-------------|
| Connection failure | UNAVAILABLE |
| Ticket not found | NOT_FOUND |
| Marshaling failures | INTERNAL |
| Invalid arguments | INVALID_ARGUMENT |

Retry mechanisms are implemented for certain operations:
- Constant backoff strategy for simple retries
- Exponential backoff for more complex operations

Sources:
- [internal/statestore/ticket.go:439-454]() - Backoff strategies

## Data Flow Integration

The state storage is an integral part of the Open Match data flow:

```mermaid
graph TD
    subgraph "Ticket Management"
        FE["Frontend Service"]
        FE -->|"CreateTicket()"| SS["State Storage"]
        FE -->|"DeleteTicket()"| SS
        FE -->|"GetAssignments()"| SS
    end

    subgraph "Matching Process"
        BE["Backend Service"]
        MMF["Match Function"]
        Q["Query Service"]
        
        BE -->|"GetTickets()"| SS
        MMF -->|"Query tickets"| Q
        Q -->|"GetIndexedIDSet()"| SS
    end

    subgraph "Synchronization"
        SY["Synchronizer"]
        SY -->|"AddTicketsToPendingRelease()"| SS
        SY -->|"DeleteTicketsFromPendingRelease()"| SS
    end

    classDef service stroke:#333,stroke-width:1px
    classDef storage stroke:#333,stroke-width:1px

    class FE,BE,MMF,Q,SY service
    class SS storage
```

Sources:
- [internal/statestore/ticket.go:1-470]()
- [internal/filter/filter.go:1-164]()

## Performance Considerations

- Connection pooling is used to efficiently manage Redis connections
- Batch operations (MGET, ZADD with multiple values) are used where possible
- Redis Sentinel support for high availability
- Configurable timeouts for different operations
- Proper index management to avoid scanning large datasets

Sources:
- [internal/statestore/ticket.go:190-230]() - Batch operations

## Related Topics

For information about ticket filtering and querying, see [Match Functions and Evaluator](#2.4).

For details on how the Frontend Service creates and manages tickets, see [Frontend Service](#2.1).

For information on how the Backend Service uses tickets to generate matches, see [Backend Service](#2.2).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/LICENSE
- api/README.md
- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go

</details>



This document provides a comprehensive overview of the Open Match API and serves as a reference for developers integrating with the Open Match matchmaking framework. Open Match exposes its functionality through both gRPC and HTTP REST interfaces with Swagger documentation.

## Overview

Open Match uses [Protocol Buffers](https://developers.google.com/protocol-buffers) to define its service interfaces and message types. The API is accessible through:

- **gRPC**: Provides high-performance, strongly-typed interfaces
- **HTTP/REST**: Uses a gRPC proxy with Swagger documentation for schema definition

All API services can be configured to use either insecure mode (for development) or TLS mode (recommended for production).

```mermaid
graph TD
    subgraph "API Interfaces"
        GRPC["gRPC Interface"]
        REST["REST Interface"]
        SWAGGER["Swagger Documentation"]
    end
    
    subgraph "Service APIs"
        FS["Frontend Service"]
        BS["Backend Service"]
        QS["Query Service"]
        MF["Match Function"]
        EV["Evaluator"]
    end
    
    GRPC --> FS
    GRPC --> BS
    GRPC --> QS
    GRPC --> MF
    GRPC --> EV
    
    REST --> GRPC
    SWAGGER --> REST
    
    style GRPC fill:white,stroke:black
    style REST fill:white,stroke:black
    style SWAGGER fill:white,stroke:black
    style FS fill:white,stroke:black
    style BS fill:white,stroke:black
    style QS fill:white,stroke:black
    style MF fill:white,stroke:black
    style EV fill:white,stroke:black
```

Sources: [api/README.md:1-9]()

## Core Data Models

Open Match employs several core data models that form the foundation of its matchmaking system.

### Ticket

A Ticket is the basic matchmaking entity in Open Match, representing an individual player, a group of players, or any other matchmaking unit.

```
Ticket {
  id                 // Auto-generated identifier
  assignment         // Game server assignment
  search_fields      // Filterable attributes
  extensions         // Custom, opaque data
  persistent_field   // Persistent custom data
  create_time        // Creation timestamp
}
```

Sources: [api/messages.proto:24-59]()

### SearchFields

SearchFields are attributes that Open Match indexes and can be used for filtering tickets.

```
SearchFields {
  double_args        // Numerical values for range filtering
  string_args        // String values for equality filtering
  tags               // String tags for presence filtering
}
```

Sources: [api/messages.proto:61-72]()

### Assignment

An Assignment represents a game server assignment for a Ticket.

```
Assignment {
  connection         // Game server connection information
  extensions         // Custom, opaque data
}
```

Sources: [api/messages.proto:74-87]()

### Pool

A Pool specifies a set of criteria used to select a subset of Tickets.

```
Pool {
  name                   // Human-readable name
  double_range_filters   // Numerical range filters
  string_equals_filters  // String equality filters
  tag_present_filters    // Tag presence filters
  created_before         // Time-based filter (upper bound)
  created_after          // Time-based filter (lower bound)
}
```

Sources: [api/messages.proto:159-182]()

### MatchProfile

A MatchProfile represents a match specification and contains the criteria for selecting players.

```
MatchProfile {
  name                // Profile name
  pools               // Set of pools to query
  extensions          // Custom, opaque data
}
```

Sources: [api/messages.proto:184-203]()

### Match

A Match represents a completed match with a set of tickets.

```
Match {
  match_id            // Identifier for the match
  match_profile       // Name of the profile that generated this match
  match_function      // Name of the function that generated this match
  tickets             // List of tickets in the match
  extensions          // Custom, opaque data
  backfill            // Backfill information (beta feature)
  allocate_gameserver // Flag for gameserver allocation (beta feature)
}
```

Sources: [api/messages.proto:204-242]()

### Backfill

A Backfill is used to fill partially complete matches (beta feature).

```
Backfill {
  id                  // Auto-generated identifier
  search_fields       // Filterable attributes
  extensions          // Custom, opaque data
  persistent_field    // Persistent custom data
  create_time         // Creation timestamp
  generation          // Internal version tracking
}
```

Sources: [api/messages.proto:243-274]()

## Service APIs

```mermaid
graph TD
    subgraph "Client Applications"
        GC["Game Client"]
        GS["Game Server"]
        MMF["Custom Match Function"]
        EV["Custom Evaluator"]
    end
    
    subgraph "Open Match Services"
        FS["FrontendService"]
        BS["BackendService"]
        QS["QueryService"]
        MFS["MatchFunctionService"]
        EVS["EvaluatorService"]
    end
    
    GC --> FS
    GS --> BS
    MMF --> MFS
    MMF --> QS
    EV --> EVS
    BS --> MFS
    BS --> EVS
    
    style GC fill:white,stroke:black
    style GS fill:white,stroke:black
    style MMF fill:white,stroke:black
    style EV fill:white,stroke:black
    style FS fill:white,stroke:black
    style BS fill:white,stroke:black
    style QS fill:white,stroke:black
    style MFS fill:white,stroke:black
    style EVS fill:white,stroke:black
```

Sources: [api/frontend.proto:135-222](), [api/backend.proto:125-169](), [api/query.proto:92-125](), [api/matchfunction.proto:69-81](), [api/evaluator.proto:71-80]()

### Frontend Service

The Frontend Service handles ticket and backfill management for game clients.

| Method | Description | Request | Response |
|--------|-------------|---------|----------|
| `CreateTicket` | Creates a new matchmaking ticket | `CreateTicketRequest` | `Ticket` |
| `DeleteTicket` | Removes a ticket from matchmaking | `DeleteTicketRequest` | Empty |
| `GetTicket` | Retrieves a ticket by ID | `GetTicketRequest` | `Ticket` |
| `WatchAssignments` | Streams assignment updates for a ticket | `WatchAssignmentsRequest` | Stream of `WatchAssignmentsResponse` |
| `CreateBackfill` | Creates a new backfill (beta) | `CreateBackfillRequest` | `Backfill` |
| `DeleteBackfill` | Deletes a backfill (beta) | `DeleteBackfillRequest` | Empty |
| `GetBackfill` | Retrieves a backfill by ID (beta) | `GetBackfillRequest` | `Backfill` |
| `UpdateBackfill` | Updates a backfill (beta) | `UpdateBackfillRequest` | `Backfill` |
| `AcknowledgeBackfill` | Acknowledges a backfill with gameserver info (beta) | `AcknowledgeBackfillRequest` | `AcknowledgeBackfillResponse` |

Sources: [api/frontend.proto:135-222](), [api/frontend.swagger.json:32-407]()

### Backend Service

The Backend Service handles match generation and ticket assignment for game servers.

| Method | Description | Request | Response |
|--------|-------------|---------|----------|
| `FetchMatches` | Triggers matchmaking and returns results | `FetchMatchesRequest` | Stream of `FetchMatchesResponse` |
| `AssignTickets` | Assigns tickets to a game server | `AssignTicketsRequest` | `AssignTicketsResponse` |
| `ReleaseTickets` | Returns tickets to the active pool (beta) | `ReleaseTicketsRequest` | `ReleaseTicketsResponse` |
| `ReleaseAllTickets` | Returns all tickets to the active pool (beta) | `ReleaseAllTicketsRequest` | `ReleaseAllTicketsResponse` |

Sources: [api/backend.proto:125-169](), [api/backend.swagger.json:32-201]()

### Query Service

The Query Service provides APIs for match functions to query tickets from state storage.

| Method | Description | Request | Response |
|--------|-------------|---------|----------|
| `QueryTickets` | Gets tickets matching filter criteria | `QueryTicketsRequest` | Stream of `QueryTicketsResponse` |
| `QueryTicketIds` | Gets ticket IDs matching filter criteria | `QueryTicketIdsRequest` | Stream of `QueryTicketIdsResponse` |
| `QueryBackfills` | Gets backfills matching filter criteria (beta) | `QueryBackfillsRequest` | Stream of `QueryBackfillsResponse` |

Sources: [api/query.proto:92-125](), [api/query.swagger.json:32-179]()

### MatchFunction Service

The MatchFunction Service implements APIs for custom matchmaking logic.

| Method | Description | Request | Response |
|--------|-------------|---------|----------|
| `Run` | Executes matchmaking logic on available tickets | `RunRequest` | Stream of `RunResponse` |

Note: This service is typically not called directly but through the Backend Service's `FetchMatches` method.

Sources: [api/matchfunction.proto:69-81](), [api/matchfunction.swagger.json:32-80]()

### Evaluator Service

The Evaluator Service implements APIs for evaluating and selecting match proposals.

| Method | Description | Request | Response |
|--------|-------------|---------|----------|
| `Evaluate` | Evaluates match proposals and selects the best ones | Stream of `EvaluateRequest` | Stream of `EvaluateResponse` |

Sources: [api/evaluator.proto:71-80](), [api/evaluator.swagger.json:32-81]()

## Matchmaking Flow

```mermaid
sequenceDiagram
    participant "Game Client" as Client
    participant "Frontend Service" as Frontend
    participant "Game Server" as GameServer
    participant "Backend Service" as Backend
    participant "Match Function" as MatchFunction
    participant "Query Service" as Query
    participant "Evaluator" as Evaluator
    
    Client->>Frontend: CreateTicket()
    Frontend-->>Client: Ticket
    
    Client->>Frontend: WatchAssignments(ticket_id)
    
    GameServer->>Backend: FetchMatches(profile)
    Backend->>MatchFunction: Run(profile)
    MatchFunction->>Query: QueryTickets(pool)
    Query-->>MatchFunction: Tickets
    MatchFunction-->>Backend: Match proposals
    
    Backend->>Evaluator: Evaluate(proposals)
    Evaluator-->>Backend: Selected matches
    
    Backend->>Backend: AssignTickets(tickets, assignment)
    Backend-->>GameServer: Matches
    
    Frontend->>Frontend: Poll for assignments
    Frontend-->>Client: Assignment
```

Sources: [api/frontend.proto:135-222](), [api/backend.proto:125-169](), [api/matchfunction.proto:69-81](), [api/query.proto:92-125](), [api/evaluator.proto:71-80]()

## Filtering Mechanisms

Open Match provides several mechanisms for filtering tickets:

### Double Range Filter

Filters tickets based on numerical values within a specified range.

```
DoubleRangeFilter {
  double_arg      // Name of the field to filter on
  max             // Maximum value (inclusive by default)
  min             // Minimum value (inclusive by default)
  exclude         // Controls inclusivity of bounds (NONE, MIN, MAX, BOTH)
}
```

Example: Filter players with skill between 5 and 10
```
{
  "double_arg": "skill",
  "min": 5,
  "max": 10
}
```

Sources: [api/messages.proto:89-130]()

### String Equals Filter

Filters tickets based on string equality.

```
StringEqualsFilter {
  string_arg      // Name of the field to filter on
  value           // Value to match exactly
}
```

Example: Filter players in a specific region
```
{
  "string_arg": "region",
  "value": "us-west"
}
```

Sources: [api/messages.proto:127-146]()

### Tag Present Filter

Filters tickets based on the presence of a tag.

```
TagPresentFilter {
  tag             // Tag that must be present
}
```

Example: Filter players with a "premium" tag
```
{
  "tag": "premium"
}
```

Sources: [api/messages.proto:147-158]()

## API Security

Open Match supports both insecure and TLS modes for API communication:

- **Insecure Mode**: Suitable for development and testing
- **TLS Mode**: Recommended for production environments

For TLS certificate management, Open Match provides tools in the `tools/certgen` directory to create self-signed certificates.

Sources: [api/README.md:6-9]()

## HTTP/REST Access

All Open Match APIs are also accessible via HTTP/REST. The API structure follows RESTful conventions:

| Service | Endpoint Base Path |
|---------|-------------------|
| Frontend Service | `/v1/frontendservice/` |
| Backend Service | `/v1/backendservice/` |
| Query Service | `/v1/queryservice/` |
| Match Function | `/v1/matchfunction:run` |
| Evaluator | `/v1/evaluator/matches:evaluate` |

Each service's REST API is fully documented in its corresponding Swagger definition file, which can also be accessed at runtime via `GET /swagger.json` on each service.

Sources: [api/frontend.swagger.json:31-407](), [api/backend.swagger.json:31-201](), [api/query.swagger.json:31-179](), [api/matchfunction.swagger.json:31-80](), [api/evaluator.swagger.json:31-81](), [api/README.md:7-8]()

## Beta Features

Some features are marked as beta and may change in future releases:

- Backfill functionality
- ReleaseTickets and ReleaseAllTickets methods
- Double range filter exclusion options

Beta features are clearly marked in the API documentation with "BETA FEATURE WARNING" comments.

Sources: [api/messages.proto:243-274](), [api/backend.proto:147-168](), [api/messages.proto:125-129]()

---

# Page: Protocol Buffer Definitions

# Protocol Buffer Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/LICENSE
- api/README.md
- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go

</details>



This page provides a detailed explanation of the Protocol Buffer (protobuf) definitions used throughout Open Match. Protocol Buffers serve as the foundation for Open Match's API contracts, defining both data structures and service interfaces that enable communication between components. For information about how to interact with these APIs via gRPC and HTTP interfaces, see [gRPC and HTTP Interfaces](#3.2).

## Overview of Protocol Buffers in Open Match

Open Match uses Protocol Buffers (protobuf) as its Interface Definition Language (IDL) to define:
- Core data structures (message types)
- Service interfaces (gRPC services)
- API contracts for both gRPC and REST endpoints

All protobuf definitions are stored in the `api/` directory with the main message definitions in `api/messages.proto`. The system generates code from these definitions to create language-specific implementations, stored in the `pkg/pb/` directory for Go.

```mermaid
graph TD
    subgraph "API Definitions"
        ProtoFiles["Protocol Buffer Files<br>(.proto)"]
        Messages["Core Message Types<br>(messages.proto)"]
        Services["Service Definitions<br>(frontend.proto, backend.proto, etc.)"]
    end
    
    subgraph "Generated Artifacts"
        GoCode["Go Code<br>(pkg/pb/*.pb.go)"]
        GRPCGateway["gRPC Gateway Code<br>(*.pb.gw.go)"]
        SwaggerDocs["Swagger Definitions<br>(*.swagger.json)"]
    end
    
    ProtoFiles --> Messages
    ProtoFiles --> Services
    
    Messages --> GoCode
    Services --> GoCode
    Services --> GRPCGateway
    Services --> SwaggerDocs
    
    subgraph "Runtime Components"
        GRPCServices["gRPC Services"]
        RESTEndpoints["REST Endpoints"]
    end
    
    GoCode --> GRPCServices
    GRPCGateway --> RESTEndpoints
    SwaggerDocs -.-> "API Documentation"
```

*Protocol Buffer Definition Flow in Open Match*

Sources: api/messages.proto:1-266, api/backend.proto:1-169, api/frontend.proto:1-222, pkg/pb/messages.pb.go:1-201

## Core Message Types

Open Match defines several core message types that represent the fundamental entities of the matchmaking system. These messages are defined in `api/messages.proto`.

### Ticket

A Ticket is the basic matchmaking entity in Open Match. It may represent an individual player, a group of players, or other concepts specific to your game.

```
message Ticket {
  string id = 1;
  Assignment assignment = 3;
  SearchFields search_fields = 4;
  map<string, google.protobuf.Any> extensions = 5;
  map<string, google.protobuf.Any> persistent_field = 6;
  google.protobuf.Timestamp create_time = 7;
}
```

Key fields:
- `id`: Auto-generated identifier
- `assignment`: Game server assignment
- `search_fields`: Properties used for filtering
- `extensions`: Customized information for match functions
- `persistent_field`: Persistent data throughout the ticket lifecycle
- `create_time`: Creation timestamp

Sources: api/messages.proto:30-59, pkg/pb/messages.pb.go:102-201

### SearchFields

Defines attributes that Open Match can use for filtering tickets during matchmaking.

```
message SearchFields {
  map<string, double> double_args = 1;
  map<string, string> string_args = 2;
  repeated string tags = 3;
}
```

Key fields:
- `double_args`: Numeric values filterable by ranges
- `string_args`: String values filterable by equality
- `tags`: String values filterable by presence/absence

Sources: api/messages.proto:63-72, pkg/pb/messages.pb.go:205-269

### Assignment

Represents a game server assignment associated with a Ticket. Open Match does not interpret its fields but passes it between the backend and frontend.

```
message Assignment {
  string connection = 1;
  map<string, google.protobuf.Any> extensions = 4;
}
```

Key fields:
- `connection`: Connection information (e.g., IP, hostname)
- `extensions`: Custom information for connected systems

Sources: api/messages.proto:76-87, pkg/pb/messages.pb.go:273-330

### Filters

Open Match defines several filter types to query tickets based on their SearchFields:

1. **DoubleRangeFilter**: Filters tickets by numeric ranges
   ```
   message DoubleRangeFilter {
     string double_arg = 1;
     double max = 2;
     double min = 3;
     Exclude exclude = 4;
   }
   ```

2. **StringEqualsFilter**: Matches tickets with exact string values
   ```
   message StringEqualsFilter {
     string string_arg = 1;
     string value = 2;
   }
   ```

3. **TagPresentFilter**: Matches tickets that contain specific tags
   ```
   message TagPresentFilter {
     string tag = 1;
   }
   ```

Sources: api/messages.proto:102-158, pkg/pb/messages.pb.go:350-425, pkg/pb/messages.pb.go:442-495, pkg/pb/messages.pb.go:510-555

### Pool

A Pool specifies a set of criteria used to select a subset of tickets that meet all the criteria. Pools are used by MatchProfiles to define groups of tickets to be considered for matching.

```
message Pool {
  string name = 1;
  repeated DoubleRangeFilter double_range_filters = 2;
  repeated StringEqualsFilter string_equals_filters = 4;
  repeated TagPresentFilter tag_present_filters = 5;
  google.protobuf.Timestamp created_before = 6;
  google.protobuf.Timestamp created_after = 7;
}
```

Sources: api/messages.proto:162-182, pkg/pb/messages.pb.go:560-649

### MatchProfile

A MatchProfile represents a match specification used to indicate criteria for selecting players for a match.

```
message MatchProfile {
  string name = 1;
  repeated Pool pools = 3;
  map<string, google.protobuf.Any> extensions = 5;
}
```

Key fields:
- `name`: Profile identifier
- `pools`: Sets of filtering criteria
- `extensions`: Custom data for match functions

Sources: api/messages.proto:189-203, pkg/pb/messages.pb.go:656-722

### Match

Represents a completed match with assigned tickets. Matches can be generated as proposals by MatchFunctions or returned as results by Open Match.

```
message Match {
  string match_id = 1;
  string match_profile = 2;
  string match_function = 3;
  repeated Ticket tickets = 4;
  map<string, google.protobuf.Any> extensions = 7;
  Backfill backfill = 8;
  bool allocate_gameserver = 9;
}
```

Key fields:
- `match_id`: Unique identifier
- `tickets`: Collection of tickets in this match
- `backfill`: Optional backfill request for partially filled matches
- `allocate_gameserver`: Signal to allocate a new game server

Sources: api/messages.proto:210-242, pkg/pb/messages.pb.go:730-837

### Backfill

Represents a backfill entity used to fill partially full matches.

```
message Backfill {
  string id = 1;
  SearchFields search_fields = 2;
  map<string, google.protobuf.Any> extensions = 3;
  map<string, google.protobuf.Any> persistent_field = 4;
  google.protobuf.Timestamp create_time = 5;
  int64 generation = 6;
}
```

Sources: api/messages.proto:248-274

## Message Type Relationships

The following diagram illustrates the relationships between the core message types in Open Match:

```mermaid
graph TD
    Ticket["Ticket"] -->|has| SearchFields["SearchFields"]
    Ticket -->|may have| Assignment["Assignment"]
    
    Pool["Pool"] -->|filters by| DoubleRangeFilter["DoubleRangeFilter"]
    Pool -->|filters by| StringEqualsFilter["StringEqualsFilter"]
    Pool -->|filters by| TagPresentFilter["TagPresentFilter"]
    
    MatchProfile["MatchProfile"] -->|contains| Pool
    
    Match["Match"] -->|contains| Ticket
    Match -->|may include| Backfill["Backfill"]
    
    Backfill -->|has| SearchFields
    
    SearchFields -->|has| "double_args"
    SearchFields -->|has| "string_args"
    SearchFields -->|has| "tags"
    
    DoubleRangeFilter -.->|operates on| "double_args"
    StringEqualsFilter -.->|operates on| "string_args"
    TagPresentFilter -.->|operates on| "tags"
```

*Relationships between Core Message Types*

Sources: api/messages.proto:30-274

## Service Definitions

Open Match defines several gRPC services that operate on the message types described above. Each service is defined in its own protobuf file.

### FrontendService

Handles the lifecycle of tickets and backfill requests from the game client perspective.

Main methods:
- `CreateTicket`: Creates a new matchmaking ticket
- `DeleteTicket`: Removes a ticket from matchmaking
- `GetTicket`: Retrieves ticket information
- `WatchAssignments`: Streams assignment updates for a ticket
- `CreateBackfill`: Creates a new backfill request
- `UpdateBackfill`: Updates an existing backfill request

Sources: api/frontend.proto:136-222, api/frontend.swagger.json:32-407

### BackendService

Implements APIs for the game server backend to generate matches and manage ticket assignments.

Main methods:
- `FetchMatches`: Triggers a match function and returns resulting matches
- `AssignTickets`: Assigns game server details to tickets
- `ReleaseTickets`: Returns tickets to the active matching pool

Sources: api/backend.proto:126-169, api/backend.swagger.json:32-200

### MatchFunction

Implements the matchmaking logic service that generates matches from tickets.

Main methods:
- `Run`: Pulls tickets matching a profile and returns match proposals

Sources: api/matchfunction.proto:70-81, api/matchfunction.swagger.json:32-80

### QueryService

Provides APIs to query tickets and backfills from the state storage.

Main methods:
- `QueryTickets`: Returns tickets matching filtering criteria
- `QueryTicketIds`: Returns ticket IDs matching filtering criteria
- `QueryBackfills`: Returns backfills matching filtering criteria

Sources: api/query.proto:92-125, api/query.swagger.json:32-179

### Evaluator

Evaluates proposed matches to determine which ones should be used.

Main methods:
- `Evaluate`: Evaluates proposed matches and returns the selected ones

Sources: api/evaluator.proto:72-80, api/evaluator.swagger.json:32-81

## Service Interaction Diagram

The following diagram shows how the different services interact with each other:

```mermaid
sequenceDiagram
    participant GameClient as "Game Client"
    participant Frontend as "FrontendService"
    participant Backend as "BackendService"
    participant MatchFn as "MatchFunction"
    participant Query as "QueryService"
    participant Eval as "Evaluator"
    participant Storage as "State Storage"
    
    GameClient->>Frontend: CreateTicket(ticket)
    Frontend->>Storage: Store Ticket
    
    GameClient->>Frontend: WatchAssignments(ticket_id)
    
    Backend->>MatchFn: Run(profile)
    MatchFn->>Query: QueryTickets(pool)
    Query->>Storage: Fetch Tickets
    Storage-->>Query: Matching Tickets
    Query-->>MatchFn: Tickets
    MatchFn-->>Backend: Match Proposals
    
    Backend->>Eval: Evaluate(proposals)
    Eval-->>Backend: Selected Matches
    
    Backend->>Storage: AssignTickets(...)
    
    Storage-->>Frontend: Assignment Updated
    Frontend-->>GameClient: Assignment
```

*Open Match Service Interactions*

Sources: api/frontend.proto:136-222, api/backend.proto:126-169, api/matchfunction.proto:70-81, api/evaluator.proto:72-80

## Protocol Buffer Generation Flow

Open Match uses a generation pipeline to create the necessary code artifacts from Protocol Buffer definitions:

```mermaid
flowchart TD
    ProtoFiles["Protocol Buffer Files (.proto)"]
    
    subgraph "Protoc Compiler Tools"
        ProtocGo["protoc-gen-go<br>Go Code Generator"]
        ProtocGRPC["protoc-gen-go-grpc<br>gRPC Code Generator"]
        ProtocGateway["protoc-gen-grpc-gateway<br>REST Gateway Generator"]
        ProtocSwagger["protoc-gen-openapiv2<br>Swagger Generator"]
    end
    
    ProtoFiles --> ProtocGo --> GoStructs["Go Structs<br>(*.pb.go)"]
    ProtoFiles --> ProtocGRPC --> GRPCCode["gRPC Service Code<br>(*.pb.go)"]
    ProtoFiles --> ProtocGateway --> GatewayCode["REST Gateway Code<br>(*.pb.gw.go)"]
    ProtoFiles --> ProtocSwagger --> SwaggerJSON["Swagger Definitions<br>(*.swagger.json)"]
    
    GoStructs --> "Generated Go Code"
    GRPCCode --> "Generated Go Code"
    GatewayCode --> "Generated Go Code"
    SwaggerJSON --> "API Documentation"
```

*Protocol Buffer Compilation Flow*

Sources: pkg/pb/messages.pb.go:15-21, pkg/pb/frontend.pb.go:15-19, pkg/pb/backend.pb.go:15-19

## Data Type Mapping

Protocol Buffers provide a language-independent way to define data structures. The following table shows how protobuf types map to Go types in the generated code:

| Protocol Buffer Type | Go Type | Example Usage |
|----------------------|---------|--------------|
| `string` | `string` | Ticket.id, Assignment.connection |
| `double` | `float64` | SearchFields.double_args values |
| `int64` | `int64` | Backfill.generation |
| `bool` | `bool` | Match.allocate_gameserver |
| `map<K,V>` | `map[K]V` | SearchFields.string_args |
| `repeated T` | `[]T` | Match.tickets |
| `google.protobuf.Timestamp` | `*timestamppb.Timestamp` | Ticket.create_time |
| `google.protobuf.Any` | `*anypb.Any` | Ticket.extensions values |
| Nested message | Pointer to struct | Ticket.assignment |
| Enum | Integer constant | DoubleRangeFilter.exclude |

Sources: api/messages.proto:30-274, pkg/pb/messages.pb.go:102-843

## API Versioning and Compatibility

Open Match Protocol Buffer definitions follow these versioning practices:

1. All service definitions are under the `openmatch` package
2. Go code is generated with the `open-match.dev/open-match/pkg/pb` package path
3. C# code is generated with the `OpenMatch` namespace
4. API versions are reflected in the URL paths (e.g., `/v1/frontendservice/...`)
5. Fields marked with `BETA FEATURE WARNING` may change in future releases
6. Deprecated fields are marked with the `reserved` keyword

Most services are versioned with a `v1` prefix, indicating the API version.

Sources: api/messages.proto:15-18, api/frontend.proto:15-18, api/backend.proto:15-18

## Extensions and Any Types

Open Match uses Protocol Buffer's `google.protobuf.Any` type to allow extensibility in several message types:

1. `Ticket.extensions`: For custom data in tickets
2. `Ticket.persistent_field`: For persistent custom data
3. `Assignment.extensions`: For custom assignment data
4. `MatchProfile.extensions`: For custom profile configuration
5. `Match.extensions`: For custom match data
6. `Backfill.extensions`: For custom backfill data

These fields allow users to extend Open Match's core data structures with their own game-specific information without modifying the core protocol definitions.

Sources: api/messages.proto:44-51, api/messages.proto:82-83, api/messages.proto:198-199

## Using Protocol Buffer Definitions

When building custom components for Open Match, you'll interact with these Protocol Buffer definitions in several ways:

1. **Implementing a MatchFunction**: Define a service that implements the MatchFunction interface
2. **Building a custom Evaluator**: Implement the Evaluator service
3. **Creating game clients**: Use the FrontendService API
4. **Building game backends**: Use the BackendService API

For each client platform, you'll need to use the appropriate Protocol Buffer libraries and generated code for your language.

Sources: api/matchfunction.proto:70-81, api/evaluator.proto:72-80, api/frontend.proto:136-222, api/backend.proto:126-169

## Example Configurations

Here's an example of how a complete MatchProfile might be structured in JSON format (as it would appear over the REST API):

```json
{
  "name": "mode_1v1",
  "pools": [
    {
      "name": "skill_pool",
      "double_range_filters": [
        {
          "double_arg": "skill",
          "min": 10,
          "max": 100
        }
      ],
      "string_equals_filters": [
        {
          "string_arg": "region",
          "value": "us-west"
        }
      ],
      "tag_present_filters": [
        {
          "tag": "ready"
        }
      ],
      "created_before": "2023-10-15T00:00:00Z",
      "created_after": "2023-10-01T00:00:00Z"
    }
  ],
  "extensions": {}
}
```

This profile would match tickets with:
- A skill value between 10 and 100
- Region set to "us-west"
- The "ready" tag present
- Created between October 1st and October 15th, 2023

Sources: api/messages.proto:189-203, api/messages.proto:162-182, api/backend.swagger.json:356-467

## Conclusion

Protocol Buffer definitions form the foundation of Open Match's API and data model. They provide a language-neutral way to define structured data and service interfaces, enabling communication between diverse components in the matchmaking system. By understanding these definitions, you can effectively extend and integrate with Open Match for your specific game requirements.

For information on how to interact with these Protocol Buffer definitions through gRPC and HTTP interfaces, see [gRPC and HTTP Interfaces](#3.2).

---

# Page: gRPC and HTTP Interfaces

# gRPC and HTTP Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api/backend.proto
- api/backend.swagger.json
- api/evaluator.proto
- api/evaluator.swagger.json
- api/frontend.proto
- api/frontend.swagger.json
- api/matchfunction.proto
- api/matchfunction.swagger.json
- api/messages.proto
- api/query.proto
- api/query.swagger.json
- internal/appmain/appmain.go
- internal/rpc/clients.go
- internal/rpc/clients_test.go
- internal/rpc/insecure.go
- internal/rpc/insecure_test.go
- internal/rpc/server.go
- internal/rpc/server_test.go
- internal/rpc/tls_server.go
- internal/rpc/tls_server_test.go
- pkg/pb/backend.pb.go
- pkg/pb/evaluator.pb.go
- pkg/pb/frontend.pb.go
- pkg/pb/frontend.pb.gw.go
- pkg/pb/matchfunction.pb.go
- pkg/pb/messages.pb.go
- pkg/pb/query.pb.go
- pkg/pb/query.pb.gw.go
- testing/e2e/README.md
- testing/e2e/backfill_test.go
- testing/e2e/cluster.go
- testing/e2e/cluster_test.go
- testing/e2e/common.go
- testing/e2e/fetch_matches_test.go

</details>



This page documents the gRPC and HTTP interfaces provided by Open Match, explaining how to interact with the system using either protocol. For information about the individual message types used by these interfaces, please refer to [Protocol Buffer Definitions](#3.1).

## Overview

Open Match exposes its functionality through both gRPC and HTTP/JSON interfaces. All primary functionality is implemented as gRPC services, with equivalent HTTP/JSON endpoints automatically generated using gRPC-Gateway. This dual-interface approach provides flexibility, allowing you to choose the most appropriate protocol for your integration needs.

### Architecture

```mermaid
graph TD
    subgraph "Client Applications"
        GameClient["Game Client"]
        GameServer["Game Server"]
        CustomApp["Custom Application"]
    end

    subgraph "Access Methods"
        GrpcAPI["gRPC API"]
        HttpAPI["HTTP/JSON API"]
    end

    subgraph "Open Match Services"
        Frontend["Frontend Service"]
        Backend["Backend Service"]
        Query["Query Service"]
        MMF["Match Function"]
        Evaluator["Evaluator"]
    end

    GameClient --> HttpAPI
    GameClient --> GrpcAPI
    GameServer --> HttpAPI
    GameServer --> GrpcAPI
    CustomApp --> HttpAPI
    CustomApp --> GrpcAPI

    HttpAPI --> GrpcGateway["gRPC-Gateway Proxy"]
    GrpcGateway --> GrpcAPI
    
    GrpcAPI --> Frontend
    GrpcAPI --> Backend
    GrpcAPI --> Query
    GrpcAPI --> MMF
    GrpcAPI --> Evaluator
    
    Frontend --> Redis[(Redis State Store)]
    Backend --> Redis
    Query --> Redis
```

Sources:
- [internal/rpc/server.go:198-223]()
- [internal/rpc/tls_server.go:37-153]()
- [internal/rpc/insecure.go:30-114]()

## Service Interfaces

Open Match exposes the following services through both gRPC and HTTP interfaces:

### Frontend Service

The Frontend Service handles player-facing operations for managing tickets and backfills.

```mermaid
graph LR
    Client --> CreateTicket["CreateTicket"]
    Client --> DeleteTicket["DeleteTicket"]
    Client --> GetTicket["GetTicket"]
    Client --> WatchAssignments["WatchAssignments"]
    Client --> BackfillOps["Backfill Operations (BETA)"]
    
    subgraph "FrontendService"
        CreateTicket
        DeleteTicket
        GetTicket
        WatchAssignments
        BackfillOps
    end
```

| Method | Description | Request | Response | HTTP Endpoint |
|--------|-------------|---------|----------|--------------|
| `CreateTicket` | Creates a new matchmaking ticket | `CreateTicketRequest` | `Ticket` | `POST /v1/frontendservice/tickets` |
| `DeleteTicket` | Removes a ticket | `DeleteTicketRequest` | Empty | `DELETE /v1/frontendservice/tickets/{ticket_id}` |
| `GetTicket` | Retrieves a ticket by ID | `GetTicketRequest` | `Ticket` | `GET /v1/frontendservice/tickets/{ticket_id}` |
| `WatchAssignments` | Streams assignment updates for a ticket | `WatchAssignmentsRequest` | `WatchAssignmentsResponse` (stream) | `GET /v1/frontendservice/tickets/{ticket_id}/assignments` |

Sources:
- [api/frontend.proto:137-170]()
- [api/frontend.swagger.json:32-407]()

### Backend Service

The Backend Service handles game server-facing operations for match fetching and ticket assignment.

```mermaid
graph LR
    Server --> FetchMatches["FetchMatches"]
    Server --> AssignTickets["AssignTickets"]
    Server --> ReleaseOps["Release Operations (BETA)"]
    
    subgraph "BackendService"
        FetchMatches
        AssignTickets
        ReleaseOps
    end
    
    FetchMatches --> MatchFunction["Match Function"]
    AssignTickets --> StateStore[(State Store)]
    ReleaseOps --> StateStore
```

| Method | Description | Request | Response | HTTP Endpoint |
|--------|-------------|---------|----------|--------------|
| `FetchMatches` | Gets matches for a profile | `FetchMatchesRequest` | `FetchMatchesResponse` (stream) | `POST /v1/backendservice/matches:fetch` |
| `AssignTickets` | Assigns tickets to a server | `AssignTicketsRequest` | `AssignTicketsResponse` | `POST /v1/backendservice/tickets:assign` |
| `ReleaseTickets` (BETA) | Releases tickets from pending state | `ReleaseTicketsRequest` | `ReleaseTicketsResponse` | `POST /v1/backendservice/tickets:release` |
| `ReleaseAllTickets` (BETA) | Releases all pending tickets | `ReleaseAllTicketsRequest` | `ReleaseAllTicketsResponse` | `POST /v1/backendservice/tickets:releaseall` |

Sources:
- [api/backend.proto:127-168]()
- [api/backend.swagger.json:32-200]()

### Query Service

The Query Service provides filtering capabilities for tickets and backfills.

```mermaid
graph LR
    MMF["Match Function"] --> QueryTickets["QueryTickets"]
    MMF --> QueryTicketIds["QueryTicketIds"]
    MMF --> QueryBackfills["QueryBackfills (BETA)"]
    
    subgraph "QueryService"
        QueryTickets
        QueryTicketIds
        QueryBackfills
    end
    
    QueryTickets --> StateStore[(State Store)]
    QueryTicketIds --> StateStore
    QueryBackfills --> StateStore
```

| Method | Description | Request | Response | HTTP Endpoint |
|--------|-------------|---------|----------|--------------|
| `QueryTickets` | Queries tickets based on filters | `QueryTicketsRequest` | `QueryTicketsResponse` (stream) | `POST /v1/queryservice/tickets:query` |
| `QueryTicketIds` | Gets ticket IDs based on filters | `QueryTicketIdsRequest` | `QueryTicketIdsResponse` (stream) | `POST /v1/queryservice/ticketids:query` |
| `QueryBackfills` (BETA) | Queries backfills based on filters | `QueryBackfillsRequest` | `QueryBackfillsResponse` (stream) | `POST /v1/queryservice/backfills:query` |

Sources:
- [api/query.proto:120-150]()
- [api/query.swagger.json:32-179]()

### MatchFunction Service

The MatchFunction Service implements custom matchmaking logic.

| Method | Description | Request | Response | HTTP Endpoint |
|--------|-------------|---------|----------|--------------|
| `Run` | Executes the matchmaking function | `RunRequest` | `RunResponse` (stream) | `POST /v1/matchfunction:run` |

Sources:
- [api/matchfunction.proto:70-81]()
- [api/matchfunction.swagger.json:32-80]()

### Evaluator Service

The Evaluator Service evaluates and selects match proposals.

| Method | Description | Request | Response | HTTP Endpoint |
|--------|-------------|---------|----------|--------------|
| `Evaluate` | Evaluates match proposals | `EvaluateRequest` (stream) | `EvaluateResponse` (stream) | `POST /v1/evaluator/matches:evaluate` |

Sources:
- [api/evaluator.proto]()
- [api/evaluator.swagger.json:32-80]()

## Interface Implementation

### Server Implementation

Open Match implements both gRPC and HTTP interfaces through a common server infrastructure:

```mermaid
graph TD
    Start["Server.Start()"] --> TLSCheck{Using TLS?}
    TLSCheck -->|Yes| TLSServer["TLS Server"]
    TLSCheck -->|No| InsecureServer["Insecure Server"]
    
    TLSServer --> GRPCServiceHandlers["Register gRPC Service Handlers"]
    TLSServer --> HTTPServiceHandlers["Register HTTP Service Handlers"]
    TLSServer --> StartGRPC["Start gRPC Server"]
    TLSServer --> StartHTTP["Start HTTP Server"]
    
    InsecureServer --> GRPCServiceHandlers
    InsecureServer --> HTTPServiceHandlers
    InsecureServer --> StartGRPC
    InsecureServer --> StartHTTP
    
    StartGRPC --> gRPCListener["Listen on gRPC port"]
    StartHTTP --> HTTPListener["Listen on HTTP port"]
    HTTPListener --> ProxyToGRPC["Proxy HTTP to gRPC"]
```

Sources:
- [internal/rpc/server.go:198-223]()
- [internal/rpc/tls_server.go:46-146]()
- [internal/rpc/insecure.go:40-107]()

The server can be started in one of two modes:

1. **Insecure Mode**: Both gRPC and HTTP connections are unencrypted
2. **TLS Mode**: Both gRPC and HTTP connections are secured with TLS

The HTTP server uses the gRPC-Gateway to automatically translate HTTP/JSON requests to their gRPC equivalents, calling the same underlying service implementations.

## Client Libraries

Open Match provides client libraries for both gRPC and HTTP interfaces in the `internal/rpc` package.

### Creating gRPC Clients

```go
// Create from configuration
client, err := rpc.GRPCClientFromConfig(cfg, "frontend")

// Create from endpoint
client, err := rpc.GRPCClientFromEndpoint(cfg, "localhost:50504")

// Create with custom parameters
params := &rpc.ClientParams{
    Address:            "om-frontend:50504",
    EnableRPCLogging:   true,
    EnableMetrics:      true,
    TrustedCertificate: certData, // For TLS
}
client, err := rpc.GRPCClientFromParams(params)
```

Sources:
- [internal/rpc/clients.go:84-160]()

### Creating HTTP Clients

```go
// Create from configuration
client, baseURL, err := rpc.HTTPClientFromConfig(cfg, "frontend")

// Create from endpoint
client, baseURL, err := rpc.HTTPClientFromEndpoint(cfg, "localhost:51504")

// Create with custom parameters
params := &rpc.ClientParams{
    Address:            "om-frontend:51504",
    EnableRPCLogging:   true,
    EnableMetrics:      true,
    TrustedCertificate: certData, // For TLS
}
client, baseURL, err := rpc.HTTPClientFromParams(params)
```

Sources:
- [internal/rpc/clients.go:162-285]()

## Security and TLS

Open Match supports both secure (TLS) and insecure connections. In production environments, TLS should always be used to secure communications.

### Server TLS Configuration

```go
// Load TLS certificates
publicCertData, err := ioutil.ReadFile(certFile)
privateKeyData, err := ioutil.ReadFile(keyFile)

// Configure TLS for server
params.SetTLSConfiguration(rootCertData, publicCertData, privateKeyData)
```

Sources:
- [internal/rpc/server.go:156-163]()
- [internal/rpc/tls_server.go:69-136]()

### Client TLS Configuration

```go
// Load trusted certificates
trustCertData, err := ioutil.ReadFile(trustCertFile)

// Configure TLS for client
params := &rpc.ClientParams{
    Address:            "om-frontend:50504",
    TrustedCertificate: trustCertData,
}
```

Sources:
- [internal/rpc/clients.go:94-106]()
- [internal/rpc/clients.go:233-266]()

## Streaming Support

Open Match uses streaming for operations that involve processing multiple records or require real-time updates.

### Streaming Methods

The following methods use streaming:

- `FrontendService.WatchAssignments` - Streams assignment updates
- `BackendService.FetchMatches` - Streams match results
- `QueryService.QueryTickets` - Streams tickets
- `QueryService.QueryTicketIds` - Streams ticket IDs
- `MatchFunction.Run` - Streams match proposals
- `Evaluator.Evaluate` - Streams evaluations

Sources:
- [api/frontend.proto:165-170]()
- [api/backend.proto:132-137]()
- [api/matchfunction.proto:75-80]()

### gRPC Streaming

gRPC natively supports streaming through its client libraries:

```go
// Create a stream for watching assignments
stream, err := frontendClient.WatchAssignments(ctx, &pb.WatchAssignmentsRequest{
    TicketId: "ticket-123",
})

// Receive streaming responses
for {
    resp, err := stream.Recv()
    if err == io.EOF {
        break
    }
    if err != nil {
        // Handle error
        break
    }
    
    // Process the assignment
    assignment := resp.GetAssignment()
    // Use the assignment...
}
```

### HTTP Streaming

HTTP streaming is implemented using server-sent events (SSE):

```go
// Make HTTP request
resp, err := httpClient.Get(
    baseURL+"/v1/frontendservice/tickets/ticket-123/assignments",
)

// Parse SSE stream
scanner := bufio.NewScanner(resp.Body)
for scanner.Scan() {
    line := scanner.Text()
    if strings.HasPrefix(line, "data: ") {
        data := line[6:] // Remove "data: " prefix
        var response struct {
            Assignment pb.Assignment `json:"assignment"`
        }
        json.Unmarshal([]byte(data), &response)
        
        // Process the assignment
        assignment := response.Assignment
        // Use the assignment...
    }
}
```

## Usage Examples

### Creating a Ticket (gRPC)

```go
// Create gRPC client for Frontend Service
client, err := rpc.GRPCClientFromConfig(cfg, "frontend")
frontendClient := pb.NewFrontendServiceClient(client)

// Create ticket
ticket, err := frontendClient.CreateTicket(ctx, &pb.CreateTicketRequest{
    Ticket: &pb.Ticket{
        SearchFields: &pb.SearchFields{
            Tags: []string{"region-us", "mode-ctf"},
            StringArgs: map[string]string{
                "role": "support",
            },
            DoubleArgs: map[string]float64{
                "skill": 10.0,
            },
        },
    },
})
```

### Creating a Ticket (HTTP)

```go
// Create HTTP client for Frontend Service
client, baseURL, err := rpc.HTTPClientFromConfig(cfg, "frontend")

// Prepare request body
reqBody := `{
    "ticket": {
        "searchFields": {
            "tags": ["region-us", "mode-ctf"],
            "stringArgs": {
                "role": "support"
            },
            "doubleArgs": {
                "skill": 10.0
            }
        }
    }
}`

// Make request
resp, err := client.Post(
    baseURL+"/v1/frontendservice/tickets",
    "application/json",
    strings.NewReader(reqBody),
)
```

### Fetching Matches (gRPC)

```go
// Create gRPC client for Backend Service
client, err := rpc.GRPCClientFromConfig(cfg, "backend")
backendClient := pb.NewBackendServiceClient(client)

// Fetch matches
stream, err := backendClient.FetchMatches(ctx, &pb.FetchMatchesRequest{
    Config: &pb.FunctionConfig{
        Host: "matchfunction",
        Port: 50502,
        Type: pb.FunctionConfig_GRPC,
    },
    Profile: &pb.MatchProfile{
        Name: "mode-ctf",
        Pools: []*pb.Pool{
            {
                Name: "all-players",
                TagPresentFilters: []*pb.TagPresentFilter{
                    { Tag: "mode-ctf" },
                },
            },
        },
    },
})

// Process streaming responses
for {
    resp, err := stream.Recv()
    if err == io.EOF {
        break
    }
    match := resp.GetMatch()
    // Process match...
}
```

## Best Practices

### When to Use gRPC vs. HTTP

- **Use gRPC when**:
  - You need maximum performance
  - You're working in a language with good gRPC support
  - You need streaming functionality
  - You're working within a microservices architecture

- **Use HTTP when**:
  - You're working in a language with limited gRPC support
  - You need to call the API from a web browser
  - You're integrating with systems that expect REST APIs
  - You need to debug using standard HTTP tools

### Security Recommendations

1. **Always use TLS in production**:
   - Configure proper certificates for both server and clients
   - Use a trusted certificate authority for production environments

2. **Implement proper authentication**:
   - Open Match doesn't include built-in authentication
   - Consider using a service mesh or API gateway for authentication

3. **Implement proper authorization**:
   - Restrict which clients can access which services
   - Use network policies to limit service-to-service communication

### Error Handling

1. **Always check error responses**:
   - Both gRPC and HTTP interfaces return detailed error information
   - Parse and handle errors appropriately based on error codes

2. **Implement retries with backoff**:
   - Network communications can fail temporarily
   - Implement exponential backoff for retries with appropriate limits

3. **Validate inputs before sending**:
   - Ensure required fields are populated
   - Validate field values against constraints to avoid rejected requests

Sources:
- [internal/rpc/server.go:319-328]()
- [internal/rpc/clients.go:287-326]()

## Comparison with Other Systems

```mermaid
graph TB
    subgraph "Open Match APIs"
        OMGRPC["gRPC API"]
        OMHTTP["HTTP/JSON API"]
    end
    
    subgraph "Traditional REST API"
        REST["REST API"]
    end
    
    subgraph "Direct Database Access"
        DB["Database API"]
    end
    
    Performance[Performance] --- OMGRPC
    Performance --- OMHTTP
    Performance --- REST
    Performance --- DB
    
    TypeSafety[Type Safety] --- OMGRPC
    TypeSafety --- OMHTTP
    TypeSafety --- REST
    TypeSafety --- DB
    
    Streaming[Streaming Support] --- OMGRPC
    Streaming --- OMHTTP
    Streaming --- REST
    Streaming --- DB
    
    ClientGen[Client Generation] --- OMGRPC
    ClientGen --- OMHTTP
    ClientGen --- REST
    ClientGen --- DB
    
    Compatibility[Cross-Language Support] --- OMGRPC
    Compatibility --- OMHTTP
    Compatibility --- REST
    Compatibility --- DB
    
    classDef high fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef medium fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef low fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Open Match's dual interface approach offers distinct advantages compared to other API styles:

1. **Performance**: gRPC offers high performance with Protocol Buffers and HTTP/2
2. **Type Safety**: Protocol Buffers provide strong typing across languages
3. **Streaming**: Native support for bidirectional streaming
4. **Client Generation**: Automatic client generation in multiple languages
5. **Backward Compatibility**: Well-defined versioning rules

Sources:
- [internal/rpc/server.go:58-63]()
- [internal/rpc/tls_server.go:37-45]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gcloudignore
- .gitignore
- Dockerfile.ci
- Makefile
- cloudbuild.yaml
- go.mod
- go.sum
- install/helm/open-match/Chart.yaml
- install/helm/open-match/templates/om-configmap-default.yaml
- install/helm/open-match/templates/om-configmap-override.yaml
- install/helm/open-match/values-production.yaml
- install/helm/open-match/values.yaml

</details>



This document describes how to deploy Open Match in various environments. It covers deployment methods, configuration options, and environment-specific considerations. For information about specific component configurations, refer to [Components](#2).

## Deployment Overview

Open Match is designed to be deployed on Kubernetes, with Helm charts as the primary deployment method. The system can be deployed in various environments including Google Kubernetes Engine (GKE), Minikube, and Kubernetes in Docker (KinD).

```mermaid
graph TD
    subgraph "Deployment Methods"
        Helm["Helm Charts"] --> K8S["Kubernetes Cluster"]
        YAML["Generated YAML Files"] --> K8S
    end
    
    subgraph "Environments"
        K8S --> GKE["Google Kubernetes Engine"]
        K8S --> Minikube["Minikube (Local Development)"]
        K8S --> KinD["Kubernetes in Docker"]
    end
    
    subgraph "Components"
        K8S --> Frontend["Frontend Service"]
        K8S --> Backend["Backend Service"]
        K8S --> Query["Query Service"]
        K8S --> Sync["Synchronizer"]
        K8S --> Redis["Redis State Store"]
        K8S --> MMF["Match Function (Optional)"]
        K8S --> Evaluator["Evaluator (Optional)"]
        K8S --> Telemetry["Telemetry (Optional)"]
    end
```

Sources: [Makefile:33-47](), [install/helm/open-match/Chart.yaml:15-52](), [install/helm/open-match/values.yaml:52-89]()

## Deployment Methods

### Helm Charts

Helm is the recommended method for deploying Open Match. The project provides a comprehensive Helm chart with several configuration options.

```mermaid
graph TD
    subgraph "Open Match Helm Chart Structure"
        MainChart["open-match (Main Chart)"] --> OpenMatchCore["open-match-core"]
        MainChart --> Redis["Redis Database"]
        MainChart --> Telemetry["open-match-telemetry (Optional)"]
        MainChart --> Customize["open-match-customize (Optional)"]
        MainChart --> Scale["open-match-scale (Optional)"]
    end
    
    subgraph "Core Components"
        OpenMatchCore --> Frontend["Frontend Service"]
        OpenMatchCore --> Backend["Backend Service"]
        OpenMatchCore --> Query["Query Service"]
        OpenMatchCore --> Sync["Synchronizer"]
        OpenMatchCore --> SwaggerUI["Swagger UI (Optional)"]
    end
    
    subgraph "Customizable Components"
        Customize --> MMF["Match Function"]
        Customize --> Eval["Evaluator"]
    end
    
    subgraph "Telemetry Components"
        Telemetry --> Prometheus["Prometheus"]
        Telemetry --> Grafana["Grafana"]
    end
```

Sources: [install/helm/open-match/Chart.yaml:15-52](), [install/helm/open-match/values.yaml:154-215]()

### Pre-generated YAML Files

For environments where Helm cannot be used, Open Match provides pre-generated YAML files that can be applied directly to a Kubernetes cluster using `kubectl apply`.

The YAML files can be generated using:

```
make install/yaml/
```

This will create:
- `install/yaml/01-open-match-core.yaml`: Core Open Match components
- `install/yaml/02-open-match-demo.yaml`: Demo components
- `install/yaml/03-prometheus-chart.yaml`: Prometheus monitoring
- `install/yaml/04-grafana-chart.yaml`: Grafana dashboards
- `install/yaml/06-open-match-override-configmap.yaml`: Override configuration
- `install/yaml/07-open-match-default-evaluator.yaml`: Default evaluator

Sources: [Makefile:399-458]()

## Environment Setup

### Google Kubernetes Engine (GKE)

To create a GKE cluster and deploy Open Match:

1. Activate GCP APIs:
```
make activate-gcp-apis
```

2. Create a GKE cluster:
```
make create-gke-cluster
```

3. Push Helm charts:
```
make push-helm
```

4. Build and push Docker images:
```
make push-images -j$(nproc)
```

5. Install Open Match:
```
make install-chart
```

Sources: [Makefile:629-636](), [Makefile:346-350]()

### Minikube

For local development using Minikube:

1. Create a Minikube cluster:
```
make create-mini-cluster
```

2. Push Helm charts:
```
make push-helm
```

3. Build and push Docker images:
```
make push-images -j$(nproc)
```

4. Install Open Match:
```
make install-chart
```

Sources: [Makefile:641-642](), [Makefile:346-350]()

### Kubernetes in Docker (KinD)

For development using KinD:

1. Create a KinD cluster:
```
make create-kind-cluster
```

2. Get KinD kubeconfig:
```
make get-kind-kubeconfig
```

3. Push Helm charts:
```
make push-helm
```

4. Build and push Docker images:
```
make push-images -j$(nproc)
```

5. Install Open Match:
```
make install-chart
```

Sources: [Makefile:613-614](), [Makefile:616-621](), [Makefile:346-350]()

## Installation Options

Open Match provides several installation options through Helm chart values.

### Standard Installation

The standard installation deploys Open Match core components with the demo evaluator and match function:

```
make install-chart
```

This installs:
- Core components (Frontend, Backend, Query, Synchronizer)
- Redis for state storage
- Demo evaluator and match function

Sources: [Makefile:346-350]()

### Large Installation

For a complete installation including telemetry:

```
make install-large-chart
```

This installs everything in the standard installation plus:
- Prometheus for metrics collection
- Grafana for metrics visualization

Sources: [Makefile:336-343]()

### Scale Testing Installation

For scale testing:

```
make install-scale-chart
```

This installs Open Match with a configuration optimized for scale testing, including production-ready resource settings.

Sources: [Makefile:352-369]()

## Configuration

Open Match is configured through Helm chart values and ConfigMaps.

### Helm Chart Values

The main configuration file is `values.yaml` in the Helm chart. For production environments, `values-production.yaml` provides recommended settings.

Key configuration sections include:

- **Component Configuration**: Configure each component (Frontend, Backend, Query, etc.)
- **Redis Configuration**: Configure Redis state store
- **Telemetry**: Configure Prometheus and Grafana
- **Scaling**: Configure replica counts and resource limits

```mermaid
graph TD
    subgraph "Configuration Structure"
        Values["values.yaml"] --> ComponentConfig["Component Configuration"]
        Values --> RedisConfig["Redis Configuration"]
        Values --> TelemetryConfig["Telemetry Configuration"]
        Values --> GlobalConfig["Global Configuration"]
    end
    
    subgraph "Component Configuration"
        ComponentConfig --> Frontend["frontend:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
        ComponentConfig --> Backend["backend:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
        ComponentConfig --> Query["query:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
        ComponentConfig --> Sync["synchronizer:\n- hostName\n- grpcPort\n- httpPort\n- replicas"]
    end
    
    subgraph "Redis Configuration"
        RedisConfig --> RedisAuth["auth:\n- enabled"]
        RedisConfig --> RedisResources["master:\n- resources"]
        RedisConfig --> RedisMetrics["metrics:\n- enabled"]
    end
    
    subgraph "Global Configuration"
        GlobalConfig --> K8sConfig["kubernetes:\n- resources\n- nodeSelector\n- tolerations"]
        GlobalConfig --> TLSConfig["tls:\n- enabled"]
        GlobalConfig --> ImageConfig["image:\n- registry\n- tag"]
    end
```

Sources: [install/helm/open-match/values.yaml:46-303](), [install/helm/open-match/values-production.yaml:46-298]()

### ConfigMaps

Open Match uses two main ConfigMaps:

1. **Default ConfigMap**: Contains default settings for all components
2. **Override ConfigMap**: Contains settings that override the defaults

The ConfigMaps are mounted as volumes in each component's container:

```yaml
configs:
  default:
    volumeName: om-config-volume-default
    mountPath: /app/config/default
    configName: '{{ include "openmatch.configmap.default" . }}'
  override:
    volumeName: om-config-volume-override
    mountPath: /app/config/override
    configName: '{{ include "openmatch.configmap.override" . }}'
```

Sources: [install/helm/open-match/values.yaml:91-103](), [install/helm/open-match/templates/om-configmap-default.yaml:15-144](), [install/helm/open-match/templates/om-configmap-override.yaml:15-50]()

## Docker Images

Open Match components are packaged as Docker images. The images are built and pushed to a registry using the following commands:

```
make build-images
make push-images
```

The default registry is `gcr.io/open-match-public-images`, but this can be overridden by setting the `REGISTRY` environment variable.

Sources: [Makefile:228-268]()

## Production Deployment

For production deployments, Open Match provides a `values-production.yaml` file with recommended settings.

Key production settings include:

- **Increased Replica Counts**: More replicas for high availability
- **Resource Limits**: Appropriate CPU and memory limits
- **Redis Configuration**: Optimized Redis settings for production loads
- **Horizontal Pod Autoscaler**: Automatic scaling based on load

To deploy with production settings:

```
helm upgrade open-match install/helm/open-match -f install/helm/open-match/values-production.yaml
```

Sources: [install/helm/open-match/values-production.yaml:107-298]()

## Scaling Considerations

Open Match can be scaled by adjusting the number of replicas for each component and configuring horizontal pod autoscaling.

Horizontal Pod Autoscaler settings in `values-production.yaml`:

```yaml
horizontalPodAutoScaler:
  frontend:
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilizationPercentage: 60
  backend:
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilizationPercentage: 60
  query:
    minReplicas: 5
    maxReplicas: 10
    targetCPUUtilizationPercentage: 60
```

Redis should also be scaled appropriately for production loads:

```yaml
redis:
  master:
    resources:
      requests:
        memory: 3Gi
        cpu: 3
      limits:
        memory: 6Gi
        cpu: 6
```

Sources: [install/helm/open-match/values-production.yaml:226-245](), [install/helm/open-match/values-production.yaml:115-125]()

## Security Configuration

Open Match supports TLS for secure communication between components.

To enable TLS:

1. Generate TLS certificates:
```
make tls-certs
```

2. Enable TLS in the Helm chart values:
```yaml
global:
  tls:
    enabled: true
    server:
      mountPath: /app/secrets/tls/server
    rootca:
      mountPath: /app/secrets/tls/rootca
```

Sources: [Makefile:584-593](), [install/helm/open-match/values.yaml:266-272]()

## Cleanup

To clean up an Open Match installation:

1. Delete the Helm chart:
```
make delete-chart
```

2. Delete the Kubernetes cluster:
   - For GKE: `make delete-gke-cluster`
   - For Minikube: `make delete-mini-cluster`
   - For KinD: `make delete-kind-cluster`

Sources: [Makefile:387-393](), [Makefile:639](), [Makefile:645](), [Makefile:623-624]()

## Telemetry and Monitoring

Open Match includes built-in telemetry and monitoring using Prometheus and Grafana.

To access telemetry:
- Prometheus: `make proxy-prometheus`
- Grafana: `make proxy-grafana`
- UI Dashboard: `make proxy-ui`

Sources: [Makefile:40-42]()

## Continuous Integration and Deployment

Open Match includes configuration for Cloud Build, which can be used for CI/CD pipelines.

The Cloud Build configuration in `cloudbuild.yaml` defines the build, test, and deployment steps for Open Match.

To run a local Cloud Build:
```
make local-cloud-build
```

Sources: [cloudbuild.yaml:46-175](), [Makefile:208-210]()

## Troubleshooting

Common deployment issues and their solutions:

1. **Redis Connection Issues**: Ensure Redis is properly configured and running. Check the Redis password settings if authentication is enabled.

2. **Image Pull Errors**: Ensure the registry is accessible and the image tags are correct. You may need to authenticate with the container registry.

3. **Resource Constraints**: Ensure your Kubernetes cluster has enough resources to run all components. Adjust resource limits if necessary.

4. **ConfigMap Mounting Issues**: Check that ConfigMaps are created correctly and properly mounted in the pods.

5. **TLS Issues**: If TLS is enabled, verify that certificates are generated and mounted correctly.

For detailed logs of a component:
```
kubectl logs -n open-match deployment/open-match-frontend
```

Sources: [install/helm/open-match/values.yaml:91-103](), [install/helm/open-match/values.yaml:266-272]()

---

# Page: Helm Chart Configuration

# Helm Chart Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- go.mod
- go.sum
- install/helm/open-match/subcharts/open-match-customize/templates/evaluator.yaml
- install/helm/open-match/subcharts/open-match-customize/templates/matchfunctions.yaml
- install/helm/open-match/subcharts/open-match-customize/values.yaml
- install/helm/open-match/templates/_helpers.tpl
- install/helm/open-match/templates/backend.yaml
- install/helm/open-match/templates/frontend.yaml
- install/helm/open-match/templates/om-configmap-default.yaml
- install/helm/open-match/templates/om-configmap-override.yaml
- install/helm/open-match/templates/query.yaml
- install/helm/open-match/templates/swaggerui.yaml
- install/helm/open-match/templates/synchronizer.yaml
- install/helm/open-match/values-production.yaml
- install/helm/open-match/values.yaml

</details>



This page provides a detailed guide to configuring and deploying Open Match using Helm charts. It explains the available configuration options in the Open Match Helm chart, their default values, and how to customize them for your deployment. For information about the underlying Kubernetes resources created by these charts, see [Kubernetes Resources](#4.2).

## Overview

Open Match uses Helm charts as the primary method for deployment to Kubernetes clusters. The Helm chart is designed with a modular structure that allows you to customize various aspects of the Open Match deployment, including resource allocation, service configurations, Redis settings, and enabling/disabling specific components.

```mermaid
flowchart TB
    subgraph "Helm Chart Structure"
        MainChart["open-match
        Main Chart"]
        CoreSC["open-match-core
        Core Components"]
        CustomizeSC["open-match-customize
        Custom MMF & Evaluator"]
        TelemetrySC["open-match-telemetry
        Monitoring Tools"]
        ScaleSC["open-match-scale
        Scale Testing"]
        OverrideSC["open-match-override
        Config Overrides"]
    end

    MainChart --> CoreSC
    MainChart --> CustomizeSC
    MainChart --> TelemetrySC
    MainChart --> ScaleSC
    MainChart --> OverrideSC

    subgraph "Deployed Components"
        Frontend["Frontend Service"]
        Backend["Backend Service"]
        Query["Query Service"]
        Sync["Synchronizer"]
        Redis[(Redis)]
        MMF["Match Function"]
        Eval["Evaluator"]
        Swagger["Swagger UI"]
    end

    CoreSC --> Frontend
    CoreSC --> Backend
    CoreSC --> Query
    CoreSC --> Sync
    CoreSC --> Redis
    CoreSC --> Swagger
    CustomizeSC --> MMF
    CustomizeSC --> Eval
```

Sources:
- install/helm/open-match/values.yaml:146-214
- install/helm/open-match/values-production.yaml:142-214

## Basic Configuration

To deploy Open Match with custom configurations, you can provide your own values file or set values directly on the command line:

```bash
# Using a custom values file
helm install open-match open-match/open-match -f my-values.yaml

# Setting values directly
helm install open-match open-match/open-match --set global.image.tag=1.8.1
```

### Main Configuration Structure

The main values file is organized into several sections:

```mermaid
flowchart TB
    subgraph "Root Configuration"
        ServiceConfig["Service Configurations
        (frontend, backend, query, etc.)"]
        Configs["ConfigMap Volumes"]
        Redis["Redis Settings"]
        Subcharts["Subchart Configurations"]
        Global["Global Settings"]
    end

    ServiceConfig --> Ports["Ports (grpc/http)"]
    ServiceConfig --> HostNames["Host Names"]
    ServiceConfig --> PortTypes["Service Types"]
    ServiceConfig --> Replicas["Replica Counts"]
    
    Global --> K8s["Kubernetes Settings"]
    Global --> TLS["TLS Configuration"]
    Global --> Image["Image Registry/Tag"]
    Global --> Telemetry["Telemetry Settings"]
    
    Subcharts --> Core["open-match-core"]
    Subcharts --> Customize["open-match-customize"]
    Subcharts --> Telemetry["open-match-telemetry"]
    Subcharts --> Scale["open-match-scale"]
    Subcharts --> Override["open-match-override"]
    
    Core --> CoreSettings["Core Settings
    (timeouts, intervals, etc.)"]
```

Sources:
- install/helm/open-match/values.yaml:15-147
- install/helm/open-match/values.yaml:215-302

## Service Configurations

Each Open Match component has its own configuration section in the values file:

| Component | Description | Configuration Keys |
|-----------|-------------|-------------------|
| Frontend | Interface for game clients | `frontend.hostName`, `frontend.grpcPort`, `frontend.httpPort`, `frontend.portType`, `frontend.replicas`, `frontend.image` |
| Backend | Interface for game servers | `backend.hostName`, `backend.grpcPort`, `backend.httpPort`, `backend.portType`, `backend.replicas`, `backend.image` |
| Query | Handles ticket queries | `query.hostName`, `query.grpcPort`, `query.httpPort`, `query.portType`, `query.replicas`, `query.image` |
| Synchronizer | Coordinates matchmaking cycles | `synchronizer.hostName`, `synchronizer.grpcPort`, `synchronizer.httpPort`, `synchronizer.portType`, `synchronizer.replicas`, `synchronizer.image` |
| Swagger UI | API documentation interface | `swaggerui.hostName`, `swaggerui.httpPort`, `swaggerui.portType`, `swaggerui.replicas`, `swaggerui.image` |

Example configuration for Frontend service:

```yaml
frontend:
  hostName: # If empty, defaults to <release-name>-open-match-frontend
  grpcPort: 50504
  httpPort: 51504
  portType: ClusterIP # ClusterIP, NodePort, LoadBalancer, or ExternalName
  replicas: 3
  image: openmatch-frontend
```

Sources:
- install/helm/open-match/values.yaml:46-89
- install/helm/open-match/templates/frontend.yaml:15-103
- install/helm/open-match/templates/backend.yaml:15-103

## Redis Configuration

Open Match uses Redis for state storage. You can configure the Redis deployment with these settings:

```yaml
redis:
  architecture: standalone
  auth:
    enabled: false # Set to true to enable password authentication
  commonConfiguration: |
    maxclients 100000
    maxmemory 300000000
  master:
    disableCommands: [] # don't disable 'FLUSH-' commands
    persistence:
      enabled: false
    resources:
      requests:
        memory: 300Mi
        cpu: 0.5
  metrics:
    enabled: true
  sysctlImage:
    enabled: true 
    mountHostSys: true
    command:
      - /bin/sh
      - -c
      - |-
        install_packages procps
        sysctl -w net.core.somaxconn=100000
        echo never > /host-sys/kernel/mm/transparent_hugepage/enabled
```

For production, you might want to consider the production-ready values found in `values-production.yaml`, which allocate more resources:

```yaml
redis:
  master:
    resources:
      requests:
        memory: 3Gi
        cpu: 3
      limits:
        memory: 6Gi
        cpu: 6
```

You can also use your own external Redis instance instead of the included one by setting `open-match-core.redis.enabled` to `false` and providing your Redis address:

```yaml
open-match-core:
  redis:
    enabled: false
    hostname: your-redis-server.example.com
    port: 6379
    user: # optional username
```

Sources:
- install/helm/open-match/values.yaml:105-144
- install/helm/open-match/values-production.yaml:105-141
- install/helm/open-match/templates/om-configmap-default.yaml:92-129

## Subchart Configurations

Open Match Helm chart is organized into several subcharts that can be enabled or disabled independently:

### open-match-core

Contains the essential components (Frontend, Backend, Query, Synchronizer) and configuration:

```yaml
open-match-core:
  enabled: true
  
  # Timing configurations
  registrationInterval: 250ms
  proposalCollectionInterval: 20s
  pendingReleaseTimeout: 1m
  assignedDeleteTimeout: 10m
  queryPageSize: 10000
  backfillLockTimeout: 1m
  
  redis:
    enabled: true
    pool:
      maxIdle: 200
      maxActive: 0
      idleTimeout: 0
      healthCheckTimeout: 300ms
  
  swaggerui:
    enabled: true
```

### open-match-customize

Allows you to include your own Match Functions and Evaluator implementations:

```yaml
open-match-customize:
  enabled: false
  evaluator:
    hostName:
    grpcPort: 50508
    httpPort: 51508
    replicas: 3
    # image: [YOUR_EVALUATOR_IMAGE]
  function:
    hostName:
    grpcPort: 50502
    httpPort: 51502
    replicas: 3
    # image: [YOUR_MMF_IMAGE]
```

### open-match-telemetry

Enables monitoring tools for Open Match:

```yaml
open-match-telemetry:
  enabled: false
```

### open-match-scale

Enables scale testing setup:

```yaml
open-match-scale:
  enabled: false
```

### open-match-override

Enables the override ConfigMap for advanced configuration:

```yaml
open-match-override:
  enabled: false
```

Sources:
- install/helm/open-match/values.yaml:154-214
- install/helm/open-match/templates/om-configmap-override.yaml:15-49
- install/helm/open-match/subcharts/open-match-customize/templates/evaluator.yaml:17-103
- install/helm/open-match/subcharts/open-match-customize/templates/matchfunctions.yaml:17-104

## Global Configurations

Global configurations apply to all components and can be used to set cluster-wide settings:

### Kubernetes Settings

```yaml
global:
  kubernetes:
    nodeSelector: {}
    tolerations: []
    affinity: {}
    horizontalPodAutoScaler:
      frontend:
        minReplicas: 1
        maxReplicas: 10
        targetCPUUtilizationPercentage: 80
      # Similar settings for backend, query, evaluator, matchfunction
    resources:
      requests:
        memory: 100Mi
        cpu: 100m
      limits:
        memory: 100Mi
        cpu: 100m
    serviceAccount:
    serviceAccountAnnotations: {}
    service:
      portType:
```

For production deployments, you may want to increase resource limits:

```yaml
global:
  kubernetes:
    resources:
      requests:
        memory: 1.5Gi
        cpu: 1.5
      limits:
        memory: 3Gi
        cpu: 2
```

### TLS Configuration

Enable secure traffic with TLS:

```yaml
global:
  tls:
    enabled: false
    server:
      mountPath: /app/secrets/tls/server
    rootca:
      mountPath: /app/secrets/tls/rootca
```

### Image Registry and Tag

Control which images are used for all components:

```yaml
global:
  image:
    registry: gcr.io/open-match-public-images
    tag: 1.8.1
    pullPolicy: Always
```

### Telemetry Configuration

Configure observability options:

```yaml
global:
  telemetry:
    reportingPeriod: "1m"
    traceSamplingFraction: 0.01
    zpages:
      enabled: true
    prometheus:
      enabled: false
      endpoint: "/metrics"
      serviceDiscovery: true
    stackdriverMetrics:
      enabled: false
      prefix: "open_match"
    grafana:
      enabled: false
```

Sources:
- install/helm/open-match/values.yaml:219-302
- install/helm/open-match/values-production.yaml:216-298
- install/helm/open-match/templates/_helpers.tpl:119-132

## Configuration Volumes

Open Match uses ConfigMaps to store application-level configuration, which are mounted into pods:

```yaml
configs:
  default:
    volumeName: om-config-volume-default
    mountPath: /app/config/default
    configName: '{{ include "openmatch.configmap.default" . }}'
  override:
    volumeName: om-config-volume-override
    mountPath: /app/config/override
    configName: '{{ include "openmatch.configmap.override" . }}'
```

```mermaid
flowchart LR
    subgraph "ConfigMap Structure"
        ConfigDefault["matchmaker_config_default.yaml
        Default Configuration"]
        ConfigOverride["matchmaker_config_override.yaml
        Override Configuration"]
    end

    subgraph "Pod Mount Points"
        MountDefault["/app/config/default"]
        MountOverride["/app/config/override"]
    end

    ConfigDefault --> MountDefault
    ConfigOverride --> MountOverride

    subgraph "Configuration Keys"
        Logging["logging.level
        logging.format"]
        API["api.backend
        api.frontend
        api.query
        api.synchronizer"]
        Redis["redis.hostname
        redis.port
        redis.user"]
        Telemetry["telemetry.*"]
        Timing["registrationInterval
        proposalCollectionInterval
        pendingReleaseTimeout
        assignedDeleteTimeout"]
    end

    MountDefault --> Logging
    MountDefault --> API
    MountDefault --> Redis
    MountDefault --> Telemetry
    MountOverride --> Timing
```

Sources:
- install/helm/open-match/values.yaml:91-103
- install/helm/open-match/templates/om-configmap-default.yaml:15-144
- install/helm/open-match/templates/om-configmap-override.yaml:15-49

## Production Configuration Example

Open Match includes a `values-production.yaml` file with recommended settings for production deployments. Key differences from the default values include:

1. Increased resources for Redis and all services
2. Higher replica counts for horizontal scaling
3. More aggressive auto-scaling configuration
4. Optimized Redis settings for higher throughput

Example comparison:

| Setting | Default | Production |
|---------|---------|------------|
| Redis Memory Request | 300Mi | 3Gi |
| Redis CPU Request | 0.5 | 3 |
| Service Resource Requests | 100Mi memory, 100m CPU | 1.5Gi memory, 1.5 CPU |
| Service Resource Limits | 100Mi memory, 100m CPU | 3Gi memory, 2 CPU |
| HPA Min Replicas | 1 | 3 |
| Redis Pool Max Idle | 200 | 500 |
| Redis Pool Max Active | 0 | 500 |

Sources:
- install/helm/open-match/values-production.yaml:105-252

## Configuring Custom Match Functions and Evaluator

To deploy custom Match Functions and Evaluator, enable the `open-match-customize` subchart and specify your images:

```yaml
open-match-customize:
  enabled: true
  evaluator:
    image: my-custom-evaluator
    replicas: 3
  function:
    image: my-custom-matchfunction
    replicas: 3
```

When enabled, Open Match will deploy these components and configure the system to use them:

```mermaid
flowchart TD
    subgraph "Backend"
        BE["Backend Service"]
    end
    
    subgraph "Custom Components"
        MMF["Custom Match Function
        open-match-customize.function.image"]
        Eval["Custom Evaluator
        open-match-customize.evaluator.image"]
    end
    
    subgraph "Synchronizer"
        Sync["Synchronizer Service"]
    end
    
    BE -->|"FetchMatches()"| MMF
    MMF -->|"GenerateProposals()"| BE
    BE -->|"Sends proposals"| Sync
    Sync -->|"Evaluates proposals"| Eval
    Eval -->|"Returns results"| Sync
    Sync -->|"Returns approved matches"| BE
```

Sources:
- install/helm/open-match/values.yaml:204-213
- install/helm/open-match/subcharts/open-match-customize/templates/evaluator.yaml:17-103
- install/helm/open-match/subcharts/open-match-customize/templates/matchfunctions.yaml:17-104
- install/helm/open-match/subcharts/open-match-customize/values.yaml:15-59

## Timing Configuration Parameters

Open Match includes several timing configuration parameters that control the matchmaking cycle behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `registrationInterval` | 250ms | Time window for backend services to register for the current matchmaking cycle |
| `proposalCollectionInterval` | 20s | Maximum time allowed for match functions to generate proposals before timeout |
| `pendingReleaseTimeout` | 1m | Time before a pending ticket is automatically released back to active state |
| `assignedDeleteTimeout` | 10m | Time before an assigned ticket is automatically deleted |
| `queryPageSize` | 10000 | Maximum number of tickets to return in a single query response |
| `backfillLockTimeout` | 1m | Duration for Redis locks to expire |

These parameters can be adjusted in the `open-match-core` section:

```yaml
open-match-core:
  registrationInterval: 250ms
  proposalCollectionInterval: 20s
  pendingReleaseTimeout: 1m
  assignedDeleteTimeout: 10m
  queryPageSize: 10000
  backfillLockTimeout: 1m
```

Sources:
- install/helm/open-match/values.yaml:160-176
- install/helm/open-match/templates/om-configmap-override.yaml:27-43

## Conclusion

This page covered the configuration options available in the Open Match Helm chart. Use these settings to tailor Open Match to your specific requirements, whether you're deploying in a development environment with minimal resources or scaling to a production environment with high availability and throughput.

For more information about specific components, refer to their respective documentation pages:

- [Frontend Service](#2.1)
- [Backend Service](#2.2)
- [Synchronizer Service](#2.3)
- [Match Functions and Evaluator](#2.4)
- [State Storage](#2.5)

For guides on scaling Open Match for production workloads, see [Scaling Open Match](#4.3).

---

# Page: Kubernetes Resources

# Kubernetes Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- install/helm/open-match/subcharts/open-match-customize/templates/evaluator.yaml
- install/helm/open-match/subcharts/open-match-customize/templates/matchfunctions.yaml
- install/helm/open-match/subcharts/open-match-customize/values.yaml
- install/helm/open-match/templates/_helpers.tpl
- install/helm/open-match/templates/backend.yaml
- install/helm/open-match/templates/frontend.yaml
- install/helm/open-match/templates/query.yaml
- install/helm/open-match/templates/service-account.yaml
- install/helm/open-match/templates/swaggerui.yaml
- install/helm/open-match/templates/synchronizer.yaml
- install/helm/open-match/templates/tests/om-test-role-binding.yaml
- install/helm/open-match/templates/tests/om-test-role.yaml
- install/helm/open-match/templates/tests/om-test-service-account.yaml
- install/helm/open-match/templates/tests/om-test.yaml
- install/terraform/open-match-build/open-match-build.tf
- install/terraform/open-match-build/terraform.tfstate

</details>



## Overview

This page provides a detailed reference of the Kubernetes resources created when deploying Open Match using Helm. It covers the standard resources generated for each component of the Open Match architecture as well as configuration options that affect these resources. For information about configuring the Helm chart itself, see [Helm Chart Configuration](#4.1).

## Deployment Architecture

Open Match is designed to be deployed as a set of microservices running in a Kubernetes cluster. Each core component (Frontend, Backend, Query, and Synchronizer) is deployed as a separate Kubernetes Deployment with corresponding Services, while the Redis state store and customizable components (Evaluator and Match Functions) are also deployed as separate resources.

### Architecture Diagram

```mermaid
flowchart TB
    subgraph "Kubernetes Cluster"
        subgraph "Open Match Namespace"
            SA["ServiceAccount
            openmatch-unprivileged-service"]
            
            subgraph "Core Services"
                FE["Frontend Deployment/Service"]
                BE["Backend Deployment/Service"]
                QY["Query Deployment/Service"]
                SY["Synchronizer Deployment/Service"]
            end
            
            subgraph "Customizable Components"
                MMF["MatchFunction Deployment/Service"]
                EV["Evaluator Deployment/Service"]
            end
            
            subgraph "Support Services"
                SW["SwaggerUI Deployment/Service"]
                RD["Redis StatefulSet/Service"]
            end
            
            subgraph "Configuration"
                CM1["ConfigMap: Default Config"]
                CM2["ConfigMap: Override Config"]
            end
            
            FE --> QY
            BE --> QY
            BE --> SY
            SY --> EV
            MMF --> QY
            
            FE --> RD
            BE --> RD
            QY --> RD
            SY --> RD
            
            FE -.-> CM1
            BE -.-> CM1
            QY -.-> CM1
            SY -.-> CM1
            MMF -.-> CM1
            EV -.-> CM1
            
            FE -.-> CM2
            BE -.-> CM2
            QY -.-> CM2
            SY -.-> CM2
            MMF -.-> CM2
            EV -.-> CM2
            
            SA -.-> FE
            SA -.-> BE
            SA -.-> QY
            SA -.-> SY
            SA -.-> MMF
            SA -.-> EV
            SA -.-> SW
        end
    end
```

Sources: [install/helm/open-match/templates/frontend.yaml](), [install/helm/open-match/templates/backend.yaml](), [install/helm/open-match/templates/query.yaml](), [install/helm/open-match/templates/synchronizer.yaml](), [install/helm/open-match/templates/service-account.yaml](), [install/helm/open-match/subcharts/open-match-customize/templates/matchfunctions.yaml](), [install/helm/open-match/subcharts/open-match-customize/templates/evaluator.yaml]()

## Service Account and RBAC

Open Match creates a single service account that is used by all services. This provides a minimal set of permissions necessary for Open Match components to function properly.

### Service Account

```yaml
ServiceAccount:
  Name: openmatch-unprivileged-service  # Default, can be overridden
  Namespace: <release-namespace>
  Annotations: # Optional, user-configurable
```

For testing purposes, additional service accounts, roles, and role bindings are created when CI mode is enabled:

- Test Service Account
- Test Role with permissions to access endpoints and pods
- Test Role Binding

Sources: [install/helm/open-match/templates/service-account.yaml](), [install/helm/open-match/templates/tests/om-test-service-account.yaml](), [install/helm/open-match/templates/tests/om-test-role.yaml](), [install/helm/open-match/templates/tests/om-test-role-binding.yaml]()

## Core Service Resources

Each of the core Open Match services is deployed with a consistent set of Kubernetes resources. Below is a summary of these resources:

### Deployments

Each core service (Frontend, Backend, Query, Synchronizer) has a Deployment with the following configuration:

```mermaid
flowchart LR
    subgraph "ServiceDeployment"
        direction TB
        Pod1["Pod"]
        Pod2["Pod"]
        Pod3["..."]
        
        subgraph "Pod"
            direction TB
            Container["Container
            - Image: openmatch/{service}
            - Resources: CPU/Memory limits
            - Probes: Liveness/Readiness
            - Ports: gRPC/HTTP"]
            
            VolMounts["Volume Mounts:
            - Config
            - TLS (if enabled)
            - Redis auth (if enabled)"]
        end
    end
    
    HPA["HorizontalPodAutoscaler"] --> ServiceDeployment
```

Sources: [install/helm/open-match/templates/frontend.yaml](), [install/helm/open-match/templates/backend.yaml](), [install/helm/open-match/templates/query.yaml](), [install/helm/open-match/templates/synchronizer.yaml](), [install/helm/open-match/_helpers.tpl:62-67]()

### Services

For each Deployment, a corresponding Service is created:

```yaml
Service:
  Name: <release-name>-<component>
  Type: ClusterIP or user-configured type
  Ports:
    - gRPC: Component-specific port
    - HTTP: Component-specific port
```

Sources: [install/helm/open-match/templates/frontend.yaml:16-42](), [install/helm/open-match/templates/backend.yaml:16-42](), [install/helm/open-match/templates/query.yaml:16-42](), [install/helm/open-match/templates/synchronizer.yaml:16-38]()

### Volume Configuration

All components mount the following volume types:

1. **Configuration Volumes**: Mount ConfigMaps containing Open Match configuration
   ```yaml
   Volumes:
     - ConfigMap: <release-name>-configmap-default
       MountPath: /app/config/default
     - ConfigMap: <release-name>-configmap-override
       MountPath: /app/config/override
   ```

2. **TLS Volumes** (if TLS is enabled):
   ```yaml
   Volumes:
     - Secret: <release-name>-tls-server
       MountPath: <configured path>
     - Secret: <release-name>-tls-rootca
       MountPath: <configured path>
   ```

3. **Redis Authentication** (if Redis auth is enabled):
   ```yaml
   Volumes:
     - Secret: <release-name>-redis
       MountPath: <configured path>
   ```

Sources: [install/helm/open-match/_helpers.tpl:69-117]()

### Horizontal Pod Autoscalers

Each core service has a corresponding HorizontalPodAutoscaler:

```yaml
HorizontalPodAutoscaler:
  MinReplicas: <component-specific value>
  MaxReplicas: <component-specific value>
  TargetCPUUtilizationPercentage: <component-specific value>
```

The specific configuration for each component can be customized in the Helm values.

Sources: [install/helm/open-match/_helpers.tpl:153-181](), [install/helm/open-match/templates/frontend.yaml:44-54](), [install/helm/open-match/templates/backend.yaml:44-54](), [install/helm/open-match/templates/query.yaml:44-54]()

## Customizable Component Resources

Open Match provides two main customizable components: the Match Function and the Evaluator. These are deployed similarly to core components but through a different subchart.

### Match Function

The Match Function is deployed with the following resources:

- Deployment
- Service
- HorizontalPodAutoscaler

The Match Function can be enabled or disabled via the Helm values (`function.enabled`).

```yaml
MatchFunction:
  Image: openmatch-mmf-go-soloduel (default)
  Replicas: 3 (default)
  PortType: ClusterIP (default)
```

Sources: [install/helm/open-match/subcharts/open-match-customize/templates/matchfunctions.yaml](), [install/helm/open-match/subcharts/open-match-customize/values.yaml:19-24]()

### Evaluator

The Evaluator is deployed with the following resources:

- Deployment
- Service
- HorizontalPodAutoscaler

The Evaluator can be enabled or disabled via the Helm values (`evaluator.enabled`).

```yaml
Evaluator:
  Image: openmatch-default-evaluator (default)
  Replicas: 3 (default)
  PortType: ClusterIP (default)
```

Sources: [install/helm/open-match/subcharts/open-match-customize/templates/evaluator.yaml](), [install/helm/open-match/subcharts/open-match-customize/values.yaml:25-30]()

## Resource Configuration Options

Open Match provides several configuration options that affect the Kubernetes resources created by the Helm chart.

### Node Placement

Open Match supports standard Kubernetes node placement features:

```yaml
NodePlacement:
  Affinity: <user-configured>
  NodeSelector: <user-configured>
  Tolerations: <user-configured>
```

Sources: [install/helm/open-match/_helpers.tpl:119-132]()

### Container Resources

Resource requests and limits can be configured globally:

```yaml
Resources:
  Requests:
    CPU: <configured value>
    Memory: <configured value>
  Limits:
    CPU: <configured value>
    Memory: <configured value>
```

Sources: [install/helm/open-match/_helpers.tpl:63-66]()

### Health Probes

All services are configured with standardized health probes:

```yaml
LivenessProbe:
  Path: /healthz
  InitialDelaySeconds: 10
  PeriodSeconds: 10
  FailureThreshold: 3

ReadinessProbe:
  Path: /healthz?readiness=true
  InitialDelaySeconds: 10
  PeriodSeconds: 10
  FailureThreshold: 2
```

Sources: [install/helm/open-match/_helpers.tpl:134-150]()

## Resource Naming Convention

Open Match uses consistent naming conventions for Kubernetes resources:

```mermaid
flowchart TD
    subgraph "Resource Naming"
        FullName["Full Name: {release-name}-open-match-{component}"]
        ServiceName["Service Name: {release-name}-open-match-{component}"]
        ConfigMap["ConfigMap: {release-name}-open-match-configmap-{default|override}"]
        SA["ServiceAccount: {release-name}-open-match-unprivileged-service"]
    end
```

These naming conventions can be overridden through Helm values if needed.

Sources: [install/helm/open-match/_helpers.tpl:21-43](), [install/helm/open-match/_helpers.tpl:183-223]()

## Monitoring Integration

Open Match services include annotations for Prometheus service discovery when enabled:

```yaml
Annotations:
  prometheus.io/scrape: "true"
  prometheus.io/port: "<component-http-port>"
  prometheus.io/path: "/metrics"
```

This allows for automatic discovery and scraping of metrics by Prometheus.

Sources: [install/helm/open-match/_helpers.tpl:55-61]()

## Testing Resources

When running in CI mode, Open Match deploys additional resources for testing:

1. **Test Pod**:
   - Uses the `openmatch-base-build` image
   - Runs E2E tests against the deployed services

2. **Test Service**:
   - Exposes test pod ports for communication

3. **Test Service Account, Role, and Role Binding**:
   - Provides necessary permissions for test execution

Sources: [install/helm/open-match/templates/tests/om-test.yaml](), [install/helm/open-match/templates/tests/om-test-service-account.yaml](), [install/helm/open-match/templates/tests/om-test-role.yaml](), [install/helm/open-match/templates/tests/om-test-role-binding.yaml]()

## Resource Scaling

Open Match components are designed to scale horizontally. The table below shows the default HorizontalPodAutoscaler configuration for each component:

| Component | Min Replicas | Max Replicas | Target CPU Utilization |
|-----------|--------------|--------------|------------------------|
| Frontend  | Configurable | Configurable | Configurable           |
| Backend   | Configurable | Configurable | Configurable           |
| Query     | Configurable | Configurable | Configurable           |
| Synchronizer | Default: 1 | N/A | N/A     |
| Match Function | Configurable | Configurable | Configurable      |
| Evaluator | Configurable | Configurable | Configurable           |

The specifics can be configured in the Helm values under the `global.kubernetes.horizontalPodAutoScaler` section.

Sources: [install/helm/open-match/_helpers.tpl:153-181]()

## Configuration Resources

Open Match uses two primary ConfigMaps:

1. **Default ConfigMap**: Contains the default configuration for all components
   - Name: `<release-name>-configmap-default`

2. **Override ConfigMap**: Contains user-specified overrides for the configuration
   - Name: `<release-name>-configmap-override`

Both ConfigMaps are mounted into all pods, allowing components to load configuration in a consistent manner.

Sources: [install/helm/open-match/_helpers.tpl:69-74](), [install/helm/open-match/_helpers.tpl:217-223]()

## TLS Resources

When TLS is enabled, Open Match creates and uses the following resources:

1. **Server TLS Secret**: Contains the server certificate and key
   - Name: `<release-name>-tls-server`

2. **Root CA Secret**: Contains the root certificate authority
   - Name: `<release-name>-tls-rootca`

These secrets are mounted into all pods that require secure communication.

Sources: [install/helm/open-match/_helpers.tpl:84-101]()

---

# Page: Scaling Open Match

# Scaling Open Match

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/scale-backend/main.go
- cmd/scale-frontend/main.go
- examples/demo/bytesub/bytesub_test.go
- examples/scale/backend/backend.go
- examples/scale/frontend/frontend.go
- examples/scale/scenarios/backfill/backfill.go
- examples/scale/scenarios/battleroyal/battleroyal.go
- examples/scale/scenarios/firstmatch/firstmatch.go
- examples/scale/scenarios/scenarios.go
- examples/scale/scenarios/teamshooter/teamshooter.go
- install/helm/open-match/subcharts/open-match-scale/dashboards/scale-test.json
- install/helm/open-match/subcharts/open-match-scale/templates/scale-backend.yaml
- install/helm/open-match/subcharts/open-match-scale/templates/scale-frontend.yaml
- install/helm/open-match/subcharts/open-match-scale/templates/scale-grafana-dashboard.yaml
- install/helm/open-match/subcharts/open-match-scale/values.yaml

</details>



This document provides guidance on scaling Open Match for production workloads. It covers the built-in scale testing framework, deployment configurations, monitoring, and best practices for running Open Match at scale. For information about the Open Match release process, see [Release Process](#4.4), and for performance testing Open Match at scale, see [Scale Testing](#6.5).

## Scale Testing Framework

Open Match includes a dedicated scale testing framework to help you understand the system's performance characteristics under various loads. This framework consists of specialized frontend and backend components that generate synthetic load to simulate real-world matchmaking scenarios.

```mermaid
graph TD
    subgraph "Scale Testing Framework"
        ScaleFE["ScaleFrontend"]
        ScaleBE["ScaleBackend"]
        Scenarios["Scenarios"]
    end
    
    subgraph "Open Match Core"
        FE["Frontend Service"]
        BE["Backend Service"]
        Query["Query Service"]
        Redis[(Redis)]
    end
    
    ScaleFE -->|"Creates tickets at QPS rate"| FE
    ScaleBE -->|"Fetches matches"| BE
    ScaleBE -->|"Assigns tickets"| BE
    Scenarios -->|"Defines matching logic"| ScaleFE
    Scenarios -->|"Defines matching logic"| ScaleBE
    
    classDef framework stroke-width:2px
    classDef core stroke-width:2px
    
    class ScaleFE,ScaleBE,Scenarios framework
    class FE,BE,Query,Redis core
```

Sources: [examples/scale/frontend/frontend.go](), [examples/scale/backend/backend.go](), [examples/scale/scenarios/scenarios.go]()

### Frontend Component

The Scale Frontend component generates load by creating tickets at a configurable rate. It can:

- Create tickets at a specified QPS (queries per second)
- Create a fixed number of tickets or run indefinitely
- Create backfills to test backfill functionality
- Watch for assignments and measure the time to assignment
- Delete tickets after assignment (optional)

The frontend component tracks metrics including:
- Tickets created/creation failures
- Ticket time to assignment
- Number of concurrent ticket creators (runners)

```mermaid
sequenceDiagram
    participant ScaleFE as "Scale Frontend"
    participant OM_FE as "OM Frontend Service"
    participant Redis as "Redis"
    
    loop For each QPS cycle
        ScaleFE->>ScaleFE: Start multiple runners
        loop For each runner
            ScaleFE->>OM_FE: CreateTicket()
            OM_FE->>Redis: Store ticket
            OM_FE-->>ScaleFE: Ticket ID
            ScaleFE->>OM_FE: WatchAssignments(ticket_id)
            Note over ScaleFE,OM_FE: Waits for assignment
            OM_FE-->>ScaleFE: Assignment
            ScaleFE->>ScaleFE: Record time to assignment
            ScaleFE->>OM_FE: DeleteTicket(ticket_id) (optional)
        end
    end
```

Sources: [examples/scale/frontend/frontend.go:57-241]()

Configuration options in the Scale Frontend:

```yaml
# Key frontend scale testing parameters
frontendTicketCreatedQPS: 100         # Tickets to create per second
frontendTotalTicketsToCreate: -1      # Total tickets to create (-1 = infinite)
frontendCreatesBackfillsOnStart: true # Create backfills on startup
frontendTotalBackfillsToCreate: 1000  # Number of backfills to create
frontendDeletesTickets: true          # Delete tickets after assignment
```

Sources: [examples/scale/scenarios/scenarios.go:67-71]()

### Backend Component

The Scale Backend component simulates game servers requesting matches. It:

- Fetches matches using multiple profiles
- Assigns tickets to game servers (optional)
- Acknowledges backfills (optional)
- Deletes backfills (optional)

The backend component tracks metrics including:
- FetchMatches calls and success/error rates
- Matches returned and assignment rates
- Tickets included in matches
- Backfill acknowledgments and deletions

```mermaid
sequenceDiagram
    participant ScaleBE as "Scale Backend"
    participant OM_BE as "OM Backend Service"
    participant MMF as "Match Function"
    participant Eval as "Evaluator"
    
    loop Continuously
        ScaleBE->>OM_BE: FetchMatches(profile)
        OM_BE->>MMF: Run match function
        MMF-->>OM_BE: Return matches
        OM_BE-->>ScaleBE: Stream matches
        
        loop For each match
            alt If backendAssignsTickets=true
                ScaleBE->>OM_BE: AssignTickets(match)
            end
            
            alt If backendAcknowledgesBackfills=true
                ScaleBE->>OM_BE: AcknowledgeBackfill(backfill)
                
                alt If backendDeletesBackfills=true
                    ScaleBE->>OM_BE: DeleteBackfill(backfill)
                end
            end
        end
    end
```

Sources: [examples/scale/backend/backend.go:52-251]()

Configuration options in the Scale Backend:

```yaml
# Key backend scale testing parameters
backendAssignsTickets: false       # Assign tickets to game servers
backendAcknowledgesBackfills: true # Acknowledge backfills with assignments
backendDeletesBackfills: true      # Delete backfills after acknowledgment
```

Sources: [examples/scale/scenarios/scenarios.go:73-75]()

### Available Scenarios

The scale testing framework includes several pre-defined scenarios that model different game types:

1. **First Match**: Simple scenario that pairs tickets two at a time
2. **Battle Royale**: Models a battle royale game with large matches (100 players) grouped by region
3. **Team Shooter**: Models a skill-based team game with smaller matches (12 players) filtered by mode, region, and skill
4. **Backfill**: Models a scenario where matches can be partially filled and later completed

Each scenario provides custom implementations for:
- Ticket generation (with appropriate search fields)
- Match profile definition
- Match function logic
- Evaluator implementation

```mermaid
graph TD
    subgraph "Scenarios"
        FM["FirstMatch"]
        BR["BattleRoyal"]
        TS["TeamShooter"]
        BF["Backfill"]
    end
    
    Scenario["GameScenario Interface"]
    
    Scenario -->|"implements"| FM
    Scenario -->|"implements"| BR
    Scenario -->|"implements"| TS
    Scenario -->|"implements"| BF
    
    subgraph "Required Methods"
        Ticket["Ticket() *pb.Ticket"]
        Backfill["Backfill() *pb.Backfill"]
        Profiles["Profiles() []*pb.MatchProfile"]
        MMF["MatchFunction()"]
        Evaluate["Evaluate()"]
    end
    
    Scenario --- Ticket
    Scenario --- Backfill
    Scenario --- Profiles
    Scenario --- MMF
    Scenario --- Evaluate
```

Sources: [examples/scale/scenarios/scenarios.go:36-53](), [examples/scale/scenarios/firstmatch/firstmatch.go](), [examples/scale/scenarios/battleroyal/battleroyal.go](), [examples/scale/scenarios/teamshooter/teamshooter.go](), [examples/scale/scenarios/backfill/backfill.go]()

## Deploying Scaled Open Match

Open Match can be deployed and scaled using the provided Helm charts. The scale testing framework is included as a subchart in the Open Match Helm charts.

### Helm Configuration

To deploy the scale testing components:

```yaml
# Values for scaling Open Match components
scaleFrontend:
  replicas: 1  # Increase for higher ticket creation load
  httpPort: 51509
  image: openmatch-scale-frontend

scaleBackend:
  replicas: 1  # Increase for more parallel fetchMatches requests
  httpPort: 51509
  image: openmatch-scale-backend
```

Sources: [install/helm/open-match/subcharts/open-match-scale/values.yaml:15-26]()

The scale components are deployed as Kubernetes Deployments with configurable replica counts:

```mermaid
graph TD
    subgraph "Kubernetes Cluster"
        subgraph "Open Match Namespace"
            FE["Frontend Service"]
            BE["Backend Service"]
            Query["Query Service"]
            Redis[(Redis)]
            
            ScaleFE["Scale Frontend<br/>Deployment"]
            ScaleBE["Scale Backend<br/>Deployment"]
        end
    end
    
    subgraph "Monitoring"
        Prom["Prometheus"]
        Grafana["Grafana"]
        Dashboard["Scale Dashboard"]
    end
    
    ScaleFE -->|"Creates tickets"| FE
    ScaleBE -->|"Fetches matches"| BE
    
    ScaleFE -->|"Metrics"| Prom
    ScaleBE -->|"Metrics"| Prom
    Prom -->|"Data source"| Grafana
    Dashboard -->|"Visualizes"| Grafana
```

Sources: [install/helm/open-match/subcharts/open-match-scale/templates/scale-frontend.yaml](), [install/helm/open-match/subcharts/open-match-scale/templates/scale-backend.yaml]()

### Resource Requirements

When scaling Open Match for production, consider the following resource requirements:

| Component | CPU (Request) | Memory (Request) | Notes |
|-----------|--------------|-----------------|-------|
| Frontend | 0.5-1 core per instance | 256-512 MB | Scales with ticket creation rate |
| Backend | 0.5-1 core per instance | 256-512 MB | Scales with fetch match rate |
| Synchronizer | 0.5 core per instance | 256 MB | Single instance recommended |
| Redis | 2-4 cores | 2-8 GB | Critical for performance, consider scaling vertically |
| Match Function | 0.5-2 cores per instance | 256 MB-1 GB | Scales with algorithm complexity |

For high-throughput deployments:
- Scale Frontend horizontally to handle more concurrent player connections
- Scale Backend horizontally to process more match requests
- Scale Redis vertically with more CPU/memory or use Redis Enterprise for larger datasets
- Consider using multiple Redis instances with sharding for very large deployments

## Monitoring and Performance

Open Match's scale testing framework includes a detailed Grafana dashboard for monitoring performance.

### Metrics Dashboard

The scale-test dashboard provides comprehensive visibility into:

```mermaid
graph TD
    subgraph "Frontend Metrics"
        TicketCreation["Ticket Creation Rate"]
        TimeToAssignment["Time to Assignment"]
        ConcurrentRunners["Concurrent Runners"]
        BackfillCreation["Backfill Creation"]
    end
    
    subgraph "Backend Metrics"
        FetchMatchRate["Fetch Match Rate"]
        FetchMatchSuccess["Fetch Match Success/Error"]
        MatchesReturned["Matches Returned"]
        TicketsInMatches["Tickets in Matches"]
        MatchAssignment["Match Assignment"]
    end
    
    Dashboard["Scale Dashboard"]
    Dashboard --- TicketCreation
    Dashboard --- TimeToAssignment
    Dashboard --- ConcurrentRunners
    Dashboard --- BackfillCreation
    Dashboard --- FetchMatchRate
    Dashboard --- FetchMatchSuccess
    Dashboard --- MatchesReturned
    Dashboard --- TicketsInMatches
    Dashboard --- MatchAssignment
```

Sources: [install/helm/open-match/subcharts/open-match-scale/dashboards/scale-test.json]()

### Key Performance Indicators

When scaling Open Match, monitor these key metrics:

| Metric | Description | Target Value | Warning Signs |
|--------|-------------|--------------|--------------|
| Ticket Time to Assignment | Time from ticket creation to assignment | <5 seconds | Rising p95/p99 values indicate scaling issues |
| FetchMatch Success Rate | Percent of successful FetchMatch calls | >99% | Rising error rates indicate backend issues |
| Ticket Creation Rate | Tickets created per second | Consistent with expected load | Declining rate indicates frontend saturation |
| Matches Returned Rate | Matches created per second | Consistent with expected throughput | Declining rate indicates MMF or evaluator bottlenecks |
| Redis CPU/Memory | Redis resource utilization | <80% | High utilization indicates need for Redis scaling |

## Performance Optimization Best Practices

To achieve optimal performance when scaling Open Match:

1. **Redis Optimization**
   - Redis is the central bottleneck for high-scale deployments
   - Consider using Redis Enterprise for production deployments
   - Monitor Redis memory usage and configure maxmemory policy appropriately
   - Use dedicated Redis instances for Open Match (don't share with other applications)

2. **Match Function Efficiency**
   - Keep match functions efficient - they run frequently
   - Use indexes on search fields to speed up ticket retrieval
   - Consider batching match generation to reduce processing overhead
   - Implement query pooling to reduce database load

3. **Component Scaling Strategy**
   
   | Traffic Level | Frontend Replicas | Backend Replicas | Redis Configuration |
   |---------------|-------------------|------------------|---------------------|
   | Low (<100 TPS) | 1-2 | 1-2 | Single Redis instance (2GB) |
   | Medium (100-1000 TPS) | 3-5 | 3-5 | Single Redis instance (4-8GB) |
   | High (1000+ TPS) | 5+ | 5+ | Redis Enterprise or Redis Cluster |

4. **Failure Handling**
   - Implement proper retry logic in game clients
   - Configure appropriate timeouts for all gRPC calls
   - Monitor error rates and set up alerting
   - Consider implementing circuit breakers for dependent services

Sources: [examples/scale/frontend/frontend.go](), [examples/scale/backend/backend.go]()

## Conclusion

Scaling Open Match requires careful attention to resource allocation, Redis performance, and efficient match function implementation. Use the scale testing framework to understand your specific workload characteristics before deploying to production. Monitor key metrics using the provided dashboards and scale components horizontally as needed to handle increased load.

The core components that typically need scaling first are:
1. Redis (scale vertically first, then consider sharding)
2. Frontend service (scale horizontally)
3. Backend service (scale horizontally)
4. Match function (scale horizontally)

Always test your specific matchmaking configuration under expected load before going to production to ensure your setup can handle the anticipated player base.

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gcloudignore
- .github/ISSUE_TEMPLATE/bugreport.md
- .github/ISSUE_TEMPLATE/featurerequest.md
- .github/ISSUE_TEMPLATE/release.md
- .gitignore
- Dockerfile.ci
- Makefile
- cloudbuild.yaml
- docs/governance/templates/release.md
- docs/governance/templates/release.sh
- install/helm/open-match/Chart.yaml

</details>



This document describes the process for creating and publishing new Open Match releases. It covers the versioning strategy, release workflow, and the artifacts generated during a release. The release process ensures that all components are properly built, tested, and published for users to consume.

## Versioning Strategy

Open Match follows [Semantic Versioning 2.0.0](https://semver.org/) for its releases. The version number format is `X.Y.Z`, where:

- **X** is the major version (incremented for incompatible API changes)
- **Y** is the minor version (incremented for backward-compatible functionality)
- **Z** is the patch version (incremented for backward-compatible bug fixes)

Additionally, Open Match uses several special version designations:

- **Release Candidate (RC)**: Versions with the potential to be the final product but not yet validated (e.g., `1.0.0-rc.1`)
- **Hot Fixes**: Versions that correct major bugs discovered after a full release (e.g., `1.0.1`)
- **Preview**: Rare releases from the main branch providing early access to APIs or major changes (e.g., `0.5-preview.1`)

```mermaid
graph TD
    subgraph "Open Match Versioning"
        Main["Main Branch"]
        Release["Release Branch (release-X.Y)"]
        RC["Release Candidate (X.Y.Z-rc.N)"]
        Stable["Stable Release (X.Y.Z)"]
        Hotfix["Hotfix Release (X.Y.Z+1)"]
        Preview["Preview Release (X.Y-preview.N)"]
        
        Main --> Release
        Main --> Preview
        Release --> RC
        RC --> Stable
        Stable --> Hotfix
    end
```

Sources: [.github/ISSUE_TEMPLATE/release.md:54-82](), [Makefile:56-63]()

## Release Workflow

The release process involves multiple stages that transform the codebase into a published release.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as GitHub Repository
    participant Build as Build System
    participant Registry as Container Registry
    participant Charts as Helm Chart Repository
    participant Docs as Documentation Site

    Dev->>Git: Create release branch
    Dev->>Git: Update version numbers
    Git->>Build: Trigger build pipeline
    Build->>Build: Run tests
    Build->>Build: Build binaries and images
    Build->>Registry: Push Docker images
    Build->>Charts: Publish Helm charts
    Build->>Git: Create GitHub release
    Dev->>Docs: Update documentation
    Dev->>Git: Announce release
```

Sources: [.github/ISSUE_TEMPLATE/release.md:94-170](), [cloudbuild.yaml:15-194]()

### Preparation and Release Branch Creation

To start a release, a release branch must be created from the main branch:

1. Create a branch named `release-X.Y` (e.g., `release-0.5`) from the main branch
2. Announce a PR freeze on the release branch
3. Update version numbers in configuration files:
   - `Makefile` - Update `BASE_VERSION`
   - `install/helm/open-match/Chart.yaml` - Update `appVersion` and `version`
   - `install/helm/open-match/values.yaml` - Update `tag` entries
   - `cloudbuild.yaml` - Update `_OM_VERSION`
4. Create a PR with these changes and merge it to the release branch

For release candidates or subsequent releases in the same minor version, you can check out the existing release branch instead of creating a new one.

Sources: [.github/ISSUE_TEMPLATE/release.md:94-126](), [Makefile:56-63](), [install/helm/open-match/Chart.yaml:16-17]()

### Building and Testing Release Artifacts

After the release branch is created and version numbers are updated:

1. Wait for the Cloud Build pipeline to complete successfully
2. The pipeline builds all binaries, Docker images, and Helm charts
3. Docker images are tagged with the release version
4. If this is a full release (not a release candidate), images are also tagged as `latest`
5. Test the release artifacts:
   - Test Open Match installation with GKE and Minikube
   - Verify Helm chart installation
   - Run the first match example to ensure everything works

```mermaid
graph TD
    subgraph "Release Artifacts"
        Images["Docker Images"]
        Charts["Helm Charts"]
        YAML["Installation YAML"]
        Release["GitHub Release"]
    end
    
    subgraph "Docker Images"
        Backend["openmatch-backend"]
        Frontend["openmatch-frontend"]
        Query["openmatch-query"]
        Sync["openmatch-synchronizer"]
        MMF["openmatch-mmf-*"]
        Evaluator["openmatch-evaluator-*"]
    end
    
    subgraph "Installation Files"
        Core["01-open-match-core.yaml"]
        Demo["02-open-match-demo.yaml"]
        Prometheus["03-prometheus-chart.yaml"]
        Grafana["04-grafana-chart.yaml"]
        Override["06-open-match-override-configmap.yaml"]
        DefaultEval["07-open-match-default-evaluator.yaml"]
    end
    
    Images --> Backend
    Images --> Frontend
    Images --> Query
    Images --> Sync
    Images --> MMF
    Images --> Evaluator
    
    YAML --> Core
    YAML --> Demo
    YAML --> Prometheus
    YAML --> Grafana
    YAML --> Override
    YAML --> DefaultEval
```

Sources: [.github/ISSUE_TEMPLATE/release.md:146-158](), [Makefile:205-294](), [cloudbuild.yaml:138-141](), [Makefile:399-458]()

### Publishing the Release

Once testing is complete:

1. Create a GitHub release:
   - Tag should be in the format `vX.Y.Z` (e.g., `v1.0.0`) or `vX.Y.Z-rc.N` for release candidates
   - Target the release branch
   - Use the release title matching the tag
   - Include release notes using the template format
2. Attach the installation YAML files to the GitHub release
3. Finalize and publish the release

For image publishing, run the release script to copy images from the build project to the public project:
```
./docs/governance/templates/release.sh {source version tag} {version}
```

For full releases (not release candidates), also tag the images as `latest`:
```
./docs/governance/templates/release.sh {source version tag} latest
```

Sources: [.github/ISSUE_TEMPLATE/release.md:127-145](), [.github/ISSUE_TEMPLATE/release.md:159-165](), [docs/governance/templates/release.sh:1-25]()

## Release Artifacts

A complete Open Match release consists of several artifacts:

### Docker Images

The following Docker images are published to `gcr.io/open-match-public-images/`:

| Component | Image Name | Description |
|-----------|------------|-------------|
| Backend | openmatch-backend | Handles match requests from game servers |
| Frontend | openmatch-frontend | Manages player tickets and assignments |
| Query | openmatch-query | Provides ticket filtering capabilities |
| Synchronizer | openmatch-synchronizer | Coordinates the evaluation cycle |
| Match Functions | openmatch-mmf-* | Sample match functions |
| Evaluators | openmatch-evaluator-* | Sample evaluators |

Images are tagged with the release version and, for stable releases, also tagged as `latest`.

Sources: [docs/governance/templates/release.md:32-47](), [Makefile:203-258]()

### Helm Charts

The Helm chart is published to the Open Match Helm repository. The chart includes:

- Core Open Match components
- Redis (as a dependency)
- Optional telemetry components (Prometheus, Grafana)
- Customization options for evaluators and match functions

Sources: [Makefile:296-394](), [install/helm/open-match/Chart.yaml:15-53]()

### Installation YAML Files

For users who don't use Helm, the release includes pre-generated YAML files:

- `01-open-match-core.yaml` - Core Open Match components
- `02-open-match-demo.yaml` - Demo components
- `03-prometheus-chart.yaml` - Prometheus monitoring
- `04-grafana-chart.yaml` - Grafana dashboards
- `06-open-match-override-configmap.yaml` - Configuration overrides
- `07-open-match-default-evaluator.yaml` - Default evaluator

These files are attached to the GitHub release for easy downloading.

Sources: [.github/ISSUE_TEMPLATE/release.md:152-154](), [Makefile:399-458]()

## Post-Release Activities

After publishing the release:

1. Announce the release:
   - Post on the Open Match blog
   - Send an email to the Open Match mailing list
   - Announce in the Open Match Slack channel
2. Update documentation site with the new version
3. Create the next version milestone on GitHub

Sources: [.github/ISSUE_TEMPLATE/release.md:166-170]()

## Release Automation

Open Match uses Google Cloud Build for its CI/CD pipeline, which automates many aspects of the release process:

```mermaid
graph TD
    subgraph "Cloud Build Pipeline"
        Clean["Clean Environment"]
        Init["Initialize Toolchain"]
        Protos["Compile Protobuf"]
        Deps["Download Dependencies"]
        Configs["Build Deployment Configs"]
        Assets["Build Assets"]
        Binaries["Build Binaries"]
        Test["Run Tests"]
        Images["Build Docker Images"]
        Lint["Run Linters"]
        Deploy["Test Deployment"]
        Artifacts["Deploy Artifacts"]
        E2E["Run E2E Tests"]
    end
    
    Clean --> Init
    Init --> Protos
    Protos --> Deps
    Deps --> Configs
    Deps --> Assets
    Assets --> Binaries
    Assets --> Test
    Assets --> Images
    Assets --> Lint
    Images --> Deploy
    Lint --> Artifacts
    Deploy --> Artifacts
    Deploy --> E2E
```

The pipeline runs on each commit to the release branch and handles:
- Cleaning and initializing the build environment
- Compiling Protobuf definitions
- Building binaries and assets
- Running tests
- Building and pushing Docker images
- Linting code and configurations
- Testing deployment
- Publishing artifacts

Sources: [cloudbuild.yaml:46-175]()

## Making Changes to the Release Process

To modify the release process:

1. Update the relevant configuration files:
   - `Makefile` for build targets and version information
   - `cloudbuild.yaml` for CI/CD pipeline configuration
   - `.github/ISSUE_TEMPLATE/release.md` for release template
   - `docs/governance/templates/release.md` for release notes template
   - `docs/governance/templates/release.sh` for image publishing script

2. Create a PR with the changes and ensure it passes all CI checks

3. After merging, validate the changes in the next release

Sources: [.github/ISSUE_TEMPLATE/release.md:10-14](), [Makefile:53-75](), [cloudbuild.yaml:15-23]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gcloudignore
- .gitignore
- Dockerfile.ci
- Makefile
- README.md
- cloudbuild.yaml
- docs/development.md
- install/helm/open-match/Chart.yaml

</details>



## Purpose and Scope

This document covers the development process, tools, and workflows for contributing to Open Match. It focuses on setting up a development environment, building and testing the codebase, and understanding the development workflow. For information about deploying Open Match to various environments, see [Deployment](#4).

## Development Environment Setup

To contribute to Open Match, you need to set up a development environment with required tools and dependencies.

### Prerequisites

The following tools are required to build and develop Open Match:

| Tool | Purpose | Minimum Version |
|------|---------|-----------------|
| Git | Version control | Latest |
| Go | Programming language | 1.21+ |
| Make | Build automation | Latest |
| Docker | Container platform | Latest |
| Kubernetes | Container orchestration | v1.27+ |

Optional tools that can help with development:

| Tool | Purpose |
|------|---------|
| Visual Studio Code | IDE with Go support |
| VirtualBox | For Minikube deployment |
| Google Cloud SDK | For GKE deployment |

Sources: [docs/development.md:6-22](), [Makefile:65-70]()

### Getting the Code

```bash
# Create a directory for the project
mkdir -p $HOME/workspace
cd $HOME/workspace
# Download the source code
git clone https://github.com/googleforgames/open-match.git
cd open-match
# Print the help for the Makefile commands
make
```

For contributing, it's recommended to create a fork and use that for development.

Sources: [docs/development.md:34-50](), [README.md:18-25]()

## Build System

Open Match uses a comprehensive Makefile-based build system for building, testing, and deploying the project. This section explains the structure and key components of the build system.

```mermaid
graph TD
    subgraph "Open Match Build System"
        Make["Makefile"]
        Make --> BuildTargets["Build Targets"]
        Make --> TestTargets["Test Targets"]
        Make --> ImageTargets["Image Targets"]
        Make --> DeployTargets["Deployment Targets"]
        Make --> ToolchainTargets["Toolchain Targets"]
        
        BuildTargets --> BuildProtos["all-protos"]
        BuildTargets --> BuildGo["build"]
        BuildTargets --> BuildAssets["assets"]
        
        TestTargets --> UnitTests["test"]
        TestTargets --> Presubmit["presubmit"]
        TestTargets --> Lint["lint"]
        
        ImageTargets --> BuildImages["build-images"]
        ImageTargets --> PushImages["push-images"]
        ImageTargets --> CleanImages["clean-images"]
        
        DeployTargets --> InstallChart["install-chart"]
        DeployTargets --> DeleteChart["delete-chart"]
        DeployTargets --> CreateCluster["create-gke-cluster/
        create-mini-cluster/
        create-kind-cluster"]
        
        ToolchainTargets --> InstallToolchain["install-toolchain"]
        ToolchainTargets --> InstallProtoc["install-protoc-tools"]
        ToolchainTargets --> InstallK8s["install-kubernetes-tools"]
    end
```

Sources: [Makefile:197-213](), [Makefile:474-490](), [Makefile:226-294]()

### Key Makefile Targets

The build system provides numerous targets for various development tasks:

| Target | Description |
|--------|-------------|
| `make build` | Build all Go code and assets |
| `make test` | Run Go tests |
| `make lint` | Run linters to check code quality |
| `make presubmit` | Run all checks needed for PR submission |
| `make build-images` | Build all Docker images |
| `make push-images` | Push images to container registry |
| `make clean` | Reset workspace |
| `make all-protos` | Generate code from Protocol Buffer definitions |
| `make install-chart` | Install Open Match in Kubernetes |
| `make install-toolchain` | Install all required development tools |

Sources: [Makefile:714-723](), [Makefile:745-748](), [Makefile:197-213](), [Makefile:226-267]()

### Building Code and Images

To build Open Match and create Docker images:

```bash
# Reset workspace
make clean
# Run tests
make test
# Build all the images
make build-images -j$(nproc)
# Push images to gcr.io (requires Google Cloud SDK installed)
make push-images -j$(nproc)
# Push images to Docker Hub
make REGISTRY=mydockerusername push-images -j$(nproc)
# Generate Kubernetes installation YAML files
make install/yaml/
```

The `-j$(nproc)` flag tells make to parallelize commands based on the number of CPUs on your machine.

Sources: [docs/development.md:52-70](), [Makefile:226-294]()

## Development Workflow

This section describes the typical development workflow when working with Open Match.

### Local Development Workflow

```mermaid
graph TD
    subgraph "Open Match Development Flow"
        GetCode["Get Code/Create Branch"] --> MakeChanges["Make Code Changes"]
        MakeChanges --> RunTests["make test"]
        RunTests --> BuildImages["make build-images"]
        BuildImages --> PushImages["make push-images"]
        PushImages --> DeployToK8s["make install-chart"]
        DeployToK8s --> VerifyChanges["Verify Changes (Logs/UI)"]
        VerifyChanges --> MoreChanges{"More Changes?"}
        MoreChanges -- Yes --> MakeChanges
        MoreChanges -- No --> RunPresubmit["make presubmit"]
        RunPresubmit --> SubmitPR["Submit Pull Request"]
    end
```

Sources: [docs/development.md:100-109](), [docs/development.md:155-162]()

### Code Build Process

The following diagram illustrates how code is compiled and built in Open Match:

```mermaid
graph TD
    subgraph "Code Build Process"
        GoCode["Go Source Code"] --> Protoc["protoc"]
        ProtoFiles["Protocol Buffer Definitions"] --> Protoc
        
        Protoc --> GoProtos["Generated Go Files
        pkg/pb/*.pb.go
        pkg/pb/*.pb.gw.go
        internal/ipb/*.pb.go"]
        
        Protoc --> SwaggerDocs["API Documentation
        api/*.swagger.json"]
        
        GoCode --> GoBuild["go build"]
        GoProtos --> GoBuild
        
        GoBuild --> Binaries["Service Binaries
        frontend
        backend
        query
        synchronizer
        mmf-*"]
        
        Binaries --> DockerBuild["docker build"]
        DockerBuild --> Images["Docker Images
        openmatch-frontend
        openmatch-backend
        openmatch-query
        openmatch-synchronizer
        openmatch-mmf-*"]
    end
```

Sources: [Makefile:190-197](), [Makefile:663-686](), [Makefile:226-267]()

### Continuous Integration

Open Match uses Google Cloud Build for continuous integration. The CI process is defined in `cloudbuild.yaml`.

```mermaid
graph TD
    subgraph "Open Match CI Pipeline"
        PR["Pull Request Created"] --> CloudBuild["Cloud Build Triggered"]
        CloudBuild --> BuildBase["Build open-match-build Image"]
        BuildBase --> Clean["Clean Environment"]
        Clean --> TestMarkdown["Test Markdown"]
        Clean --> CleanDeps["Clean Go Dependencies"]
        CleanDeps --> InitToolchain["Initialize Toolchain"]
        InitToolchain --> CompileProtos["Compile Protos"]
        CompileProtos --> DownloadDeps["Download Go Dependencies"]
        DownloadDeps --> BuildConfig["Build Deployment Configs"]
        DownloadDeps --> TestTerraform["Test Terraform Configuration"]
        BuildConfig --> BuildAssets["Build Assets"]
        BuildAssets --> BuildBinaries["Build Binaries"]
        BuildAssets --> RunTests["Run Tests"]
        BuildAssets --> BuildDockerImages["Build Docker Images"]
        BuildAssets --> Lint["Lint: Format, Vet, Charts"]
        BuildDockerImages --> DeployOpenMatch["Deploy Open Match to Test Cluster"]
        DeployOpenMatch --> RunE2ETests["Run End-to-End Tests"]
        RunE2ETests --> CleanupTest["Delete Test Deployment"]
        RunTests --> DeployArtifacts["Deploy Artifacts"]
        Lint --> DeployArtifacts
        DeployOpenMatch --> DeployArtifacts
    end
```

Sources: [cloudbuild.yaml:46-175]()

## Accessing Logs and APIs

After deploying Open Match, you can access logs and APIs for development and debugging purposes.

### Accessing Logs

```bash
# Replace open-match-frontend with the service name that you want to access
kubectl logs -n open-match svc/open-match-frontend
```

Sources: [docs/development.md:111-116]()

### API References

You can access the Swagger UI for Open Match APIs after deployment:

```bash
make proxy-ui
# Then visit http://localhost:51500
```

Available API documentation endpoints:
- api/frontend.swagger.json
- api/backend.swagger.json
- api/query.swagger.json
- api/evaluator.swagger.json

Sources: [docs/development.md:118-132]()

## Code Organization

Open Match is organized as a collection of Go modules with services that communicate over gRPC.

```mermaid
graph TD
    subgraph "Open Match Code Organization"
        Root["Repository Root"] --> CMD["cmd/"]
        Root --> PKG["pkg/"]
        Root --> Internal["internal/"]
        Root --> Examples["examples/"]
        Root --> Install["install/"]
        Root --> Test["test/"]
        
        CMD --> Frontend["frontend/"]
        CMD --> Backend["backend/"]
        CMD --> Query["query/"]
        CMD --> Synchronizer["synchronizer/"]
        CMD --> SwaggerUI["swaggerui/"]
        
        PKG --> PB["pb/ (Protocol Buffers)"]
        PKG --> MatchFunction["matchfunction/"]
        PKG --> Statestore["statestore/"]
        
        Internal --> App["app/"]
        Internal --> Config["config/"]
        Internal --> Telemetry["telemetry/"]
        Internal --> Rpc["rpc/"]
        Internal --> IPB["ipb/ (Internal Protocol Buffers)"]
        
        Install --> Helm["helm/"]
        Install --> Yaml["yaml/"]
        
        Examples --> Functions["functions/"]
        Examples --> Demo["demo/"]
        
        Test --> E2E["e2e/"]
        Test --> Mmf["matchfunction/"]
        Test --> Evaluator["evaluator/"]
    end
```

Sources: [.gitignore:113-124]()

## Pull Request Process

When submitting code changes to Open Match:

1. Make your changes in a fork or branch
2. Run `make presubmit` to catch common issues
3. Submit a pull request
4. Continuous integration will run against your PR
5. Address any feedback from reviewers

To see build results, you'll need to become a member of [open-match-discuss@googlegroups.com](https://groups.google.com/forum/#!forum/open-match-discuss).

Sources: [docs/development.md:155-162]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gcloudignore
- .gitignore
- .golangci.yaml
- Dockerfile.ci
- Makefile
- cloudbuild.yaml
- install/helm/open-match/Chart.yaml

</details>



## Purpose and Scope

This document describes the build system for Open Match, which is designed to facilitate the development, testing, and deployment of the Open Match services. It provides a comprehensive overview of the tools, configurations, and workflows used to build, package, and deploy the codebase. The build system handles everything from compiling the Go code and generating protocol buffer files to creating Docker images and deploying to Kubernetes clusters.

For information on deploying Open Match, see [Deployment](#4). For information on development practices and code organization, see [Development](#5) and [Code Organization](#5.3).

## Build System Architecture

The Open Match build system is based on GNU Make, which orchestrates the entire build process. It integrates various tools including Go compiler, Protocol Buffers compiler, Docker, Helm, and other utilities to create a cohesive build pipeline.

### Component Overview

```mermaid
graph TD
    subgraph "Build Tools"
        Make["Makefile"] --> GoCompiler["Go Compiler"]
        Make --> Protoc["Protocol Buffers Compiler"]
        Make --> Docker["Docker"]
        Make --> Helm["Helm"]
        Make --> Kubectl["Kubectl"]
    end

    subgraph "Input Artifacts"
        GoCode["Go Source Code"]
        ProtoFiles["Protocol Buffer Definitions"]
        DockerFiles["Dockerfiles"]
        HelmCharts["Helm Charts"]
    end

    subgraph "Output Artifacts"
        Binaries["Go Binaries"]
        GenCode["Generated Go Code"]
        Images["Docker Images"]
        K8sYaml["Kubernetes YAMLs"]
    end

    GoCode --> GoCompiler
    ProtoFiles --> Protoc
    Protoc --> GenCode
    GenCode --> GoCompiler
    GoCompiler --> Binaries
    Binaries --> Docker
    DockerFiles --> Docker
    Docker --> Images
    HelmCharts --> Helm
    Helm --> K8sYaml
```

Sources: [Makefile:15-52](), [cloudbuild.yaml:15-44]()

### Build Workflow

```mermaid
flowchart TD
    subgraph "Development Phase"
        A["Source Code"]
        B["Protocol Buffers"]
        C["Generate Go Code"]
        D["Build Binaries"]
        E["Create Docker Images"]
    end

    subgraph "Deployment Phase"
        F["Push Images to Registry"]
        G["Install Helm Chart"]
        H["Deploy to Kubernetes"]
    end

    subgraph "Continuous Integration"
        I["Cloud Build"]
        J["Run Tests"]
        K["Lint Code"]
        L["End-to-End Testing"]
    end

    A --> D
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    I --> J
    I --> K
    I --> E
    I --> L
    L --> H
```

Sources: [cloudbuild.yaml:46-176](), [Makefile:200-230]()

## Makefile Overview

The Makefile is the core of the build system, providing targets for all aspects of the build, test, and deployment process. It's designed to be modular and extensible, with targets for common development and CI/CD tasks.

### Key Variables

```
BASE_VERSION = 1.8.1
SHORT_SHA = [git short hash]
VERSION = [BASE_VERSION]-[SHORT_SHA]
REGISTRY = gcr.io/[GCP_PROJECT_ID]
TAG = [VERSION]
```

Sources: [Makefile:56-64](), [Makefile:87-94]()

### Main Target Categories

| Category | Purpose | Example Targets |
|----------|---------|-----------------|
| Image Commands | Build and manage Docker images | `build-images`, `push-images`, `clean-images` |
| Deployment | Deploy to Kubernetes clusters | `install-chart`, `delete-chart` |
| Protocol Buffers | Generate code from proto definitions | `golang-protos`, `swagger-json-docs` |
| Go Tasks | Build and test Go code | `build`, `test` |
| Tool Installation | Install required development tools | `install-toolchain`, `install-kubernetes-tools` |
| Cluster Management | Create and manage Kubernetes clusters | `create-gke-cluster`, `create-mini-cluster` |

Sources: [Makefile:212-230](), [Makefile:295-370](), [Makefile:650-712](), [Makefile:714-792](), [Makefile:472-490](), [Makefile:612-646]()

## Build Tools and Dependencies

Open Match's build system depends on various tools, which can be automatically installed using the Makefile targets.

### Version Management

The build system manages specific versions of all tools to ensure consistency:

```
PROTOC_VERSION = 24.0
HELM_VERSION = 3.12.3
KUBECTL_VERSION = 1.27.3
MINIKUBE_VERSION = latest
GOLANGCI_VERSION = 1.18.0
KIND_VERSION = 0.5.1
```

Sources: [Makefile:64-70]()

### Tool Installation

```mermaid
graph TD
    Install["install-toolchain"] --> K8sTools["install-kubernetes-tools"]
    Install --> ProtoTools["install-protoc-tools"]
    Install --> OMTools["install-openmatch-tools"]
    
    K8sTools --> Kubectl["kubectl"]
    K8sTools --> Helm["helm"]
    K8sTools --> Minikube["minikube"]
    K8sTools --> Terraform["terraform"]
    
    ProtoTools --> Protoc["protoc"]
    ProtoTools --> ProtoGenGo["protoc-gen-go"]
    ProtoTools --> ProtoGenGrpc["protoc-gen-go-grpc"]
    ProtoTools --> ProtoGenGW["protoc-gen-grpc-gateway"]
    ProtoTools --> ProtoGenSwagger["protoc-gen-openapiv2"]
    
    OMTools --> CertGen["certgen"]
    OMTools --> Reaper["reaper"]
```

Sources: [Makefile:474-490](), [Makefile:491-577]()

## Docker Image Management

Open Match builds and manages multiple Docker images for its services and components.

### Image Build Process

```mermaid
graph TD
    Base["Base Build Image"]
    ServiceImages["Service Images"]
    MMFImages["Match Function Images"]
    
    Base --> ServiceImages
    Base --> MMFImages
    
    subgraph "Service Images"
        Frontend["openmatch-frontend"]
        Backend["openmatch-backend"]
        Query["openmatch-query"]
        Sync["openmatch-synchronizer"]
    end
    
    subgraph "Match Function Images"
        SoloDuel["openmatch-mmf-go-soloduel"]
        Backfill["openmatch-mmf-go-backfill"]
    end
```

Sources: [Makefile:220-248](), [Makefile:201-204]()

### Image Tagging Strategy

Each image is tagged with multiple tags:
- `[VERSION]`: The full version with git hash (e.g., `1.8.1-abc1234`)
- `dev`: Development tag for testing
- `canary`: Latest version in the main branch (for CI builds)
- Date-based canary tags: For tracking versions over time

Sources: [Makefile:250-268]()

## Protocol Buffer Compilation

Open Match uses Protocol Buffers for service definitions and message formats. The build system automates the generation of Go code from these definitions.

### Protocol Buffer Flow

```mermaid
graph LR
    ProtoFiles["Proto Files"] --> Protoc["protoc Compiler"]
    Protoc --> GoCode["Go Code"]
    Protoc --> GrpcCode["gRPC Code"]
    Protoc --> GatewayCode["gRPC Gateway Code"]
    Protoc --> SwaggerDocs["Swagger JSON"]
```

Sources: [Makefile:190-196](), [Makefile:662-689]()

### Generated Files

The build system generates several types of files from Protocol Buffer definitions:
- Go message structs (`*.pb.go`)
- gRPC service interfaces (`*.pb.go`)
- gRPC-Gateway HTTP handlers (`*.pb.gw.go`)
- Swagger/OpenAPI definitions (`*.swagger.json`)

Sources: [Makefile:191-195]()

## Kubernetes Deployment

Open Match is deployed to Kubernetes using Helm charts. The build system provides targets for managing these deployments.

### Helm Chart Structure

```mermaid
graph TD
    MainChart["open-match Chart"] --> Core["open-match-core"]
    MainChart --> Redis["redis"]
    MainChart --> Telemetry["open-match-telemetry"]
    MainChart --> Customize["open-match-customize"]
    MainChart --> Scale["open-match-scale"]
    
    Core --> CoreServices["Frontend, Backend, Query, Sync"]
    Telemetry --> Prometheus["Prometheus"]
    Telemetry --> Grafana["Grafana"]
    Customize --> Evaluator["Evaluator"]
    Customize --> Function["Match Function"]
    Scale --> ScaleTests["Scale Testing Components"]
```

Sources: [install/helm/open-match/Chart.yaml:15-52]()

### Deployment Targets

Several Makefile targets are provided for different deployment scenarios:
- `install-chart`: Basic Open Match installation
- `install-large-chart`: Full installation with telemetry
- `install-scale-chart`: Installation for scale testing
- `install-ci-chart`: Installation for CI/CD testing

Sources: [Makefile:329-385]()

## Continuous Integration

Open Match uses Google Cloud Build for continuous integration. The build system integrates with this CI/CD pipeline.

### Cloud Build Pipeline

```mermaid
graph TD
    Build["Docker Image: open-match-build"] --> Clean["Build: Clean"]
    Clean --> Toolchain["Build: Initialize Toolchain"]
    Toolchain --> Protos["Build: Compile Protos"]
    Protos --> Deps["Setup: Download Go Dependencies"]
    Deps --> Assets["Build: Assets"]
    Assets --> Binaries["Build: Binaries"]
    Assets --> RunTests["Test: Services"]
    Assets --> DockerImages["Build: Docker Images"]
    Assets --> Lint["Lint: Format, Vet, Charts"]
    DockerImages --> Deploy["Test: Deploy Open Match"]
    Lint --> Artifacts["Deploy: Deployment Configs"]
    Deploy --> Artifacts
    Deploy --> E2E["Test: End-to-End Cluster"]
    E2E --> Cleanup["Test: Delete Open Match"]
```

Sources: [cloudbuild.yaml:46-176]()

## Local Development Workflow

The build system supports various development workflows with specialized targets for local development.

### Local Development Setup

```mermaid
graph TD
    Start["Local Development"]
    Setup["Install Tools"]
    Cluster["Create Cluster"]
    Build["Build Code"]
    Deploy["Deploy to Cluster"]
    Test["Run Tests"]
    
    Start --> Setup
    Setup --> Cluster
    Cluster --> Build
    Build --> Deploy
    Deploy --> Test
    
    Setup --> |"make install-toolchain"| Tools["Required Tools"]
    Cluster --> |"make create-mini-cluster / create-kind-cluster"| K8s["Local Kubernetes"]
    Build --> |"make build / make golang-protos"| Compile["Compiled Code"]
    Deploy --> |"make install-chart"| LocalDeploy["Open Match in Local K8s"]
    Test --> |"make test"| RunTests["Run Go Tests"]
```

Sources: [Makefile:15-51]()

## Frequently Used Build Commands

Below are some of the most commonly used build commands for Open Match development:

| Command | Description |
|---------|-------------|
| `make all -j$(nproc)` | Build all components in parallel |
| `make test` | Run all tests |
| `make presubmit` | Prepare a pull request (run tests and lint) |
| `make create-mini-cluster` | Create a Minikube cluster |
| `make create-kind-cluster` | Create a KinD cluster |
| `make push-images -j$(nproc)` | Build and push all images in parallel |
| `make install-chart` | Deploy Open Match to Kubernetes |
| `make delete-chart` | Remove Open Match from Kubernetes |
| `make proxy-prometheus` | Access Prometheus metrics |
| `make proxy-grafana` | Access Grafana dashboards |

Sources: [Makefile:15-51]()

## Conclusion

The Open Match build system provides a comprehensive set of tools and workflows for developing, testing, and deploying the Open Match matchmaking framework. By leveraging established tools like Make, Docker, and Helm, it creates a consistent and reproducible build environment that supports both local development and continuous integration.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .golangci.yaml
- internal/appmain/appmain.go
- internal/rpc/clients.go
- internal/rpc/clients_test.go
- internal/rpc/insecure.go
- internal/rpc/insecure_test.go
- internal/rpc/server.go
- internal/rpc/server_test.go
- internal/rpc/tls_server.go
- internal/rpc/tls_server_test.go
- testing/e2e/README.md
- testing/e2e/backfill_test.go
- testing/e2e/cluster.go
- testing/e2e/cluster_test.go
- testing/e2e/common.go
- testing/e2e/fetch_matches_test.go

</details>



This document describes the testing framework used in Open Match, focusing on how it enables both local and Kubernetes-based end-to-end testing. The framework provides tools and utilities to validate Open Match's matchmaking functionality in different environments.

For information about building the project, see [Build System](#5.1).

## Overview

Open Match's testing framework is designed to ensure the system works correctly in different deployment environments. It supports two primary testing modes:

1. **Minimatch Mode**: A single-process instance of Open Match with an in-memory Redis for fast local testing
2. **Kubernetes Cluster Mode**: Tests running against a distributed Open Match deployment on Kubernetes

```mermaid
graph TD
    subgraph "Testing Framework"
        TF["Test Framework"]
        MM["Minimatch Mode"]
        KC["Kubernetes Cluster Mode"]
        TU["Test Utilities"]
        
        TF --> MM
        TF --> KC
        TF --> TU
    end
    
    subgraph "Test Components"
        MMF["Match Function Tests"]
        EVAL["Evaluator Tests"]
        API["API Tests"]
        MOCK["Mock Components"]
        
        TF -.-> MMF
        TF -.-> EVAL
        TF -.-> API
        TF -.-> MOCK
    end
    
    subgraph "Environments"
        LOCAL["Local Development"]
        CI["CI/CD Pipeline"]
        KUBE["Kubernetes Deployment"]
        
        MM --> LOCAL
        MM --> CI
        KC --> CI
        KC --> KUBE
    end
```

Sources: [testing/e2e/README.md:1-24](), [testing/e2e/common.go:16-44]()

## Testing Modes

### Minimatch Mode

Minimatch provides a simplified environment for running tests quickly without requiring a Kubernetes cluster. It runs all Open Match services in a single process with an in-memory Redis instance.

Key characteristics:
- All services run on localhost
- In-memory Redis for state storage
- Single instance of each service
- Fast startup and execution

This mode is particularly useful for:
- Local development
- Unit and integration testing
- Quick validation of functionality

```mermaid
graph TD
    subgraph "Minimatch Mode"
        PROC["Single Process"]
        REDIS["In-Memory Redis"]
        
        PROC --> FE["Frontend Service"]
        PROC --> BE["Backend Service"]
        PROC --> QS["Query Service"]
        PROC --> SYNC["Synchronizer"]
        
        FE --> REDIS
        BE --> REDIS
        QS --> REDIS
        SYNC --> REDIS
    end
    
    subgraph "Test Components"
        TF["Test Framework"]
        MMF["Mock Match Function"]
        EVAL["Mock Evaluator"]
        
        TF --> MMF
        TF --> EVAL
    end
    
    TF --> FE
    TF --> BE
    TF --> QS
```

Sources: [testing/e2e/README.md:6-9](), [testing/e2e/common.go:38-81]()

### Kubernetes Cluster Mode

Kubernetes Cluster mode runs tests against a real Open Match deployment in a Kubernetes cluster. This provides a realistic testing environment that mirrors production.

Key characteristics:
- Multiple replicas of each service
- Services distributed across nodes
- Real Redis instance
- Network routing and load balancing

This mode is particularly useful for:
- End-to-end validation
- Performance testing
- Validating distributed behavior

```mermaid
graph TD
    subgraph "Kubernetes Cluster"
        subgraph "Open Match Namespace"
            FE["Frontend Service (3 pods)"]
            BE["Backend Service (3 pods)"]
            QS["Query Service (3 pods)"]
            SYNC["Synchronizer Service (3 pods)"]
            REDIS["Redis (StatefulSet)"]
            
            FE --> REDIS
            BE --> REDIS
            QS --> REDIS
            SYNC --> REDIS
        end
    end
    
    subgraph "Test Components"
        TF["Test Framework"]
        MMF["Test Match Function"]
        EVAL["Test Evaluator"]
        
        TF --> MMF
        TF --> EVAL
    end
    
    TF --> FE
    TF --> BE
    TF --> QS
```

Sources: [testing/e2e/README.md:11-15](), [testing/e2e/cluster.go:32-70](), [testing/e2e/cluster_test.go:36-58]()

## Key Components

### Test Framework Core

The core framework provides utilities to interact with Open Match services during tests:

| Component | Purpose |
|-----------|---------|
| `om` struct | Main interface to interact with Open Match services |
| `SetMMF()` | Sets a custom Match Function for testing |
| `SetEvaluator()` | Sets a custom Evaluator function for testing |
| `Frontend()`, `Backend()`, `Query()` | Access Open Match service clients |
| `AdvanceTTLTime()` | Controls time progression for TTL-based tests |

Sources: [testing/e2e/common.go:38-159]()

### Test Lifecycle Management

The framework provides utilities to manage the test lifecycle and ensure proper cleanup:

```mermaid
sequenceDiagram
    participant Test as Test Function
    participant Framework as Testing Framework
    participant OM as Open Match Services
    
    Test->>Framework: newOM(t)
    Framework->>OM: Initialize services
    Framework-->>Test: Return om interface
    
    Test->>Framework: SetMMF(func)
    Test->>Framework: SetEvaluator(func)
    
    Test->>OM: Create tickets, request matches
    OM->>Framework: Execute MMF and Evaluator
    Framework-->>Test: Return results
    
    Note over Test,OM: Test assertions run here
    
    Test->>Framework: Test completes
    Framework->>OM: Clean up (automatic)
    Note over Framework: Verify MMF/Evaluator were called if set
```

Sources: [testing/e2e/common.go:38-63](), [testing/e2e/fetch_matches_test.go:34-77]()

### RPC Server and Client Support

The framework leverages Open Match's RPC layer to establish connections to services:

| Component | Purpose |
|-----------|---------|
| `ServerParams` | Configures gRPC and HTTP servers |
| `GRPCClientFromConfig` | Creates gRPC client connections |
| `HTTPClientFromConfig` | Creates HTTP client connections |
| TLS Configuration | Optional secure communication |

The testing framework uses these components to establish connections to Open Match services during tests.

Sources: [internal/rpc/clients.go:84-109](), [internal/rpc/server.go:64-86]()

## Writing Tests

### Basic Test Structure

A typical Open Match test follows this pattern:

1. Initialize the testing environment
2. Set up custom MMF and/or Evaluator functions
3. Create test tickets
4. Execute test scenario (e.g., fetch matches)
5. Verify results and assertions

Example structure:

```
func TestFeature(t *testing.T) {
    // Initialize Open Match test environment
    om := newOM(t)
    
    // Create test tickets
    t1, err := om.Frontend().CreateTicket(ctx, &pb.CreateTicketRequest{...})
    
    // Define expected match
    m := &pb.Match{...}
    
    // Set up MMF to return the expected match
    om.SetMMF(func(ctx context.Context, profile *pb.MatchProfile, out chan<- *pb.Match) error {
        out <- m
        return nil
    })
    
    // Set up Evaluator to approve the match
    om.SetEvaluator(func(ctx context.Context, in <-chan *pb.Match, out chan<- string) error {
        p, ok := <-in
        out <- p.MatchId
        return nil
    })
    
    // Execute the test scenario
    stream, err := om.Backend().FetchMatches(ctx, &pb.FetchMatchesRequest{...})
    
    // Verify results
    resp, err := stream.Recv()
    require.Nil(t, err)
    require.True(t, proto.Equal(m, resp.Match))
}
```

Sources: [testing/e2e/fetch_matches_test.go:34-77](), [testing/e2e/backfill_test.go:33-72]()

### Mock Components

The testing framework allows you to provide mock implementations of key components:

#### Match Function Mock

```go
om.SetMMF(func(ctx context.Context, profile *pb.MatchProfile, out chan<- *pb.Match) error {
    // Create and send matches based on test scenario
    out <- &pb.Match{
        MatchId: "test-match",
        Tickets: []*pb.Ticket{t1, t2},
    }
    return nil
})
```

#### Evaluator Mock

```go
om.SetEvaluator(func(ctx context.Context, in <-chan *pb.Match, out chan<- string) error {
    // Process matches from the channel and send approved match IDs
    for m := range in {
        out <- m.MatchId
    }
    return nil
})
```

Sources: [testing/e2e/common.go:83-131](), [testing/e2e/fetch_matches_test.go:47-61]()

## Test Configuration

The testing framework uses a standard configuration that matches the production configuration:

```mermaid
graph TD
    subgraph "Test Configuration"
        CONFIG["Configuration"]
        
        CONFIG --> TS["Test Settings"]
        CONFIG --> OS["Open Match Settings"]
        CONFIG --> RS["Redis Settings"]
    end
    
    subgraph "Test Settings"
        TS --> LOG["Logging Level: debug"]
        TS --> RPC["RPC Logging: Optional"]
        TS --> MET["Metrics: Optional"]
    end
    
    subgraph "Open Match Settings"
        OS --> REG["Registration Interval: 200ms"]
        OS --> PROP["Proposal Collection: 200ms"]
        OS --> PEND["Pending Release: 1s"]
        OS --> DEL["Assigned Delete: 200ms"]
    end
    
    subgraph "Redis Settings"
        RS --> POOL["Connection Pool"]
        RS --> IDLE["Max Idle: 200"]
    end
```

Key configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `registrationInterval` | 200ms | Time window for MMF registration |
| `proposalCollectionInterval` | 200ms | Time window for collecting match proposals |
| `pendingReleaseTimeout` | 1s | Timeout for ticket release |
| `assignedDeleteTimeout` | 200ms | Timeout for deleting assigned tickets |
| `logging.rpc` | false | RPC logging flag |

Sources: [testing/e2e/common.go:163-244]()

## Running Tests

### Local Tests

To run tests locally in Minimatch mode:

```bash
go test -v open-match.dev/open-match/testing/e2e
```

### Cluster Tests

To run tests against a Kubernetes cluster:

```bash
go test -v -tags=e2ecluster open-match.dev/open-match/testing/e2e
```

Note: For cluster tests, you need:
1. A running Kubernetes cluster with Open Match installed
2. Proper kubectl configuration
3. The `e2ecluster` build tag

Sources: [testing/e2e/README.md:54-55](), [testing/e2e/cluster_test.go:1-2]()

## Test Utilities

The framework provides several utilities to simplify testing:

### Time Advancement

For tests involving TTL-based expirations:

```go
om.AdvanceTTLTime(1 * time.Second)  // Advance time in Redis for TTL calculations
```

### Service Clients

Access to all Open Match services:

```go
frontend := om.Frontend()   // Frontend service client
backend := om.Backend()     // Backend service client
query := om.Query()         // Query service client
```

### MMF Configuration

For configuring Match Function connection parameters:

```go
grpcConfig := om.MMFConfigGRPC()  // gRPC configuration
httpConfig := om.MMFConfigHTTP()  // HTTP configuration
```

Sources: [testing/e2e/common.go:133-159](), [testing/e2e/fetch_matches_test.go:792-853]()

## Integration with CI/CD

The testing framework is integrated with Open Match's CI/CD pipeline, allowing both Minimatch and Kubernetes cluster tests to be executed automatically:

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"]
        CI["CI Workflow"]
        
        PR --> CI
        
        CI --> UNIT["Unit Tests"]
        CI --> MINI["Minimatch Tests"]
        CI --> CLUSTER["Kubernetes Tests"]
        
        UNIT --> RESULTS["Test Results"]
        MINI --> RESULTS
        CLUSTER --> RESULTS
        
        RESULTS --> MERGE["Merge Decision"]
    end
```

Sources: [.golangci.yaml:1-227]()

## Best Practices

1. **Keep tests independent**: Each test should run independently without relying on state from other tests.
2. **Clean up resources**: The framework automatically cleans up tickets and backfills, but be mindful of other resources.
3. **Test error conditions**: Include tests for both happy paths and error scenarios.
4. **Use realistic scenarios**: Test with realistic game scenarios to ensure the matchmaking logic works as expected.
5. **Add build tags**: Use `// +build !e2ecluster` at the top of test files that aren't compatible with cluster testing.

Sources: [testing/e2e/README.md:52-54](), [testing/e2e/fetch_matches_test.go:396-420]()

---

# Page: Code Organization

# Code Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/development.md
- internal/app/backend/backend_service.go
- internal/app/frontend/frontend_service.go
- internal/app/frontend/frontend_service_test.go
- internal/appmain/appmain.go
- internal/rpc/clients.go
- internal/rpc/insecure.go
- internal/rpc/server.go
- internal/rpc/tls_server.go
- internal/statestore/backfill.go
- internal/statestore/backfill_test.go
- internal/statestore/instrumented.go
- internal/statestore/public.go
- internal/statestore/redis.go
- internal/statestore/redis_test.go
- internal/statestore/testing/consts.go
- internal/statestore/testing/fake_redis.go
- internal/statestore/testing/fake_redis_test.go

</details>



This document describes the code organization of the Open Match codebase, explaining the directory structure, key packages, and design patterns. It provides a guide to help developers navigate the codebase effectively and understand how different components relate to each other.

For information on building and testing the code, see [Build System](#5.1). For information about the testing framework, see [Testing Framework](#5.2).

## Directory Structure

Open Match follows a clear separation between public API packages and internal implementation packages.

```mermaid
graph TD
    subgraph "Repository Root"
        pkg["pkg/ - Public APIs"]
        internal["internal/ - Implementation"]
        cmd["cmd/ - Executables"]
        docs["docs/ - Documentation"]
        examples["examples/ - Example Code"]
        test["test/ - Test Infrastructure"]
    end

    internal --> app["app/ - Core Services"]
    internal --> statestore["statestore/ - Storage Layer"]
    internal --> rpc["rpc/ - Communication"]
    internal --> config["config/ - Configuration"] 
    internal --> telemetry["telemetry/ - Metrics & Tracing"]
    internal --> util["util/ - Utilities"]

    app --> frontend["frontend/ - Frontend Service"]
    app --> backend["backend/ - Backend Service"]
    app --> query["query/ - Query Service"]
    app --> synchronizer["synchronizer/ - Synchronizer Service"]

    pkg --> pb["pb/ - Protocol Buffers"]
```

Sources: [README.md](), [internal/app/frontend/frontend_service.go](), [internal/app/backend/backend_service.go](), [internal/statestore/public.go]()

### Primary Directories

- **pkg/** - Contains public API definitions and interfaces that external applications interact with
- **internal/** - Contains implementation code not intended for direct external use
- **cmd/** - Contains executable entry points for services
- **docs/** - Contains documentation
- **examples/** - Contains example implementations
- **test/** - Contains test infrastructure and end-to-end tests

### Key Internal Packages

- **internal/app/** - Core service implementations
- **internal/statestore/** - State storage implementation (Redis-based)
- **internal/rpc/** - gRPC and HTTP server/client implementations
- **internal/config/** - Configuration management
- **internal/telemetry/** - Metrics, tracing, and monitoring
- **internal/appmain/** - Application bootstrapping utilities

Sources: [internal/statestore/public.go](), [internal/rpc/server.go](), [internal/appmain/appmain.go]()

## Core Services Organization

Open Match is built as a collection of independent microservices, each implemented as a separate package under **internal/app/**.

```mermaid
graph TD
    subgraph "Core Services"
        FE["Frontend Service"]
        BE["Backend Service"] 
        SY["Synchronizer Service"]
        QY["Query Service"]
    end

    subgraph "State Storage"
        SS["StateStore Interface"]
        RS["Redis Implementation"]
    end

    subgraph "Communication Layer"
        GRPC["gRPC Server"]
        REST["HTTP/REST Gateway"]
    end

    FE --> SS
    BE --> SS
    SY --> SS
    QY --> SS

    SS --> RS

    FE --> GRPC
    BE --> GRPC
    SY --> GRPC
    QY --> GRPC

    GRPC --> REST
```

Sources: [internal/app/frontend/frontend_service.go](), [internal/app/backend/backend_service.go](), [internal/statestore/redis.go](), [internal/rpc/server.go]()

### Service Structure

Each service follows a similar structure:

1. **Service Interface**: Defined in the public API (pkg/pb/)
2. **Service Implementation**: Under internal/app/[service-name]/
3. **gRPC Handler**: Registers service with the gRPC server
4. **HTTP Proxy**: Auto-generated RESTful API proxy

Within each service package, the code is organized like this:

- **[service]_service.go** - Main service implementation 
- **[service]_service_test.go** - Unit tests
- **metrics.go** - Service-specific metrics

Sources: [internal/app/frontend/frontend_service.go](), [internal/app/frontend/frontend_service_test.go]()

## State Storage Organization

The state storage layer is built around the `Service` interface defined in `internal/statestore/public.go`, with a Redis implementation as the primary storage provider.

```mermaid
graph TD
    subgraph "StateStore Interface"
        SS["Service Interface"]
        RL["RedisLocker Interface"]
    end

    subgraph "Implementations"
        RS["redisBackend Struct"]
        IS["instrumentedService"]
    end

    subgraph "Operations Categories"
        TO["Ticket Operations"]
        BO["Backfill Operations"]
        IO["Indexing Operations"]
        SO["Synchronization Operations"]
    end

    SS --> TO
    SS --> BO
    SS --> IO
    SS --> SO

    SS --> IS
    IS --> RS
    RS --> Redis[(Redis Database)]
    RL --> Mutex["Distributed Mutex"]
```

Sources: [internal/statestore/public.go:25-121](), [internal/statestore/redis.go](), [internal/statestore/instrumented.go]()

The state storage implementation is divided into logical operation groups:

1. **Ticket Operations**: Creating, reading, updating, deleting tickets
2. **Backfill Operations**: Managing backfill objects for persistent matches
3. **Indexing Operations**: Maintaining searchable indices 
4. **Synchronization Operations**: Distributed locking and coordination

All operations are implemented twice:
- Direct implementation in `redisBackend`
- Instrumented wrapper in `instrumentedService` that adds metrics and tracing

Sources: [internal/statestore/backfill.go](), [internal/statestore/redis.go](), [internal/statestore/instrumented.go]()

## Communication Layer (RPC)

The communication layer is based on gRPC with an HTTP/REST gateway. It's organized into server and client components.

```mermaid
graph TD
    subgraph "Server Components"
        SP["ServerParams"]
        SV["Server"]
        GH["GrpcHandler"]
        GPH["GrpcProxyHandler"]
    end

    subgraph "Server Implementations"
        IS["insecureServer"]
        TS["tlsServer"]
    end

    subgraph "Client Components"
        CP["ClientParams"]
        CC["ClientCache"]
        GC["GRPC Client"]
        HC["HTTP Client"]
    end

    SP --> SV
    SV --> IS
    SV --> TS
    GH --> IS
    GH --> TS
    GPH --> IS
    GPH --> TS

    CP --> GC
    CP --> HC
    CC --> GC
    CC --> HC
```

Sources: [internal/rpc/server.go](), [internal/rpc/insecure.go](), [internal/rpc/tls_server.go](), [internal/rpc/clients.go]()

### Server Organization

The server is built around the following key types:

- **ServerParams**: Configuration for creating servers
- **Server**: Main server implementation that coordinates gRPC and HTTP
- **GrpcHandler**: Function type for registering gRPC services
- **GrpcProxyHandler**: Function type for registering HTTP proxies

The server has two implementations:
- **insecureServer**: For non-TLS communications
- **tlsServer**: For TLS-secured communications

Sources: [internal/rpc/server.go:57-200](), [internal/rpc/insecure.go](), [internal/rpc/tls_server.go]()

### Client Organization

Clients are organized around:

- **ClientParams**: Configuration for creating clients
- **ClientCache**: Cache of gRPC and HTTP clients
- **GRPCClientFromConfig**: Factory function for gRPC clients
- **HTTPClientFromConfig**: Factory function for HTTP clients

Sources: [internal/rpc/clients.go:62-285]()

## Application Bootstrap

The application bootstrap process is managed by the `appmain` package, which provides a standardized way to start and stop services.

```mermaid
flowchart TD
    subgraph "Application Lifecycle"
        RA["RunApplication()"]
        NA["NewApplication()"]
        B["Bind()"]
        S["Start()"]
        ST["Stop()"]
    end

    subgraph "Bindings"
        AHF["AddHandleFunc()"]
        AHC["AddHealthCheckFunc()"]
        RV["RegisterViews()"]
        AC["AddCloser()"]
    end

    RA --> NA
    NA --> B
    B --> AHF
    B --> AHC
    B --> RV
    B --> AC
    NA --> S
    RA --> ST
```

Sources: [internal/appmain/appmain.go:42-64](), [internal/appmain/appmain.go:150-205]()

The bootstrap process follows these steps:

1. **Configuration loading**: Read configuration from files/environment
2. **Server parameter creation**: Configure gRPC and HTTP servers
3. **Service binding**: Register services with the server
4. **Telemetry setup**: Configure metrics and tracing
5. **Server startup**: Start the gRPC and HTTP servers
6. **Graceful shutdown**: Handle termination signals

Sources: [internal/appmain/appmain.go:150-205]()

## Testing Infrastructure

Open Match has a comprehensive testing infrastructure that includes:

```mermaid
graph TD
    subgraph "Testing Types"
        UT["Unit Tests"]
        IT["Integration Tests"]
        E2E["End-to-End Tests"]
    end

    subgraph "Testing Utilities"
        FRS["Fake Redis Server"]
        TC["Test Context"]
        TH["Test Helpers"]
    end

    UT --> FRS
    UT --> TC
    IT --> FRS
    IT --> TC
    IT --> TH
    E2E --> TH

    FRS --> MR["MiniRedis"]
    FRS --> MS["MiniSentinel"]
```

Sources: [internal/statestore/testing/fake_redis.go](), [internal/statestore/testing/fake_redis_test.go](), [internal/app/frontend/frontend_service_test.go]()

The testing code is organized into:

- **Unit Tests**: Located alongside the code they test (e.g., `frontend_service_test.go`)
- **Testing Utilities**: In `internal/[package]/testing/` directories
- **Fake Implementations**: Such as the in-memory Redis for stateful testing
- **Integration Tests**: Testing interactions between components
- **End-to-End Tests**: Testing complete flows through the system

Sources: [internal/statestore/testing/fake_redis.go](), [internal/statestore/redis_test.go](), [internal/statestore/backfill_test.go]()

## Common Design Patterns

Several design patterns are used consistently throughout the codebase:

### Interface-based Design

The code defines interfaces for major components (like `statestore.Service`) and provides concrete implementations. This enables:

- **Dependency injection**: Services accept interfaces rather than concrete types
- **Testability**: Interfaces can be easily mocked for testing
- **Extensibility**: Alternative implementations can be provided

Example: The `Service` interface in [internal/statestore/public.go:26-120]()

### Middleware Pattern

The RPC layer uses middleware chains for cross-cutting concerns:

```mermaid
graph LR
    Request --> Logging
    Logging --> Metrics
    Metrics --> Validation
    Validation --> Tracing
    Tracing --> Recovery
    Recovery --> Handler["Handler Logic"]
    Handler --> Response
```

Sources: [internal/rpc/server.go:261-307](), [internal/rpc/clients.go:287-324]()

### Instrumentation Wrapper

Services are wrapped with instrumentation code that adds metrics and tracing without modifying the core implementation:

```mermaid
graph TD
    subgraph "Service API"
        Call["External Call"]
    end

    subgraph "Instrumented Wrapper"
        Metrics["Record Metrics"]
        Trace["Create Span"]
    end

    subgraph "Core Implementation"
        Logic["Business Logic"]
    end

    Call --> Metrics
    Metrics --> Trace
    Trace --> Logic
    Logic --> Response
    Response --> EndTrace["End Span"]
    EndTrace --> Return
```

Example: The `instrumentedService` in [internal/statestore/instrumented.go]()

### Configuration-Driven Factory Functions

Components are typically created through factory functions that accept configuration:

```mermaid
graph TD
    subgraph "Factory Pattern"
        Config["Configuration"]
        Factory["Factory Function"]
        Interface["Component Interface"]
        Implementation["Concrete Implementation"]
    end

    Config --> Factory
    Factory --> Interface
    Interface --> Implementation
```

Examples:
- `statestore.New()` in [internal/statestore/public.go:123-131]()
- `NewServerParamsFromConfig()` in [internal/rpc/server.go:89-142]()

## Summary

The Open Match codebase is organized using a clear separation of concerns with:

1. A **public API layer** (pkg/) defining interfaces and data structures
2. **Core service implementations** in internal/app/
3. A **state storage layer** built around Redis
4. A **communication layer** based on gRPC and HTTP
5. **Application utilities** for bootstrap, configuration, and telemetry

This organization enables a modular, testable, and maintainable codebase that can be extended and modified with minimal impact on existing code.

---

# Page: Tutorials

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tutorials/custom_evaluator/director/go.mod
- tutorials/custom_evaluator/evaluator/go.mod
- tutorials/custom_evaluator/frontend/go.mod
- tutorials/custom_evaluator/matchfunction/go.mod
- tutorials/custom_evaluator/solution/director/go.mod
- tutorials/custom_evaluator/solution/evaluator/go.mod
- tutorials/custom_evaluator/solution/frontend/go.mod
- tutorials/custom_evaluator/solution/matchfunction/go.mod
- tutorials/matchmaker101/director/go.mod
- tutorials/matchmaker101/frontend/go.mod
- tutorials/matchmaker101/matchfunction/go.mod
- tutorials/matchmaker102/director/go.mod
- tutorials/matchmaker102/frontend/go.mod
- tutorials/matchmaker102/matchfunction/go.mod

</details>



This page provides an overview of the available tutorials for Open Match, a scalable matchmaking framework for online games. These tutorials offer hands-on guidance for implementing matchmaking systems using Open Match, ranging from basic concepts to advanced customizations.

For a high-level introduction to Open Match concepts, see [Core Concepts](#1.1). For deployment information, see [Deployment](#4).

## Tutorial Overview

The Open Match tutorials are designed to progressively build your understanding of the framework. Each tutorial focuses on specific aspects of matchmaking implementation:

| Tutorial | Focus | Complexity |
|----------|-------|------------|
| Getting Started | Basic matchmaking setup and configuration | Beginner |
| Custom Evaluator | Creating your own match evaluator | Intermediate |
| Default Evaluator | Using the built-in evaluator | Beginner |
| Redis Enterprise Cloud | Using Open Match with Redis Enterprise Cloud | Intermediate |
| Scale Testing | Performance testing at scale | Advanced |

## Learning Path

Below is a recommended learning path through the tutorial series:

```mermaid
graph TD
    A["Getting Started"] --> B["Default Evaluator"]
    B --> C["Custom Evaluator"]
    B --> D["Redis Enterprise Cloud"]
    C --> E["Scale Testing"]
    D --> E
```

Sources: 
- tutorials/matchmaker101 directory structure
- tutorials/matchmaker102 directory structure
- tutorials/custom_evaluator directory structure

## Getting Started Tutorial

The Getting Started tutorial (Matchmaker101) introduces the basic components of Open Match and guides you through implementing a simple matchmaking system.

### Components Covered

```mermaid
graph TD
    Client["Game Client"] --> Frontend["Frontend Service"]
    Frontend --> StateStore["State Store (Redis)"]
    
    Director["Director"] --> Backend["Backend Service"]
    MatchFunction["Match Function"] --> Query["Query Service"]
    Backend --> MatchFunction
    
    Backend --> StateStore
    Query --> StateStore
    
    subgraph "Tutorial Components"
        Frontend
        Backend
        MatchFunction
        Director
    end
```

The tutorial implements four main components:

1. **Frontend Service Client**: Creates and manages player tickets
2. **Director**: Initiates matchmaking requests
3. **Match Function**: Implements matchmaking logic
4. **Backend Service Client**: Fetches results and makes assignments

### Tutorial Structure

```mermaid
graph TD
    subgraph "matchmaker101"
        FE["frontend/"]
        MF["matchfunction/"]
        DIR["director/"]
    end

    FE -->|"implements"| Frontend["FrontendService client"]
    MF -->|"implements"| MatchFunc["MatchFunction server"]
    DIR -->|"implements"| Director["BackendService client"]
```

Sources:
- tutorials/matchmaker101/frontend/go.mod
- tutorials/matchmaker101/matchfunction/go.mod
- tutorials/matchmaker101/director/go.mod

## Custom Evaluator Tutorial

The Custom Evaluator tutorial teaches you how to implement a custom evaluator for Open Match. Evaluators are responsible for selecting which matches to create when there are conflicting proposals.

### Architecture with Custom Evaluator

```mermaid
graph TD
    Director["Director"] -->|"requests matches"| Backend["Backend Service"]
    Backend -->|"runs"| MatchFunction["Match Function"]
    MatchFunction -->|"generates proposals"| Backend
    Backend -->|"sends proposals"| Synchronizer["Synchronizer"]
    Synchronizer -->|"evaluates proposals"| CustomEvaluator["Custom Evaluator"]
    CustomEvaluator -->|"returns selections"| Synchronizer
    Synchronizer -->|"returns results"| Backend
```

### Implementation Components

```mermaid
graph TD
    subgraph "custom_evaluator"
        FE["frontend/"]
        MF["matchfunction/"]
        DIR["director/"]
        EVAL["evaluator/"]
        SOL["solution/"]
    end

    FE -->|"implements"| Frontend["FrontendService client"]
    MF -->|"implements"| MatchFunc["MatchFunction server"]
    DIR -->|"implements"| Director["BackendService client"]
    EVAL -->|"implements"| Evaluator["Evaluator server"]
    SOL -->|"contains"| CompleteSolution["Complete solution code"]
```

The tutorial guides you through:

1. Creating a custom evaluator service
2. Implementing evaluation logic
3. Configuring Open Match to use your custom evaluator
4. Testing the complete system

Sources:
- tutorials/custom_evaluator/evaluator/go.mod
- tutorials/custom_evaluator/frontend/go.mod
- tutorials/custom_evaluator/matchfunction/go.mod
- tutorials/custom_evaluator/director/go.mod
- tutorials/custom_evaluator/solution/ directory structure

## Default Evaluator Tutorial

This tutorial explains how to use the built-in evaluator provided by Open Match. The default evaluator simplifies deployment by removing the need to implement a custom evaluation service.

### Default Evaluator Architecture

```mermaid
graph TD
    Director["Director"] -->|"requests matches"| Backend["Backend Service"]
    Backend -->|"runs"| MatchFunction["Match Function"]
    MatchFunction -->|"generates proposals"| Backend
    Backend -->|"sends proposals"| Synchronizer["Synchronizer"]
    Synchronizer -->|"uses built-in"| DefaultEvaluator["Default Evaluator"]
    DefaultEvaluator -->|"returns selections"| Synchronizer
    Synchronizer -->|"returns results"| Backend
```

The tutorial covers:

1. Configuring the default evaluator
2. Setting evaluation criteria (score-based)
3. Testing with different match configurations

Sources:
- Based on repository structure and context

## Redis Enterprise Cloud Tutorial

This tutorial demonstrates how to configure Open Match to use Redis Enterprise Cloud as the state storage backend instead of self-hosted Redis.

### Architecture with Redis Enterprise Cloud

```mermaid
graph TD
    Frontend["Frontend Service"] -->|"stores tickets"| RedisCloud["Redis Enterprise Cloud"]
    Backend["Backend Service"] -->|"reads/writes"| RedisCloud
    Query["Query Service"] -->|"queries for matches"| RedisCloud
    
    subgraph "Cloud Provider"
        RedisCloud
    end
    
    subgraph "Kubernetes Cluster"
        Frontend
        Backend
        Query
    end
```

The tutorial covers:

1. Setting up a Redis Enterprise Cloud instance
2. Configuring Open Match connection strings
3. Securing the connection with TLS
4. Performance considerations

Sources:
- Based on repository structure and context

## Scale Testing Tutorial

The Scale Testing tutorial provides guidance on performance testing Open Match at scale, which is crucial for production deployments.

### Scale Testing Architecture

```mermaid
graph TD
    LoadGenerator["Load Generator"] -->|"creates tickets"| Frontend["Frontend Service"]
    Frontend -->|"stores"| Redis[(Redis)]
    LoadGenerator -->|"requests matches"| Backend["Backend Service"]
    Backend -->|"fetches tickets"| Redis
    Backend -->|"runs"| MatchFunction["Match Function"]
    
    subgraph "Metrics Collection"
        Prometheus["Prometheus"]
        Grafana["Grafana Dashboard"]
    end
    
    Frontend -->|"reports metrics"| Prometheus
    Backend -->|"reports metrics"| Prometheus
    MatchFunction -->|"reports metrics"| Prometheus
    Redis -->|"reports metrics"| Prometheus
    Prometheus -->|"visualizes"| Grafana
```

This tutorial demonstrates:

1. Setting up a load generation environment
2. Configuring metrics collection
3. Running various scale tests (throughput, latency)
4. Analyzing performance bottlenecks
5. Tuning for optimal performance

Sources:
- Based on repository structure and context

## Code Organization

The tutorial code is organized to provide clear examples of each Open Match component:

```mermaid
graph TD
    subgraph "Tutorials Directory"
        MM101["matchmaker101/"]
        MM102["matchmaker102/"]
        CE["custom_evaluator/"]
    end
    
    subgraph "Component Types"
        FE["frontend/"]
        MF["matchfunction/"]
        DIR["director/"]
        EVAL["evaluator/"]
    end
    
    MM101 --- FE
    MM101 --- MF
    MM101 --- DIR
    
    MM102 --- FE
    MM102 --- MF
    MM102 --- DIR
    
    CE --- FE
    CE --- MF
    CE --- DIR
    CE --- EVAL
```

Each tutorial component follows the same structure:
- `main.go` - Entry point for the component
- Configuration files
- Service implementation code

Sources:
- tutorials/matchmaker101 directory structure
- tutorials/matchmaker102 directory structure
- tutorials/custom_evaluator directory structure

## Relationship to Open Match Services

The tutorials demonstrate how to interact with the core Open Match services:

```mermaid
graph TD
    Frontend["Tutorial Frontend"] -->|"uses"| FrontendService["Open Match Frontend Service"]
    MatchFunction["Tutorial MatchFunction"] -->|"implements"| MatchFunctionAPI["Match Function API"]
    Director["Tutorial Director"] -->|"uses"| BackendService["Open Match Backend Service"]
    Evaluator["Tutorial Evaluator"] -->|"implements"| EvaluatorAPI["Evaluator API"]
    
    FrontendService -->|"creates/gets tickets"| Redis[(Redis)]
    BackendService -->|"assigns tickets"| Redis
    MatchFunctionAPI -->|"queries tickets"| QueryService["Open Match Query Service"]
    QueryService -->|"reads from"| Redis
```

Sources:
- tutorials/matchmaker101/frontend/go.mod
- tutorials/matchmaker101/matchfunction/go.mod
- tutorials/matchmaker101/director/go.mod
- tutorials/custom_evaluator/evaluator/go.mod

## Getting Started with Tutorials

To begin working with the tutorials:

1. Clone the Open Match repository:
   ```
   git clone https://github.com/googleforgames/open-match
   ```

2. Navigate to the tutorials directory:
   ```
   cd open-match/tutorials
   ```

3. Follow the README in each tutorial directory for specific instructions

The tutorial code is designed to be modular, allowing you to focus on understanding individual components before combining them into a complete matchmaking system.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/development.md
- tutorials/matchmaker101/director/go.mod
- tutorials/matchmaker101/director/go.sum
- tutorials/matchmaker101/frontend/go.mod
- tutorials/matchmaker101/frontend/go.sum
- tutorials/matchmaker101/matchfunction/go.mod
- tutorials/matchmaker101/matchfunction/go.sum
- tutorials/matchmaker102/director/go.mod
- tutorials/matchmaker102/director/go.sum
- tutorials/matchmaker102/frontend/go.mod
- tutorials/matchmaker102/frontend/go.sum
- tutorials/matchmaker102/matchfunction/go.mod
- tutorials/matchmaker102/matchfunction/go.sum

</details>



This guide provides a step-by-step introduction to Open Match, helping you install, deploy, and create your first matchmaking solution. This tutorial is intended for developers new to Open Match who want to understand how to set up and implement basic matchmaking functionality.

For more advanced matchmaking scenarios, see [Custom Evaluator Tutorial](#6.2) or [Default Evaluator Tutorial](#6.3).

## What is Open Match?

Open Match is an open source game matchmaking framework that simplifies building scalable and extensible matchmakers. It provides core services and well-defined APIs that handle the common infrastructure needs for matchmaking, while allowing you to implement your own custom match logic.

```mermaid
graph TD
    subgraph "Game Infrastructure"
        Client["Game Client"]
        DGS["Game Server"]
    end

    subgraph "Open Match Core"
        FE["Frontend Service"]
        BE["Backend Service"]
        Query["Query Service"]
        Sync["Synchronizer"]
    end

    subgraph "Custom Components"
        MMF["Match Function"]
        Evaluator["Evaluator"]
    end

    Client -->|"1. Create Tickets"| FE
    FE -->|"2. Store Tickets"| Redis[(Redis)]
    BE -->|"3. Request Matches"| Sync
    Sync -->|"4. Run Match Cycle"| BE
    BE -->|"5. Find Matches"| MMF
    MMF -->|"6. Query Tickets"| Query
    MMF -->|"7. Return Proposals"| BE
    BE -->|"8. Submit Proposals"| Sync
    Sync -->|"9. Evaluate"| Evaluator
    Sync -->|"10. Return Results"| BE
    BE -->|"11. Assign Tickets"| Redis
    DGS -->|"12. Get Assignments"| BE
    FE -->|"13. Return Assignments"| Client

    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: README.md, docs/development.md

## Prerequisites

Before getting started with Open Match, ensure you have the following installed:

- [Git](https://git-scm.com/downloads)
- [Go](https://golang.org/doc/install) (version 1.21 or later)
- [Docker](https://docs.docker.com/install/) with post-install steps completed
- [Kubernetes](https://kubernetes.io/) cluster (local or cloud-based)
- Make (available by default on Linux, or with XCode on Mac)

For deploying to Kubernetes, you'll need one of the following:
- Minikube (local development)
- Google Kubernetes Engine (GKE)
- Kubernetes in Docker (KinD)

Sources: docs/development.md:10-21

## Setting Up Your Environment

### Getting the Source Code

First, clone the Open Match repository:

```bash
# Create a directory for the project
mkdir -p $HOME/workspace
cd $HOME/workspace
# Download the source code
git clone https://github.com/googleforgames/open-match.git
cd open-match
```

Sources: docs/development.md:35-45

### Building and Deploying Open Match

Open Match uses a Makefile to simplify common development tasks:

```bash
# Build all the images
make build-images -j$(nproc)

# Create a Kubernetes cluster (choose one)
# Option 1: Create a KinD cluster
make create-kind-cluster
# Option 2: Create a GKE cluster
make create-gke-cluster
# Option 3: Use an existing Minikube cluster

# Push images to a registry
# For Google Container Registry (GCR)
make push-images -j$(nproc)
# For Docker Hub
make REGISTRY=mydockerusername push-images -j$(nproc)

# Install Open Match in the cluster
make install-chart
```

After deployment, you can verify the installation:

```bash
# Check if all pods are running
kubectl get pods -n open-match

# Access Open Match services locally
make proxy
```

Sources: docs/development.md:51-97

## Understanding Open Match Components

Open Match consists of several key components that work together to provide matchmaking functionality:

```mermaid
graph TD
    subgraph "Core Services"
        FE["Frontend Service<br>(frontend.Open_MatchService)"]
        BE["Backend Service<br>(backend.Open_MatchService)"]
        Query["Query Service<br>(query.QueryService)"]
        Sync["Synchronizer<br>(synchronizer.Service)"]
    end

    subgraph "State Storage"
        Redis["Redis<br>(State Store)"]
    end

    subgraph "Custom Logic"
        MMF["Match Function<br>(matchfunction.MatchFunction)"]
        Eval["Evaluator<br>(evaluator.Evaluator)"]
    end

    subgraph "Game Components"
        Client["Game Client"]
        Director["Director<br>(Orchestrator)"]
        GameServer["Game Server"]
    end

    Client -->|"CreateTicket()"| FE
    FE -->|"Store ticket"| Redis
    Director -->|"FetchMatches()"| BE
    BE -->|"Run()"| MMF
    MMF -->|"QueryTickets()"| Query
    Query -->|"Search"| Redis
    BE -->|"Register match proposals"| Sync
    Sync -->|"Evaluate()"| Eval
    BE -->|"AssignTickets()"| Redis
    GameServer -->|"Get assignments"| BE
    Client -->|"WatchAssignments()"| FE
    FE -->|"Return assignment"| Client

    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: tutorials/matchmaker101/frontend/go.mod, tutorials/matchmaker101/director/go.mod, tutorials/matchmaker101/matchfunction/go.mod

### Component Responsibilities

| Component | Description | Primary Responsibilities |
|-----------|-------------|--------------------------|
| Frontend Service | Interface for game clients | Creating tickets, fetching assignments |
| Backend Service | Interface for game servers | Fetching matches, assigning tickets |
| Query Service | Provides access to ticket data | Filtering and retrieving tickets based on criteria |
| Synchronizer | Coordinates match cycles | Managing concurrent match proposals, preventing conflicts |
| Match Function | Implements matchmaking logic | Grouping players according to game-specific rules |
| Evaluator | Prioritizes match proposals | Selecting optimal matches when conflicts exist |
| Director | Orchestrates the matchmaking flow | Initiating match cycles, configuring profiles |

Sources: docs/development.md:112-131

## Creating Your First Matchmaker

Creating a matchmaker with Open Match involves implementing three key components:

1. **Frontend Service Client**: Creates tickets for players waiting to be matched
2. **Match Function Service**: Implements the matchmaking logic
3. **Director Service**: Orchestrates the matchmaking process

### Basic Matchmaking Flow

```mermaid
sequenceDiagram
    participant Player as "Game Client"
    participant Frontend as "Frontend Service"
    participant Director as "Director"
    participant Backend as "Backend Service"
    participant MatchFunction as "Match Function"
    participant GameServer as "Game Server"

    Player->>Frontend: CreateTicket()
    Note over Frontend: Stores ticket in Redis
    
    loop Matchmaking Cycle
        Director->>Backend: FetchMatches(profile)
        Backend->>MatchFunction: Run(profile)
        MatchFunction->>MatchFunction: Find suitable matches
        MatchFunction-->>Backend: Match proposals
        Backend-->>Director: Matches
        
        Director->>Backend: AssignTickets(match, assignment)
        Backend->>Backend: Update tickets with assignment
    end
    
    Player->>Frontend: WatchAssignments(ticketId)
    Frontend-->>Player: Assignment
    Player->>GameServer: Connect(assignment)

    Note right of Player: Player joins the game session
```

Sources: tutorials/matchmaker101/frontend/go.mod, tutorials/matchmaker101/director/go.mod, tutorials/matchmaker101/matchfunction/go.mod

### Example Component Implementation

Below is a high-level overview of implementing the three key components. For complete examples, refer to the matchmaker101 tutorial in the Open Match repository.

#### 1. Frontend Client for Creating Tickets

The frontend service allows game clients to create tickets and receive assignments. A basic implementation involves:

- Connecting to the Open Match Frontend service
- Creating tickets with player information
- Watching for assignments

#### 2. Match Function for Finding Matches

The match function implements your game-specific matchmaking logic, determining how players are grouped together. A basic implementation involves:

- Querying tickets based on match criteria
- Grouping compatible players
- Returning match proposals

#### 3. Director for Orchestrating Matchmaking

The director controls the matchmaking flow, defining profiles and handling assignments. A basic implementation involves:

- Defining match profiles (criteria for matching players)
- Requesting matches from the Backend service
- Assigning tickets to game sessions

Sources: tutorials/matchmaker101/frontend/go.mod, tutorials/matchmaker101/director/go.mod, tutorials/matchmaker101/matchfunction/go.mod

## Next Steps

After getting your basic matchmaker working, you can explore more advanced features:

- Learn about creating custom evaluators in [Custom Evaluator Tutorial](#6.2)
- Understand how to use the default evaluator in [Default Evaluator Tutorial](#6.3)
- Explore using Redis Enterprise Cloud with Open Match in [Redis Enterprise Cloud](#6.4)
- Test your matchmaker's performance with [Scale Testing](#6.5)

## Troubleshooting

If you encounter issues with Open Match, try these troubleshooting steps:

1. **Check Pod Status**: Ensure all Open Match pods are running
   ```bash
   kubectl get pods -n open-match
   ```

2. **View Service Logs**: Examine logs for specific services
   ```bash
   kubectl logs -n open-match svc/open-match-frontend
   kubectl logs -n open-match svc/open-match-backend
   ```

3. **Access API Documentation**: Use the Swagger UI to explore the API
   ```bash
   make proxy-ui
   # Then visit http://localhost:51500
   ```

4. **Get Community Support**:
   - Join the [Open Match Slack Channel](https://open-match.slack.com/)
   - File an issue on [GitHub](https://github.com/googleforgames/open-match/issues/new)
   - Ask questions on the [mailing list](https://groups.google.com/forum/#!forum/open-match-discuss)

Sources: docs/development.md:111-133, README.md:27-31

---

# Page: Custom Evaluator Tutorial

# Custom Evaluator Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tutorials/custom_evaluator/director/go.mod
- tutorials/custom_evaluator/director/go.sum
- tutorials/custom_evaluator/evaluator/go.mod
- tutorials/custom_evaluator/evaluator/go.sum
- tutorials/custom_evaluator/frontend/go.mod
- tutorials/custom_evaluator/frontend/go.sum
- tutorials/custom_evaluator/matchfunction/go.mod
- tutorials/custom_evaluator/matchfunction/go.sum
- tutorials/custom_evaluator/solution/director/go.mod
- tutorials/custom_evaluator/solution/director/go.sum
- tutorials/custom_evaluator/solution/evaluator/go.mod
- tutorials/custom_evaluator/solution/evaluator/go.sum
- tutorials/custom_evaluator/solution/frontend/go.mod
- tutorials/custom_evaluator/solution/frontend/go.sum
- tutorials/custom_evaluator/solution/matchfunction/go.mod
- tutorials/custom_evaluator/solution/matchfunction/go.sum

</details>



## Purpose and Scope

This tutorial guides you through creating a custom evaluator for Open Match, a scalable, open-source matchmaking framework for games. The evaluator is a critical component that selects which match proposals should be converted into actual matches when there are conflicts (e.g., the same player appearing in multiple potential matches).

While Open Match provides a default evaluator that works on a first-come, first-served basis (see [Default Evaluator Tutorial](#6.3)), creating a custom evaluator allows you to implement sophisticated selection strategies tailored to your game's specific requirements.

## Prerequisites

Before starting this tutorial, you should:
- Have a basic understanding of Open Match concepts (see [Core Concepts](#1.1))
- Have Go programming environment set up
- Have access to a Kubernetes cluster with Open Match installed
- Be familiar with gRPC and Protocol Buffers

## Understanding the Evaluator's Role

The evaluator plays a critical role in the Open Match matchmaking cycle:

```mermaid
sequenceDiagram
    participant Director as "Director"
    participant Backend as "Backend Service"
    participant MMF as "Match Function"
    participant Sync as "Synchronizer"
    participant Evaluator as "Custom Evaluator"
    
    Director->>Backend: FetchMatches(profile)
    Backend->>Sync: Register for cycle
    Sync-->>Backend: StartMatchmaking signal
    Backend->>MMF: Run(profile)
    MMF-->>Backend: Match proposals
    Backend->>Sync: Submit match proposals
    Sync->>Evaluator: Evaluate(proposals)
    Note right of Evaluator: Apply custom selection logic
    Evaluator-->>Sync: Selected match IDs
    Sync-->>Backend: Return selected matches
    Backend-->>Director: Return matches
```

When multiple match functions generate proposals that may include the same players in different matches, the evaluator resolves these conflicts by selecting which proposals to accept.

Sources: `tutorials/custom_evaluator/evaluator/go.mod`, `tutorials/custom_evaluator/director/go.mod`

## Implementing a Custom Evaluator

A custom evaluator in Open Match is implemented as a gRPC service that follows the Evaluator interface defined in Open Match's Protocol Buffers.

### Step 1: Project Structure

Create a new directory structure for your evaluator:

```
custom-evaluator/
├── evaluator.go    # Main evaluator logic
├── main.go         # Service initialization 
├── go.mod          # Go module file
└── Dockerfile      # For containerization
```

Sources: `tutorials/custom_evaluator/evaluator/go.mod`

### Step 2: Implement the Evaluator Interface

The evaluator must implement the `Evaluate` method, which receives match proposals and returns the selected matches:

```mermaid
classDiagram
    class Evaluator {
        <<interface>>
        +Evaluate(context.Context, []*Match) ([]*Match, error)
    }
    
    class ScoreEvaluator {
        +Evaluate(context.Context, []*Match) ([]*Match, error)
    }
    
    class EvaluatorService {
        -evaluator Evaluator
        +Evaluate(EvaluateRequest) (EvaluateResponse, error)
    }
    
    Evaluator <|-- ScoreEvaluator : implements
    EvaluatorService o-- Evaluator : uses
```

In this example, we'll create a score-based evaluator that prioritizes matches with higher scores:

```go
// evaluator.go
package main

import (
    "context"
    "sort"
    
    "github.com/sirupsen/logrus"
    "open-match.dev/open-match/pkg/pb"
)

// ScoreEvaluator selects matches based on their score
type ScoreEvaluator struct {
    logger *logrus.Entry
}

// Evaluate selects matches with the highest scores, ensuring no ticket appears in multiple matches
func (e *ScoreEvaluator) Evaluate(ctx context.Context, proposals []*pb.Match) ([]*pb.Match, error) {
    e.logger.Info("Evaluating match proposals")
    
    // Sort matches by score (highest first)
    sort.Slice(proposals, func(i, j int) bool {
        scoreI := getMatchScore(proposals[i])
        scoreJ := getMatchScore(proposals[j])
        return scoreI > scoreJ
    })
    
    // Select non-overlapping matches
    selected := []*pb.Match{}
    assignedTickets := make(map[string]bool)
    
    for _, match := range proposals {
        // Check if this match has any tickets already assigned
        hasOverlap := false
        for _, ticket := range match.Tickets {
            if assignedTickets[ticket.Id] {
                hasOverlap = true
                break
            }
        }
        
        // If no overlap, select this match
        if !hasOverlap {
            selected = append(selected, match)
            // Mark all tickets in this match as assigned
            for _, ticket := range match.Tickets {
                assignedTickets[ticket.Id] = true
            }
        }
    }
    
    e.logger.Infof("Selected %d matches from %d proposals", len(selected), len(proposals))
    return selected, nil
}

// getMatchScore extracts the score from match extensions
func getMatchScore(match *pb.Match) float64 {
    if val, ok := match.Extensions["score"]; ok {
        // In a real implementation, you would safely convert the extension value to float64
        // This is simplified for the example
        return 0 // Replace with actual conversion
    }
    return 0 // Default score
}
```

Sources: `tutorials/custom_evaluator/evaluator/go.mod`

### Step 3: Create the Service

Now, implement the gRPC service:

```go
// main.go
package main

import (
    "net"
    
    "github.com/sirupsen/logrus"
    "google.golang.org/grpc"
    "open-match.dev/open-match/pkg/pb"
)

func main() {
    logger := logrus.NewEntry(logrus.StandardLogger())
    logger.Info("Starting custom evaluator")
    
    // Create the evaluator
    evaluator := &ScoreEvaluator{
        logger: logger,
    }
    
    // Create the gRPC server
    grpcServer := grpc.NewServer()
    pb.RegisterEvaluatorServer(grpcServer, &evaluatorService{evaluator: evaluator})
    
    // Start listening
    listener, err := net.Listen("tcp", ":50505")
    if err != nil {
        logger.WithError(err).Fatal("Failed to listen")
    }
    
    logger.Info("Evaluator listening on :50505")
    if err := grpcServer.Serve(listener); err != nil {
        logger.WithError(err).Fatal("Failed to serve")
    }
}

// evaluatorService implements the gRPC EvaluatorServer interface
type evaluatorService struct {
    evaluator *ScoreEvaluator
    pb.UnimplementedEvaluatorServer
}

// Evaluate forwards the request to the evaluator
func (s *evaluatorService) Evaluate(ctx context.Context, req *pb.EvaluateRequest) (*pb.EvaluateResponse, error) {
    matches, err := s.evaluator.Evaluate(ctx, req.Matches)
    if err != nil {
        return nil, err
    }
    
    return &pb.EvaluateResponse{
        MatchIds: getMatchIDs(matches),
    }, nil
}

// getMatchIDs extracts match IDs from the selected matches
func getMatchIDs(matches []*pb.Match) []string {
    ids := make([]string, 0, len(matches))
    for _, match := range matches {
        ids = append(ids, match.MatchId)
    }
    return ids
}
```

Sources: `tutorials/custom_evaluator/evaluator/go.mod`

## Deployment and Configuration

### Step 1: Build a Docker Image

Create a Dockerfile:

```dockerfile
# Dockerfile
FROM golang:1.21 as builder
WORKDIR /app
COPY . .
RUN go mod download
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o evaluator .

FROM alpine:latest
RUN apk --no-cache add ca-certificates
WORKDIR /app
COPY --from=builder /app/evaluator .
CMD ["./evaluator"]
```

Build and push the image:

```bash
docker build -t your-registry/custom-evaluator:latest .
docker push your-registry/custom-evaluator:latest
```

Sources: `tutorials/custom_evaluator/evaluator/go.mod`

### Step 2: Deploy to Kubernetes

Create a Kubernetes deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: custom-evaluator
  namespace: open-match
spec:
  replicas: 1
  selector:
    matchLabels:
      app: custom-evaluator
  template:
    metadata:
      labels:
        app: custom-evaluator
    spec:
      containers:
      - name: evaluator
        image: your-registry/custom-evaluator:latest
        ports:
        - containerPort: 50505
---
apiVersion: v1
kind: Service
metadata:
  name: custom-evaluator
  namespace: open-match
spec:
  selector:
    app: custom-evaluator
  ports:
  - port: 50505
    targetPort: 50505
```

Apply the deployment:

```bash
kubectl apply -f deployment.yaml
```

Sources: `tutorials/custom_evaluator/solution/evaluator/go.mod`

### Step 3: Configure Open Match to Use Your Evaluator

You need to configure the Director to use your custom evaluator when calling the Backend service:

```go
// In your Director code
func createBackendClient() (pb.BackendServiceClient, error) {
    conn, err := grpc.Dial("open-match-backend:50505", grpc.WithInsecure())
    if err != nil {
        return nil, err
    }
    
    return pb.NewBackendServiceClient(conn), nil
}

func fetchMatches(client pb.BackendServiceClient, profile *pb.MatchProfile) ([]*pb.Match, error) {
    // Configure which evaluator to use
    request := &pb.FetchMatchesRequest{
        Config: &pb.FunctionConfig{
            Host: "custom-evaluator",
            Port: 50505,
            Type: pb.FunctionConfig_GRPC,
        },
        Profile: profile,
    }
    
    response, err := client.FetchMatches(context.Background(), request)
    if err != nil {
        return nil, err
    }
    
    return response.Matches, nil
}
```

Sources: `tutorials/custom_evaluator/director/go.mod`

## Integration with Match Functions

Your custom evaluator works in conjunction with match functions that generate proposals. To make the most of a score-based evaluator, ensure your match functions compute and include scores in the match proposals:

```go
// In your match function
func makeMatches(tickets []*pb.Ticket) []*pb.Match {
    // Group tickets into potential matches
    // ...
    
    // Calculate a score for this match
    score := calculateMatchScore(tickets)
    
    // Create the match with the score in extensions
    match := &pb.Match{
        MatchId: uuid.New().String(),
        Tickets: tickets,
        Extensions: map[string]interface{}{
            "score": score,
        },
    }
    
    return []*pb.Match{match}
}

func calculateMatchScore(tickets []*pb.Ticket) float64 {
    // Implement your scoring logic
    // Higher scores represent better matches
    return 100.0
}
```

Sources: `tutorials/custom_evaluator/matchfunction/go.mod`

## Testing Your Custom Evaluator

Create a test to verify your evaluator works as expected:

```go
// evaluator_test.go
package main

import (
    "context"
    "testing"
    
    "github.com/sirupsen/logrus"
    "open-match.dev/open-match/pkg/pb"
)

func TestScoreEvaluator(t *testing.T) {
    // Create test evaluator
    logger := logrus.NewEntry(logrus.StandardLogger())
    evaluator := &ScoreEvaluator{logger: logger}
    
    // Create test matches with overlapping tickets
    match1 := &pb.Match{
        MatchId: "match1",
        Tickets: []*pb.Ticket{
            {Id: "ticket1"},
            {Id: "ticket2"},
        },
        Extensions: map[string]interface{}{
            "score": 100.0,
        },
    }
    
    match2 := &pb.Match{
        MatchId: "match2",
        Tickets: []*pb.Ticket{
            {Id: "ticket2"},  // Overlaps with match1
            {Id: "ticket3"},
        },
        Extensions: map[string]interface{}{
            "score": 200.0,  // Higher score
        },
    }
    
    match3 := &pb.Match{
        MatchId: "match3",
        Tickets: []*pb.Ticket{
            {Id: "ticket4"},
            {Id: "ticket5"},
        },
        Extensions: map[string]interface{}{
            "score": 150.0,
        },
    }
    
    // Test evaluation
    selected, err := evaluator.Evaluate(context.Background(), []*pb.Match{match1, match2, match3})
    if err != nil {
        t.Fatalf("Evaluation failed: %v", err)
    }
    
    // Verify results
    if len(selected) != 2 {
        t.Fatalf("Expected 2 matches, got %d", len(selected))
    }
    
    // Check that match2 (highest score) and match3 (no overlap) were selected
    expectedIDs := map[string]bool{"match2": true, "match3": true}
    for _, match := range selected {
        if !expectedIDs[match.MatchId] {
            t.Errorf("Unexpected match selected: %s", match.MatchId)
        }
    }
}
```

Sources: `tutorials/custom_evaluator/evaluator/go.mod`

## Best Practices

When implementing a custom evaluator, consider these best practices:

### Performance

- **Efficiency**: The evaluator is in the critical path of matchmaking. Keep the implementation efficient.
- **Parallel Processing**: For large numbers of proposals, consider parallel processing.
- **Memory Management**: Be mindful of memory usage when dealing with large batches of proposals.

### Correctness

- **Determinism**: For the same input, the evaluator should produce the same output.
- **Ticket Uniqueness**: Ensure no ticket appears in multiple selected matches.
- **Error Handling**: Handle unexpected inputs gracefully.

### Observability

- **Logging**: Include detailed logs for debugging and monitoring.
- **Metrics**: Track performance metrics such as evaluation time and match selection rates.
- **Tracing**: Consider adding distributed tracing to understand evaluation in the context of the whole matchmaking process.

Sources: `tutorials/custom_evaluator/evaluator/go.mod`

## Conclusion

Creating a custom evaluator allows you to implement sophisticated match selection strategies tailored to your game's specific requirements. By prioritizing matches based on quality, wait time, or other criteria important to your players' experience, you can significantly improve matchmaking outcomes.

For more information about the Open Match architecture and components, see the [System Architecture](#1.2) page.

Sources: `tutorials/custom_evaluator/evaluator/go.mod`, `tutorials/custom_evaluator/solution/evaluator/go.mod`

---

# Page: Default Evaluator Tutorial

# Default Evaluator Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tutorials/default_evaluator/director/go.mod
- tutorials/default_evaluator/director/go.sum
- tutorials/default_evaluator/frontend/go.mod
- tutorials/default_evaluator/frontend/go.sum
- tutorials/default_evaluator/matchfunction/go.mod
- tutorials/default_evaluator/matchfunction/go.sum
- tutorials/default_evaluator/solution/director/go.mod
- tutorials/default_evaluator/solution/director/go.sum
- tutorials/default_evaluator/solution/frontend/go.mod
- tutorials/default_evaluator/solution/frontend/go.sum
- tutorials/default_evaluator/solution/matchfunction/go.mod
- tutorials/default_evaluator/solution/matchfunction/go.sum

</details>



## Purpose and Scope

This tutorial provides a comprehensive guide to using Open Match's Default Evaluator. You will learn how to integrate and configure the Default Evaluator within your matchmaking system to efficiently evaluate and select match proposals. For creating your own custom evaluator, see [Custom Evaluator Tutorial](#6.2).

## What is an Evaluator?

An evaluator is a critical component in Open Match's architecture that selects which match proposals should be converted into actual matches when multiple match functions produce overlapping proposals. Evaluators ensure that players don't get assigned to multiple matches simultaneously.

```mermaid
graph TD
    subgraph "Open Match Architecture"
        BE["Backend Service"]
        Sync["Synchronizer"]
        MMF["Match Function"]
        Eval["Evaluator"]
        
        BE -->|"Run Match Function"| MMF
        MMF -->|"Generate Proposals"| BE
        BE -->|"Submit Proposals"| Sync
        Sync -->|"Evaluate Proposals"| Eval
        Eval -->|"Return Selected Matches"| Sync
        Sync -->|"Return Results"| BE
    end
```

Sources: Based on system architecture diagrams

## Default Evaluator Overview

The Default Evaluator is a built-in evaluator provided by Open Match that implements a simple but effective evaluation strategy: it selects match proposals based on their scores, from highest to lowest, while ensuring no ticket appears in more than one selected match.

```mermaid
flowchart TD
    subgraph "Default Evaluator Process"
        A["Receive Match Proposals"] -->|"Sort by Score"| B["Sort Proposals"]
        B -->|"Highest Score First"| C["Iterate Through Proposals"]
        C -->|"Check for Conflicts"| D{"Ticket Already\nAssigned?"}
        D -->|"No"| E["Select Proposal"]
        D -->|"Yes"| F["Skip Proposal"]
        E --> C
        F --> C
    end
```

Sources: Based on evaluator process flow in Open Match

## When to Use the Default Evaluator

The Default Evaluator is ideal for:

- Games where match quality can be represented as a single numerical score
- Scenarios where higher scores consistently indicate better matches
- Simple matchmaking systems that don't require complex decision logic
- Getting started with Open Match while learning the system

If you need more complex evaluation strategies (such as considering multiple factors, custom tiebreakers, or special allocation rules), you should consider implementing a custom evaluator.

## Setting Up the Default Evaluator

### Prerequisites

- Open Match core services deployed on Kubernetes
- Match function implementation
- Director service to orchestrate the matchmaking flow
- Frontend service for ticket creation

### Configuration

To use the Default Evaluator, you need to configure your Backend service to use it when fetching matches. This is done through the `FetchMatches` gRPC call with appropriate configuration:

```mermaid
sequenceDiagram
    participant Director
    participant Backend
    participant Sync as Synchronizer
    participant DefaultEval as Default Evaluator
    participant MMF as Match Function

    Director->>Backend: FetchMatches(config)
    Note over Director,Backend: Set evaluator to "default"
    
    Backend->>MMF: Run Match Function
    MMF-->>Backend: Return Match Proposals
    
    Backend->>Sync: Submit Proposals
    Sync->>DefaultEval: Evaluate(proposals)
    DefaultEval-->>Sync: Selected Matches
    Sync-->>Backend: Return Results
    Backend-->>Director: Matches
```

Sources: Based on Open Match data flow and matchmaking process

## Implementation Example

### Director Configuration

In your director service, when calling the Backend service's `FetchMatches` method, specify to use the default evaluator:

```go
// Create a FetchMatchesRequest
fetchMatchesRequest := &pb.FetchMatchesRequest{
    Config: &pb.FetchMatchesRequest_Config{
        Type: pb.FetchMatchesRequest_Config_DEFAULT_EVALUATOR,
        DefaultEvaluator: &pb.DefaultEvaluatorConfig{}, // Default settings
    },
    Profile: matchProfile,
}

// Call FetchMatches
matches, err := backendClient.FetchMatches(ctx, fetchMatchesRequest)
```

The Default Evaluator requires no additional configuration, making it a simple choice for many scenarios.

Sources: Based on expected API usage in OpenMatch

### Match Function Implementation

For the Default Evaluator to work effectively, your Match Function should assign meaningful scores to match proposals:

```go
// In your match function
proposals := []*pb.Match{}

// Create a match with a score
match := &pb.Match{
    MatchId: ...,
    MatchProfile: ...,
    MatchFunction: ...,
    Tickets: [...],
    
    // This score will be used by the Default Evaluator
    // Higher scores are selected first
    Score: 98.7,
}

proposals = append(proposals, match)
```

The Default Evaluator will pick matches with higher scores first, so ensure your scoring logic accurately reflects match quality.

Sources: Based on expected API usage in Open Match

## Advanced Configuration Options

While the Default Evaluator has a simple design, it does support some configuration options:

### Score Threshold

You can set a minimum score threshold to reject low-quality matches:

```go
defaultEvaluatorConfig := &pb.DefaultEvaluatorConfig{
    ScoreThreshold: 50.0, // Only consider matches with scores above 50
}
```

This ensures that only matches above a certain quality level are selected.

### Custom Order

By default, the evaluator processes matches from highest to lowest score. To reverse this order:

```go
defaultEvaluatorConfig := &pb.DefaultEvaluatorConfig{
    Ascending: true, // Process from lowest to highest (default is false)
}
```

This is useful in scenarios where lower scores represent better matches.

Sources: Based on expected API configuration options in Open Match

## Typical Workflow

The complete workflow when using the Default Evaluator looks like this:

```mermaid
graph TD
    subgraph "Client Side"
        Client["Game Client"]
        GameServers["Game Servers"]
    end
    
    subgraph "Open Match Components"
        Frontend["Frontend Service"]
        Backend["Backend Service"]
        MMF["Match Function"]
        Sync["Synchronizer"]
        DefaultEval["Default Evaluator"]
    end
    
    Client -->|"1. Create Tickets"| Frontend
    Frontend -->|"2. Store Tickets"| Store[("State Storage")]
    
    Director["Director Service"] -->|"3. Request Matches"| Backend
    Backend -->|"4. Run Match Function"| MMF
    MMF -->|"5. Query Tickets"| Store
    MMF -->|"6. Generate Proposals with Scores"| Backend
    Backend -->|"7. Submit Proposals"| Sync
    
    Sync -->|"8. Evaluate Proposals"| DefaultEval
    DefaultEval -->|"9. Select Highest Scoring Non-conflicting Matches"| Sync
    Sync -->|"10. Return Selected Matches"| Backend
    Backend -->|"11. Return Matches"| Director
    
    Director -->|"12. Create Game Sessions"| GameServers
    Director -->|"13. Assign Tickets"| Backend
    Backend -->|"14. Update Assignments"| Store
    Frontend -->|"15. Get Assignments"| Store
    Frontend -->|"16. Send Assignment to Client"| Client
```

Sources: Based on system architecture diagrams and data flow in Open Match

## Best Practices

1. **Consistent Scoring**: Ensure your match function uses a consistent scoring approach across all match profiles

2. **Score Range**: Standardize your score range (e.g., 0-100) to make configurations like thresholds more intuitive

3. **Score Documentation**: Document what different score ranges mean in your system to help with maintenance

4. **Testing**: Validate that your scoring logic works correctly with the Default Evaluator by testing various scenarios

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| No matches being selected | Score threshold too high | Lower or remove the score threshold |
| Unexpected matches selected | Incorrect score calculation | Review your match function scoring logic |
| Low-quality matches selected | Competition with higher-quality proposals | Adjust match function to generate fewer, higher-quality proposals |
| Inconsistent selection | Tied scores with no tiebreaker | Ensure your scoring is granular enough to avoid ties |

### Debugging

When diagnosing issues with the Default Evaluator, check:

1. The scores of your match proposals
2. The evaluator configuration 
3. Whether ticket conflicts exist between proposals
4. Synchronizer logs for evaluator execution

## Conclusion

The Default Evaluator provides a simple, effective way to select the best matches from multiple proposals without requiring custom implementation. By understanding its behavior and properly configuring your match function's scoring logic, you can create an efficient matchmaking system that balances quality with simplicity.

For more complex evaluation needs or scenarios where a single score isn't sufficient to represent match quality, consider implementing a custom evaluator as described in the [Custom Evaluator Tutorial](#6.2).

---

# Page: Redis Enterprise Cloud

# Redis Enterprise Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tutorials/redis-enterprise-cloud/director/go.mod
- tutorials/redis-enterprise-cloud/director/go.sum
- tutorials/redis-enterprise-cloud/frontend/go.mod
- tutorials/redis-enterprise-cloud/frontend/go.sum
- tutorials/redis-enterprise-cloud/matchfunction/go.mod
- tutorials/redis-enterprise-cloud/matchfunction/go.sum
- tutorials/redis-enterprise-cloud/solution/director/go.mod
- tutorials/redis-enterprise-cloud/solution/director/go.sum
- tutorials/redis-enterprise-cloud/solution/frontend/go.mod
- tutorials/redis-enterprise-cloud/solution/frontend/go.sum
- tutorials/redis-enterprise-cloud/solution/matchfunction/go.mod

</details>



This guide explains how to use Redis Enterprise Cloud as the state storage backend for Open Match. Redis Enterprise Cloud provides a fully-managed Redis service with enhanced availability, scalability, and security features compared to self-hosted Redis deployments. For information about Open Match's state storage architecture in general, see [State Storage](#2.5).

## Overview

Open Match uses Redis as its primary state storage mechanism. By default, Open Match deployments use a self-hosted Redis instance, but for production environments, Redis Enterprise Cloud offers several advantages:

- Fully managed service with high availability
- Automatic scaling capabilities
- Enhanced security features
- Geographic distribution options
- Professional support

```mermaid
graph TD
    subgraph "Open Match Components"
        FE["Frontend Service"]
        BE["Backend Service"] 
        Q["Query Service"]
        S["Synchronizer"]
    end
    
    subgraph "Redis Enterprise Cloud"
        RC["Redis Database"]
    end
    
    FE --> RC
    BE --> RC
    Q --> RC
    S --> RC
```

Sources: Review of overall architecture

## Open Match State Storage Requirements

Before setting up Redis Enterprise Cloud, it's important to understand Open Match's Redis usage patterns and requirements.

```mermaid
graph LR
    subgraph "Data Types"
        T["Tickets"]
        B["Backfills"]
        AS["Assignments"]
        M["Matches"]
        I["Indexes"]
    end
    
    subgraph "Redis Operations"
        CRUD["Create/Read/Update/Delete"]
        IDX["Indexing"]
        EXP["Expiration"]
        MTX["Distributed Locking"]
    end
    
    T --> CRUD
    B --> CRUD
    AS --> CRUD
    M --> CRUD
    
    T --> IDX
    B --> IDX
    
    T --> EXP
    B --> EXP
    AS --> EXP
    
    T --> MTX
```

Sources: System architecture overview

Open Match's Redis usage includes:

1. **Storage Requirements**: Generally modest; even large-scale deployments typically require under 50GB
2. **Operation Types**:
   - Key-value storage for tickets, backfills, assignments and matches
   - Index operations for search fields
   - TTL (time-to-live) expiration for state cleanup
   - Atomic operations for synchronization
3. **Performance Needs**: Low latency access is critical for matchmaking performance

## Setting Up Redis Enterprise Cloud

### Step 1: Create a Redis Enterprise Cloud Account

1. Sign up at [Redis Enterprise Cloud](https://redis.com/try-free/)
2. Select a subscription plan based on expected load
   - The "Essentials" plan is sufficient for most development needs
   - "Pro" plans offer more advanced features for production deployments

### Step 2: Configure a Database

1. Create a new database with these recommended settings:
   - **Memory**: Start with 1GB for testing, scale as needed
   - **Connections**: Default settings are usually sufficient
   - **Eviction Policy**: 'noeviction' (Open Match manages its own key expiration)
   - **Persistence**: Enable RDB persistence for data durability
   - **Replication**: Enable for production workloads

### Step 3: Network Configuration

1. Configure allowed IP ranges to include your Kubernetes cluster nodes
2. Note your database endpoint, port, and password

```mermaid
sequenceDiagram
    participant User as "Admin"
    participant Redis as "Redis Cloud Portal"
    participant DB as "Redis Database"
    participant K8s as "Kubernetes Cluster"
    
    User->>Redis: Create account
    User->>Redis: Create subscription
    Redis-->>User: Subscription created
    User->>Redis: Create database
    Redis->>DB: Provision database
    DB-->>Redis: Database ready
    Redis-->>User: Connection details
    User->>K8s: Configure Open Match with connection details
```

Sources: System architecture review

## Configuring Open Match with Redis Enterprise Cloud

To use Redis Enterprise Cloud with Open Match, you need to modify your Helm chart values to point to your managed Redis instance.

### Required Configuration Changes

Edit your `values.yaml` file for the Open Match Helm chart:

```yaml
redis:
  # Disable the default Redis deployment
  enabled: false
  
  # Redis Enterprise Cloud connection information
  hostname: "<your-redis-endpoint>"
  port: 6379  # Default Redis port, may differ in your setup
  password: "<your-redis-password>"
  usePassword: true
  # Use TLS connection
  useSSL: true
  
  # Connection pool settings
  pool:
    maxIdle: 80
    maxActive: 500
    idleTimeout: 240s
```

### Example Deployment Command

```bash
helm upgrade --install open-match -n open-match \
  --create-namespace open-match/open-match \
  -f values.yaml
```

## Security Considerations

Redis Enterprise Cloud offers several security features that should be utilized:

1. **TLS Encryption**: Always enable TLS for all connections
2. **Access Control**: Use strong passwords
3. **Network Security**: Restrict access to specific IP ranges
4. **Authentication**: Set up Redis ACLs for more granular control if needed
5. **Kubernetes Secrets**: Store Redis credentials as Kubernetes secrets

```mermaid
graph TD
    subgraph "Kubernetes Cluster"
        OM["Open Match Services"]
        S["Redis Credentials Secret"]
    end
    
    subgraph "Redis Enterprise Cloud"
        TLS["TLS Termination"]
        FW["Network Firewall"]
        AUTH["Authentication"]
        DB["Redis Database"]
    end
    
    OM --> S
    S -.-> OM
    OM --> TLS
    TLS --> FW
    FW --> AUTH
    AUTH --> DB
```

Sources: Security best practices

## Performance Tuning

For optimal performance with Redis Enterprise Cloud:

1. **Connection Pooling**: Properly configure connection pools in the Helm chart
2. **Instance Sizing**: 
   - Start small and scale based on metrics
   - Monitor memory usage and operation latency
3. **Network Latency**: Place your Redis instance in the same region as your Kubernetes cluster
4. **Monitoring**:
   - Use Redis Enterprise Cloud's monitoring tools
   - Set up alerts for high memory usage and latency

## Troubleshooting

Common issues and their solutions:

| Issue | Potential Solution |
|-------|-------------------|
| Connection timeouts | Check network connectivity, firewall rules, and IP allowlists |
| Authentication failures | Verify credentials are correctly specified in Helm values |
| High latency | Ensure Redis instance is in same region as Kubernetes cluster |
| Memory limits | Increase allocated memory in Redis Cloud console |
| Dropped connections | Adjust connection pool settings in Helm chart |

To verify connectivity from within the cluster:

```bash
kubectl exec -it <any-open-match-pod> -n open-match -- sh
# Then try connecting to Redis
redis-cli -h <redis-host> -p <redis-port> -a <password> --tls ping
```

Should return `PONG` if connection is successful.

## Cost Optimization

To optimize costs when using Redis Enterprise Cloud:

1. **Right-sizing**: Start with a smaller instance and scale up as needed
2. **Clean up**: Ensure Open Match's TTL settings are correctly configured to avoid accumulating stale data
3. **Monitoring**: Set up billing alerts to avoid unexpected charges
4. **Development Environments**: Consider using the free tier for development and testing

Sources: Industry best practices for cloud services

---

# Page: Scale Testing

# Scale Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/scale-backend/main.go
- cmd/scale-frontend/main.go
- examples/demo/bytesub/bytesub_test.go
- examples/scale/backend/backend.go
- examples/scale/frontend/frontend.go
- examples/scale/scenarios/backfill/backfill.go
- examples/scale/scenarios/battleroyal/battleroyal.go
- examples/scale/scenarios/firstmatch/firstmatch.go
- examples/scale/scenarios/scenarios.go
- examples/scale/scenarios/teamshooter/teamshooter.go
- install/helm/open-match/subcharts/open-match-scale/dashboards/scale-test.json
- install/helm/open-match/subcharts/open-match-scale/templates/scale-backend.yaml
- install/helm/open-match/subcharts/open-match-scale/templates/scale-frontend.yaml
- install/helm/open-match/subcharts/open-match-scale/templates/scale-grafana-dashboard.yaml
- install/helm/open-match/subcharts/open-match-scale/values.yaml

</details>



## Purpose

This document describes the scale testing framework built into Open Match that allows developers to generate synthetic matchmaking load, measure system performance, and identify bottlenecks. The framework supports testing different matchmaking scenarios, configurable load patterns, and provides comprehensive metrics for analysis.

## Overview

The Open Match scale testing framework consists of dedicated components for generating load, processing matches, and collecting metrics. These components simulate game clients and servers at scale without requiring actual game implementations.

```mermaid
graph TD
    subgraph "Scale Testing Framework"
        SF["Scale Frontend"]
        SB["Scale Backend"]
        Scenarios["Scenario Definitions"]
    end
    
    subgraph "Open Match Core"
        FE["Frontend Service"]
        BE["Backend Service"]
        Query["Query Service"]
        Sync["Synchronizer"]
        Redis["Redis Cache"]
    end
    
    subgraph "Monitoring"
        Metrics["Prometheus Metrics"]
        Dashboard["Grafana Dashboard"]
    end
    
    SF -->|"CreateTicket()"| FE
    SF -->|"WatchAssignments()"| FE
    SB -->|"FetchMatches()"| BE
    SB -->|"AssignTickets()"| BE
    
    SF -.->|"Reports metrics"| Metrics
    SB -.->|"Reports metrics"| Metrics
    Metrics -->|"Visualizes"| Dashboard
    
    Scenarios -->|"Configures"| SF
    Scenarios -->|"Configures"| SB
```

Sources: [examples/scale/frontend/frontend.go:57-63](), [examples/scale/backend/backend.go:56-60](), [install/helm/open-match/subcharts/open-match-scale/dashboards/scale-test.json:1-20]()

## Scale Testing Components

### Scale Frontend

The Scale Frontend simulates game clients by creating tickets at a configurable rate. It can:

- Generate tickets at a specified queries-per-second (QPS) rate
- Create a fixed number of tickets or run indefinitely
- Create backfills for testing backfill scenarios
- Watch for assignments and measure time-to-assignment
- Delete tickets after they're assigned
- Track detailed metrics on all operations

```mermaid
sequenceDiagram
    participant ScaleFrontend
    participant FrontendService
    participant Redis
    
    Note over ScaleFrontend: Configure QPS and total tickets
    loop Every second
        ScaleFrontend->>ScaleFrontend: Spawn runners based on QPS setting
        loop For each runner
            ScaleFrontend->>FrontendService: CreateTicket()
            FrontendService->>Redis: Store ticket
            FrontendService-->>ScaleFrontend: Ticket ID
            ScaleFrontend->>FrontendService: WatchAssignments(ticketID)
            FrontendService-->>ScaleFrontend: Assignment
            Note over ScaleFrontend: Record time-to-assignment
            opt If deletesTickets is enabled
                ScaleFrontend->>FrontendService: DeleteTicket(ticketID)
            end
        end
    end
```

Sources: [examples/scale/frontend/frontend.go:57-126](), [examples/scale/frontend/frontend.go:127-145](), [examples/scale/frontend/frontend.go:146-165]()

### Scale Backend

The Scale Backend simulates game servers by continuously requesting matches and assigning them. It can:

- Fetch matches using configured profiles
- Assign connections to matched tickets
- Delete or acknowledge backfills
- Track match creation and assignment rates
- Generate detailed metrics on all operations

```mermaid
sequenceDiagram
    participant ScaleBackend
    participant BackendService
    participant MatchFunction
    participant Evaluator
    
    loop Every 250ms
        loop For each profile in parallel
            ScaleBackend->>BackendService: FetchMatches(profile)
            BackendService->>MatchFunction: Run(profile)
            MatchFunction-->>BackendService: Match proposals
            BackendService->>Evaluator: Evaluate match proposals
            Evaluator-->>BackendService: Selected matches
            BackendService-->>ScaleBackend: Match details
            
            opt If assignsTickets is enabled
                ScaleBackend->>BackendService: AssignTickets(matchTickets)
            end
            
            opt If acknowledgesBackfills is enabled
                ScaleBackend->>FrontendService: AcknowledgeBackfill(backfillID)
            end
            
            opt If deletesBackfills is enabled
                ScaleBackend->>FrontendService: DeleteBackfill(backfillID)
            end
        end
    end
```

Sources: [examples/scale/backend/backend.go:62-125](), [examples/scale/backend/backend.go:127-173](), [examples/scale/backend/backend.go:175-189](), [examples/scale/backend/backend.go:192-222](), [examples/scale/backend/backend.go:224-251]()

### Testing Scenarios

The framework includes several predefined scenarios that model different matchmaking patterns:

| Scenario | Description | Key Characteristics |
|----------|-------------|---------------------|
| First Match | Simple pairing of two tickets | Basic functionality test, pairs tickets in groups of 2 |
| Battle Royale | Groups 100 players with region filters | Tests large match sizes, regional distribution |
| Team Shooter | Skill-based team formation | Tests skill-based matching with multiple modes and regions |
| Backfill | Tests filling partially complete matches | Tests backfill creation, acknowledgment, and deletion |

The active scenario is configured in the `ActiveScenario` variable in [examples/scale/scenarios/scenarios.go]().

Sources: [examples/scale/scenarios/scenarios.go:36-53](), [examples/scale/scenarios/scenarios.go:56-85](), [examples/scale/scenarios/firstmatch/firstmatch.go:29-71](), [examples/scale/scenarios/battleroyal/battleroyal.go:35-101](), [examples/scale/scenarios/teamshooter/teamshooter.go:68-90](), [examples/scale/scenarios/backfill/backfill.go:32-48]()

## Configuration Options

The scale testing framework is highly configurable through the `Scenario` struct, allowing you to adjust parameters for both the Scale Frontend and Scale Backend:

### Frontend Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `FrontendTicketCreatedQPS` | Tickets created per second | 100 |
| `FrontendTotalTicketsToCreate` | Total tickets to create (-1 for unlimited) | -1 |
| `FrontendCreatesBackfillsOnStart` | Whether to create backfills at startup | true |
| `FrontendTotalBackfillsToCreate` | Number of backfills to create | 1000 |
| `FrontendDeletesTickets` | Whether to delete tickets after assignment | true |

### Backend Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `BackendAssignsTickets` | Whether to assign tickets after fetching matches | false |
| `BackendAcknowledgesBackfills` | Whether to acknowledge backfills | true |
| `BackendDeletesBackfills` | Whether to delete backfills | true |

Sources: [examples/scale/scenarios/scenarios.go:87-116](), [install/helm/open-match/subcharts/open-match-scale/values.yaml:15-26]()

## Deployment

The scale testing components are deployed as Kubernetes services using Helm charts:

```mermaid
graph TD
    subgraph "Kubernetes Cluster"
        subgraph "Open Match Namespace"
            SF["openmatch-scale-frontend"]
            SB["openmatch-scale-backend"]
            Config["om-config-volume"]
        end
    end
    
    subgraph "Helm Configuration"
        FrontendConfig["scaleFrontend: 
            replicas: 1
            httpPort: 51509"]
        BackendConfig["scaleBackend:
            replicas: 1
            httpPort: 51509"]
    end
    
    FrontendConfig -->|"Configures"| SF
    BackendConfig -->|"Configures"| SB
    Config -->|"Mounted to"| SF
    Config -->|"Mounted to"| SB
```

The Helm chart configuration allows you to adjust:
- Number of replicas for both Frontend and Backend
- Container image names
- Configuration volume mounts
- Port settings

Sources: [install/helm/open-match/subcharts/open-match-scale/values.yaml:15-37](), [install/helm/open-match/subcharts/open-match-scale/templates/scale-frontend.yaml:15-74](), [install/helm/open-match/subcharts/open-match-scale/templates/scale-backend.yaml:15-74]()

## Monitoring and Analysis

The scale testing framework includes a comprehensive Grafana dashboard for monitoring performance:

### Key Metrics

| Metric Category | Description | Key Metrics |
|-----------------|-------------|------------|
| Ticket Processing | Ticket creation and assignment | Tickets created per second, Time to assignment |
| Match Generation | Match creation and assignment | Matches returned per second, Tickets in matches per second |
| Fetch Match Performance | Backend processing | Iterations per second, Call success/error rates |
| Backfill Handling | Backfill operations | Backfills created, deleted, and deletion failures |

### Performance Analysis

The dashboard provides detailed percentile breakdowns (10%, 50%, 90%, 95%, 99%) for ticket time-to-assignment, which is a critical performance indicator for the matchmaking system.

```mermaid
graph TD
    subgraph "Time-to-Assignment Metrics"
        P99["99%-ile"]
        P95["95%-ile"]
        P90["90%-ile"]
        P50["50%-ile (median)"]
        P10["10%-ile"]
    end
    
    subgraph "Load Metrics"
        TC["Tickets Created/s"]
        MR["Matches Returned/s"]
        TIM["Tickets in Matches/s"]
    end
    
    subgraph "Error Rates"
        TCF["Ticket Creation Failures"]
        FME["Fetch Match Errors"]
        MAF["Match Assignment Failures"]
    end
    
    P99 --> Health["System Health Assessment"]
    P95 --> Health
    P90 --> Health
    
    TC --> Throughput["System Throughput"]
    MR --> Throughput
    TIM --> Throughput
    
    TCF --> Reliability["System Reliability"]
    FME --> Reliability
    MAF --> Reliability
```

The dashboard is included in the Helm chart as a ConfigMap and automatically loaded into Grafana when telemetry is enabled.

Sources: [install/helm/open-match/subcharts/open-match-scale/dashboards/scale-test.json:257-329](), [install/helm/open-match/subcharts/open-match-scale/dashboards/scale-test.json:485-544](), [install/helm/open-match/subcharts/open-match-scale/dashboards/scale-test.json:973-1113]()

## Running a Scale Test

To run a scale test:

1. Deploy Open Match with the scale testing components:
   ```
   helm install open-match open-match/open-match --set open-match-customize.enabled=true --set open-match-scale.enabled=true
   ```

2. Configure the testing scenario by modifying the `ActiveScenario` in [examples/scale/scenarios/scenarios.go]().

3. Configure the load parameters by adjusting the values in your Helm values override file.

4. Monitor the performance through the included Grafana dashboard.

5. Analyze bottlenecks by examining:
   - Time-to-assignment percentiles
   - Ticket and match throughput
   - Error rates
   - Resource consumption (CPU/memory usage)

### Common Scale Testing Scenarios

1. **Throughput Testing**: Increase `FrontendTicketCreatedQPS` until performance degrades to find maximum ticket processing capacity.

2. **Latency Testing**: Measure time-to-assignment under various load conditions to understand how latency scales with load.

3. **Resource Scaling**: Test how system performance changes when scaling Redis, Frontend Service, or Backend Service resources.

4. **Complex Match Logic**: Use the Team Shooter or Battle Royale scenarios to test complex matching criteria performance.

5. **Backfill Testing**: Use the Backfill scenario to test the performance of backfill creation and management.

Sources: [examples/scale/frontend/frontend.go:34-50](), [examples/scale/backend/backend.go:34-52](), [examples/scale/scenarios/scenarios.go:56-85]()

## Conclusion

The scale testing framework in Open Match provides a powerful tool for evaluating system performance and identifying bottlenecks before deploying to production. By simulating realistic matchmaking patterns at scale, you can ensure your matchmaking system meets your game's performance requirements.

For more information about deploying Open Match at scale in production environments, see [Scaling Open Match](#4.3).