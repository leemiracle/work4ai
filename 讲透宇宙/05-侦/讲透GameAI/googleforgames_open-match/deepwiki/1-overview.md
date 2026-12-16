<!-- source: DeepWiki mcp.deepwiki.com · repo googleforgames/open-match · page 1 Overview · fetched 2026-11-12 -->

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

