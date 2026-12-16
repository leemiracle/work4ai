<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 2 Server Core · fetched 2026-11-12 -->

# Server Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- console/ui.go
- main.go
- migrate/migrate.go
- migrate/sql/20180805174141-tournaments.sql
- migrate/sql/20201005180855-console.sql
- migrate/sql/20210416090601-purchase.sql
- server/api.go
- server/config.go
- server/console.go
- server/db.go
- server/logger.go

</details>



The Server Core is the foundation of the Nakama server that manages configuration, initialization, session handling, and request processing. This document covers the essential components and processes that make up the core server architecture. For details about runtime code execution, see Runtime Environment, and for API details, see API and Protocol.

## Core Architecture

The Nakama server core consists of several key components that work together to provide the foundation for all server functionality. At a high level, the server follows a component-based architecture with clear separation of concerns.

```mermaid
graph TD
    subgraph "Nakama Server Core"
        Config["Config System (server/config.go:36-62)"]
        API["API Server (server/api.go:74-97)"]
        Console["Console Server (server/console.go:76-108)"]
        SessionReg["Session Registry (server/session_registry.go:29-183)"]
        Tracker["Presence Tracker (server/tracker.go:30-172)"]
        MsgRouter["Message Router (server/message_router.go:16-150)"]
        Pipeline["Request Pipeline (server/pipeline.go:27-189)"]
        Runtime["Runtime Environment (server/runtime.go)"]
    end

    Client["Game Clients"] --> API
    Admin["Admin Console"] --> Console
    
    Config --> API
    Config --> Console
    Config --> Runtime
    
    API --> SessionReg
    API --> Pipeline
    API --> Tracker
    
    Pipeline --> Runtime
    Pipeline --> MsgRouter
    
    MsgRouter --> SessionReg
    Tracker --> SessionReg
    
    DB[(Database)] <--> API
    DB <--> Console
    DB <--> Runtime
```

**Sources:** [server/config.go:34-60](), [main.go:66-140](), [server/api.go:72-94]()

---

## Configuration System

The configuration system is a fundamental part of the server core that manages all server settings. It abstracts details of loading configuration from files, environment variables, and command-line arguments, and provides a unified interface for other components.

### Configuration Interface

The `Config` interface defines accessor methods for various parts of the configuration, such as session settings, database, metrics, runtime, and more.

```mermaid
classDiagram
    class Config {
        <<interface>>
        +GetName() string
        +GetDataDir() string
        +GetShutdownGraceSec() int
        +GetLogger() *LoggerConfig
        +GetMetrics() *MetricsConfig
        +GetSession() *SessionConfig
        +GetSocket() *SocketConfig
        +GetDatabase() *DatabaseConfig
        +GetSocial() *SocialConfig
        +GetRuntime() *RuntimeConfig
        +GetMatch() *MatchConfig
        +GetTracker() *TrackerConfig
        +GetConsole() *ConsoleConfig
        +GetLeaderboard() *LeaderboardConfig
        +GetMatchmaker() *MatchmakerConfig
        +GetIAP() *IAPConfig
        +GetGoogleAuth() *GoogleAuthConfig
        +GetSatori() *SatoriConfig
        +GetStorage() *StorageConfig
        +GetMFA() *MFAConfig
        +GetParty() *PartyConfig
        +GetLimit() int
        +Clone() (Config, error)
        +GetRuntimeConfig() (runtime.Config, error)
    }

    class config {
        -Name string
        -Config []string
        -ShutdownGraceSec int
        -Datadir string
        -Logger *LoggerConfig
        -Metrics *MetricsConfig
        -Session *SessionConfig
        -Socket *SocketConfig
        -Database *DatabaseConfig
        -Social *SocialConfig
        -Runtime *RuntimeConfig
        -Match *MatchConfig
        -Tracker *TrackerConfig
        -Console *ConsoleConfig
        -Leaderboard *LeaderboardConfig
        -Matchmaker *MatchmakerConfig
        -IAP *IAPConfig
        -GoogleAuth *GoogleAuthConfig
        -Satori *SatoriConfig
        -Storage *StorageConfig
        -MFA *MFAConfig
        -Party *PartyConfig
        -Limit int
    }

    Config <|.. config
```

