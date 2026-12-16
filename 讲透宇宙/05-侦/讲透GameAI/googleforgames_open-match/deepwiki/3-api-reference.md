<!-- source: DeepWiki mcp.deepwiki.com · repo googleforgames/open-match · page 3 API Reference · fetched 2026-11-12 -->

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

