<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 7 Multiplayer · fetched 2026-11-12 -->

# Multiplayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_leaderboard_test.go
- server/api_test.go
- server/console_config.go
- server/match_common.go
- server/match_handler.go
- server/match_registry.go
- server/match_registry_test.go
- server/matchmaker.go
- server/matchmaker_process.go
- server/matchmaker_test.go
- server/pipeline_match.go
- server/runtime_go_match_core.go
- server/runtime_javascript_match_core.go
- server/runtime_lua_match_core.go
- server/runtime_test.go

</details>



This page documents Nakama's multiplayer system, which provides real-time multiplayer gameplay, matchmaking, and match management. Nakama supports both authoritative (server-driven) and relayed (client-driven) multiplayer models.

For detailed information on specific subsystems, see the following child pages:
- [Matches](#7.1) — Authoritative match system, match handlers, lifecycle management, and custom match logic.
- [Matchmaker](#7.2) — Player matchmaking, ticket system, custom matching logic, and performance metrics.
- [Realtime Chat](#7.3) — Channel-based messaging, chat rooms, direct messages, and message history.
- [Parties](#7.4) — Social party system, party management, join requests, and party-based matchmaking.

---

## System Overview

Nakama's multiplayer system is composed of several core subsystems implemented as concrete types and interfaces. The architecture bridges the high-level multiplayer business logic with the underlying language runtimes and the real-time message pipeline.

**Diagram: Multiplayer System Architecture and Code Entities**

```mermaid
graph TD
    subgraph "Client_Layer"
        Client["Game_Client"]
    end

    subgraph "API_Gateway_Layer"
        WS["WebSocket_Handler"]
    end

    subgraph "Core_Server_Layer"
        Pipeline["Pipeline_(server/pipeline_match.go)"]
    end

    subgraph "Multiplayer_Business_Logic"
        MatchRegistry["MatchRegistry_(server/match_registry.go)"]
        MatchHandler["MatchHandler_(server/match_handler.go)"]
        Matchmaker["Matchmaker_(server/matchmaker.go)"]
    end

    subgraph "Runtime_Cores"
        LuaCore["RuntimeLuaMatchCore_(server/runtime_lua_match_core.go)"]
        JsCore["RuntimeJavaScriptMatchCore_(server/runtime_javascript_match_core.go)"]
        GoCore["RuntimeGoMatchCore_(server/runtime_go_match_core.go)"]
    end

    Client -- "Realtime_Msgs" --> WS
    WS -- "Envelope" --> Pipeline
    Pipeline -- "Match_Management" --> MatchRegistry
    Pipeline -- "Matchmaking" --> Matchmaker
    MatchRegistry -- "Match_Lifecycle" --> MatchHandler
    MatchHandler -- "Game_Logic" --> LuaCore
    MatchHandler -- "Game_Logic" --> JsCore
    MatchHandler -- "Game_Logic" --> GoCore
```

**Key Code Entities:**

| System Component | Code Entity / File | Role |
| :--- | :--- | :--- |
| **Match Registry** | `MatchRegistry` [server/match_registry.go:87-126]() | Tracks all active matches and manages their lifecycle across the cluster. |
| **Match Handler** | `MatchHandler` [server/match_handler.go:79-116]() | Manages the execution loop and state for a single authoritative match. |
| **Matchmaker** | `Matchmaker` [server/matchmaker.go:175-192]() | Processes matchmaking tickets and pairs compatible players. |
| **Runtime Cores** | `RuntimeMatchCore` [server/match_handler.go:87-87]() | Interface for language-specific match logic (Lua, JS, Go). |

Sources:
- [server/match_registry.go:87-126]()
- [server/match_handler.go:79-116]()
- [server/matchmaker.go:175-192]()
- [server/pipeline_match.go:31-31]()

---

## Match Types

Nakama distinguishes between two primary match modes:

1.  **Authoritative Matches**: These matches execute server-side logic via the `RuntimeMatchCore`. The server maintains the state and processes inputs every tick. For details, see [Matches](#7.1).
2.  **Relayed Matches**: The server acts only as a message relay between clients. There is no server-side state or logic execution. These are managed via `StreamModeMatchRelayed` [server/pipeline_match.go:31-31]().

Sources:
- [server/pipeline_match.go:31-31]()
- [server/match_registry.go:102-103]()

---

## Match Registry and Lifecycle

The `MatchRegistry` is responsible for match discovery and management. It provides functions to `CreateMatch` [server/match_registry.go:89-89](), `ListMatches` [server/match_registry.go:103-103](), and handle player `JoinAttempt` [server/match_registry.go:110-110]() requests.

**Diagram: Match Registry Code Structure**

```mermaid
classDiagram
    class MatchRegistry {
        <<interface>>
        +CreateMatch()
        +JoinAttempt()
        +SendData()
        +ListMatches()
    }
    class LocalMatchRegistry {
        -matches MapOf_uuid_MatchHandler
        -indexWriter bluge_Writer
        +processLabelUpdates()
    }
    class MatchHandler {
        -inputCh chan_MatchDataMessage
        -tick int64
        +Stop()
    }
    MatchRegistry <|-- LocalMatchRegistry
    LocalMatchRegistry "1" *-- "many" MatchHandler : manages
```

Each authoritative match runs in its own `MatchHandler` goroutine, which processes messages from an `inputCh` [server/match_handler.go:101-101]() and executes the `MatchLoop` [server/runtime_go_match_core.go:176-176]() based on the configured `tickRate`.

Sources:
- [server/match_registry.go:87-149]()
- [server/match_handler.go:79-116]()
- [server/match_handler.go:179-202]()

---

## Matchmaker

The `Matchmaker` subsystem allows players to find each other using a ticket-based system. Players call `Add` [server/matchmaker.go:181-181]() to submit a `MatchmakerEntry` [server/matchmaker.go:67-76]() containing their properties and requirements.

- **Tickets**: A unique string representing a matchmaking request.
- **Properties**: String or numeric metadata used for filtering (e.g., skill level, region).
- **Queries**: A Bluge-based query string used to define who a player wants to match with.

The matchmaker periodically runs a `Process` loop to find groups of tickets that satisfy each other's requirements. For details, see [Matchmaker](#7.2).

Sources:
- [server/matchmaker.go:67-114]()
- [server/matchmaker.go:175-192]()
- [server/matchmaker_test.go:46-56]()

---

## Real-time Messaging and Parties

Multiplayer features are integrated with Nakama's real-time communication layers:

- **Realtime Chat**: Provides the infrastructure for `rtapi.Envelope` delivery across channels and direct messages. For details, see [Realtime Chat](#7.3).
- **Parties**: A social grouping system that allows players to form a `Party` before entering the matchmaker together. For details, see [Parties](#7.4).

Sources:
- [server/pipeline_match.go:38-47]()
- [server/matchmaker.go:71-71]()
- [server/match_registry.go:121-121]()

---