### Configuration Loading Process

Configuration loading involves multiple steps to assemble the final configuration used by the server:

1. **Parse command-line arguments** to identify any configuration files.
2. **Load default config values** by creating a new config object.
3. **Read and parse configuration files** in YAML format, merging them.
4. **Override configurations with command-line arguments**.
5. **Manage runtime environment variables** with precedence handling.
6. **Validate the final configuration**, ensuring required parameters are present and valid.

```mermaid
sequenceDiagram
    participant Main
    participant ParseArgs
    participant NewConfig
    participant ValidateConfig
    
    Main->>ParseArgs: Parse arguments (server/config.go:64-133)
    ParseArgs->>NewConfig: Create default config
    ParseArgs->>ParseArgs: Load from config files and merge
    ParseArgs->>ParseArgs: Override with CLI args
    ParseArgs-->>Main: Return final config object
    Main->>ValidateConfig: Validate config for correctness (server/config.go:135-430)
    ValidateConfig-->>Main: Return validation warnings (if any)
```

**Sources:** [server/config.go:34-133](), [server/config.go:134-430](), [main.go:137-139]()

For comprehensive details on all configuration options, environment variables, and validation rules, see the child page [Configuration](#2.1).

---

## Server Lifecycle

The server lifecycle encompasses the entire journey of Nakama's runtime, including startup, operation, and graceful shutdown.

### Startup Sequence

The startup procedure is a carefully ordered sequence that initializes the Nakama server:

1. Parse and validate the configuration.
2. Set up logging systems based on configuration.
3. Establish database connections and verify/migrate schema.
4. Initialize core server components such as metrics, session registry, trackers, and caches.
5. Initialize the runtime environment for server-side logic.
6. Start API and Console servers with associated listeners.
7. Register OS signal handlers for lifecycle events like shutdown.

```mermaid
sequenceDiagram
    participant Main
    participant Config
    participant DB
    participant Services
    participant Runtime
    participant API
    participant Console
    
    Main->>Config: Parse and validate config (main.go:140-142)
    Main->>DB: Connect to database and check migrations (main.go:159-175)
    Main->>Services: Initialize core services (main.go:181-192)
    Main->>Runtime: Initialize runtime modules (main.go:193-203)
    Main->>API: Start API server (main.go:204-234)
    Main->>Console: Start Console server (main.go:235-270)
    Main->>Main: Wait for termination signal (main.go:271-288)
```

### Graceful Shutdown

Nakama implements a graceful shutdown procedure triggered by system signals, ensuring server components can clean up and close connections properly:

1. Receive termination signal from OS (SIGINT, SIGTERM).
2. Begin shutdown handlers, refusing new requests.
3. Notify and close sessions in registries.
4. Stop API and Console servers.
5. Stop auxiliary services (matchmaker, runtime, trackers).
6. Exit process cleanly.

```mermaid
sequenceDiagram
    participant OS
    participant Main
    participant Handler
    participant SessionRegistry
    participant Components
    
    OS->>Main: Send SIGINT/SIGTERM
    Main->>Handler: Trigger shutdown procedures (main.go:245-265)
    Handler->>SessionRegistry: Notify matches and sessions to terminate
    Handler->>Components: Stop API, Console, Matchmaker, Tracker (main.go, server/api.go, server/console.go)
    Main->>Main: Exit process
```

For detailed lifecycle management including signal handling and shutdown sequencing, see the child page [Server Lifecycle](#2.2).

**Sources:** [main.go:137-288](), [server/api.go:335-344](), [server/console.go:488-496]()

---

## Request Processing Pipeline

The request pipeline is critical to handling incoming real-time API (RTAPI) requests received via WebSocket sessions.

### Pipeline Structure

The pipeline processes requests through a set of staged handlers:

1. Identify the message type from the API envelope.
2. Execute any registered "before" hooks coded in runtime modules to pre-process requests.
3. Call the appropriate message handler function.
4. Execute any registered "after" hooks post-processing.
5. Return the final response or error.

```mermaid
flowchart TD
    Client["Client"] --> Session["Session"]
    Session --> Pipeline["Pipeline.ProcessRequest (server/pipeline.go)"]
    
    subgraph "Pipeline Processing"
        Identify["Identify Message Type"]
        BeforeHook["Execute Before Hook (if any)"]
        Handler["Execute Message Handler"]
        AfterHook["Execute After Hook (if any)"]
    end
    
    Pipeline --> Identify
    Identify --> BeforeHook
    BeforeHook --> Handler
    Handler --> AfterHook
    AfterHook --> Response["Send Response"]
    
    Response --> Session
    Session --> Client
```

### Request Handlers

The pipeline routes messages to handlers according to message types such as:

| Message Type  | Handler Function         | Description                      |
|---------------|--------------------------|---------------------------------|
| ChannelJoin   | `channelJoin`            | Join a chat channel             |
| ChannelLeave  | `channelLeave`           | Leave a chat channel            |
| MatchCreate   | `matchCreate`            | Create a new game match         |
| MatchJoin     | `matchJoin`              | Join an existing match          |
| MatchDataSend | `matchDataSend`          | Send data to a match            |
| MatchmakerAdd | `matchmakerAdd`          | Add player to matchmaking       |
| MatchmakerRemove | `matchmakerRemove`     | Remove player from matchmaking  |
| Rpc           | `rpc`                    | Execute an RPC function         |
| StatusUpdate  | `statusUpdate`           | Update user status              |
| PartyCreate   | `partyCreate`            | Create a social party           |
| PartyJoin     | `partyJoin`              | Join a party                   |
| PartyLeave    | `partyLeave`             | Leave a party                  |
| PartyPromote  | `partyPromote`           | Promote party member           |
| PartyAccept   | `partyAccept`            | Accept party membership request|
| PartyRemove   | `partyRemove`            | Remove party member            |
| PartyClose    | `partyClose`             | Close a party                  |
| PartyJoinRequestList | `partyJoinRequestList`| List party join requests     |
| PartyMatchmakerAdd | `partyMatchmakerAdd`  | Add party to matchmaker        |
| PartyMatchmakerRemove | `partyMatchmakerRemove`| Remove party from matchmaker|
| PartyDataSend | `partyDataSend`          | Send data in a party           |

**Sources:** [server/pipeline.go:63-145]()

---

## Session Management

The session management system handles client connections (especially WebSocket), session state, message delivery, and session lifecycle.

### Session Registry

The `SessionRegistry` interface manages active sessions offering add, remove, get, and broadcast functionalities.

```mermaid
classDiagram
    class SessionRegistry {
        <<interface>>
        +Stop()
        +Count() int
        +Get(sessionID uuid.UUID) Session
        +Add(session Session)
        +Remove(sessionID uuid.UUID)
        +Disconnect(ctx, sessionID, ban, reason) error
        +SingleSession(ctx, tracker, userID, sessionID)
        +Range(fn func(Session) bool)
    }
    
    class LocalSessionRegistry {
        -sessions map[uuid.UUID]Session
        -sessionCount int
        -metrics Metrics
        +Stop()
        +Count() int
        +Get(sessionID uuid.UUID) Session
        +Add(session Session)
        +Remove(sessionID uuid.UUID)
        +Disconnect(ctx, sessionID, ban, reason) error
        +SingleSession(ctx, tracker, userID, sessionID)
        +Range(fn func(Session) bool)
    }
    
    class Session {
        <<interface>>
        +Logger() *zap.Logger
        +ID() uuid.UUID
        +UserID() uuid.UUID
        +Username() string
        +Vars() map[string]string
        +Expiry() int64
        +ClientIP() string
        +ClientPort() string
        +Lang() string
        +Context() context.Context
        +Format() SessionFormat
        +Send(envelope, reliable) error
        +SendBytes(payload, reliable) error
        +Close(msg, reason, envelopes...)
    }
    
    SessionRegistry <|.. LocalSessionRegistry
    LocalSessionRegistry o-- Session
```

### WebSocket Sessions

WebSocket sessions encapsulate the real-time client connection, handling authentication, message reception, sending, and ping/pong health checks.

```mermaid
sequenceDiagram
    participant Client
    participant WSAcceptor
    participant Session
    participant Pipeline
    participant Registry
    
    Client->>WSAcceptor: Connect via WebSocket
    WSAcceptor->>WSAcceptor: Authenticate Client
    WSAcceptor->>Session: Create Session Object
    WSAcceptor->>Registry: Register Session
    WSAcceptor->>Session: Start Consuming Messages
    
    loop While connection active
        Client->>Session: Send message
        Session->>Session: Parse and validate message
        Session->>Pipeline: Pass message for processing
        Pipeline-->>Session: Response message
        Session-->>Client: Send response
    end
    
    Note over Session: Periodically ping/pong to maintain connection
    
    Client->>Session: Disconnect
    Session->>Registry: Remove Session
```

**Sources:** [server/session_registry.go:29-183](), [server/socket_ws.go:29-137](), [server/session_ws.go:77-519]()

---

## Message Routing

The Message Router manages sending messages to appropriate recipients. It supports message format conversions and handles delivery reliability.

```mermaid
classDiagram
    class MessageRouter {
        <<interface>>
        +SendToPresenceIDs(logger, presenceIDs, envelope, reliable)
        +SendToStream(logger, stream, envelope, reliable)
        +SendDeferred(logger, messages)
        +SendToAll(logger, envelope, reliable)
    }
    
    class LocalMessageRouter {
        -protojsonMarshaler *protojson.MarshalOptions
        -sessionRegistry SessionRegistry
        -tracker Tracker
        +SendToPresenceIDs(logger, presenceIDs, envelope, reliable)
        +SendToStream(logger, stream, envelope, reliable)
        +SendDeferred(logger, messages)
        +SendToAll(logger, envelope, reliable)
    }
    
    MessageRouter <|.. LocalMessageRouter
    LocalMessageRouter o-- SessionRegistry
    LocalMessageRouter o-- Tracker
```

**Sources:** [server/message_router.go:16-150]()

---

## Presence Tracking

The Tracker maintains live user presence status across streams including notifications, chat, matches, and parties.

```mermaid
classDiagram
    class Tracker {
        <<interface>>
        +Track(ctx, sessionID, stream, userID, meta) (bool, bool)
        +TrackMulti(ctx, sessionID, ops, userID) bool
        +Untrack(sessionID, stream, userID)
        +UntrackMulti(sessionID, streams, userID)
        +UntrackAll(sessionID, reason)
        +ListByStream(stream, includeHidden, includeNotHidden) []*Presence
        +ListPresenceIDByStream(stream) []*PresenceID
        +SetMatchJoinListener(func)
        +SetMatchLeaveListener(func)
        +SetPartyJoinListener(func)
        +SetPartyLeaveListener(func)
        +Stop()
    }
    
    class LocalTracker {
        -logger *zap.Logger
        -sessionRegistry SessionRegistry
        -statusRegistry StatusRegistry
        -metrics Metrics
        -router MessageRouter
        -name string
        -presencesByStream map[uint8]map[PresenceStream]map[presenceCompact]*Presence
        -presencesBySession map[uuid.UUID]map[presenceCompact]*Presence
        -matchJoinListener func
        -matchLeaveListener func
        -partyJoinListener func
        -partyLeaveListener func
        -eventsCh chan trackerEvent
        -stopCh chan struct{}
    }
    
    class PresenceStream {
        +Mode uint8
        +Subject uuid.UUID
        +Subcontext uuid.UUID
        +Label string
    }
    
    class Presence {
        +ID PresenceID
        +Stream PresenceStream
        +UserID uuid.UUID
        +Meta PresenceMeta
        +Username string
        +SessionID uuid.UUID
        +Node string
        +Hidden bool
        +Persistence bool
    }
    
    Tracker <|.. LocalTracker
    LocalTracker o-- Presence
    Presence o-- PresenceStream
```

**Sources:** [server/tracker.go:30-172]()

---

## API Server

The API Server handles all HTTP and gRPC API requests from clients. It sets up handlers, authentication, request routing, and processing.

```mermaid
classDiagram
    class ApiServer {
        -logger *zap.Logger
        -db *sql.DB
        -config Config
        -socialClient *social.Client
        -storageIndex StorageIndex
        -leaderboardCache LeaderboardCache
        -leaderboardRankCache LeaderboardRankCache
        -sessionCache SessionCache
        -sessionRegistry SessionRegistry
        -statusRegistry StatusRegistry
        -matchRegistry MatchRegistry
        -partyRegistry PartyRegistry
        -tracker Tracker
        -router MessageRouter
        -streamManager StreamManager
        -metrics Metrics
        -matchmaker Matchmaker
        -runtime *Runtime
        -grpcServer *grpc.Server
        -grpcGatewayServer *http.Server
        +Stop()
        +RpcFunc(ctx, in)
        +RpcFuncHttp(w, r)
    }
    
    ApiServer o-- SessionRegistry
    ApiServer o-- MessageRouter
    ApiServer o-- Tracker
    ApiServer o-- Config
    ApiServer o-- Runtime
```

- Instantiates a gRPC server and a corresponding HTTP reverse proxy (gRPC Gateway).
- Registers Nakama's gRPC service implementations.
- Incorporates security interceptors and metrics handlers.
- Starts goroutines to handle network listeners for gRPC and HTTP.

**Sources:** [server/api.go:74-97](), [server/api.go:96-335](), [server/api_rpc.go:46-322]()

---

## Integration Points

The Server Core exposes several extension and integration points primarily via the Runtime system:

- **Runtime Hooks:** Custom "before" and "after" hooks for request lifecycle.
- **RPC Functions:** Custom remote procedure call handlers executing within the runtime sandbox.
- **HTTP Handlers:** Custom HTTP endpoints registered in runtime.
- **Event Handlers:** Hooks for system events like session start or end.
- **Storage Index Filters:** Custom filters applied to stored objects.

```mermaid
flowchart TD
    subgraph "Server Core"
        Pipeline["Request Pipeline"]
        API["API Server"]
        Runtime["Runtime Environment"]
        Events["Event System"]
        Storage["Storage System"]
    end
    
    subgraph "Extension Points"
        BeforeHooks["Before Hooks"]
        AfterHooks["After Hooks"]
        RPCFunctions["RPC Functions"]
        HTTPHandlers["HTTP Handlers"]
        EventHandlers["Event Handlers"]
        StorageFilters["Storage Index Filters"]
    end
    
    Pipeline -->|"Calls"| BeforeHooks
    Pipeline -->|"Calls"| AfterHooks
    API -->|"Routes to"| RPCFunctions
    API -->|"Routes to"| HTTPHandlers
    Events -->|"Triggers"| EventHandlers
    Storage -->|"Applies"| StorageFilters
    
    BeforeHooks -->|"Implemented in"| Runtime
    AfterHooks -->|"Implemented in"| Runtime
    RPCFunctions -->|"Implemented in"| Runtime
    HTTPHandlers -->|"Implemented in"| Runtime
    EventHandlers -->|"Implemented in"| Runtime
    StorageFilters -->|"Implemented in"| Runtime
```

**Sources:** [server/pipeline.go:155-186](), [server/api_rpc.go:128-143](), [server/api.go:236-246](), [server/runtime.go:50-51](), [server/runtime_javascript.go:103-108]()

---

## Summary

The Server Core provides the foundation for the Nakama server, handling configuration, session management, request processing, and message routing. It is designed for extensibility and robustness, featuring separation of concerns and stable interfaces. Understanding these core components is vital for operating, extending, or debugging the Nakama server.

For more in-depth details, particularly on server configuration and lifecycle processes, refer to the child pages:

- [Configuration](#2.1)
- [Server Lifecycle](#2.2)

---

**Sources:**

- [server/config.go:34-133,135-430]()
- [main.go:66-288]()
- [server/api.go:74-335]()
- [server/pipeline.go:27-189,155-186]()
- [server/session_registry.go:29-183]()
- [server/socket_ws.go:29-137]()
- [server/session_ws.go:77-519]()
- [server/message_router.go:16-150]()
- [server/tracker.go:30-172]()
- [server/api_rpc.go:46-322,128-143]()
- [server/runtime.go:50-51]()
- [server/runtime_javascript.go:103-108]()
- [server/console.go:76-108,488-496]()

---

