# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/api-explorer.png
- .github/dashboard.png
- .github/modules.png
- .github/nakama.png
- .github/players.png
- .github/storage.png
- CHANGELOG.md
- README.md
- sample_go_module/README.md
- server/runtime_go_nakama.go
- server/runtime_javascript_nakama.go
- server/runtime_lua_nakama.go

</details>



Nakama is a distributed server for social and realtime games and applications. It provides a comprehensive suite of features for building scalable, social, and interactive gaming experiences. This page introduces the key features and components of Nakama, giving you a high-level understanding of its capabilities and architecture.

For more detailed information on Nakama's architecture, see [Architecture Overview](#1.1). If you're ready to set up your own instance, refer to [Getting Started](#1.2).

## What is Nakama?

Nakama is an open-source, distributed game server designed to provide backend services for games and applications. Written primarily in Go, Nakama is production-ready and supports various game genres and application types by offering robust core features such as user authentication, social interactions, multiplayer systems, storage, leaderboards, and extensibility via custom server logic.

### High-Level System Architecture

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        GameClients["Game Clients<br/>Unity, Mobile, Web, Console"]
    end
    
    subgraph APIGateway["API Gateway Layer"]
        HTTPServer["HTTP/REST Gateway<br/>Port 7350"]
        gRPCServer["gRPC Server<br/>Port 7349"] 
        WSHandler["WebSocket Handler<br/>Real-time /ws"]
        ConsoleUI["Console UI<br/>Port 7351"]
    end
    
    subgraph CoreServer["Core Server Layer"]
        ApiServer["ApiServer<br/>Request Processing"]
        Pipeline["Pipeline<br/>Real-time Message Router"]
        RuntimeManager["Runtime Manager<br/>Multi-Language Support"]
    end
    
    subgraph BusinessLogic["Business Logic Layer"]
        AuthSystem["Authentication<br/>Multiple Providers"]
        SocialGraph["Social Features<br/>Friends/Groups/Parties"]
        StorageEngine["Storage & Accounts<br/>Key-Value + Wallets"]
        MatchSystem["Match System<br/>Authoritative Matches"]
        LeaderboardSystem["Leaderboards<br/>& Tournaments"]
        NotificationSystem["Notifications<br/>& Messaging"]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        Database[("PostgreSQL/CockroachDB<br/>Primary Data Store")]
        SessionCache["Session Cache<br/>JWT Tokens & Auth"]
        LeaderboardCache["Leaderboard Cache<br/>Rank Performance"]
        SearchIndex["Search Indices<br/>Bluge/Storage"]
        PrometheusMetrics["Prometheus Metrics<br/>Monitoring"]
    end
    
    GameClients --> HTTPServer
    GameClients --> gRPCServer
    GameClients --> WSHandler
    ConsoleUI --> ApiServer
    
    HTTPServer --> ApiServer
    gRPCServer --> ApiServer
    WSHandler --> Pipeline
    
    ApiServer --> RuntimeManager
    Pipeline --> RuntimeManager
    
    RuntimeManager --> AuthSystem
    RuntimeManager --> SocialGraph
    RuntimeManager --> StorageEngine
    RuntimeManager --> MatchSystem
    RuntimeManager --> LeaderboardSystem
    RuntimeManager --> NotificationSystem
    
    AuthSystem --> Database
    SocialGraph --> Database
    StorageEngine --> Database
    MatchSystem --> SessionCache
    LeaderboardSystem --> LeaderboardCache
    NotificationSystem --> Database
    
    StorageEngine --> SearchIndex
    LeaderboardSystem --> SearchIndex
    
    ApiServer --> PrometheusMetrics
    Pipeline --> PrometheusMetrics
```

Sources: [README.md:8-25](), [README.md:91-95]()

## Core Features

Nakama provides an extensive feature set to build connected games and social applications. These core capabilities include:

| Feature Category       | Capabilities                                                   | Representative Runtime API Functions                                      |
|-----------------------|---------------------------------------------------------------|-------------------------------------------------------------------------|
| Users & Authentication | Register/login via social providers, device ID, email          | `authenticate_apple`, `authenticate_custom`, `authenticate_device`, `authenticate_email`, `authenticate_facebook`, etc. |
| Storage               | Store user records, settings, and custom objects               | `storage_read`, `storage_write`, `storage_delete`, `storage_list`, `storage_index_list` |
| Social                | Friends, blocking, social graph, groups, clans                 | `friends_list`, `friends_add`, `friends_block`, `group_create`, `groups_list` |
| Chat                  | One-on-one, group, and global chat with persistence            | `channel_message_send`, `channel_messages_list`, `channel_id_build`          |
| Multiplayer           | Real-time and turn-based multiplayer with authoritative matches | `match_create`, `match_list`, `match_signal`                                  |
| Leaderboards          | Dynamic leaderboards, rankings, and seasons                    | `leaderboard_create`, `leaderboard_record_write`, `leaderboard_records_list` |
| Tournaments           | Competitive events with scheduling and prizes                  | `tournament_create`, `tournament_join`, `tournament_record_write`           |
| Parties               | Player parties and team communication                           | `party_list` runtime API, real-time party management                        |
| Monetization          | In-app purchase and subscription validation                    | `purchase_validate_apple`, `purchase_validate_google`, `subscription_validate_apple`, etc. |
| Communication         | In-app notifications to client sockets                         | `notification_send`, `notifications_send`, `notifications_list`             |
| Extensibility         | Custom server logic via Lua, JavaScript/TypeScript, or Go      | `register_rpc`, `register_req_before`, `register_rt_after`, etc.            |
| Matchmaking           | Player matching and ticket systems                              | `register_matchmaker_matched`, matchmaker APIs                            |

Recent major features based on changelog include:

- **Fleet Manager API** enabling session-based multiplayer integrations
- **Satori Analytics Client** for live-event messaging and operations
- **Advanced Storage Indexing** with full-text search via Bluge
- **Enhanced Party System** with listing and customizable labels
- **Rebuilt Vue.js Console UI** with Heroic UI library integration

Sources: [README.md:17-28](), [server/runtime_lua_nakama.go:135-325](), [server/runtime_javascript_nakama.go:59-89](), [CHANGELOG.md:8-40]()

## Core System Components

Nakama’s modular architecture cleanly separates concerns and supports scalability and extensibility.

### Code Component Architecture

```mermaid
graph TB
    subgraph ServerCore["Server Core"]
        Config["Config<br/>Configuration Management"]
        Logger["Logger<br/>zap.Logger"]
        Database[("sql.DB<br/>PostgreSQL Connection")]
    end
    
    subgraph CoreRegistries["Core Registries"]
        SessionRegistry["SessionRegistry<br/>Active Sessions"]
        SessionCache["SessionCache<br/>JWT Token Cache"]  
        StatusRegistry["StatusRegistry<br/>User Status"]
        MatchRegistry["MatchRegistry<br/>Active Matches"]
        PartyRegistry["PartyRegistry<br/>Active Parties"]
    end
    
    subgraph BusinessSystems["Business Systems"]
        LeaderboardCache["LeaderboardCache<br/>Rank Performance"]
        LeaderboardRankCache["LeaderboardRankCache<br/>Skiplist Implementation"]
        LeaderboardScheduler["LeaderboardScheduler<br/>Tournament Management"]
        StorageIndex["StorageIndex<br/>Bluge Search Engine"]
        SocialClient["SocialClient<br/>External Auth Providers"]
        Tracker["Tracker<br/>Presence & Location"]
        Metrics["Metrics<br/>Prometheus Integration"]
    end
    
    subgraph RuntimeModules["Runtime Modules"]
        RuntimeLuaNakamaModule["RuntimeLuaNakamaModule"]
        RuntimeJavascriptNakamaModule["RuntimeJavascriptNakamaModule"]  
        RuntimeGoNakamaModule["RuntimeGoNakamaModule"]
    end
    
    subgraph MessageFlow["Message Flow"]
        StreamManager["StreamManager<br/>Real-time Streams"]
        MessageRouter["MessageRouter<br/>Broadcast Engine"]
    end
    
    Config --> Logger
    Config --> Database
    
    SessionRegistry --> SessionCache
    StatusRegistry --> Tracker
    MatchRegistry --> StreamManager
    PartyRegistry --> MessageRouter
    
    LeaderboardCache --> Database
    LeaderboardRankCache --> Database
    StorageIndex --> Database
    
    RuntimeLuaNakamaModule --> Database
    RuntimeLuaNakamaModule --> SessionRegistry
    RuntimeLuaNakamaModule --> StorageIndex
    RuntimeLuaNakamaModule --> SocialClient
    RuntimeLuaNakamaModule --> LeaderboardCache
    RuntimeLuaNakamaModule --> Metrics
    
    RuntimeJavascriptNakamaModule --> Database
    RuntimeJavascriptNakamaModule --> SessionRegistry
    RuntimeJavascriptNakamaModule --> StorageIndex
    
    RuntimeGoNakamaModule --> Database
    RuntimeGoNakamaModule --> SessionRegistry
    RuntimeGoNakamaModule --> StorageIndex
    
    StreamManager --> MessageRouter
    MessageRouter --> Tracker
```

Key architectural layers and responsibilities:

- **Server Core**: Central configuration, logging, and database connectivity.
- **Core Registries**: In-memory state tracking for sessions, matches, user status, and parties.
- **Business Systems**: Feature-specific components like leaderboards, storage indexing, social integrations, presence tracking, and server metrics.
- **Runtime Modules**: Multi-language scripting environments offering unified APIs for custom logic via Lua (`RuntimeLuaNakamaModule`), JavaScript/TypeScript (`RuntimeJavascriptNakamaModule`), and native Go plugins (`RuntimeGoNakamaModule`).
- **Message Flow**: Infrastructure managing real-time data streams and message routing, critical for WebSocket communication and presence.

Each runtime module interacts with core registries and business systems to implement game logic and respond to client requests.

Sources: [server/runtime_lua_nakama.go:62-95](), [server/runtime_javascript_nakama.go:59-89](), [server/runtime_go_nakama.go:43-68](), [sample_go_module/README.md:1-7]()

## Protocols and Communication

Nakama supports multiple client communication protocols effective for a wide range of client platform requirements and latencies:

- **gRPC**: High-performance RPC protocol for structured request/response interactions.
- **HTTP/REST**: Simple and widely compatible API requests.
- **WebSockets**: Bidirectional realtime communication supporting presence, chat, and multiplayer.
- **rUDP**: Optional UDP-based real-time protocol for low-latency game data.

Example: Authenticating a user using the HTTP REST API with device ID:

```bash
curl "127.0.0.1:7350/v2/account/authenticate/device?create=true" \
  --user "defaultkey:" \
  --data '{"id": "someuniqueidentifier"}'
```

Sources: [README.md:72-87]()

## Runtime Environment

Nakama’s extensibility is centered around a multi-language runtime system, allowing custom server logic to be written in:

- **Lua**, interpreted within the GopherLua VM, implemented in `RuntimeLuaNakamaModule`
- **JavaScript/TypeScript**, executed with the Goja VM, implemented in `RuntimeJavascriptNakamaModule`
- **Go**, as compiled plugin modules loaded via standard Go plugin system, implemented in `RuntimeGoNakamaModule`

### Runtime Architecture in Code Terms

```mermaid
graph TB
    subgraph RuntimeEntrypoints["Runtime Entrypoints"]
        RPCFunctions["RPC Functions<br/>Custom Endpoints"]
        BeforeHooks["API Hooks<br/>Before/After Interceptors"]
        MatchHandlers["Match Handlers<br/>Authoritative Logic"]
        EventHandlers["Event Handlers<br/>Tournaments/Leaderboards"]
    end
    
    subgraph RuntimeCores["Runtime Cores"]
        RuntimeLuaNakamaModule["RuntimeLuaNakamaModule<br/>GopherLua VM"]
        RuntimeJavascriptNakamaModule["RuntimeJavascriptNakamaModule<br/>Goja VM"] 
        RuntimeGoNakamaModule["RuntimeGoNakamaModule<br/>Direct Function Calls"]
    end
    
    subgraph UserCode["User Code"]
        LuaScripts["Lua Scripts<br/>.lua files"]
        JSModules["JavaScript/TypeScript<br/>Node.js style modules"]
        GoPlugins["Go Plugins<br/>.so shared objects"]
    end
    
    subgraph NakamaAPI["Nakama Module API"]
        NakamaModuleAPI["Unified API<br/>Database, Storage, Social, etc."]
        RuntimeContext["Runtime Context<br/>User, Session, Environment"]
    end
    
    subgraph CoreServices["Core Services"]
        Database[("Database")]
        SessionRegistry["SessionRegistry"]
        StorageEngine["StorageIndex"]
        SocialClient["SocialClient"]
    end
    
    RPCFunctions --> RuntimeLuaNakamaModule
    RPCFunctions --> RuntimeJavascriptNakamaModule
    RPCFunctions --> RuntimeGoNakamaModule
    
    BeforeHooks --> RuntimeLuaNakamaModule
    BeforeHooks --> RuntimeJavascriptNakamaModule
    BeforeHooks --> RuntimeGoNakamaModule
    
    MatchHandlers --> RuntimeLuaNakamaModule
    MatchHandlers --> RuntimeJavascriptNakamaModule
    MatchHandlers --> RuntimeGoNakamaModule
    
    RuntimeLuaNakamaModule --> LuaScripts
    RuntimeJavascriptNakamaModule --> JSModules
    RuntimeGoNakamaModule --> GoPlugins
    
    RuntimeLuaNakamaModule --> NakamaModuleAPI
    RuntimeJavascriptNakamaModule --> NakamaModuleAPI
    RuntimeGoNakamaModule --> NakamaModuleAPI
    
    NakamaModuleAPI --> Database
    NakamaModuleAPI --> SessionRegistry
    NakamaModuleAPI --> StorageEngine
    NakamaModuleAPI --> SocialClient
```

The runtime environment enables registration of:

| Runtime Capability  | Lua API                         | JavaScript API                     | Go API                         |
|---------------------|--------------------------------|----------------------------------|-------------------------------|
| RPC Registration    | `register_rpc`                  | `initializer.registerRpc`         | `initializer.RegisterRpc`      |
| API Request Hooks   | `register_req_before`, `register_req_after` | `initializer.registerBeforeReq`, `initializer.registerAfterReq` | `initializer.RegisterBeforeReq`, `initializer.RegisterAfterReq` |
| Realtime Hooks       | `register_rt_before`, `register_rt_after` | correspondingly implemented       | correspondingly implemented    |
| Match Handlers      | Custom match functions via `register_matchmaker_matched` and other APIs | Custom match functions            | Custom match functions         |
| Database Access     | Via `sql_query`, `sql_exec`    | Via `nk.sqlQuery`, `nk.sqlExec`  | Via `nk.SqlQuery`, `nk.SqlExec`|

For detailed runtime development see child pages:
- [Lua Runtime](#3.1)
- [JavaScript Runtime](#3.2)
- [Go Runtime](#3.3)
- [Runtime Hooks](#3.4)

Sources: [server/runtime_lua_nakama.go:63-132](), [server/runtime_javascript_nakama.go:60-123](), [server/runtime_go_nakama.go:44-96](), [sample_go_module/README.md:1-27]()

## Administration

Nakama includes a comprehensive web-based administration console accessible by default on port 7351. The console provides capabilities for:

| Feature           | Description                          |
|-------------------|------------------------------------|
| User Management   | View and manage user accounts        |
| Storage Browser   | Inspect and modify storage objects   |
| Leaderboards     | View and manage leaderboard data     |
| Match Monitor     | Observe active matches and sessions  |
| Runtime Modules  | Manage and inspect registered runtime modules |
| Metrics          | View server performance and usage metrics |

The console is embedded tightly into the server binary for convenience and secure access.

Sources: [README.md:91-102]()

## Deployment Options

Nakama can be deployed flexibly to suit various environments:

| Deployment Option       | Description                                        |
|------------------------|--------------------------------------------------|
| Local Development      | Run locally using prebuilt binaries or Docker    |
| Cloud Providers        | Deploy on AWS, Google Cloud, Azure, Digital Ocean|
| Heroic Cloud           | Heroic Labs managed Nakama service                |
| Docker & Docker Compose| Containerized deployment with orchestrated services |

Production deployments typically separate the Nakama server from the database, with recommended CPU, memory, and storage configurations for scaling.

Sources: [README.md:104-114]()

## Getting Started

You can start using Nakama with multiple methods:

1. **Docker Compose** (recommended for fastest local setup)

```bash
docker-compose -f ./docker-compose.yml up
```

2. **Native Binaries**

Run database like CockroachDB, apply migrations, then start Nakama:

```bash
nakama migrate up --database.address "root@127.0.0.1:26257"
nakama --database.address "root@127.0.0.1:26257"
```

3. **Go Plugin Development**

Setup a Go module for custom plugins and build `.so` shared object files loaded at runtime:

```bash
go mod init "plugin_code"
go get -u "github.com/heroiclabs/nakama-common@v1.23.0"
go build -buildmode=plugin -trimpath -o ./plugin_code.so
```

Startup Nakama with `--runtime.path` set to your modules folder.

For detailed setup, see [Getting Started](#1.2).

Sources: [README.md:34-69](), [sample_go_module/README.md:29-72]()

## Client Libraries

Nakama officially supports multiple client libraries to simplify integration:

- .NET (C#)
- Unity Engine
- JavaScript
- Java (Android)
- Unreal Engine
- Godot
- Defold
- Swift (iOS)

These libraries implement Nakama client protocols for streamlined game and app development.

Sources: [README.md:89-90]()

## Next Steps

To deepen your understanding, explore these linked pages:

- [Architecture Overview](#1.1) — Detailed Nakama system architecture
- [Getting Started](#1.2) — Instructions to install and run Nakama locally
- [Server Core](#2) — Server configuration and lifecycle
- [Runtime Environment](#3) — How to extend Nakama with server-side code
- [API and Protocol](#4) — Client-server communication protocols

---

This overview provides the foundational understanding needed before delving into Nakama's more detailed subsystems.

Sources Summary:  
[README.md:8-95](), [server/runtime_lua_nakama.go:62-132](), [server/runtime_javascript_nakama.go:59-123](), [server/runtime_go_nakama.go:43-96](), [sample_go_module/README.md:1-72](), [CHANGELOG.md:8-40]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- go.mod
- go.sum
- internal/satori/satori.go
- internal/satori/satori_test.go
- main.go
- server/api.go
- server/config.go
- server/console.go
- server/runtime.go
- server/runtime_go.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_lua.go
- vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go
- vendor/modules.txt

</details>



This page provides a high-level technical overview of Nakama's system architecture, focusing on the main server components, their responsibilities, and how they interact at the code level. Nakama is a distributed backend server for games and apps, providing services such as authentication, matchmaking, chat, leaderboards, storage, and extensible runtime logic.

For configuration details, see page [2.1]. For setup and installation, see [1.2].

---

## System Architecture: Layered Overview

Nakama is organized into several layers, each with clear responsibilities. The following diagram maps major system terms and user-facing components to concrete code entities and their file locations.

### Nakama System Architecture and Code Entities

```mermaid
graph TB
    subgraph "ClientLayer"
        "GameClients[\"Game Clients (Unity, Web, Mobile, Console)\"]"
        "ConsoleUI[\"Console UI (Admin Web App)\"]"
    end

    subgraph "APIGatewayLayer"
        "HTTPGateway[\"HTTP/REST Gateway (Port 7350)\"]"
        "gRPCServer[\"gRPC Server (Port 7349)\"]"
        "WebSocketHandler[\"WebSocket Handler (/ws)\"]"
        "ConsoleServer[\"Console Server (Port 7351)\"]"
    end

    subgraph "CoreServerLayer"
        "ApiServer[\"ApiServer (server/api.go)\"]"
        "Pipeline[\"Pipeline (server/pipeline.go)\"]"
        "Runtime[\"Runtime (server/runtime.go)\"]"
    end

    subgraph "BusinessLogicLayer"
        "Auth[\"Authentication\"]"
        "Social[\"Social Features\"]"
        "Storage[\"Storage & Accounts\"]"
        "Matches[\"Match System\"]"
        "Leaderboards[\"Leaderboards\"]"
        "Notifications[\"Notifications\"]"
    end

    subgraph "InfrastructureLayer"
        "Database[\"PostgreSQL/CockroachDB\"]"
        "Cache[\"SessionCache, LeaderboardCache\"]"
        "Index[\"StorageIndex\"]"
        "Metrics[\"Prometheus Metrics\"]"
    end

    "GameClients" --> "HTTPGateway"
    "GameClients" --> "gRPCServer"
    "GameClients" --> "WebSocketHandler"
    "ConsoleUI" --> "ConsoleServer"

    "HTTPGateway" --> "ApiServer"
    "gRPCServer" --> "ApiServer"
    "WebSocketHandler" --> "Pipeline"
    "ConsoleServer" --> "ApiServer"

    "ApiServer" --> "Runtime"
    "Pipeline" --> "Runtime"

    "Runtime" --> "Auth"
    "Runtime" --> "Social"
    "Runtime" --> "Storage"
    "Runtime" --> "Matches"
    "Runtime" --> "Leaderboards"
    "Runtime" --> "Notifications"

    "Auth" --> "Database"
    "Social" --> "Database"
    "Storage" --> "Database"
    "Matches" --> "Cache"
    "Leaderboards" --> "Cache"
    "Notifications" --> "Database"

    "Storage" --> "Index"
    "Leaderboards" --> "Index"
```

### Key Code Entities

- `ApiServer` ([server/api.go]()) — Handles REST/gRPC API requests, authentication, and routing.
- `Pipeline` ([server/pipeline.go]()) — Central processing pipeline applying runtime hooks and dispatching service logic.
- `Runtime` ([server/runtime.go]()) — Manages execution of custom server logic implemented in Lua, JavaScript, or Go.
- `SessionCache`, `LeaderboardCache`, `StorageIndex` ([main.go]()) — In-memory caches and storage index supporting fast access and query.

Sources: [main.go:136-213](), [server/api.go:72-94](), [server/runtime_lua_nakama.go:132-328](), [server/runtime_javascript_nakama.go:122-312](), [server/runtime_go_nakama.go:43-93]()

---

## Core Components and Code Mapping

| Layer                | Component                    | Key Code Entities / Files                            |
|----------------------|------------------------------|-----------------------------------------------------|
| API Gateway Layer    | HTTP/REST, gRPC, WebSocket   | `ApiServer` ([server/api.go]()), `WebSocketHandler` (not shown here) |
| Core Server Layer    | Request Pipeline, Runtime    | `Pipeline` ([server/pipeline.go]()), `Runtime` ([server/runtime.go]()) |
| Business Logic Layer | Auth, Social, Storage, Matchmaking, Leaderboards, Notifications | Runtime modules (Lua, JavaScript, Go)              |
| Infrastructure Layer | Database, Caches, Index      | `SessionCache`, `LeaderboardCache`, `StorageIndex` ([main.go]())     |

- **ApiServer** manages client-facing APIs (gRPC & HTTP REST), routes requests, enforces auth, and integrates with social clients ([server/api.go:74-170]()).
- **Pipeline** is the main request processing layer applying hooks, invoking core game services, and managing errors ([server/pipeline.go:27-42]()).
- **Runtime** supports extensible server code in Lua, JavaScript, and Go. It offers a unified API surface across languages ([server/runtime.go:51-60]()).
- **SessionCache** and other caches maintain user sessions and leaderboard states in memory for fast reads ([main.go:182-190]()).

Sources: [main.go:177-198](), [server/api.go:43-120](), [server/pipeline.go:30-45]()

---

## Request Flow and Pipeline

Nakama handles incoming requests via the `ApiServer`, which delegates core processing to the `Pipeline`. The pipeline applies runtime hooks for extensibility, invokes core logic, and manages responses.

### Request Flow and Code Entities Sequence

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant ApiServer as "ApiServer (server/api.go)"
    participant Pipeline as "Pipeline (server/pipeline.go)"
    participant RuntimeHooks as "Runtime Hooks"
    participant CoreLogic as "Core Services"
    participant Runtime as "Runtime Modules"
    participant DB as "Database"

    Client->>ApiServer: API/gRPC/WebSocket Request
    ApiServer->>Pipeline: Forward Request

    Pipeline->>RuntimeHooks: Execute 'before' Hook
    alt Hook Modifies Request
        RuntimeHooks-->>Pipeline: Modified Request
    else Hook Denies
        RuntimeHooks-->>Pipeline: Error
        Pipeline-->>ApiServer: Error
        ApiServer-->>Client: Error Response
        return
    end

    Pipeline->>CoreLogic: Execute Core Logic
    CoreLogic->>DB: Database Queries
    DB-->>CoreLogic: Return Data

    alt RPC Call
        CoreLogic->>Runtime: Execute Registered RPC Function
        Runtime-->>CoreLogic: RPC Result
    end

    CoreLogic-->>Pipeline: Return Response

    Pipeline->>RuntimeHooks: Execute 'after' Hook
    alt Hook Modifies Response
        RuntimeHooks-->>Pipeline: Modified Response
    end

    Pipeline-->>ApiServer: Final Response
    ApiServer-->>Client: API Response
```

The pipeline supports extensibility by allowing runtime hooks (before/after) on API and real-time requests. It routes RPC endpoints to runtime functions implemented by server-side code modules.

Sources: [server/pipeline.go:27-42](), [server/api.go:96-117]().

---

## Multi-Language Runtime Environment

Nakama's runtime system enables custom server logic through Lua, JavaScript, and Go, using a unified API surface for interactions with server features (authentication, storage, matchmaking, etc).

### Runtime System and Code Entities

```mermaid
graph TB
    subgraph "RuntimeEntrypoints"
        "register_rpc[\"register_rpc (Lua)\"]"
        "registerRpc[\"registerRpc (JavaScript)\"]"
        "RegisterRpc[\"RegisterRpc (Go)\"]"
        "register_req_before[\"register_req_before (Lua)\"]"
        "registerReqBefore[\"registerReqBefore (JavaScript)\"]"
        "RegisterBefore[\"RegisterBefore (Go)\"]"
    end

    subgraph "RuntimeCores"
        "RuntimeLuaNakamaModule[\"RuntimeLuaNakamaModule (server/runtime_lua_nakama.go)\"]"
        "RuntimeJavascriptNakamaModule[\"RuntimeJavascriptNakamaModule (server/runtime_javascript_nakama.go)\"]"
        "RuntimeGoNakamaModule[\"RuntimeGoNakamaModule (server/runtime_go_nakama.go)\"]"
    end

    "register_rpc" --> "RuntimeLuaNakamaModule"
    "register_req_before" --> "RuntimeLuaNakamaModule"
    "registerRpc" --> "RuntimeJavascriptNakamaModule"
    "registerReqBefore" --> "RuntimeJavascriptNakamaModule"
    "RegisterRpc" --> "RuntimeGoNakamaModule"
    "RegisterBefore" --> "RuntimeGoNakamaModule"

    "RuntimeLuaNakamaModule" --> "NakamaAPI[\"Nakama API Surface\"]"
    "RuntimeJavascriptNakamaModule" --> "NakamaAPI"
    "RuntimeGoNakamaModule" --> "NakamaAPI"

    "NakamaAPI" --> "Auth[\"Authentication\"]"
    "NakamaAPI" --> "Storage[\"Storage\"]"
    "NakamaAPI" --> "Social[\"Social\"]"
    "NakamaAPI" --> "Match[\"Match\"]"
    "NakamaAPI" --> "Leaderboards[\"Leaderboards\"]"
    "NakamaAPI" --> "Tournaments[\"Tournaments\"]"
```

### Implementation Summary

- **Lua Runtime**: `RuntimeProviderLua` initializes from Lua module files loading into memory and maps registrations (e.g., `register_rpc`) to Lua function tables ([server/runtime_lua.go:91-250](), [server/runtime_lua_nakama.go:132-328]()).
- **JavaScript Runtime**: `RuntimeProviderJS` manages JS code execution in VMs with callbacks registered via methods like `registerRpc`, managing `RuntimeJavascriptNakamaModule` to provide the Nakama API ([server/runtime_javascript.go:48-120](), [server/runtime_javascript_nakama.go:122-312]()).
- **Go Runtime**: `RuntimeGoInitializer` loads Go plugin `.so` files, calling their exported `InitModule` function to register RPC and hook functions in `RuntimeGoNakamaModule` ([server/runtime_go.go:42-130](), [server/runtime_go_nakama.go:43-93]()).

Each runtime exposes the *Nakama API* with interfaces for core game backend features and can hook into specific server lifecycle events and runtime execution modes.

### Example Feature API Functions

| Feature Category | Example Functions (Code Symbol)                     |
|------------------|----------------------------------------------------|
| Authentication   | `authenticateApple`, `authenticateEmail`, `authenticateCustom` |
| Storage          | `storageRead`, `storageWrite`, `storageDelete`    |
| Social           | `friendsList`, `groupCreate`, `userGroupsList`    |
| Matchmaking      | `matchCreate`, `matchJoin`, `matchmakerAdd`       |
| Leaderboards     | `leaderboardCreate`, `leaderboardRecordWrite`     |
| Tournaments      | `tournamentCreate`, `tournamentRecordsList`       |
| Messaging        | `notificationSend`, `channelMessageSend`          |

Sources: [server/runtime_lua_nakama.go:130-328](), [server/runtime_javascript_nakama.go:122-312](), [server/runtime_go_nakama.go:43-93](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85]()

---

## Session Management and Realtime Communication

Nakama's real-time multiplayer and presence features are supported by several code components tracking user sessions, connections, presence, and message routing.

### Realtime System and Code Entities

```mermaid
graph TB
    subgraph "ClientConnections"
        "WebSocketClient[\"WebSocket Client\"]"
    end

    subgraph "ConnectionManagement"
        "SocketWS[\"WebSocketHandler (server/socket_ws.go)\"]"
        "SessionRegistry[\"SessionRegistry (server/session_registry.go)\"]"
        "SessionWS[\"sessionWS (server/session_ws.go)\"]"
        "Tracker[\"Tracker (server/tracker.go)\"]"
    end

    subgraph "MessageProcessing"
        "Pipeline[\"Pipeline (server/pipeline.go)\"]"
        "Router[\"MessageRouter\"]"
        "StreamManager[\"StreamManager\"]"
    end

    WebSocketClient --> SocketWS
    SocketWS --> SessionRegistry
    SocketWS --> SessionWS
    SessionRegistry --> SessionWS
    SessionRegistry --> Tracker
    SessionWS --> StreamManager
    SessionWS --> Router
    Tracker --> Router
    Router --> SessionWS
    StreamManager --> Channels["Channels"]
    StreamManager --> Matches["Matches"]
```

### Explanation of Entities

- **WebSocketHandler (`SocketWS`)** ([server/socket_ws.go]()) — Accepts and authenticates WebSocket client connections.
- **SessionRegistry** ([server/session_registry.go]()) — Maintains all active user sessions centrally.
- **SessionCache** ([main.go]()) — Caches and validates session tokens for authentication and access.
- **Tracker** ([server/tracker.go]()) — Maintains presence information and subscriptions to streams per user.
- **MessageRouter** ([main.go]()) — Routes real-time messages to appropriate handlers or sessions.
- **StreamManager** ([main.go]()) — Manages streams such as chat channels and matches to fan out messages.

Sources: [main.go:181-195](), [server/tracker.go:34-85](), [server/session_registry.go:17-32]()

---

## Storage System

Nakama's storage subsystem provides a scalable key-value storage service with support for permissions, versioning, and indexing for efficient queries.

### Storage System and Code Entities

```mermaid
graph TB
    subgraph "StorageSystem"
        Client["Game Client"] --> ApiServer["ApiServer (server/api.go)"]
        ApiServer --> StorageService["Storage Service"]
        StorageService --> DB["Database (PostgreSQL)"]
        StorageService --> StorageIndex["StorageIndex (Bluge, server/storage_index.go)"]
        StorageService --> storageWrite["storageWrite"]
        StorageService --> storageRead["storageRead"]
        StorageService --> storageDelete["storageDelete"]
        StorageService --> storageList["storageList"]
        StorageService --> storageIndexList["storageIndexList"]
        StorageIndex --> DB
    end
```

### Features

- Supports **collections** and **keys** to logically organize objects.
- Data is associated with **user IDs** for scoping.
- Built-in **read/write permissions** control object access.
- Supports **optimistic concurrency** using versioning.
- Integrates with a filesystem-based **StorageIndex** based on Bluge for search and filtering.

Sources: [server/api.go:58-59](), [server/runtime_javascript_nakama.go:368-446](), [server/runtime_lua_nakama.go:536-594]()

---

## Authentication System

Nakama supports multi-provider authentication methods implemented through server runtime functions.

### Authentication System and Code Entities

```mermaid
graph TB
    Client["Game Client"] --> ApiServer["ApiServer (server/api.go)"]
    ApiServer --> AuthService["Authentication Service Runtime Functions"]
    AuthService --> authenticateEmail["authenticateEmail"]
    AuthService --> authenticateDevice["authenticateDevice"]
    AuthService --> authenticateCustom["authenticateCustom"]
    AuthService --> authenticateApple["authenticateApple"]
    AuthService --> authenticateFacebook["authenticateFacebook"]
    AuthService --> authenticateGoogle["authenticateGoogle"]
    AuthService --> authenticateSteam["authenticateSteam"]
    AuthService --> authenticateGameCenter["authenticateGameCenter"]
    AuthService --> generateTokenWithExpiry["generateTokenWithExpiry"]
    generateTokenWithExpiry --> SessionCache["SessionCache"]
    SessionCache --> ApiServer
```

### Authentication Flow

1. Client sends credentials or tokens to the `ApiServer`.
2. The server validates them using specific runtime functions (`authenticateEmail`, etc).
3. A new session token is created via `generateTokenWithExpiry`.
4. Token is stored in the `SessionCache` for quick validation.
5. Client uses this token for subsequent API requests and WebSocket connection auth.

Sources: [server/runtime_go_nakama.go:95-430](), [server/api.go:427-450]()

---

## Console and Administration

Nakama features a built-in web-based admin console providing server management tools with role-based access control.

### Console System and Code Entities

```mermaid
graph TB
    AdminUser["Admin User"] --> ConsoleUI["Console UI"]
    ConsoleUI --> ConsoleServer["Console Server (server/console.go)"]
    ConsoleServer --> ConsoleAuth["Console Auth (JWT & Session)"]
    ConsoleServer --> ConsoleAPI["Console API"]
    ConsoleAPI --> Status["Server Status"]
    ConsoleAPI --> Users["User Management"]
    ConsoleAPI --> Storage["Storage Browser"]
    ConsoleAPI --> Leaderboards["Leaderboard Management"]
    ConsoleAPI --> Groups["Group Management"]
    ConsoleAPI --> Config["Server Configuration"]
    ConsoleAPI --> APIExplorer["API Explorer"]
    ConsoleServer --> RBAC["Role-Based Access Control (restrictedMethods)"]
```

### Console Features

- Provides dashboard with server metrics and status.
- Supports user, storage, leaderboard, and group management.
- Integrated API Explorer for testing Nakama APIs interactively.
- Role-based access control implemented via `restrictedMethods`.
- Uses a dedicated gRPC server and gateway ([server/console.go:50-170]()).

Sources: [server/console.go:47-100](), [main.go:240-245]()

---

## Conclusion

Nakama's architecture is designed to be modular, extensible, and scalable. The system offers a comprehensive suite of backend features for games and interactive apps:

- **Modularity**: Clear separation of concerns from API entrypoints, core logic, to infrastructure components.
- **Extensibility**: Runtime hooks and RPCs in Lua, JavaScript, and Go allow customization of backend logic.
- **Scalability**: Supports large-scale multiplayer services with distributed session and presence management.
- **Flexibility**: Multiple authentication methods and runtime languages cater to diverse use cases.
- **Performance**: Optimized for realtime communication with in-memory caches and indexed storage.

This architecture overview is foundational for understanding Nakama's internals and how to develop or extend its capabilities.

---

Sources:

- [main.go:136-213]()
- [server/api.go:74-170]()
- [server/pipeline.go:27-42]()
- [server/runtime.go:51-60]()
- [server/runtime_lua_nakama.go:130-328]()
- [server/runtime_javascript_nakama.go:122-312]()
- [server/runtime_go_nakama.go:43-93]()
- [server/session_registry.go:17-32]()
- [server/tracker.go:34-85]()
- [server/runtime_lua.go:91-250]()
- [server/runtime_javascript.go:48-120]()
- [server/runtime_go.go:42-130]()
- [server/console.go:47-100]()
- [server/api_rpc.go:34-78]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- build/Dockerfile
- build/Dockerfile.dsym
- build/Dockerfile.local
- build/pluginbuilder/Dockerfile
- docker-compose-postgres.yml
- docker-compose-tests.yml
- docker-compose.yml
- sample_go_module/README.md

</details>



This guide explains how to set up and run the Nakama server for local development and testing. Nakama is a distributed game backend server designed for social and realtime multiplayer games and apps. This page covers running Nakama locally using Docker, highlighting the quickstart process and system data flow. For full production deployment details, refer to the [Deployment](#10) section.

## Prerequisites

Before beginning the setup, ensure you have:

- A compatible database server: CockroachDB (recommended) or PostgreSQL
- Docker and Docker Compose installed, with Docker daemon running
- Basic command-line interface (CLI) skills

Sources: [README.md:33-41]()

## Installation Options

Nakama supports two main installation approaches:

- Using **Docker**, which is recommended for quick local setup with minimal manual configuration.
- Using **native binaries** for direct execution on your platform if you prefer not to use containerization.

The Docker option typically involves running Nakama alongside a database container via Docker Compose, which ensures dependency startup order and health-check-based readiness.

### Installation Methods Diagram

```mermaid
graph TD
    Start["Getting_Started_with_Nakama"] --> Docker["Docker_Installation_(recommended)"]
    Start --> Binary["Binary_Installation"]

    Docker --> DockerCockroach["Docker + CockroachDB"]
    Docker --> DockerPostgres["Docker + PostgreSQL"]

    Binary --> BinaryCockroach["Binary + CockroachDB"]
    Binary --> BinaryPostgres["Binary + PostgreSQL"]

    DockerCockroach --> Running["Nakama_Running"]
    DockerPostgres --> Running
    BinaryCockroach --> Running
    BinaryPostgres --> Running

    Running --> ConsoleUI["Access_Admin_Console"]
    Running --> ClientConnect["Connect_Game_Clients"]
```

Sources: [README.md:33-41](), [docker-compose.yml](), [docker-compose-postgres.yml]()

## Docker Installation (Recommended)

Using Docker Compose is the fastest way to run Nakama locally as it automates launching both Nakama and the database with proper configuration.

### Running Nakama with CockroachDB

Create a project directory and add `docker-compose.yml` with the following service definitions:

```yaml
services:
  cockroachdb:
    image: cockroachdb/cockroach:latest-v24.1
    command: start-single-node --insecure --store=attrs=ssd,path=/var/lib/cockroach/
    volumes:
      - data:/var/lib/cockroach
    ports:
      - "26257:26257"
      - "8080:8080"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health?ready=1"]
      interval: 3s
      timeout: 3s
      retries: 5

  nakama:
    image: registry.heroiclabs.com/heroiclabs/nakama:3.37.0
    entrypoint:
      - "/bin/sh"
      - "-ecx"
      - >
          /nakama/nakama migrate up --database.address root@cockroachdb:26257 &&
          exec /nakama/nakama --name nakama1 --database.address root@cockroachdb:26257 --logger.level DEBUG --session.token_expiry_sec 7200 --metrics.prometheus_port 9100
    restart: "no"
    links:
      - "cockroachdb:db"
    depends_on:
      cockroachdb:
        condition: service_healthy
      prometheus:
        condition: service_started
    volumes:
      - ./:/nakama/data
    ports:
      - "7349:7349"
      - "7350:7350"
      - "7351:7351"
      - "9100:9100"
    healthcheck:
      test: ["CMD", "/nakama/nakama", "healthcheck"]
      interval: 10s
      timeout: 5s
      retries: 5

  prometheus:
    image: prom/prometheus
    entrypoint: /bin/sh -c
    command: >
      sh -s <<EOF
      cat > ./prometheus.yml <<EON
      global:
        scrape_interval: 15s
        evaluation_interval: 15s

      scrape_configs:
        - job_name: prometheus
          static_configs:
          - targets: ['localhost:9090']

        - job_name: nakama
          metrics_path: /
          static_configs:
          - targets: ['nakama:9100']
      EON
      prometheus --config.file=./prometheus.yml
      EOF
    ports:
      - "9090:9090"
volumes:
  data:
```

Run the server and database together by executing:

```bash
docker-compose up
```

This starts CockroachDB first, waits for its readiness, migrates the Nakama database schema, then launches the Nakama server with debug logging and metrics enabled on port 9100.

Sources: [docker-compose.yml:1-75]()

### Running Nakama with PostgreSQL

Alternatively, configure with PostgreSQL by creating `docker-compose-postgres.yml`:

```yaml
services:
  postgres:
    container_name: postgres
    image: postgres:16.8-alpine
    environment:
      - POSTGRES_DB=nakama
      - POSTGRES_PASSWORD=localdb
    volumes:
      - data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "postgres", "-d", "nakama"]
      interval: 3s
      timeout: 3s
      retries: 5

  nakama:
    container_name: nakama
    image: registry.heroiclabs.com/heroiclabs/nakama:3.37.0
    entrypoint:
      - "/bin/sh"
      - "-ecx"
      - >
          /nakama/nakama migrate up --database.address postgres:localdb@postgres:5432/nakama &&
          exec /nakama/nakama --name nakama1 --database.address postgres:localdb@postgres:5432/nakama --logger.level DEBUG --session.token_expiry_sec 7200
    restart: always
    links:
      - "postgres:db"
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./:/nakama/data
    ports:
      - "7349:7349"
      - "7350:7350"
      - "7351:7351"
    healthcheck:
      test: ["CMD", "/nakama/nakama", "healthcheck"]
      interval: 10s
      timeout: 5s
      retries: 5
volumes:
  data:
```

Start containers with:

```bash
docker-compose -f docker-compose-postgres.yml up
```

Sources: [docker-compose-postgres.yml:1-53]()

## System Architecture and Data Flow

Key entities and flow involved when running Nakama locally with Docker:

```mermaid
graph TB
    subgraph "Docker Compose Environment"
        CockroachDB["CockroachDB\n(container)"]
        PostgreSQL["PostgreSQL\n(container)"]
        NakamaServer["Nakama Server\n(container)"]

        CockroachDB -.-> NakamaServer
        PostgreSQL -.-> NakamaServer
    end

    subgraph "Local Host"
        NakamaConsole["Admin Console UI\nPort 7351"]
        GameClients["Game Clients\n(gRPC 7349, HTTP/WebSockets 7350)"]
        Prometheus["Prometheus\nPort 9090"]

        NakamaConsole -->|HTTP Requests| NakamaServer
        GameClients -->|gRPC/HTTP/WebSocket| NakamaServer
        NakamaServer -->|Metrics| Prometheus
    end

    NakamaServer -->|SQL Queries| CockroachDB
    NakamaServer -->|SQL Queries| PostgreSQL
```

This diagrams maps conceptual system components to Docker services. Nakama connects to its chosen database (CockroachDB or PostgreSQL) via configured SQL connections. Game clients communicate with Nakama’s APIs over specified ports, and the built-in console UI is served by Nakama on port 7351. Metrics emitted by Nakama are scraped by Prometheus when included.

Sources: [docker-compose.yml:1-75](), [docker-compose-postgres.yml:1-53](), [README.md:34-40]()

## Binary Installation (Alternative)

If you prefer running Nakama without Docker:

1. Download the Nakama server binary for your platform from the [releases](https://github.com/heroiclabs/nakama/releases).
2. Download and install a compatible database (CockroachDB or PostgreSQL).
3. Start the database server following its documentation.
4. Run database migrations to prepare Nakama’s schema:

   ```shell
   nakama migrate up --database.address "root@127.0.0.1:26257"
   ```

5. Run the Nakama server by connecting to the database:

   ```shell
   nakama --database.address "root@127.0.0.1:26257"
   ```

On startup, Nakama logs connection parameters and configuration info.

Sources: [README.md:51-69]()

## Server Startup Lifecycle in Docker

```mermaid
sequenceDiagram
    participant User
    participant DC as "Docker Compose"
    participant DB as "Database Container"
    participant NS as "Nakama Server Container"

    User->>DC: Run "docker-compose up"
    DC->>DB: Start database container
    Note over DB: Start DB server, expose ports, and confirm health
    DC->>NS: Start Nakama server container
    NS->>DB: Connect, run migrations (`migrate up`)
    NS->>NS: Launch Nakama main process
    NS->>User: Indicate server is ready with logs
```

Sources: [docker-compose.yml:19-27](), [docker-compose-postgres.yml:21-29]()

## Verifying the Installation

When Nakama starts successfully, typical log output includes lines such as:

```
{"level":"info","ts":"...","msg":"Node","name":"nakama1","version":"3.37.0","runtime":"go1.20.1","cpu":4}
{"level":"info","ts":"...","msg":"Database connections","dsns":["root@cockroachdb:26257"]}
```

These confirm that Nakama has successfully connected to the database and started its node instance.

Sources: [README.md:65-69]()

## Accessing the Admin Console

Nakama exposes a web-based administrative console interface accessible at:

```
http://127.0.0.1:7351
```

This UI is embedded within the Nakama server process; no additional installation is required. The console allows managing users, viewing server status, and configuring features.

Sources: [README.md:90-102]()

## Key Network Ports Summary

| Port | Purpose                         |
|-------|-------------------------------|
| 7349  | gRPC API (client communication)|
| 7350  | HTTP API and WebSocket API     |
| 7351  | Admin Console UI (Web)         |
| 9100  | Prometheus metrics (optional)  |

Ports 7349 and 7350 serve game clients, 7351 is used to access the admin console, and 9100 exposes server metrics if Prometheus is used.

Sources: [docker-compose.yml:37-45](), [docker-compose-postgres.yml:37-45]()

## Basic Command-line Configuration Options

Important command-line flags when running Nakama server:

| Flag                     | Description                         | Default                      |
|--------------------------|-----------------------------------|------------------------------|
| `--name`                 | Nakama server node name            | "nakama"                     |
| `--database.address`     | Database connection DSN            | (required)                   |
| `--logger.level`         | Log verbosity (DEBUG, INFO, etc.) | "info"                      |
| `--session.token_expiry_sec` | Session token expiry in seconds | 60                           |
| `--runtime.path`          | Directory path for runtime modules | (optional)                   |

Additional configurations are in [Configuration](#2.1).

Sources: [docker-compose.yml:22-26](), [docker-compose-postgres.yml:22-29]()

## Adding Custom Server Logic Plugins

Nakama can be extended with custom server logic written in Go, Lua, or JavaScript. To add custom modules:

1. Develop your module source code in a directory.
2. Build the module (e.g., Go plugin compiled as a `.so` file).
3. Mount the directory containing modules into the Nakama container using Docker volumes.
4. Provide the path to the modules with `--runtime.path` when starting Nakama.

Example Docker volume mount and flag:

```yaml
volumes:
  - "./your-modules-dir:/nakama/modules"
```

And start Nakama with:

```bash
nakama --runtime.path /nakama/modules
```

This setup allows Nakama to load your custom modules at startup.

Sources: [sample_go_module/README.md:13-27](), [sample_go_module/README.md:55-97]()

## Basic Usage Example: Authenticate a User

After Nakama is running, test user authentication via device ID with:

```bash
curl "http://127.0.0.1:7350/v2/account/authenticate/device?create=true" \
  --user "defaultkey:" \
  --data '{"id": "someuniqueidentifier"}'
```

Response includes an authentication token:

```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

This token is used in subsequent client requests for session authentication.

Sources: [README.md:75-88]()

## Conclusion and Next Steps

With Nakama running locally, you can now:

- Explore [Server Core](#2) to learn about internal server components and configuration.
- Develop custom game logic with the [Runtime Environment](#3).
- Integrate your game clients using the [API and Protocol](#4).
- Understand user and social features in [Authentication and Users](#5).
- Manage game data using [Storage and Data](#6).

These sections provide in-depth technical documentation tailored to developers extending and deploying Nakama.

Sources: [README.md:10-25]()

---

This completes the quick start guide for setting up Nakama locally with Docker, providing an overview of essential configuration, architecture, and usage workflows.

# End of Getting Started (1.2)

---

# Page: Server Core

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

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- flags/flags.go
- flags/vars.go
- main.go
- server/api.go
- server/config.go
- server/console.go

</details>





This document provides a comprehensive guide to Nakama server configuration. It covers the structure, loading, validation, and management of configuration options, including how configuration is represented in code, how it is loaded from files and command-line arguments, and how it is validated at startup.

This page is focused on the server's core configuration system. For information about the server lifecycle and startup/shutdown procedures, see [Server Lifecycle](#2.2). For details on runtime environment configuration for custom server logic, see [Runtime Environment](#3).

---

## Purpose and Scope

- **Purpose:**  
  To explain how Nakama's configuration system works, including:
  - The structure and extensibility of configuration options.
  - How configuration is loaded and merged from YAML files, environment variables, and command-line arguments.
  - How configuration is validated and warnings/errors are surfaced.
  - The mapping between configuration sections and code entities.

- **Scope:**  
  This page covers only the configuration system itself, not the meaning of every individual configuration option. For detailed descriptions of specific configuration fields (e.g., database, session, runtime), refer to the relevant subsystem documentation.

---

## Configuration System Overview

Nakama's configuration is centralized in the `Config` interface and its implementation (the `config` struct), which aggregate all server settings. Configuration can be provided via YAML files, environment variables injected into the runtime environment, or command-line arguments. The effective configuration is constructed with precedence: default values, then YAML config files, and finally overridden by command-line flags.

The primary API for loading configuration is the `ParseArgs` function, which reads YAML files (if specified by command-line), unmarshals their content, applies command-line overrides, and prepares runtime environment variables.

The configuration is validated for correctness and consistency via the `ValidateConfig` function at server startup, which can fail fast with descriptive error logs or output warnings for suboptimal or deprecated settings.

### Diagram: Configuration Flow and Core Entities

```mermaid
flowchart TD
    CLICK Main "main.go:70-140"  
    CLICK ParseArgs "server/config.go:64-133"  
    CLICK ValidateConfig "server/config.go:135-428"  
    CLICK ConfigInterface "server/config.go:36-62"  
    CLICK ConfigStruct "server/config.go:441-608"  
    CLICK YAMLFiles "Filesystem (config.yaml)"  
    CLICK CmdLine "Command-line Arguments"  
    CLICK EnvVars "Runtime Environment Variables"  

    Main -->|Calls| ParseArgs
    ParseArgs -->|Reads| YAMLFiles
    ParseArgs -->|Overrides| CmdLine
    ParseArgs -->|Merges| EnvVars
    ParseArgs -->|Constructs| ConfigStruct
    ConfigStruct -->|Implements| ConfigInterface
    ParseArgs -->|Returns| ConfigInterface
    Main -->|Calls after ParseArgs| ValidateConfig
    ValidateConfig -->|Reads| ConfigInterface
```

**Sources:**  
[main.go:70-140](), [server/config.go:15-133,135-428,441-608]()

---

## Configuration Structure

The core configuration is expressed via the `Config` interface, which exposes getter methods for each subsystem configuration component. These components are defined as structs embedding all configuration options related to that subsystem.

The `config` struct in `server/config.go` implements this interface and holds fields such as `LoggerConfig`, `MetricsConfig`, `SessionConfig`, `SocketConfig`, `DatabaseConfig`, `RuntimeConfig`, and others, representing distinct server domains.

### Primary Configuration Sections

| Section        | Struct/Type Name     | Purpose                                           |
|----------------|----------------------|--------------------------------------------------|
| `name`         | `string`             | Unique node name within a Nakama cluster         |
| `data_dir`     | `string`             | Base directory for server runtime data           |
| `logger`       | `LoggerConfig`       | Logging levels, format, and output configuration |
| `metrics`      | `MetricsConfig`      | Metrics collection and export settings           |
| `session`      | `SessionConfig`      | Session token and encryption configuration        |
| `socket`       | `SocketConfig`       | Network socket parameters, TLS options, keys     |
| `database`     | `DatabaseConfig`     | Database connection and pooling settings          |
| `social`       | `SocialConfig`       | Social auth provider API keys                      |
| `runtime`      | `RuntimeConfig`      | Script runtime environment configuration          |
| `match`        | `MatchConfig`        | Matchmaking and match lifecycle parameters        |
| `tracker`      | `TrackerConfig`      | Presence and online status tracking configuration |
| `console`      | `ConsoleConfig`      | Admin console server settings                      |
| `leaderboard`  | `LeaderboardConfig`  | Leaderboard update and caching parameters         |
| `matchmaker`   | `MatchmakerConfig`   | Advanced matchmaking engine tuning                 |
| `iap`          | `IAPConfig`          | In-App Purchase validation parameters             |
| `google_auth`  | `GoogleAuthConfig`   | Google auth credentials and OAuth config          |
| `satori`       | `SatoriConfig`       | Satori analytics integration                       |
| `storage`      | `StorageConfig`      | Storage backend configuration                      |
| `mfa`          | `MFAConfig`          | Multi-factor auth configuration                    |
| `party`        | `PartyConfig`        | Social party system settings                        |

Each configuration struct defines fields tagged with YAML annotations for mapping with configuration files and command-line options supporting flattened or nested flag names.

**Sources:**  
[server/config.go:15-62,441-608]()

---

## Configuration Loading and Merging

The main entry point to loading and assembling configuration is the `ParseArgs` function.

It performs these steps:

1. **Instantiate default configuration** with `NewConfig()` (implicit in `ParseArgs`).
2. **Parse command-line flags to detect config file paths.** `ParseArgs` uses the `flags` package (`flags.NewFlagMakerFlagSet`) to parse flags such as `--config` specifying YAML config files.
3. **Read and unmarshal YAML files** sequentially, merging the configuration values into the main config struct.
4. **Re-parse command-line flags with the updated config struct** to override any parameters provided via command line.
5. **Convert and merge runtime environment variables** specified in config and flags into a unified `map[string]string` accessible to the runtime.
6. **Parse and initialize OAuth configuration for Google auth if credentials JSON is provided.**
7. **Return the fully assembled configuration struct implementing `Config`.**

Parameters specified in YAML files have lower precedence than command-line flags passed on startup.

Environment variables configured for the runtime are merged and converted to key-value mappings exposed to the Lua/JS/Go runtimes.

### Diagram: Configuration Loading Sequence

```mermaid
sequenceDiagram
    participant Main as "main.go:main()"
    participant ParseArgs as "server.ParseArgs()"
    participant FlagMaker as "flags.NewFlagMakerFlagSet"
    participant YAML as "YAML File(s)"
    participant ConfigStruct as "Config struct instance"
    participant EnvVars as "Runtime Environment vars"

    Main->>ParseArgs: argv, logger
    ParseArgs->>FlagMaker: parse CLI for --config paths
    FlagMaker->>ParseArgs: list of config files
    ParseArgs->>YAML: open/read/unmarshal each config file
    YAML-->>ConfigStruct: populate fields
    ParseArgs->>FlagMaker: parse CLI flags again for overrides
    FlagMaker-->>ConfigStruct: override values
    ParseArgs->>EnvVars: merge runtime.env vars from CLI and YAML
    EnvVars-->>ConfigStruct: set runtime environment map
    ParseArgs-->>Main: return final Config struct
```

**Sources:**  
[server/config.go:64-133](), [main.go:70-140]()

---

## Configuration Validation

To ensure the Nakama server runs properly and securely, `ValidateConfig` performs a series of checks on the assembled config object. It verifies:

- **Mandatory fields** such as `name`, `socket.server_key`, `session.encryption_key`, `runtime.http_key` are present and conform to constraints.
- **Token expiration settings** have sensible intervals (e.g., token expiry seconds >= 1).
- **Encryption keys** are not identical (e.g., session and refresh token keys).
- **Single socket usage constraints** for session settings.
- **Console credentials and parameters** meet required patterns (e.g., console username regex).
- **Runtime configuration bounds** (e.g., Lua min/max count ranges).
- **TLS certificate and key correctness for socket** if specified.
- **Database connection strings** are valid URLs.
- **Deprecations** that generate warnings rather than breaking startup.
- **Security warnings** if production defaults / weak keys remain.
- **File system paths** exist or log warnings if missing (e.g., runtime paths).

Fail-fast behavior: Critical errors cause logging fatal and application exits.

Some warnings are surfaced as logs but do not prevent server startup; they are returned as a map of warning messages indexed by affected config fields.

### Table: Selected Configuration Validation Rules

| Field                         | Validation                                   | Outcome        |
|-------------------------------|----------------------------------------------|----------------|
| `name`                        | Length between 1 and 16                       | Fatal if fail  |
| `socket.server_key`           | Must be set, non-empty                        | Fatal if fail  |
| `session.encryption_key`      | Must be set, non-empty, not equal to refresh key | Fatal if fail  |
| `session.token_expiry_sec`    | >= 1                                         | Fatal if fail  |
| `runtime.http_key`            | Must be set, non-empty                        | Fatal if fail  |
| `console.username`            | Must match regex pattern, non-empty          | Fatal if fail  |
| `console.password`            | Must be set, non-empty                        | Fatal if fail  |
| `database.addresses`          | At least one, valid URL format                | Fatal if fail  |
| `socket.tls_cert_path`, `socket.tls_key_path` | Both must be set together or none           | Fatal if fail  |
| Runtime environment variables | Key-value pairs parsed and merged            | No fail, warning logged |
| Deprecated fields             | Presence logged as warnings                    | Warning only   |

**Sources:**  
[server/config.go:134-428]()

---

## Configuration Extensibility and Cloning 

The `Config` interface declares a `Clone()` method, implemented in the `config` struct to produce a deep copy of the entire configuration object. This allows isolated runtime access and modifications without mutating the global config state.

Each subsystem configuration struct offers a `Clone()` method, used internally during the cloning process to create copies of nested configuration data.

Additionally, the `GetRuntimeConfig()` method provides a way to extract runtime-specific configuration as the `runtime.Config` interface, which is crucial for passing configuration safely to custom server-side logic runtimes (Lua, JS, Go runtime environments).

### Cloning Diagram: Copying Configuration for Runtime Usage

```mermaid
flowchart TD
    ConfigInstance["config struct"]
    CloneMethod["config.Clone()"]
    FieldClones["SubsystemConfig.Clone() for each field"]
    RuntimeConfig["runtime.Config interface"]

    ConfigInstance --> CloneMethod
    CloneMethod --> FieldClones
    FieldClones -->|Deep copies| NewConfigInstance["New config struct copy"]
    NewConfigInstance -->|Extracts| RuntimeConfig
```

**Sources:**  
[server/config.go:530-555,644-673]()

---

## Mapping Configuration to Subsystems and Server Components

Each major Nakama subsystem consumes its relevant configuration subset from the main `Config` object, accessed via getter methods. This mapping is tightly integrated with server initialization and startup routines.

### Diagram: Configuration Sections with Consuming Server Components

```mermaid
flowchart LR
    subgraph "Config (server/config.go)"
        LoggerConfig["LoggerConfig"]
        MetricsConfig["MetricsConfig"]
        SessionConfig["SessionConfig"]
        SocketConfig["SocketConfig"]
        DatabaseConfig["DatabaseConfig"]
        SocialConfig["SocialConfig"]
        RuntimeConfig["RuntimeConfig"]
        MatchConfig["MatchConfig"]
        TrackerConfig["TrackerConfig"]
        ConsoleConfig["ConsoleConfig"]
        LeaderboardConfig["LeaderboardConfig"]
        MatchmakerConfig["MatchmakerConfig"]
        IAPConfig["IAPConfig"]
        GoogleAuthConfig["GoogleAuthConfig"]
        SatoriConfig["SatoriConfig"]
        StorageConfig["StorageConfig"]
        MFAConfig["MFAConfig"]
        PartyConfig["PartyConfig"]
    end

    LoggerConfig --> LoggingSubsys["Logging Subsystem"]
    MetricsConfig --> MetricsSubsys["Metrics"]
    SessionConfig --> SessionSubsys["Session Management"]
    SocketConfig --> SocketSubsys["Socket / Network Layer"]
    DatabaseConfig --> DatabaseSubsys["Database Connection Pool"]
    SocialConfig --> SocialSubsys["Social Authentication Integrations"]
    RuntimeConfig --> RuntimeSubsys["Script Runtime Environments"]
    MatchConfig --> MatchSubsys["Matchmaking and Matches"]
    TrackerConfig --> TrackerSubsys["Presence and Tracking"]
    ConsoleConfig --> ConsoleSubsys["Admin Console Server"]
    LeaderboardConfig --> LeaderboardSubsys["Leaderboard Caches"]
    MatchmakerConfig --> MatchmakerSubsys["Matchmaker Engine"]
    IAPConfig --> IAPSubsys["In-App Purchases"]
    GoogleAuthConfig --> GoogleAuthSubsys["Google OAuth Provider"]
    SatoriConfig --> SatoriSubsys["Satori Analytics Integration"]
    StorageConfig --> StorageSubsys["Storage System"]
    MFAConfig --> MFASubsys["Multi-Factor Authentication"]
    PartyConfig --> PartySubsys["Party System"]
```

**Sources:**  
[server/config.go:468-492](), [main.go:140-229]()

---

## Security and Best Practices

- **Change all default encryption keys, tokens, and passwords** before running in production. Defaults are insecure.
- **TLS termination is recommended on external load balancers or proxies**, not directly on Nakama. Although Nakama accepts TLS certs, production setups typically use reverse proxies.
- **Use secure, unique server keys** for socket communication to protect client-server authentication.
- **Validate the configuration carefully before startup** to prevent runtime failures or security vulnerabilities.
- **Restrict access to configuration files** containing secrets such as encryption keys and Google credentials.
- **Keep runtime environment variables sanitized** and avoid leaking sensitive information in logs.

---

## Example: Typical Configuration File (nakama.yaml)

```yaml
name: "nakama01"
data_dir: "/var/lib/nakama"
logger:
  level: "info"
  stdout: true
database:
  address:
    - "user:password@localhost:5432/nakama_db"
session:
  encryption_key: "example-session-encryption-key"
  refresh_encryption_key: "example-refresh-encryption-key"
  token_expiry_sec: 60
  refresh_token_expiry_sec: 120
  single_socket: true
socket:
  server_key: "example-server-key"
  port: 7350
runtime:
  http_key: "example-runtime-http-key"
  lua_min_count: 2
  lua_max_count: 8
```

This YAML config illustrates key settings for starting Nakama with session encryption, database connection, socket keys, and runtime parameters.

---

## Summary

Nakama's configuration system is robust and extensible, supporting layered configuration from files, environment variables, and command-line overrides. The configuration struct hierarchically organizes settings across all server subsystems, enabling fine control over runtime behavior. Comprehensive validation ensures that server-critical parameters adhere to constraints and security best practices before spinning up core services.

Understanding this configuration system is foundational to customizing and deploying Nakama clusters effectively.

---

**End of document.**

---

# Page: Server Lifecycle

# Server Lifecycle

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
- server/shutdown.go
- server/shutdown_test.go

</details>



This document details the Nakama server's lifecycle, focusing on startup, runtime, and shutdown, with direct mapping to code entities and configuration. This is essential for understanding deployment, maintenance, and troubleshooting.

## Lifecycle Phases Overview

The Nakama server lifecycle is divided into three main phases:

- **Startup**: Configuration parsing, validation, and component initialization.
- **Runtime**: Handling client connections, request processing, and game state management.
- **Shutdown**: Graceful or immediate termination of services and cleanup.

### Diagram: Nakama Server Lifecycle and Code Entry Points

```mermaid
flowchart TD
    subgraph "NakamaServerLifecycle"
        Start["main.go:main()"] --> ParseArgs["server/config.go:ParseArgs"]
        ParseArgs --> ValidateConfig["server/config.go:ValidateConfig"]
        ValidateConfig --> InitComponents["main.go:Component Initialization"]
        InitComponents --> StartApiServer["server/api.go:StartApiServer"]
        InitComponents --> StartConsoleServer["server/console.go:StartConsoleServer"]
        StartApiServer --> Runtime["Runtime Phase"]
        StartConsoleServer --> Runtime
        Runtime --> SignalReceived["OS Signal (SIGINT/SIGTERM)"]
        SignalReceived --> HandleShutdown["server/shutdown.go:HandleShutdown"]
        HandleShutdown --> Exit["Process Exit"]
    end
```

**Sources:**  
[main.go:67-266](), [server/config.go:63-430](), [server/shutdown.go:26-86]()

---

## Configuration and Startup

The Nakama server startup sequence is initiated in `main.go:main()`. The process includes command-line argument parsing, configuration loading, and validation.

### Command-Line and Special Command Handling

At startup, Nakama checks for special commands before proceeding with normal server initialization:

| Command         | Action                                      |
|-----------------|---------------------------------------------|
| `--version`     | Print version and exit                      |
| `migrate`       | Run database migrations and exit            |
| `check`         | Validate runtime modules and exit           |
| `healthcheck`   | Check server health on configured port      |
| *(none)*        | Proceed to normal server startup            |

#### Diagram: Command Processing and Code Mapping

```mermaid
flowchart TD
    Start["main.go:main()"] --> CheckArgs["os.Args"]
    CheckArgs -->|"--version"| ShowVersion["Print Version"]
    CheckArgs -->|"migrate"| RunMigrate["migrate.RunCmd"]
    CheckArgs -->|"check"| RunCheck["server/CheckRuntime"]
    CheckArgs -->|"healthcheck"| RunHealth["HTTP GET /"]
    CheckArgs -->|"default"| NormalStartup["Normal Startup Sequence"]

    ShowVersion --> Exit["os.Exit"]
    RunMigrate --> Exit
    RunCheck --> Exit
    RunHealth --> Exit
    NormalStartup --> ParseConfig["server/config.go:ParseArgs"]
    ParseConfig --> ValidateConfig["server/config.go:ValidateConfig"]
    ValidateConfig --> DbConnect["server/db.go:DbConnect"]
```

**Sources:**  
[main.go:67-134](), [server/config.go:63-132]()

---

### Core Initialization Sequence

After configuration, Nakama initializes all core components in a defined order. Each step corresponds to specific code entities.

#### Diagram: Component Initialization and Code Entities

```mermaid
sequenceDiagram
    participant Main as "main.go:main()"
    participant Config as "server/config.go:Config"
    participant DB as "server/db.go:DbConnect"
    participant Social as "server/social.NewClient"
    participant Metrics as "server/NewLocalMetrics"
    participant SessionRegistry as "server/NewLocalSessionRegistry"
    participant SessionCache as "server/NewLocalSessionCache"
    participant Tracker as "server/StartLocalTracker"
    participant Router as "server/NewLocalMessageRouter"
    participant LeaderboardCache as "server/NewLocalLeaderboardCache"
    participant LeaderboardRankCache as "server/NewLocalLeaderboardRankCache"
    participant LeaderboardScheduler as "server/NewLocalLeaderboardScheduler"
    participant MatchRegistry as "server/NewLocalMatchRegistry"
    participant Runtime as "server/NewRuntime"
    participant Matchmaker as "server/NewLocalMatchmaker"
    participant PartyRegistry as "server/NewLocalPartyRegistry"
    participant Pipeline as "server/NewPipeline"
    participant ApiServer as "server/StartApiServer"
    participant ConsoleServer as "server/StartConsoleServer"

    Main->>Config: ParseArgs()
    Main->>Config: ValidateConfig()
    Main->>DB: DbConnect()
    Main->>Social: NewClient()
    Main->>Metrics: NewLocalMetrics()
    Main->>SessionRegistry: NewLocalSessionRegistry()
    Main->>SessionCache: NewLocalSessionCache()
    Main->>Tracker: StartLocalTracker()
    Main->>Router: NewLocalMessageRouter()
    Main->>LeaderboardCache: NewLocalLeaderboardCache()
    Main->>LeaderboardRankCache: NewLocalLeaderboardRankCache()
    Main->>LeaderboardScheduler: NewLocalLeaderboardScheduler()
    Main->>MatchRegistry: NewLocalMatchRegistry()
    Main->>Runtime: NewRuntime()
    Main->>Matchmaker: NewLocalMatchmaker()
    Main->>PartyRegistry: NewLocalPartyRegistry()
    Main->>Pipeline: NewPipeline()
    Main->>ApiServer: StartApiServer()
    Main->>ConsoleServer: StartConsoleServer()
```

**Sources:**  
[main.go:136-229](), [server/config.go:63-132](), [server/api.go:96-335](), [server/console.go:110-186]()

---

### API and Console Server Startup

Two main server components are started:

- **API Server** (`server/StartApiServer`):  
  - gRPC server (default port 7349)
  - HTTP gateway (default port 7350)
  - WebSocket endpoint for real-time communication

- **Console Server** (`server/StartConsoleServer`):  
  - gRPC server for admin API (default port 7348)
  - HTTP gateway for web console (default port 7351)
  - Serves the admin dashboard UI embedded assets

Both servers bind to their configured ports and begin accepting connections asynchronously on goroutines.

**Sources:**  
[server/api.go:74-170](), [server/console.go:76-186]()

---

## Runtime Phase

During runtime, Nakama manages client connections, sessions, and request processing.

### Session Management and Presence

When a client connects (typically via WebSocket), the following occurs:

- Token authentication
- Session instantiation (`NewSessionWS` in `server/session_ws.go`)
- Presence registration within the server tracker (`server/tracker.go`)
- Processing incoming and outgoing messages

#### Diagram: WebSocket Session Lifecycle and Code Entities

```mermaid
flowchart LR
    ClientConnect["Client Connect"] --> Authenticate["server/session_ws.go:authenticateToken()"]
    Authenticate --> NewSessionWS["server/session_ws.go:NewSessionWS()"]
    NewSessionWS --> RegisterPresence["server/tracker.go:Track()"]
    RegisterPresence --> MessageProcessing["server/session_ws.go:processMessages()"]
```

**Sources:**  
[server/session_ws.go:78-531](), [server/tracker.go]()

---

### Request Pipeline and Runtime Hooks

All client requests are handled via a request processing pipeline that supports runtime hook invocations for before and after request processing.

This pipeline enables customization through Lua, JavaScript, or native Go runtime extensions by integrating hook handlers.

#### Diagram: Request Pipeline and Hook Execution Model

```mermaid
sequenceDiagram
    participant Client
    participant Session as "server/session_ws.go"
    participant Pipeline as "server/pipeline.go:ProcessRequest"
    participant BeforeHooks as "Runtime: Before Hooks"
    participant CoreHandler as "Core Request Handler"
    participant AfterHooks as "Runtime: After Hooks"

    Client->>Session: Send Request
    Session->>Pipeline: ProcessRequest()
    Pipeline->>BeforeHooks: Execute Before Hooks
    alt Request Modified or Rejected
        BeforeHooks-->>Pipeline: Modified/Rejected Request
    end
    Pipeline->>CoreHandler: Process Core Logic
    CoreHandler-->>Pipeline: Response
    Pipeline->>AfterHooks: Execute After Hooks
    alt Response Modified
        AfterHooks-->>Pipeline: Modified Response
    end
    Pipeline-->>Session: Send Response
    Session-->>Client: Response
```

**Sources:**  
[server/pipeline.go:63-189](), [server/runtime.go](), [server/runtime_lua.go](), [server/runtime_javascript.go](), [server/runtime_go.go]()

---

## Shutdown Process

Nakama supports both immediate and graceful shutdown, triggered by the OS signals SIGINT or SIGTERM.

The shutdown is managed by `HandleShutdown` in `server/shutdown.go`, coordinating orderly termination of matches, runtime, services, and finally the process exit.

### Graceful Shutdown Sequence and Code Mapping

The shutdown process works as:

1. Received OS termination signal triggers `HandleShutdown`.
2. If `shutdown_grace_sec` is greater than zero, a grace timer initiates for shutdown.
3. The match registry is instructed to stop, allowing matches to end gracefully.
4. The runtime shutdown function, if configured, executes with the grace period context.
5. After stopping matches and runtime, the API and Console servers are stopped.
6. Remaining components (matchmaker, leaderboard scheduler, tracker, session registry, etc.) are terminated.
7. Finally, the process exits.

If the grace period expires or a second shutdown signal is received, any ongoing graceful shutdown steps are bypassed, and the termination proceeds immediately.

#### Diagram: Shutdown Sequence and Code Entities

```mermaid
flowchart TD
    Signal["OS Signal (SIGINT/SIGTERM)"] --> HandleShutdown["server/shutdown.go:HandleShutdown()"]
    HandleShutdown --> CheckGrace["Check shutdown_grace_sec"]
    CheckGrace -->|grace > 0| GracefulShutdown["Graceful Shutdown Start"]
    CheckGrace -->|grace = 0| ImmediateShutdown["Immediate Shutdown"]
    GracefulShutdown --> StopMatches["MatchRegistry.Stop()"]
    GracefulShutdown --> RunShutdownFn["RuntimeShutdownFunction"]
    StopMatches --> WaitCompletion["Wait for matches to stop or timer expiry"]
    RunShutdownFn --> WaitCompletion
    ImmediateShutdown --> ForceStop["Force stop matches and runtime"]
    WaitCompletion --> StopServers["Stop ApiServer and ConsoleServer"]
    ForceStop --> StopServers
    StopServers --> StopOthers["Stop other components: Matchmaker, LeaderboardScheduler, Tracker..."]
    StopOthers --> ProcessExit["Process Exit"]
```

**Sources:**  
[main.go:239-266](), [server/shutdown.go:26-86](), [server/config.go:468-570]()

---

### Shutdown Grace Period

- The configuration option `shutdown_grace_sec` defines the grace period duration (in seconds) for shutdown:

  - **0**: No grace period; shutdown is immediate.
  - **>0**: Server waits for this period to allow matches and runtime cleanup.

- During the grace period:

  - New matches are not accepted.
  - Existing authoritative matches receive a stop signal (`MatchRegistry.Stop`).
  - The runtime shutdown function is invoked with a context that times out when grace period expires.
  - If another shutdown signal is received during this time, graceful shutdown is skipped.

This ensures cleaner termination by allowing ongoing matches and processes to conclude without abrupt disconnects.

**Behavior Summary from `HandleShutdown` function:**

- Starts a timer for the grace period if set.
- Concurrently runs the runtime shutdown function as a goroutine if provided.
- Waits for matches to stop or the timer to expire.
- If matches don’t stop before the timer, it forces termination.
- Waits for runtime shutdown function to complete if within grace period.
- Proceed to stop servers and components regardless of grace expiration.

**Sources:**  
[server/shutdown.go:26-86](), [server/shutdown_test.go:27-130](), [server/config.go:468-570]()

---

## Component Relationships and Code Entities

The following diagram maps the main lifecycle components to their code entities, bridging system concepts to code for easier navigation and understanding.

### Diagram: Component Relationships and Code Symbols

```mermaid
classDiagram
    class "main.go:main()" as Main
    class "server/config.go:Config" as Config
    class "server/api.go:ApiServer" as ApiServer
    class "server/console.go:ConsoleServer" as ConsoleServer
    class "server/session_registry.go:SessionRegistry" as SessionRegistry
    class "server/pipeline.go:Pipeline" as Pipeline
    class "server/runtime.go:Runtime" as Runtime
    class "server/message_router.go:MessageRouter" as MessageRouter
    class "server/tracker.go:Tracker" as Tracker
    class "server/match_registry.go:MatchRegistry" as MatchRegistry
    class "server/leaderboard.go:LeaderboardCache" as LeaderboardCache
    class "server/leaderboard.go:LeaderboardRankCache" as LeaderboardRankCache
    class "server/leaderboard.go:LeaderboardScheduler" as LeaderboardScheduler
    class "server/matchmaker.go:Matchmaker" as Matchmaker
    class "server/party_registry.go:PartyRegistry" as PartyRegistry

    Main --> Config : creates
    Main --> ApiServer : starts
    Main --> ConsoleServer : starts
    Main --> SessionRegistry : initializes
    Main --> Pipeline : creates
    Main --> Runtime : initializes
    Main --> MatchRegistry : creates
    Main --> Matchmaker : creates
    ApiServer --> SessionRegistry : manages
    ApiServer --> Pipeline : uses
    Pipeline --> Runtime : calls hooks
    SessionRegistry --> Tracker : updates presence
    Tracker --> MessageRouter : routes messages
    MatchRegistry --> Tracker : registers match events
    ApiServer --> MatchRegistry : uses
    ApiServer --> Matchmaker : uses
    ApiServer --> PartyRegistry : uses
    ConsoleServer --> ApiServer : interacts
    ConsoleServer --> Runtime : uses
    ConsoleServer --> SessionRegistry : uses
    ConsoleServer --> MatchRegistry : uses
    ConsoleServer --> LeaderboardCache : uses
    ConsoleServer --> LeaderboardRankCache : uses
    ConsoleServer --> LeaderboardScheduler : uses
```

**Sources:**  
[main.go:136-229](), [server/api.go:74-155](), [server/console.go:76-187]()

---

## Practical Considerations

### Configuration Parameters Affecting Lifecycle

Key configuration options that impact the server lifecycle are defined in `server/config.go`. The following table summarizes their effects:

| Parameter               | Default                | Description                                       | Lifecycle Impact                                  |
|-------------------------|------------------------|-------------------------------------------------|--------------------------------------------------|
| `name`                  | "nakama"               | Node name                                        | Used in logs, metrics, and cluster identity      |
| `data_dir`              | "./data"               | Data storage directory                           | Determines runtime module and data locations     |
| `shutdown_grace_sec`    | 0                      | Graceful shutdown period in seconds              | Wait time for matches and shutdown hooks         |
| `socket.port`           | 7350                   | Main API port                                   | HTTP/WebSocket client connections                |
| `console.port`          | 7351                   | Console/admin port                              | Admin dashboard and API                           |
| `runtime.path`          | `$data_dir/modules`    | Path to runtime modules                         | Location for custom server logic                  |

**Sources:**  
[server/config.go:468-491]()

---

### Monitoring the Server Lifecycle

- **Startup**: Log entry `"Startup done"` signals completion of initialization.
- **Runtime**: Observe API health and WebSocket activity; metrics are available for monitoring.
- **Shutdown**: Log entry `"Shutdown complete"` indicates server exit.

Nakama provides a healthcheck endpoint (`/` on the main API port) to verify server responsiveness.

**Sources:**  
[main.go:242](), [main.go:265]()

---

## Error Handling in the Lifecycle

Nakama applies error handling at each lifecycle phase:

- **Startup Errors**:  
  - Fatal errors during configuration, database connection, or port binding cause immediate termination with logged details.

- **Runtime Errors**:  
  - Errors are isolated to the session, match, or request in which they occur.
  - Session errors close only the affected connection.
  - Match errors affect only the specific match instance.

- **Shutdown Errors**:  
  - Errors during shutdown are logged but do not prevent the continuation of the shutdown process.

**Common Failure Points:**

| Failure Type       | Handling Strategy                                  |
|--------------------|---------------------------------------------------|
| Database connection | Fatal at startup; retries or recovery handled separately in runtime |
| Port binding       | Fatal at startup                                  |
| Session errors     | Close individual session                          |
| Match errors       | Isolate to that match instance                    |

**Sources:**  
[main.go:158-170](), [server/api.go:161-164](), [server/api.go:316-332](), [server/shutdown.go:26-86]()

---

## Summary

The Nakama server lifecycle follows a well-defined path from startup to shutdown:

1. **Startup**: Configuration loading, validation, and component initialization, including database connection and migration checks.
2. **Runtime**: Managing client sessions, handling requests through a customizable runtime pipeline, and tracking game state.
3. **Shutdown**: Graceful or immediate termination of matches, runtime, API servers, and ancillary components before server exit.

Understanding this lifecycle is foundational for deploying, operating, and troubleshooting Nakama servers efficiently.

---

# Additional Diagrams Linking Natural Language to Code

### Diagram: Nakama Server Startup High-Level Components vs Code

```mermaid
flowchart LR
    ConfigParse["Config Parsing - server/config.go:ParseArgs"] --> ConfigValidate["Config Validation - server/config.go:ValidateConfig"]
    ConfigValidate --> DbConnect["Database Connection - server/db.go:DbConnect"]
    DbConnect --> SocialClient["Social Client - server/social.NewClient"]
    SocialClient --> Metrics["Metrics Setup - server/NewLocalMetrics"]
    Metrics --> SessionRegistry["Session Registry - server/NewLocalSessionRegistry"]
    SessionRegistry --> Tracker["Tracker - server/StartLocalTracker"]
    Tracker --> Router["Message Router - server/NewLocalMessageRouter"]
    Router --> MatchRegistry["Match Registry - server/NewLocalMatchRegistry"]
    MatchRegistry --> RuntimeInit["Runtime - server/NewRuntime"]
    RuntimeInit --> ApiServerStart["API Server - server/api.go:StartApiServer"]
    ApiServerStart --> ConsoleServerStart["Console Server - server/console.go:StartConsoleServer"]
```

### Diagram: Nakama Server Shutdown Key Steps and Code Locations

```mermaid
flowchart LR
    SignalReceived["Signal (SIGINT/SIGTERM)"] --> HandleShutdown["server/shutdown.go:HandleShutdown()"]
    HandleShutdown --> MatchStop["MatchRegistry.Stop() - server/match_registry.go"]
    HandleShutdown --> RuntimeShutdownFn["Runtime Shutdown Function - server/runtime.go"]
    HandleShutdown --> ServersStop["ApiServer.Stop / ConsoleServer.Stop - server/api.go, server/console.go"]
    ServersStop --> OtherComponentsStop["Stop Matchmaker, Metrics, Trackers, etc."]
    OtherComponentsStop --> ExitProcess["Process Exit"]
```

**Sources:**  
[main.go:67-266](), [server/shutdown.go:26-86](), [server/api.go:74-170](), [server/console.go:76-186]()

---

**This completes the documentation of Nakama's Server Lifecycle.**

---

# Page: Runtime Environment

# Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- server/runtime.go
- server/runtime_go.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_nakama.go

</details>



The Runtime Environment is a core component of the Nakama server that enables developers to extend server functionality by writing custom server-side code. It provides the capability to implement backend game logic, custom API endpoints, and integrations with external services. The runtime system supports multiple languages—Lua, JavaScript/TypeScript, and Go—offering flexibility to developers with different language preferences or performance needs.

## Overview

Nakama's runtime system acts as the execution platform for your custom code modules, bridging your logic with Nakama's core backend infrastructure. It manages the lifecycle of loaded scripts/plugins, dispatches incoming requests to registered functions, and provides an API surface exposing Nakama's core services such as storage, authentication, matches, leaderboards, and social graph.

The runtime environment is managed by a central **Runtime Manager** that orchestrates multiple language runtimes. Each runtime hosts one or more loaded modules, which register specific callback functions triggered on API calls, real-time messages, or server events.

```mermaid
flowchart TD
    Client["Game Clients"] -->|API Requests| Nakama["Nakama Server"]
    
    subgraph "Runtime Environment"
        Nakama --> RuntimeManager["Runtime Manager"]
        RuntimeManager --> LuaRT["Lua Runtime"]
        RuntimeManager --> JsRT["JavaScript Runtime"]
        RuntimeManager --> GoRT["Go Runtime"]
        
        LuaRT --> LuaNakama["RuntimeLuaNakamaModule"]
        JsRT --> JsNakama["RuntimeJavascriptNakamaModule"]
        GoRT --> GoNakama["RuntimeGoNakamaModule"]
    end
    
    subgraph "Server Core Services"
        RuntimeManager --> CoreAPI["Core API"]
        CoreAPI --> Storage["Storage"]
        CoreAPI --> Auth["Authentication"]
        CoreAPI --> Matches["Match System"]
        CoreAPI --> Social["Social Graph"]
        CoreAPI --> Leaderboards["Leaderboards"]
        CoreAPI --> Satori["Satori Integration"]
    end
    
    subgraph "Code Extensions"
        LuaRT -.-> RPCFunctions["RPC Functions"]
        JsRT -.-> Hooks["Runtime Hooks"]
        GoRT -.-> MatchHandlers["Match Handlers"]
    end
```

Sources:  
- [server/runtime.go:39-48]()  
- [server/runtime_lua_nakama.go:62-132]()  
- [server/runtime_javascript_nakama.go:59-123]()  
- [server/runtime_go_nakama.go:42-95]()  
- [internal/satori/satori.go:40-62]()

## Supported Runtime Languages

### Lua Runtime

Lua is a lightweight, embedded scripting language favored for its simple syntax and small footprint. Nakama embeds a Lua VM based on gopher-lua, enhanced for game backend use. Your Lua modules load as `.lua` files, register callbacks, and execute with access to Nakama's APIs.

```mermaid
classDiagram
    class RuntimeLuaNakamaModule {
        +logger: *zap.Logger
        +db: *sql.DB
        +config: Config
        +socialClient: *social.Client
        +leaderboardCache: LeaderboardCache
        +rankCache: LeaderboardRankCache
        +localCache: *RuntimeLuaLocalCache
        +satori: runtime.Satori
        +Loader(l *lua.LState) int
        +registerRPC(l *lua.LState) int
        +registerReqBefore(l *lua.LState) int
        +registerReqAfter(l *lua.LState) int
        +registerRTBefore(l *lua.LState) int
        +registerRTAfter(l *lua.LState) int
        +registerShutdown(l *lua.LState) int
        +runOnce(l *lua.LState) int
    }
    
    class RuntimeProviderLua {
        +logger: *zap.Logger
        +db: *sql.DB
        +stdLibs: map[string]lua.LGFunction
        +poolCh: chan *RuntimeLua
        +maxCount: uint32
        +Rpc(ctx context.Context, id string, ...) (string, error, codes.Code)
        +BeforeRt(ctx context.Context, id string, ...) (*rtapi.Envelope, error)
        +AfterRt(ctx context.Context, id string, ...) error
        +Shutdown(ctx context.Context) error
    }
    
    RuntimeProviderLua --> RuntimeLuaNakamaModule : uses
```

Sources:  
- [server/runtime_lua_nakama.go:62-132]()  
- [server/runtime_lua_nakama.go:522-537]()  
- [server/runtime_lua.go:89-114]()

### JavaScript Runtime

The JavaScript/TypeScript runtime allows the use of modern JavaScript features and optionally TypeScript for type safety. It runs on Goja, a pure Go ECMAScript engine. This runtime loads your `index.js` (entry point) and supporting JS modules, initializes them, and executes registered callbacks.

```mermaid
classDiagram
    class RuntimeJavascriptNakamaModule {
        +ctx: context.Context
        +logger: *zap.Logger
        +config: Config
        +db: *sql.DB
        +protojsonMarshaler: *protojson.MarshalOptions
        +protojsonUnmarshaler: *protojson.UnmarshalOptions
        +localCache: *RuntimeJavascriptLocalCache
        +satori: runtime.Satori
        +Constructor(r *goja.Runtime) (*goja.Object, error)
        +mappings(r *goja.Runtime) map[string]func(goja.FunctionCall) goja.Value
        +satoriConstructor(r *goja.Runtime) (*goja.Object, error)
    }
    
    class RuntimeProviderJS {
        +logger: *zap.Logger
        +db: *sql.DB
        +config: Config
        +version: string
        +poolCh: chan *RuntimeJS
        +maxCount: uint32
        +Rpc(ctx context.Context, id string, ...) (string, error, codes.Code)
        +BeforeRt(ctx context.Context, id string, ...) (*rtapi.Envelope, error)
        +AfterRt(ctx context.Context, id string, ...) error
        +Shutdown(ctx context.Context) error
    }
    
    RuntimeProviderJS --> RuntimeJavascriptNakamaModule : uses
```

Sources:  
- [server/runtime_javascript_nakama.go:59-123]()  
- [server/runtime_javascript_nakama.go:125-143]()  
- [server/runtime_javascript.go:47-62]()  
- [server/runtime_javascript.go:151-176]()

### Go Runtime

The Go runtime enables writing native Go plugins compiled as `.so` files and loaded dynamically at server startup. This runtime offers the maximum performance and allows deep integration with Nakama's internals, using interfaces defined in Nakama's runtime package.

```mermaid
classDiagram
    class RuntimeGoNakamaModule {
        +logger: *zap.Logger
        +db: *sql.DB
        +config: Config
        +socialClient: *social.Client
        +leaderboardCache: LeaderboardCache
        +leaderboardRankCache: LeaderboardRankCache
        +storageIndex: StorageIndex
        +satori: runtime.Satori
        +fleetManager: runtime.FleetManager
        +AuthenticateApple(ctx context.Context, token, username string, create bool) (string, string, bool, error)
        +AuthenticateCustom(ctx context.Context, id, username string, create bool) (string, string, bool, error)
        +StorageRead(ctx context.Context, ...) ([]*api.StorageObject, error)
        +StorageWrite(ctx context.Context, ...) ([]*api.StorageObject, error)
    }
    
    class RuntimeGoInitializer {
        +logger: runtime.Logger
        +db: *sql.DB
        +node: string
        +version: string
        +env: map[string]string
        +nk: runtime.NakamaModule
        +config: Config
        +RegisterRpc(id string, fn func(...)) error
        +RegisterBeforeRt(id string, fn func(...)) error
        +RegisterAfterRt(id string, fn func(...)) error
        +RegisterMatch(name string, fn func(...)) error
        +RegisterShutdown(fn func(...)) error
        +RegisterStorageIndexFilter(indexName string, fn func(...)) error
    }
    
    RuntimeGoInitializer --> RuntimeGoNakamaModule : uses
```

Sources:  
- [server/runtime_go_nakama.go:42-95]()  
- [server/runtime_go.go:42-81]()  
- [server/runtime_go.go:106-112]()

## Runtime Execution Flow

Nakama manages execution of custom code via a layered hook and callback system, allowing runtime modules to hook into the request lifecycle or handle specific server events such as matchmaking, tournaments, or leaderboards.

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant API as "API Server"
    participant Runtime as "Runtime Manager"
    participant Before as "Before Hooks"
    participant Core as "Core Logic"
    participant After as "After Hooks"
    
    Client->>API: Request (RPC, API call, etc.)
    API->>Runtime: Process Request
    
    opt Before Hook Registered
        Runtime->>Before: Execute Before Hook
        alt Hook modifies request
            Before-->>Runtime: Modified Request
        else Hook rejects request
            Before-->>Runtime: Error Response
            Runtime-->>API: Error Response
            API-->>Client: Error Response
        end
    end
    
    Runtime->>Core: Execute Core Logic
    Core-->>Runtime: Response
    
    opt After Hook Registered
        Runtime->>After: Execute After Hook
        alt Hook modifies response
            After-->>Runtime: Modified Response
        end
    end
    
    Runtime-->>API: Final Response
    API-->>Client: Response to Client
```

Sources:  
- [server/runtime.go:339-414]()  
- [server/runtime_lua_nakama.go:360-403]()  
- [server/runtime_javascript_init.go:104-110]()

## Module Loading and Initialization

### Lua Module Loading

At server startup, Nakama scans configured runtime directories for `.lua` files. These modules are loaded into memory and their code executed in the Lua VM, registering callback functions (e.g., RPCs, hooks, match handlers).

```mermaid
flowchart TD
    Start["Server Startup"] --> ScanDir["Scan Runtime Directory"]
    ScanDir --> LoadLua["Load .lua Files"]
    LoadLua --> ExecCode["Execute Lua Module Code"]
    ExecCode --> RegisterCallbacks["Register Callbacks:
    - RPC Functions
    - Before/After Hooks
    - Match Handlers"]
    RegisterCallbacks --> Ready["Runtime Ready"]
```

Sources:  
- [server/runtime_lua.go:117-123]()  
- [server/runtime_lua.go:331-534]()

### JavaScript Module Loading

For JavaScript/TypeScript, Nakama loads the `index.js` entry point and supporting modules, parses the code, and calls the exported `InitModule()` function to register callbacks. Global variables can be frozen to prevent modification.

```mermaid
flowchart TD
    Start["Server Startup"] --> ScanDir["Scan Runtime Directory"]
    ScanDir --> LoadJS["Load index.js and Modules"]
    LoadJS --> ParseJS["Parse JavaScript Code"]
    ParseJS --> CallInit["Call InitModule()"]
    CallInit --> RegisterCallbacks["Register Callbacks:
    - RPC Functions
    - Before/After Hooks
    - Match Handlers"]
    RegisterCallbacks --> FreezeGlobals["Freeze Global Variables"]
    FreezeGlobals --> Ready["Runtime Ready"]
```

Sources:  
- [server/runtime_javascript.go:46-62]()  
- [server/runtime_javascript_init.go:29-31]()  
- [server/runtime_javascript.go:179-186]()

### Go Module Loading

Go plugins are compiled shared objects loaded dynamically by Nakama. During initialization, Nakama looks up an exported `InitModule` symbol and calls it, allowing the module to register its RPCs, hooks, match handlers, and other callbacks.

```mermaid
flowchart TD
    Start["Server Startup"] --> ScanDir["Scan Runtime Directory"]
    ScanDir --> LoadSO["Load .so Plugin Files"]
    LoadSO --> LookupInit["Lookup InitModule Symbol"]
    LookupInit --> CallInit["Call InitModule()"]
    CallInit --> Register["Register:
    - RPC Functions
    - Before/After Hooks
    - Match Handlers"]
    Register --> Ready["Runtime Ready"]
```

Sources:  
- [server/runtime_go.go:42-81]()  
- [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37-43]()

## Runtime Context and Environment

Your runtime code executes with a context enriched with information about the request and environment. This context provides access to server configuration, request metadata, user identity, session info, and match-specific data if relevant.

| Context Key               | Description                                                  |
|---------------------------|--------------------------------------------------------------|
| `RUNTIME_CTX_ENV`          | Environment variables from server configuration               |
| `RUNTIME_CTX_MODE`         | Execution mode (e.g., "rpc", "before", "after", "match")      |
| `RUNTIME_CTX_NODE`         | Server node ID where the code is executing                     |
| `RUNTIME_CTX_VERSION`      | Nakama server version                                         |
| `RUNTIME_CTX_HEADERS`      | HTTP headers from incoming API request                        |
| `RUNTIME_CTX_QUERY_PARAMS` | Query parameters from the request URL                         |
| `RUNTIME_CTX_USER_ID`      | ID of user making the request                                 |
| `RUNTIME_CTX_USERNAME`     | Username of user                                              |
| `RUNTIME_CTX_VARS`         | Session variables                                              |
| `RUNTIME_CTX_USER_SESSION_EXP` | Session expiry time in seconds                              |
| `RUNTIME_CTX_SESSION_ID`   | Session identifier                                           |
| `RUNTIME_CTX_LANG`         | Language code set by the client                               |
| `RUNTIME_CTX_CLIENT_IP`    | IP address of the client                                      |
| `RUNTIME_CTX_CLIENT_PORT`  | Port number of the client                                     |
| `RUNTIME_CTX_MATCH_ID`     | Active match identifier for authoritative multiplayer matches |
| `RUNTIME_CTX_MATCH_NODE`   | Node running the authoritative match                           |
| `RUNTIME_CTX_MATCH_LABEL`  | Labels associated with the match                              |
| `RUNTIME_CTX_MATCH_TICK_RATE` | Tick rate of the authoritative match                        |

Sources:  
- [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:102-160]()  
- [server/runtime_lua_nakama.go:635-638]()

## Runtime Registration Functions

Custom code must register functions to be called by Nakama during specific operations. These include:

| Registration Function         | Purpose                                  |
|------------------------------|------------------------------------------|
| `registerRpc`                | Register an RPC (remote procedure call) |
| `registerReqBefore` / `registerRtBefore` | Before-hook for HTTP or realtime request |
| `registerReqAfter` / `registerRtAfter`   | After-hook for HTTP or realtime request  |
| `registerMatchmakerMatched`  | Callback when matchmaker finds matches  |
| `registerTournamentEnd`      | Callback when tournaments end           |
| `registerTournamentReset`    | Callback when tournaments reset         |
| `registerLeaderboardReset`   | Callback when leaderboards reset        |
| `registerShutdown`           | Callback for server shutdown             |
| `registerMatch`              | Register authoritative match handlers   |
| `registerStorageIndex`       | Register storage index for optimized queries |
| `registerStorageIndexFilter` | Register filters used in storage indices  |
| `registerMatchmakerOverride`| Override default matchmaker logic        |

```mermaid
flowchart TD
    subgraph "Runtime Registration"
        RegisterRPC["registerRpc()"]
        RegisterHooks["registerReqBefore()/registerReqAfter()
                      registerRtBefore()/registerRtAfter()"]
        RegisterEvents["registerMatchmakerMatched()
                       registerTournamentEnd()
                       registerTournamentReset()
                       registerLeaderboardReset()
                       registerShutdown()"]
        RegisterStorage["registerStorageIndex()
                        registerStorageIndexFilter()"]
        RegisterMatch["registerMatch()"]
        RegisterMatchmaker["registerMatchmakerOverride()"]
    end
    
    subgraph "Runtime Execution"
        RPCExecution["RPC Function Execution"]
        HookExecution["Before/After Hook Execution"]
        EventExecution["Event Handler Execution"]
        MatchExecution["Match Handler Execution"]
        StorageExecution["Storage Filter Execution"]
        MatchmakerExecution["Matchmaker Override Execution"]
    end
    
    RegisterRPC --> RPCExecution
    RegisterHooks --> HookExecution
    RegisterEvents --> EventExecution
    RegisterMatch --> MatchExecution
    RegisterStorage --> StorageExecution
    RegisterMatchmaker --> MatchmakerExecution
```

Sources:  
- [server/runtime_lua_nakama.go:334-597]()  
- [server/runtime_javascript_init.go:102-179]()  
- [server/runtime_go.go:106-112]()

## Nakama Module API

Each runtime exposes a Nakama module API that wraps Nakama's backend functionality, enabling custom code full access to server features such as authentication, storage, matchmaking, leaderboards, notifications, parties, wallet, tournament, and more.

```mermaid
classDiagram
    class NakamaModule {
        +Authenticate Methods
        +Account Methods
        +Friends Methods
        +Groups Methods
        +Leaderboard Methods
        +Match Methods
        +Notification Methods
        +Storage Methods
        +Tournament Methods
        +Wallet Methods
        +Utils Methods
        +Metrics Methods
        +Satori Methods
        +Party Methods
    }
    
    class AuthenticateMethods {
        +authenticateApple()
        +authenticateCustom()
        +authenticateDevice()
        +authenticateEmail()
        +authenticateFacebook()
        +authenticateFacebookInstantGame()
        +authenticateGameCenter()
        +authenticateGoogle()
        +authenticateSteam()
        +authenticateTokenGenerate()
    }
    
    class StorageMethods {
        +storageList()
        +storageRead()
        +storageWrite()
        +storageDelete()
        +storageIndexList()
        +multiUpdate()
    }
    
    class MatchMethods {
        +matchCreate()
        +matchGet()
        +matchList()
        +matchSignal()
    }
    
    class MetricsMethods {
        +metricsCounterAdd()
        +metricsGaugeSet()
        +metricsTimerRecord()
    }
    
    class SatoriMethods {
        +getSatori()
        +authenticate()
        +eventsPublish()
        +flagsList()
        +flagsGet()
        +flagsUpdate()
        +propertiesGet()
        +propertiesUpdate()
    }
    
    class PartyMethods {
        +partyList()
    }
    
    NakamaModule --> AuthenticateMethods
    NakamaModule --> StorageMethods
    NakamaModule --> MatchMethods
    NakamaModule --> MetricsMethods
    NakamaModule --> SatoriMethods
    NakamaModule --> PartyMethods
```

Sources:  
- [server/runtime_lua_nakama.go:134-326]()  
- [server/runtime_javascript_nakama.go:145-313]()  
- [server/runtime_go_nakama.go:97-399]()  
- [internal/satori/satori.go:212-369]()

## Runtime Execution Modes

Nakama executes runtime code in different modes depending on context:

| Mode                        | Description                             |
|-----------------------------|--------------------------------------|
| `RuntimeExecutionModeRPC`    | RPC function execution                |
| `RuntimeExecutionModeBefore` | Before-hooks for API or realtime       |
| `RuntimeExecutionModeAfter`  | After-hooks for API or realtime        |
| `RuntimeExecutionModeMatchmaker` | Matchmaker matched callback         |
| `RuntimeExecutionModeTournamentEnd` | Tournament end callback             |
| `RuntimeExecutionModeTournamentReset` | Tournament reset callback           |
| `RuntimeExecutionModeLeaderboardReset` | Leaderboard reset callback          |
| `RuntimeExecutionModeMatch`  | Authoritative match handler execution |
| `RuntimeExecutionModeRunOnce`| One-time initialization code          |
| `RuntimeExecutionModeShutdown`| Server shutdown callback              |
| `RuntimeExecutionModeStorageIndexFilter` | Storage index filtering            |
| `RuntimeExecutionModeMatchmakerOverride` | Matchmaker override callback       |
| `RuntimeExecutionModeIAPNotification` | In-App Purchase notification handler|
| `RuntimeExecutionModeSubscriptionNotification` | Subscription notification handler  |

```mermaid
flowchart TD
    subgraph "Request Lifecycle"
        Client["Client Request"] --> BeforeHook["Before Hook"]
        BeforeHook --> CoreLogic["Core Logic"]
        CoreLogic --> AfterHook["After Hook"]
        AfterHook --> Response["Response to Client"]
    end
    
    subgraph "Event-Based Execution"
        Events["Server Events"] --> EventHandlers["Event Handlers"]
        EventHandlers --> CustomLogic["Custom Logic"]
    end
    
    subgraph "Execution Modes"
        RPC["RPC Mode"]
        Before["Before Mode"]
        After["After Mode"]
        Matchmaker["Matchmaker Mode"]
        Tournament["Tournament End/Reset Mode"]
        Leaderboard["Leaderboard Reset Mode"]
        Match["Match Mode"]
        RunOnce["RunOnce Mode"]
        Shutdown["Shutdown Mode"]
        StorageFilter["Storage Index Filter Mode"]
        MatchmakerOverride["Matchmaker Override Mode"]
        IAP["IAP Notification Mode"]
        Subscription["Subscription Notification Mode"]
    end
    
    BeforeHook --> Before
    AfterHook --> After
    Client --> RPC
    Events --> Matchmaker
    Events --> Tournament
    Events --> Leaderboard
    Events --> Match
    Events --> Shutdown
    Events --> StorageFilter
    Events --> MatchmakerOverride
    Events --> IAP
    Events --> Subscription
```

Sources:  
- [server/runtime.go:51-76]()  
- [server/runtime_lua.go:601-627]()

## Local Caching

The runtime system provides an in-memory local cache which can be used by your custom code to store frequently accessed data during runtime execution. This cache is scoped per runtime instance and accessed via functions like `localcacheGet`, `localcachePut`, `localcacheDelete`, and `localcacheClear`.

```mermaid
flowchart LR
    RuntimeCode["Runtime Code"] -->|localcachePut| Cache["Local Cache"]
    RuntimeCode -->|localcacheGet| Cache
    RuntimeCode -->|localcacheDelete| Cache
    RuntimeCode -->|localcacheClear| Cache
```

This cache helps reduce overhead from repeatedly fetching data from databases or external services during runtime executions.

```mermaid
sequenceDiagram
    participant Code as "Runtime Code"
    participant Cache as "Local Cache"
    participant DB as "Database"
    
    Code->>Cache: localcacheGet("config")
    alt Cache Hit
        Cache-->>Code: Return cached value
    else Cache Miss
        Code->>DB: Query database
        DB-->>Code: Return data
        Code->>Cache: localcachePut("config", data, ttl)
    end
    
    Note over Code,Cache: Later execution...
    
    Code->>Cache: localcacheGet("config")
    Cache-->>Code: Return cached value
```

Sources:  
- [server/runtime_lua_nakama.go:758-798]()  
- [server/runtime_javascript_nakama.go:301-304]()

## Runtime Lifecycle

The runtime starts by loading enabled modules. For each module, its code is parsed and executed to register callbacks. During operation, Nakama maintains a pool of runtime instances. When a request triggering runtime code arrives, Nakama fetches an available runtime instance from the pool, executes the registered function, then returns the instance to the pool for reuse. This reuse minimizes performance overhead.

On server shutdown, registered shutdown callbacks execute to allow cleanup.

```mermaid
flowchart TD
    Start["Server Startup"] --> LoadModules["Load Runtime Modules"]
    LoadModules --> Initialize["Initialize Modules"]
    Initialize --> RegisterCallbacks["Register Callbacks"]
    RegisterCallbacks --> WaitRequests["Wait for Requests"]
    
    WaitRequests --> ExecuteCode["Execute Custom Code"]
    ExecuteCode --> CacheResult["Cache Results (Optional)"]
    ExecuteCode --> ReturnToPool["Return Runtime to Pool"]
    
    WaitRequests --> Shutdown["Server Shutdown"]
    Shutdown --> ExecuteShutdown["Execute Shutdown Callbacks"]
    ExecuteShutdown --> End["End"]
```

Sources:  
- [server/runtime_lua.go:108-111]()  
- [server/runtime_javascript.go:170-173]()

---

This page serves as the high-level entry point to understanding Nakama’s runtime environment, its languages, execution flow, and APIs. For detailed information, usage, and API references, see the child pages:

- See [Lua Runtime](#3.1) for Lua scripting integration, API, and context details.  
- See [JavaScript Runtime](#3.2) for JavaScript/TypeScript runtime usage, VM management, and modules.  
- See [Go Runtime](#3.3) for Go plugin development, native integration, and usage patterns.  
- See [Runtime Hooks](#3.4) for the before/after hook system for API requests, RPC functions, and event handlers.

The runtime system is a powerful extensibility tool, enabling complex game backend logic to run directly within Nakama’s distributed server infrastructure.

Sources Summary:  
- [server/runtime.go:39-48]()  
- [server/runtime_lua_nakama.go:62-132]()  
- [server/runtime_lua.go:89-114,117-123,331-534,758-798]()  
- [server/runtime_javascript_nakama.go:59-143]()  
- [server/runtime_javascript.go:46-62,151-176,170-173]()  
- [server/runtime_javascript_init.go:29-31,102-179,104-110]()  
- [server/runtime_go_nakama.go:42-95]()  
- [server/runtime_go.go:42-81,106-112]()  
- [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37-43,102-160]()  
- [internal/satori/satori.go:40-62,212-369]()

---

# Page: Lua Runtime

# Lua Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- internal/gopher-lua/_state.go
- internal/gopher-lua/state.go
- internal/gopher-lua/state_test.go
- internal/gopher-lua/value.go
- server/pipeline_rpc.go
- server/runtime.go
- server/runtime_go.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_javascript_localcache.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_context.go
- server/runtime_lua_localcache.go
- server/runtime_lua_nakama.go
- server/runtime_lua_utils.go

</details>



The Lua Runtime in Nakama enables developers to write custom server-side logic using the Lua programming language. This runtime integrates deeply with Nakama’s core systems to provide extensibility while maintaining performance and reliability. This page documents the Lua Runtime’s implementation, data flow, key functions, and runtime context.

For multi-language runtime details, see also [JavaScript Runtime](#3.2) and [Go Runtime](#3.3).

---

## Overview

Nakama embeds a Lua runtime environment powered by [GopherLua](https://github.com/yuin/gopher-lua), a Lua VM implemented in Go. In Nakama, `RuntimeLuaNakamaModule` bridges Lua execution with Nakama server functionality, exposing API methods for game logic, authentication, storage, real-time multiplayer, and more.

Lua scripts are loaded and executed within a sandboxed VM session that interacts with the server for stateful and stateless operations.

```mermaid
flowchart TB
    subgraph "Nakama Server"
        API["API Layer"]
        Core["Core Server"]
        
        subgraph "Runtime Environment"
            LuaVM["Lua VM (GopherLua)"]
            LuaNakamaModule["RuntimeLuaNakamaModule"]
            LuaScripts["Lua Scripts (.lua files)"]
        end
        
        Database[(Database)]
    end
    
    Client["Game Client"]
    
    Client -- "RPC/API Calls" --> API
    API --> Core
    Core <--> LuaNakamaModule
    LuaNakamaModule <--> LuaVM
    LuaVM <--> LuaScripts
    LuaNakamaModule <--> Database
```

**Sources:** [server/runtime_lua_nakama.go:62-132](), [CHANGELOG.md:1-100]()

---

## Architecture

At the core, the Lua runtime relies on:

- **`RuntimeLuaNakamaModule`**: The central Go struct exposing Nakama server functionality to Lua scripts.
- **GopherLua VM**: The Lua interpreter in Go running user scripts.
- **Lua Scripts**: Developer-authored `.lua` files containing logic and hook registrations.

This modular design allows asynchronous execution of scripts that handle game events or custom API calls.

```mermaid
classDiagram
    class RuntimeLuaNakamaModule {
        +logger *zap.Logger
        +db *sql.DB
        +protojsonMarshaler *protojson.MarshalOptions
        +protojsonUnmarshaler *protojson.UnmarshalOptions
        +config Config
        +socialClient *social.Client
        +leaderboardCache LeaderboardCache
        +rankCache LeaderboardRankCache
        +leaderboardScheduler LeaderboardScheduler
        +sessionRegistry SessionRegistry
        +sessionCache SessionCache
        +statusRegistry StatusRegistry
        +matchRegistry MatchRegistry
        +partyRegistry PartyRegistry
        +tracker Tracker
        +metrics Metrics
        +storageIndex StorageIndex
        +streamManager StreamManager
        +router MessageRouter
        +once *sync.Once
        +localCache *RuntimeLuaLocalCache
        +registerCallbackFn func(RuntimeExecutionMode, string, *lua.LFunction)
        +announceCallbackFn func(RuntimeExecutionMode, string)
        +httpClient *http.Client
        +httpClientInsecure *http.Client
        +node string
        +matchCreateFn RuntimeMatchCreateFunction
        +eventFn RuntimeEventCustomFunction
        +satori runtime.Satori
        +Loader(l *lua.LState) int
        +registerRPC(l *lua.LState) int
        +registerReqBefore(l *lua.LState) int
        +registerReqAfter(l *lua.LState) int
        +registerRTBefore(l *lua.LState) int
        +registerRTAfter(l *lua.LState) int
        +event(l *lua.LState) int
        +storageRead(l *lua.LState) int
        +storageWrite(l *lua.LState) int
        +httpRequest(l *lua.LState) int
        +authenticateEmail(l *lua.LState) int
        +matchCreate(l *lua.LState) int
        +leaderboardRecordWrite(l *lua.LState) int
        +notificationSend(l *lua.LState) int
        +localcacheGet(l *lua.LState) int
        +localcachePut(l *lua.LState) int
        +localcacheDelete(l *lua.LState) int
        +localcacheClear(l *lua.LState) int
        +metricsCounterAdd(l *lua.LState) int
        +metricsGaugeSet(l *lua.LState) int
        +metricsTimerRecord(l *lua.LState) int
        +runOnce(l *lua.LState) int
    }
```

**Sources:** [server/runtime_lua_nakama.go:63-132]()

---

## Function Registration

When the Nakama Lua module loads, it registers a wide range of functions callable from Lua scripts. This happens in the `Loader` method of `RuntimeLuaNakamaModule` which returns a Lua table mapping function names to Go implementations.

```mermaid
flowchart LR
    subgraph "Lua Script"
        InitModule["InitModule()"]
        RegisterFunctions["Register Functions"]
        CustomLogic["Custom Game Logic"]
    end
    
    subgraph "Nakama Module"
        Loader["Loader()"]
        FunctionMap["Function Mappings"]
        RegisterCallbacks["Register Callbacks"]
    end
    
    InitModule --> RegisterFunctions
    RegisterFunctions --> Loader
    Loader --> FunctionMap
    FunctionMap --> RegisterCallbacks
    RegisterCallbacks --> CustomLogic
```

Examples of registered functions include:

- **Hook Registrations**: `register_rpc`, `register_req_before`, `register_req_after`, `register_rt_before`, `register_rt_after`, `register_matchmaker_matched`, etc.
- **Authentication**: `authenticate_apple`, `authenticate_custom`, `authenticate_email`, and others.
- **Storage APIs**: `storage_read`, `storage_write`, `storage_delete`, `storage_list`.
- **Social APIs**: `friends_add`, `group_create`, `channel_message_send`.
- **Match APIs**: `match_create`, `match_get`, `match_list`, `match_signal`.
- **Leaderboard/Tournament APIs**: `leaderboard_create`, `leaderboard_record_write`, `tournament_join`.
- **Misc Utilities**: `json_encode`, `base64_encode`, `http_request`, `uuid_v4`.
- **Metrics**: `metrics_counter_add`, `metrics_gauge_set`, `metrics_timer_record`.
- **Caching**: `localcache_get`, `localcache_put`, `localcache_delete`, `localcache_clear`.

**Sources:** [server/runtime_lua_nakama.go:134-332]()

---

## Hook Registration

Lua scripts can register hooks to extend or override Nakama's API and Realtime message processing. The Lua runtime supports:

| Hook Type               | Register Function              | Description                                   |
|------------------------|------------------------------|-----------------------------------------------|
| RPC                    | `register_rpc`                | Register custom RPC functions                  |
| Before API Request      | `register_req_before`         | Intercept API requests before processing       |
| After API Response      | `register_req_after`          | Intercept API responses after processing       |
| Before Realtime        | `register_rt_before`          | Intercept realtime messages before processing  |
| After Realtime         | `register_rt_after`           | Intercept realtime messages after processing   |
| Matchmaker Matched     | `register_matchmaker_matched` | Called when matchmaker finds player matches    |
| Tournament End         | `register_tournament_end`     | Called when a tournament ends                   |
| Tournament Reset       | `register_tournament_reset`   | Called when a tournament resets                 |
| Leaderboard Reset      | `register_leaderboard_reset`  | Called when leaderboard resets                  |
| Server Shutdown        | `register_shutdown`            | Called when server is shutting down             |
| Storage Index Creation | `register_storage_index`       | Register new storage index                      |
| Storage Index Filter   | `register_storage_index_filter`| Register a filter function for storage indexes |

These hooks enable developers to run custom code in response to a wide array of server events and API lifecycles.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant Hook
    participant Handler
    
    Client->>Server: API Request
    Server->>Hook: Before Hook
    Hook->>Hook: Process Request
    Hook->>Server: Modified Request
    Server->>Handler: Process Request
    Handler->>Server: Response
    Server->>Hook: After Hook
    Hook->>Hook: Process Response
    Hook->>Server: Modified Response
    Server->>Client: API Response
```

**Sources:** [server/runtime_lua_nakama.go:334-597]()

---

## RPC Registration and Invocation

RPC functions allow clients to invoke custom Lua server logic via Nakama's RPC API.

Sequence of RPC invocation:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant LuaRuntime
    participant RPC
    
    Client->>Server: RPC Call (id, payload)
    Server->>LuaRuntime: Find RPC Handler
    LuaRuntime->>RPC: Execute Function
    RPC->>RPC: Process Logic
    RPC->>LuaRuntime: Return Result
    LuaRuntime->>Server: Format Response
    Server->>Client: RPC Response
```

Lua Usage Example:

```lua
local nk = require("nakama")

function my_rpc_function(ctx, payload)
    -- Custom RPC logic
    return payload
end

nk.register_rpc("my_rpc_id", my_rpc_function)
```

Nakama will call the registered Lua function when an RPC with the matching id is received from a client.

**Sources:** [server/runtime_lua_nakama.go:334-357](), [server/pipeline_rpc.go:28-84]()

---

## Runtime Context

Lua scripts receive runtime context information as a Lua table that exposes environmental and execution metadata. This includes:

- Execution mode (e.g., `"rpc"`, `"before"`, `"after"`).
- Server node name.
- Server version.
- HTTP request headers and query parameters.
- User ID and username (if authenticated).
- Variables associated with the request.
- Session expiry timestamp.
- Session ID.
- Client IP and port.
- Request language code.
- Trace ID for telemetry correlation.

The context table is created by `NewRuntimeLuaContext`. It converts Go maps and values into Lua tables and primitives for easy access within Lua scripts.

```mermaid
flowchart TD
    subgraph "Runtime Context"
        ExecutionMode["Execution Mode"]
        UserInfo["User ID & Username"]
        SessionInfo["Session Data"]
        EnvVars["Environment Variables"]
        ServerInfo["Server Node & Version"]
        ClientInfo["Client IP, Port, Lang"]
        Headers["Request Headers & Query Params"]
        Trace["Trace ID"]
    end
    
    subgraph "Lua Script"
        ContextAccess["Access Context"]
        UseContext["Use Context Data"]
    end
    
    ExecutionMode --> ContextAccess
    UserInfo --> ContextAccess
    SessionInfo --> ContextAccess
    EnvVars --> ContextAccess
    ServerInfo --> ContextAccess
    ClientInfo --> ContextAccess
    Headers --> ContextAccess
    Trace --> ContextAccess
    
    ContextAccess --> UseContext
```

The context is an essential structured data object passed to callbacks for informed logic execution.

**Sources:** [server/runtime_lua_context.go:46-112](), [server/runtime_lua_nakama.go:634-638]()

---

## Local Cache

Lua Runtime provides a local in-memory cache accessible across script invocations to store arbitrary key-value data within a server node runtime instance.

APIs exposed to Lua:

- `localcache_get(key)` – Retrieve a value by key.
- `localcache_put(key, value)` – Store a key-value pair.
- `localcache_delete(key)` – Remove a key.
- `localcache_clear()` – Clear all cached entries.

```mermaid
flowchart LR
    subgraph "Lua Scripts"
        Script1["Script 1"]
        Script2["Script 2"]
        Script3["Script 3"]
    end
    
    subgraph "Local Cache"
        CacheGet["localcache_get()"]
        CachePut["localcache_put()"]
        CacheDelete["localcache_delete()"]
        CacheClear["localcache_clear()"]
        CacheStorage["In-Memory Storage"]
    end
    
    Script1 -- "Put Data" --> CachePut
    CachePut --> CacheStorage
    Script2 -- "Get Data" --> CacheGet
    CacheGet --> CacheStorage
    Script3 -- "Delete Data" --> CacheDelete
    CacheDelete --> CacheStorage
    Script1 -- "Clear All" --> CacheClear
    CacheClear --> CacheStorage
```

Example in Lua:

```lua
local nk = require("nakama")

nk.localcache_put("my_key", "my_value")
local val = nk.localcache_get("my_key")
nk.localcache_delete("my_key")
nk.localcache_clear()
```

This cache is local to the runtime instance and not shared cluster-wide.

**Sources:** [server/runtime_lua_nakama.go:758-798]()

---

## Storage Operations

Lua scripts can interact with Nakama’s underlying storage system for persistent data using these main functions:

- `storage_read(objects)` – Read storage objects.
- `storage_write(objects)` – Write storage objects.
- `storage_delete(objects)` – Delete storage objects.
- `storage_list(collection, ... )` – List storage objects by criteria.

```mermaid
flowchart TD
    subgraph "Lua Script"
        StorageRead["storage_read()"]
        StorageWrite["storage_write()"]
        StorageDelete["storage_delete()"]
        StorageList["storage_list()"]
    end
    
    subgraph "Storage Engine"
        Database[(Database)]
        StorageIndex["Storage Index"]
    end
    
    StorageRead --> Database
    StorageWrite --> Database
    StorageDelete --> Database
    StorageList --> Database
    
    StorageWrite -- "Update Index" --> StorageIndex
    StorageList -- "Query Index" --> StorageIndex
```

Example usage:

```lua
local nk = require("nakama")

local writes = {
    {collection = "player_data", key = "settings", value = {volume = 0.8}, user_id = user_id}
}
local acks = nk.storage_write(writes)

local reads = {
    {collection = "player_data", key = "settings", user_id = user_id}
}
local objs = nk.storage_read(reads)

nk.storage_delete(reads)
```

Acks returned confirm the persisted objects or error conditions.

**Sources:** [server/runtime_lua_nakama.go:549-579]()

---

## Storage Indexing

Nakama supports indexed storage for efficient queries. Lua scripts can create and filter such storage indexes:

- `register_storage_index(indexName, collection, key, ... )` – Creates a new index.
- `register_storage_index_filter(indexName, func)` – Sets a Lua function as a filter for queries.
- `storage_index_list(indexName, ...)` – Query using the index and optional filters.

```mermaid
flowchart TD
    subgraph "Storage Index Workflow"
        CreateIndex["register_storage_index()"]
        RegisterFilter["register_storage_index_filter()"]
        QueryIndex["storage_index_list()"]
    end
    
    subgraph "Storage Backend"
        IndexStorage["Index Storage"]
        FilterLogic["Filter Logic"]
    end
    
    CreateIndex --> IndexStorage
    RegisterFilter --> FilterLogic
    QueryIndex --> IndexStorage
    QueryIndex --> FilterLogic
```

Example:

```lua
local nk = require("nakama")

nk.register_storage_index("players_by_score", "player_data", "score", {"score"}, {"score"}, 1000, false)

nk.register_storage_index_filter("players_by_score", function(ctx, object)
    return object.value.score >= 1000
end)

local list = nk.storage_index_list("players_by_score", "score>=1000", 10, {"score"}, "user_id", "")
```

Filters allow custom logic in document inclusion for indexed queries.

**Sources:** [server/runtime_lua_nakama.go:580-597]()

---

## HTTP Requests

Lua scripts can perform HTTP calls to external services using `http_request`.

Parameters include:

- URL, HTTP method (GET, POST, etc.)
- HTTP headers as a Lua table
- Request body (string or nil)
- Timeout in milliseconds

```mermaid
flowchart LR
    subgraph "Lua Script"
        HttpRequest["http_request()"]
    end
    
    subgraph "HTTP Clients"
        DefaultClient["Secure HTTP Client"]
        InsecureClient["Insecure HTTP Client (skip TLS Verify)"]
    end
    
    subgraph "External Services"
        ExternalAPI["Third-Party APIs"]
    end
    
    HttpRequest --> DefaultClient
    HttpRequest -- "Insecure option" --> InsecureClient
    DefaultClient --> ExternalAPI
    InsecureClient --> ExternalAPI
```

Example:

```lua
local nk = require("nakama")
local resp = nk.http_request("https://api.example.com/data", "POST", {["Content-Type"] = "application/json"}, '{"key":"value"}', 3000)
```

Internally, two `http.Client` instances exist: one with standard TLS validation, another optionally skipping TLS verification.

**Sources:** [server/runtime_lua_nakama.go:166-185]()

---

## Authentication APIs

Lua exposes multiple ways to authenticate users programmatically:

- Apple: `authenticate_apple(token, username, create)`
- Custom: `authenticate_custom(id, username, create)`
- Device: `authenticate_device(id, username, create)`
- Email: `authenticate_email(email, password, username, create)`
- Facebook: `authenticate_facebook(token, username, create)`
- Google: `authenticate_google(token, username, create)`
- Steam: `authenticate_steam(token, username, create)`
- And others...

Each function validates credentials with configured external providers or internal logic, creates accounts if necessary, and returns user info and creation status.

```mermaid
flowchart TD
    subgraph "Authentication Methods"
        AppleAuth["authenticate_apple()"]
        CustomAuth["authenticate_custom()"]
        DeviceAuth["authenticate_device()"]
        EmailAuth["authenticate_email()"]
        FacebookAuth["authenticate_facebook()"]
        GoogleAuth["authenticate_google()"]
        SteamAuth["authenticate_steam()"]
    end
    
    subgraph "Flow"
        ValidateCreds["Validate Credentials"]
        CreateAccount["Create Account (optional)"]
        GenerateToken["Generate Session Token"]
    end
    
    AppleAuth --> ValidateCreds
    CustomAuth --> ValidateCreds
    DeviceAuth --> ValidateCreds
    EmailAuth --> ValidateCreds
    FacebookAuth --> ValidateCreds
    GoogleAuth --> ValidateCreds
    SteamAuth --> ValidateCreds
    
    ValidateCreds --> CreateAccount
    CreateAccount --> GenerateToken
```

Example:

```lua
local nk = require("nakama")
local user_id, username, created = nk.authenticate_email("user@example.com", "password", "user123", true)
```

**Sources:** [server/runtime_lua_nakama.go:186-245]()

---

## Multiplayer Matches

Lua runtime APIs support creation and interaction with multiplayer matches including:

- `match_create(module, params)`
- `match_get(match_id)`
- `match_list(limit, authoritative)`
- `match_signal(match_id, data)`

Matches are registered and managed inside Nakama’s match registry. Lua callbacks for match lifecycle can be registered for authoritative match logic.

```mermaid
flowchart TD
    subgraph "Match Operations"
        CreateMatch["match_create()"]
        GetMatch["match_get()"]
        ListMatches["match_list()"]
        SignalMatch["match_signal()"]
    end
    
    subgraph "Match Registry"
        Registry["Match Registry"]
        Authoritative["Authoritative Matches"]
        Relayed["Relayed Matches"]
    end
    
    CreateMatch --> Registry
    GetMatch --> Registry
    ListMatches --> Registry
    SignalMatch --> Registry
    
    Registry --> Authoritative
    Registry --> Relayed
```

Example:

```lua
local nk = require("nakama")

local match_id = nk.match_create("my_match", {})
local match = nk.match_get(match_id)
local matches = nk.match_list(10, true)
nk.match_signal(match_id, {data = "ping"})
```

**Sources:** [server/runtime_lua_nakama.go:240-245]()

---

## Leaderboards & Tournaments

The Lua runtime exposes APIs for leaderboards and tournaments:

- Leaderboards: `leaderboard_create(id, sort_order, operator, reset_schedule, metadata, authoritative)`
- Records: `leaderboard_record_write(...)`, `leaderboard_records_list(...)`
- Tournaments: `tournament_create(...)`, `tournament_join(...)`, `tournament_record_write(...)`, `tournament_list(...)`

Leaderboards and tournaments maintain ranking caches and use schedulers to manage resets.

```mermaid
flowchart TD
    subgraph "Leaderboard APIs"
        CreateLB["leaderboard_create()"]
        WriteRecord["leaderboard_record_write()"]
        ListRecords["leaderboard_records_list()"]
        DeleteLB["leaderboard_delete()"]
    end
    
    subgraph "Tournament APIs"
        CreateTournament["tournament_create()"]
        JoinTournament["tournament_join()"]
        WriteTournamentRecord["tournament_record_write()"]
        ListTournaments["tournament_list()"]
    end
    
    subgraph "Leaderboard System"
        LBCache["Leaderboard Cache"]
        RankCache["Rank Cache"]
        Scheduler["Leaderboard Scheduler"]
    end
    
    CreateLB --> LBCache
    WriteRecord --> LBCache
    WriteRecord --> RankCache
    ListRecords --> LBCache
    DeleteLB --> LBCache
    DeleteLB --> Scheduler
    
    CreateTournament --> LBCache
    JoinTournament --> LBCache
    WriteTournamentRecord --> LBCache
    WriteTournamentRecord --> RankCache
    ListTournaments --> LBCache
```

Example:

```lua
local nk = require("nakama")

nk.leaderboard_create("highscores", "desc", "best", "0 0 * * *", nil, false)
nk.leaderboard_record_write("highscores", "user_id", 1000, {})
local records = nk.leaderboard_records_list("highscores", {}, 10)
```

**Sources:** [server/runtime_lua_nakama.go:264-290]()

---

## Notifications

Lua scripts can send and manage notifications:

- `notification_send(user_id, subject, content, code, sender_id, persistent)`
- `notifications_send(list_of_notifications, persistent)`
- `notification_send_all(subject, content, code, persistent)`
- `notifications_list(user_id, limit, ...)`
- `notifications_delete(user_id, notification_ids)`

```mermaid
flowchart LR
    subgraph "Notification APIs"
        SendNotification["notification_send()"]
        SendMultiple["notifications_send()"]
        SendAll["notification_send_all()"]
        ListNotifications["notifications_list()"]
        DeleteNotifications["notifications_delete()"]
    end
    
    subgraph "Notification System"
        DB[(Database)]
        Queue["Notification Queue"]
    end
    
    SendNotification --> Queue
    SendMultiple --> Queue
    SendAll --> Queue
    Queue --> DB
    
    ListNotifications --> DB
    DeleteNotifications --> DB
```

Example:

```lua
local nk = require("nakama")

nk.notification_send("user1", "Hello", {text = "Welcome!"}, 1, "", true)
local list = nk.notifications_list("user1", 10)
nk.notifications_delete("user1", {"notif_id_1"})
```

**Sources:** [server/runtime_lua_nakama.go:246-252]()

---

## Satori LiveOps Integration

Nakama’s Lua runtime exposes integration with Satori, Heroic Labs' LiveOps platform for analytics, events, and feature flagging.

Lua methods:

- `get_satori()` – Returns Satori runtime module.
- `satori.authenticate(user_id, ...)` – Authenticate user in Satori.
- `satori.event(user_id, event_name, properties)` – Log custom event.
- `satori.properties(user_id)` – Fetch user properties.
- `satori.flags(user_id)` – Fetch feature flags.

```mermaid
flowchart TD
    subgraph "Lua Script"
        GetSatori["get_satori()"]
        SatoriAuthenticate["satori.authenticate()"]
        SatoriEvent["satori.event()"]
        SatoriProperties["satori.properties()"]
        SatoriFlags["satori.flags()"]
    end
    
    subgraph "Satori Client"
        SatoriModule["Satori Module"]
        SatoriCache["Satori Cache"]
    end
    
    subgraph "Satori Service"
        SatoriAPI["Satori API"]
    end
    
    GetSatori --> SatoriModule
    SatoriAuthenticate --> SatoriModule
    SatoriEvent --> SatoriModule
    SatoriProperties --> SatoriModule
    SatoriFlags --> SatoriModule
    
    SatoriModule --> SatoriCache
    SatoriModule --> SatoriAPI
```

Example:

```lua
local nk = require("nakama")

local satori = nk.get_satori()
local success = satori.authenticate(user_id, {}, {})
satori.event(user_id, "level_up", {level=5})
local props = satori.properties(user_id)
local flags = satori.flags(user_id)
```

**Sources:** [server/runtime_lua_nakama.go:325](), [internal/satori/satori.go:40-132]()

---

## Metrics and Monitoring

Lua scripts can record custom runtime metrics exposed to Nakama’s Prometheus monitoring.

Functions include:

- `metrics_counter_add(name, tags, delta)`
- `metrics_gauge_set(name, tags, value)`
- `metrics_timer_record(name, tags, durationNano)`

```mermaid
flowchart LR
    subgraph "Metrics Functions"
        CounterAdd["metrics_counter_add()"]
        GaugeSet["metrics_gauge_set()"]
        TimerRecord["metrics_timer_record()"]
    end
    
    subgraph "Metrics System"
        Prometheus["Prometheus Metrics"]
        CustomMetrics["Custom Metrics"]
    end
    
    CounterAdd --> CustomMetrics
    GaugeSet --> CustomMetrics
    TimerRecord --> CustomMetrics
    
    CustomMetrics --> Prometheus
```

Example:

```lua
local nk = require("nakama")

nk.metrics_counter_add("api_calls", {endpoint="/rpc"}, 1)
nk.metrics_gauge_set("memory_usage", {}, 512.5)
nk.metrics_timer_record("latency", {}, 50000000) -- 50 ms
```

**Sources:** [server/runtime_lua_nakama.go:712-756]()

---

## Utility Functions

Lua runtime includes numerous helpers for encoding, cryptography, UUIDs, and environment data:

| Encoding & Decoding         | Crypto                          | Misc Utilities             |
|----------------------------|--------------------------------|---------------------------|
| `json_encode`, `json_decode` | `aes128_encrypt`, `aes256_decrypt` | `uuid_v4`, `http_request` |
| `base64_encode`, `base64_decode` | `md5_hash`, `sha256_hash`, `hmac_sha256_hash` | `time`, `cron_next`, `cron_prev` |
| `base16_encode`, `base16_decode` | `bcrypt_hash`, `bcrypt_compare` | `sql_exec`, `sql_query`   |

Example:

```lua
local nk = require("nakama")

local json_str = nk.json_encode({hello = "world"})
local tbl = nk.json_decode(json_str)

local b64 = nk.base64_encode("data")
local uuid = nk.uuid_v4()

local current_time = nk.time()
```

**Sources:** [server/runtime_lua_nakama.go:158-185]()

---

## Logging

The Lua runtime provides structured logging at multiple severity levels through:

- `logger_debug`
- `logger_info`
- `logger_warn`
- `logger_error`

Example:

```lua
local nk = require("nakama")

nk.logger_info("Player joined", {user_id = "user123", level = 5})
nk.logger_error("Match error occurred", {match_id = "match456", error_code = 500})
```

Logging calls are proxied to Nakama's Zap logger with contextual fields.

```mermaid
flowchart LR
    subgraph "Logging Functions"
        LogDebug["logger_debug()"]
        LogInfo["logger_info()"]
        LogWarn["logger_warn()"]
        LogError["logger_error()"]
    end
    
    subgraph "Logging System"
        ZapLogger["Zap Logger"]
        LogOutput["Log Output"]
    end
    
    LogDebug --> ZapLogger
    LogInfo --> ZapLogger
    LogWarn --> ZapLogger
    LogError --> ZapLogger
    
    ZapLogger --> LogOutput
```

**Sources:** [server/runtime_lua_nakama.go:196-200]()

---

## Lifecycle Management

Lua runtime supports lifecycle hooks:

- `run_once(fn)` — Execute a function once on server startup.
- `register_shutdown(fn)` — Register a function to be called on server shutdown.

Use cases include resource initialization and graceful termination.

```mermaid
flowchart TD
    subgraph "Lifecycle Functions"
        RunOnce["run_once()"]
        RegisterShutdown["register_shutdown()"]
    end
    
    subgraph "Server Lifecycle"
        Startup["Server Startup"]
        Running["Server Running"]
        Shutdown["Server Shutdown"]
    end
    
    Startup --> RunOnce
    RunOnce --> Running
    RegisterShutdown --> Shutdown
```

Example:

```lua
local nk = require("nakama")

nk.run_once(function(ctx)
    nk.logger_info("Server startup init")
end)

nk.register_shutdown(function(ctx)
    nk.logger_info("Server shutting down")
end)
```

**Sources:** [server/runtime_lua_nakama.go:603-632](), [server/runtime_lua_nakama.go:527-537]()

---

## Conclusion

The Lua Runtime in Nakama is a robust system empowering developers with server-side scriptability in Lua. It spans a rich API surface covering authentication, storage, multiplayer, social features, real-time messaging, leaderboards, notifications, and monitoring.

This runtime consolidates server-side control while maintaining high performance and secure sandboxing. Lua scripts interact with well-defined runtime contexts and callbacks for responsive extensibility in distributed game services.

By leveraging this runtime, complex game features can be implemented and updated rapidly without recompiling the server core.

---

# Appendix: Key Runtime Entities Mapping in Code

```mermaid
graph LR
    subgraph "Nakama Server Code"
        LuaModule["RuntimeLuaNakamaModule\n(server/runtime_lua_nakama.go)"]
        LuaLoader["Loader() function\n(server/runtime_lua_nakama.go:135-172)"]
        LuaRPCReg["register_rpc() function\n(server/runtime_lua_nakama.go:134-332)"]
        LuaHooks["register_req_before/after\nregister_rt_before/after\nserver/runtime_lua_nakama.go"]
        LuaStorageOps["storage_read/write/delete functions\n(server/runtime_lua_nakama.go)"]
        LuaAuthFuncs["authenticate_email, _apple etc.\n(server/runtime_lua_nakama.go)"]
        LuaCache["localcache_get/put/delete\n(server/runtime_lua_nakama.go)"]
        LuaHttp["http_request()\n(server/runtime_lua_nakama.go)"]
        LuaMetrics["metrics_counter_add etc.\n(server/runtime_lua_nakama.go)"]
        LuaSatori["satori integration\n(server/runtime_lua_nakama.go, internal/satori/)"]
    end
    
    subgraph "Runtime Concept"
        ClientRPC["Client RPC Calls"]
        ServerHooks["Event Hooks"]
        DataStorage["Storage System"]
        ExternalHttp["External HTTP APIs"]
        PlayerAuth["Authentication"]
        RuntimeCache["Local Cache"]
        Metrics["Monitoring/Metrics"]
        LiveOps["Satori LiveOps"]
    end

    ClientRPC --> LuaRPCReg
    ServerHooks --> LuaHooks
    DataStorage --> LuaStorageOps
    ExternalHttp --> LuaHttp
    PlayerAuth --> LuaAuthFuncs
    RuntimeCache --> LuaCache
    Metrics --> LuaMetrics
    LiveOps --> LuaSatori
```

**Sources:** Multiple `server/runtime_lua_nakama.go` lines throughout

---

This concludes the detailed documentation of Nakama's Lua Runtime system.

---

# Page: JavaScript Runtime

# JavaScript Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- server/runtime.go
- server/runtime_go.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_context.go
- server/runtime_javascript_init.go
- server/runtime_javascript_localcache.go
- server/runtime_javascript_logger.go
- server/runtime_javascript_logger_test.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_localcache.go
- server/runtime_lua_nakama.go
- vendor/github.com/dop251/goja/array.go
- vendor/github.com/dop251/goja/array_sparse.go
- vendor/github.com/dop251/goja/builtin_array.go
- vendor/github.com/dop251/goja/compiler.go
- vendor/github.com/dop251/goja/compiler_expr.go
- vendor/github.com/dop251/goja/compiler_stmt.go
- vendor/github.com/dop251/goja/object.go
- vendor/github.com/dop251/goja/parser/expression.go
- vendor/github.com/dop251/goja/vm.go

</details>



The JavaScript Runtime in Nakama allows developers to implement server-side logic using JavaScript or TypeScript. It supports the execution of custom game logic including RPC functions, realtime message handlers, matchmaking, leaderboards, storage operations, authentication, and more. This runtime leverages a pure Go ECMAScript engine, enabling Nakama to run JavaScript code without a dependency on a Node.js environment.

This page details the implementation, data flow, core classes and functions, and the runtime context provided for JavaScript server modules.

## Overview

Nakama’s JavaScript Runtime utilizes the pure Go JavaScript engine [goja](https://github.com/dop251/goja). This enables execution of ECMAScript scripts within Nakama’s process, avoiding external dependencies and allowing isolated script execution with controlled resource usage.

The runtime embeds Nakama-specific APIs into the JavaScript environment through a specialized Nakama module. It supports lifecycle management of runtime instances, callback registration, context propagation, and integration with Nakama's core services.

```mermaid
flowchart TD
    Client["Game Client"] -->|"RPC/API Calls"| Nakama["Nakama Server"]
    
    subgraph "Nakama Server"
        Nakama --> Router["Message Router"]
        Router --> Runtime["Runtime Manager"]
        
        subgraph "Runtime Environment"
            Runtime --> jsRuntime["JavaScript Runtime"]
            jsRuntime --> gojaVM["Goja JavaScript VM"]
            jsRuntime --> nakamaModule["RuntimeJavascriptNakamaModule"]
            jsRuntime --> jsCallbacks["RuntimeJavascriptCallbacks"]
        end
        
        jsRuntime -->|"Access"| CoreServices["Core Services"]
    end
    
    subgraph "Core Services"
        CoreServices --> DB[("Database")]
        CoreServices --> Auth["Authentication"]
        CoreServices --> Storage["Storage"]
        CoreServices --> Social["Social"]
        CoreServices --> Match["Match"]
        CoreServices --> Satori["Satori Integration"]
    end
```

Sources: [server/runtime_javascript.go:47-63](), [server/runtime_javascript_nakama.go:59-129](), [internal/satori/satori.go:40-131]()

## Runtime Architecture

The core components of the JavaScript Runtime and their relationships can be summarized as follows:

```mermaid
classDiagram
    class RuntimeProviderJS {
        -logger *zap.Logger
        -db *sql.DB
        -config Config
        -poolCh chan *RuntimeJS
        -maxCount uint32
        -currentCount *atomic.Uint32
        +Rpc(ctx, id, payload) string
        +BeforeRt(ctx, id, envelope) envelope
        +AfterRt(ctx, id, envelope) error
    }
    
    class RuntimeJS {
        -logger *zap.Logger
        -node string
        -version string
        -vm *goja.Runtime
        -nakamaModule *RuntimeJavascriptNakamaModule
        -callbacks *RuntimeJavascriptCallbacks
        +SetContext(ctx)
        +GetCallback(mode, key) string
    }
    
    class RuntimeJavascriptNakamaModule {
        -ctx context.Context
        -logger *zap.Logger
        -db *sql.DB
        -config Config
        -socialClient *social.Client
        -leaderboardCache LeaderboardCache
        -rankCache LeaderboardRankCache
        -localCache *RuntimeJavascriptLocalCache
        -storageIndex StorageIndex
        -satori runtime.Satori
        +Constructor(r *goja.Runtime)
        +mappings(r *goja.Runtime) map[string]func
    }
    
    class RuntimeJavascriptCallbacks {
        +Rpc map[string]string
        +Before map[string]string
        +After map[string]string
        +Matchmaker string
        +TournamentEnd string
        +TournamentReset string
        +LeaderboardReset string
        +Shutdown string
        +StorageIndexFilter map[string]string
    }
    
    RuntimeProviderJS o-- RuntimeJS : manages pool of
    RuntimeJS o-- RuntimeJavascriptNakamaModule : contains
    RuntimeJS o-- RuntimeJavascriptCallbacks : contains
```

- **RuntimeProviderJS**: Manages a pool of `RuntimeJS` instances and orchestrates routing of requests to them.
- **RuntimeJS**: A single JavaScript runtime environment that wraps a goja VM instance. It holds the Nakama JS module and runtime callbacks.
- **RuntimeJavascriptNakamaModule**: Exposes Nakama server capabilities (storage, authentication, matchmaking, etc.) as JavaScript functions.
- **RuntimeJavascriptCallbacks**: Holds registered callback function identifiers (strings), e.g. for RPCs and hooks.

Sources: [server/runtime_javascript.go:47-63](), [server/runtime_javascript.go:151-177](), [server/runtime_javascript_nakama.go:59-129](), [server/runtime_javascript_init.go:63-77]()

### RuntimeProviderJS

`RuntimeProviderJS` is the main interface through which Nakama interacts with the JavaScript runtime layer. It:

- Initializes the JavaScript runtime environment and module cache.
- Manages a bounded pool of `RuntimeJS` VM instances to enable concurrency with resource limits.
- Handles invocation of RPCs, and before/after hooks for realtime API messages.
- Loads and compiles JavaScript modules from disk on server startup.

### RuntimeJS

A `RuntimeJS` instance encapsulates:

- The `goja.Runtime` VM where JavaScript code is executed.
- Contextual runtime information (node name, version, environment variables).
- The Nakama runtime API module (`RuntimeJavascriptNakamaModule`).
- A set of callback mappings (`RuntimeJavascriptCallbacks`).
- Ability to set the Go execution context for proper trace propagation.

### RuntimeJavascriptNakamaModule

This component exposes a rich set of Nakama functionality into the JavaScript environment by registering Go functions as JavaScript callable functions. It provides server-side APIs such as:

- Authentication (custom, device, social platforms)
- Storage object reading and writing
- Leaderboards and tournaments management
- Groups, friends, and parties management
- Matchmaking and match handling
- Metrics recording and local cache
- HTTP client, encryption, and binary utilities
- Integration with Satori (Heroic Labs' live ops system)

The module internally holds references to Nakama core services (database, social clients, caches) and provides corresponding bindings.

Sources: [server/runtime_javascript_nakama.go:59-129](), [server/runtime_javascript_nakama.go:142-311]()

## Module Initialization and Loading

The JavaScript runtime loads user JavaScript modules from disk, with a default entry file named `index.js`. The process is:

```mermaid
sequenceDiagram
    participant Server as "Nakama Server"
    participant Provider as "RuntimeProviderJS"
    participant Loader as "JavaScript Module Loader"
    participant VM as "JavaScript VM"
    participant Module as "User Module"
    
    Server->>Provider: Initialize runtime
    Provider->>Loader: Load JavaScript modules
    Loader->>Loader: Find index.js and dependencies
    Loader->>VM: Parse and compile JavaScript code
    VM->>Module: Execute InitModule function
    Module->>Provider: Register callbacks (RPC, hooks, etc.)
    Provider->>Server: Runtime initialized
```

- The VM parses and compiles JavaScript source code into executable programs.
- User JavaScript modules expose an `InitModule` function.
- This function receives runtime-provided context and functions to register callbacks.
- Callbacks include RPC handlers, before/after hooks, matchmaker events, tournament resets, etc.

Sources: [server/runtime_javascript.go:228-306](), [server/runtime_javascript_init.go:89-100]()

### JavaScript Callbacks

The JavaScript runtime supports registration of callbacks for various event types:

| Callback Type                 | Description                                   | Registration Function           |
|------------------------------|-----------------------------------------------|--------------------------------|
| RPC Functions                | Custom RPC functions callable by clients     | `registerRpc`                  |
| Before Hooks                 | Execute before message processing            | `registerReqBefore`, `registerRtBefore` |
| After Hooks                  | Execute after message processing             | `registerReqAfter`, `registerRtAfter` |
| Matchmaker Matched           | On successful matchmaking                     | `registerMatchmakerMatched`    |
| Matchmaker Override          | To override default matchmaking behavior     | `registerMatchmakerOverride`   |
| Tournament Events            | On tournament end/reset                       | `registerTournamentEnd`, `registerTournamentReset` |
| Leaderboard Reset            | On leaderboard reset                          | `registerLeaderboardReset`     |
| Shutdown                    | When server is shutting down                   | `registerShutdown`             |
| Storage Index Filter         | Custom filtering of indexed storage          | `registerStorageIndexFilter`   |
| HTTP Handler                | For custom HTTP route handling                 | `registerHttpHandler`          |

Sources: [server/runtime_javascript_init.go:101-118](), [server/runtime_javascript.go:60-111](), [CHANGELOG.md:327-333](), [CHANGELOG.md:109-112]()

## JavaScript API

The Nakama JavaScript module exposes a comprehensive API surface, grouped into several categories:

```mermaid
flowchart TD
    subgraph "JavaScript API Categories"
        Authentication["Authentication"]
        Accounts["Accounts"]
        Storage["Storage"]
        Leaderboards["Leaderboards"]
        Tournaments["Tournaments"]
        Groups["Groups"]
        Friends["Friends"]
        Notifications["Notifications"]
        Matches["Matches"]
        Purchases["Purchases"]
        Subscriptions["Subscriptions"]
        Utils["Utilities"]
        Metrics["Metrics"]
        Satori["Satori Integration"]
        LocalCache["Local Cache"]
        Parties["Parties"]
    end
    
    Authentication --> |"Functions"| AuthFunctions["authenticateApple\nauthenticateCustom\nauthenticateDevice\nauthenticateEmail\nauthenticateFacebook\nauthenticateGoogle\nauthenticateSteam\nauthenticateTokenGenerate"]
    Storage --> |"Functions"| StorageFunctions["storageList\nstorageRead\nstorageWrite\nstorageDelete\nstorageIndexList"]
    Leaderboards --> |"Functions"| LeaderboardFunctions["leaderboardCreate\nleaderboardDelete\nleaderboardList\nleaderboardRecordsList\nleaderboardRecordWrite\nleaderboardRecordsHaystack\nleaderboardRanksDisable"]
    Utils --> |"Functions"| UtilFunctions["httpRequest\nuuidv4\nbase64Encode\nbase64Decode\njwtGenerate\nbinaryToString\nstringToBinary"]
    Metrics --> |"Functions"| MetricsFunctions["metricsCounterAdd\nmetricsGaugeSet\nmetricsTimerRecord"]
    LocalCache --> |"Functions"| CacheFunctions["localcacheGet\nlocalcachePut\nlocalcacheDelete\nlocalcacheClear"]
    Satori --> |"Functions"| SatoriFunctions["getSatori().authenticate\ngetSatori().properties\ngetSatori().flags"]
    Parties --> |"Functions"| PartyFunctions["partyList"]
```

Key featured APIs:

- **Authentication:** Multiple methods including social OAuth, device ID, email/password, etc.
- **Storage:** CRUD on storage objects and querying with indexing support.
- **Leaderboards/Tournaments:** Creation, record listing, score writing, rank disabling.
- **Groups/Friends:** Management of user groups, friend lists, and blocking.
- **Matches/Matchmaking:** Match lifecycle control and matchmaking hooks.
- **Purchases/Subscriptions:** Validation and management of in-app purchases.
- **Metrics:** Custom counters, gauges, timers for monitoring.
- **Local Cache:** Fast in-memory cache for ephemeral data.
- **Satori Integration:** Connect to Heroic Labs’ live ops and analytics system.
- **Utilities:** HTTP requests, UUID generation, encryption, binary/string manipulation.

Sources: [server/runtime_javascript_nakama.go:142-597]()

## Execution Flow

A typical runtime execution for an RPC call goes as follows:

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Nakama as "Nakama Server"
    participant Provider as "RuntimeProviderJS"
    participant Pool as "Runtime Pool"
    participant JS as "JavaScript Runtime"
    participant VM as "JavaScript VM"
    
    Client->>Nakama: Make RPC call
    Nakama->>Provider: Forward to JavaScript provider
    Provider->>Pool: Acquire runtime instance
    Pool-->>Provider: Return runtime instance
    Provider->>JS: Execute RPC function (dispatcher)
    JS->>VM: Set up execution context and call JS function
    VM->>VM: Run JavaScript code
    VM-->>JS: Return results / errors
    JS-->>Provider: Return execution outcome
    Provider-->>Nakama: Return results
    Nakama-->>Client: Respond to client
    Provider->>Pool: Return runtime instance
```

- The provider maintains a pool to reduce initialization overhead.
- Execution context (user ID, session, client IP, trace ID, etc.) is propagated to scripts.
- JavaScript functions interact with Nakama services via the Nakama module.
- Results or errors are marshalled back to Nakama and then to clients.

Sources: [server/runtime_javascript.go:179-227](), [server/runtime.go:40-49]()

## JavaScript Runtime vs Other Runtimes

Nakama supports multi-language runtimes enabling developers to choose their preferred language:

| Feature               | JavaScript Runtime             | Lua Runtime                | Go Runtime                    |
| --------------------- | ------------------------------|----------------------------|------------------------------|
| Language              | JavaScript/TypeScript         | Lua                        | Go                           |
| File Extension        | `.js` / `.ts`                 | `.lua`                     | `.so` (compiled plugin)       |
| Engine                | goja (pure Go ECMAScript)     | GopherLua (Lua VM in Go)   | Native Go runtime             |
| NPM Support           | No (no Node.js modules)        | N/A                        | N/A                          |
| Performance           | Medium                       | Medium                     | High                         |
| Development Speed     | High                         | High                       | Medium                       |
| Hot Reloading         | Supported                   | Supported                  | No (requires recompile)      |
| Typing                | Optional (using TypeScript)    | No                         | Yes                          |
| Memory Safety         | Yes                          | Yes                        | Yes                          |
| Binary Data Handling  | Yes (ArrayBuffer support)      | Yes                        | Yes                          |
| Introduced            | v3.0.0                       | v1.0.0                     | v1.0.0                       |

Sources: [server/runtime.go:43-54](), [CHANGELOG.md:700-722](), [CHANGELOG.md:745-767](), [server/runtime_javascript_nakama.go:317-359]()

## Example Usage

### Module Initialization

A JavaScript runtime module must export an `InitModule` function, called by Nakama at runtime load. The function receives context and registration functionality:

```javascript
// index.js
var initializer = {
  InitModule: function(ctx, logger, nk, initializer) {
    logger.info('JavaScript module loaded');
    
    // Register an RPC function to get server time
    initializer.registerRpc('get_server_time', getServerTime);
    
    // Register hooks
    initializer.registerReqBefore('GetAccount', beforeGetAccount);
    initializer.registerReqAfter('GetAccount', afterGetAccount);
    
    // Register matchmaker matched handler
    initializer.registerMatchmakerMatched(matchmakerMatched);
    
    // Register storage index filter
    initializer.registerStorageIndexFilter('my_index', storageIndexFilter);
    
    // Register shutdown handler
    initializer.registerShutdown(onShutdown);
  }
};

// Example RPC function
function getServerTime(ctx, logger, nk, payload) {
  return JSON.stringify({ time: Math.floor(Date.now() / 1000) });
}

// Storage index filter returns boolean to include/exclude index entry
function storageIndexFilter(ctx, logger, nk, data) {
  return data.value.indexed === true;
}

// Shutdown handler example
function onShutdown(ctx, logger, nk) {
  logger.info("Server is shutting down, performing cleanup...");
  // Perform cleanup tasks here
}

// Export the initializer
module.exports = initializer;
```

Sources: [server/runtime_javascript_init.go:29-29](), [server/runtime_javascript_init.go:141-193](), [CHANGELOG.md:523-536]()

### Key Features

#### RPC Functions

JavaScript modules can expose remote procedures:

```javascript
initializer.registerRpc('my_function', function(ctx, logger, nk, payload) {
  var data = JSON.parse(payload);
  
  // Application logic here using Nakama API (nk)
  var result = processData(data);
  
  return JSON.stringify(result);
});
```

#### Hooks

JavaScript code can register hooks to intercept or modify messages:

```javascript
initializer.registerReqBefore('AuthenticateCustom', function(ctx, logger, nk, data) {
  logger.info('Custom authentication attempt: ' + data.id);
  var headers = ctx.headers;
  if (headers && headers["x-client-version"]) {
    logger.info("Client version: " + headers["x-client-version"]);
  }
  return data; // possibly modified data
});

initializer.registerReqAfter('AuthenticateCustom', function(ctx, logger, nk, data, resp) {
  logger.info('Auth completed for user: ' + resp.user.id);
});
```

#### Storage Operations

Scripted storage read/write operations:

```javascript
var storageObjects = [
  {
    collection: 'inventory',
    key: 'player1_items',
    value: { items: ['sword','shield'] },
    permissionRead: 1,
    permissionWrite: 0
  }
];

nk.storageWrite(storageObjects);

var objects = nk.storageRead([
  { collection: 'inventory', key: 'player1_items' }
]);

var results = nk.storageIndexList("player_items_index", "items.sword == true", 10);
```

#### Local Cache

High-performance in-memory local cache:

```javascript
nk.localcachePut("player_status:" + userId, { online: true, lastSeen: Date.now() }, 300);
var status = nk.localcacheGet("player_status:" + userId, { online: false, lastSeen: 0 });
nk.localcacheDelete("player_status:" + userId);
nk.localcacheClear();
```

#### Binary Data Handling

Converting between JavaScript strings and binary data buffers is supported:

```javascript
var binaryData = nk.stringToBinary("Hello World");
var text = nk.binaryToString(binaryData);
```

Sources: [server/runtime_javascript_nakama.go:241-244](), [server/runtime_javascript_nakama.go:317-359](), [server/runtime_javascript_nakama.go:371-449](), [CHANGELOG.md:505-506]()

## JavaScript Runtime Context

Each Nakama JavaScript function invocation receives a runtime context object injected into the JS VM. This object contains:

- Server node name
- Nakama server version
- Environment variables
- Execution mode (RPC, hook, matchmaker, etc.)
- HTTP headers and query parameters (if applicable)
- Session expiry timestamp
- User ID and username
- Key-value vars map
- Client session ID, IP, port
- Language preference
- Trace ID for telemetry correlation
- Match-specific details if applicable (match ID, tick rate, etc.)

```mermaid
graph TD
    ctx["Runtime JavaScript Context Object"] --> ENV["env (environment vars)"]
    ctx --> MODE["executionMode"]
    ctx --> NODE["node"]
    ctx --> VER["version"]
    ctx --> HEADERS["headers"]
    ctx --> QUERY["queryParams"]
    ctx --> EXP["userSessionExp"]
    ctx --> UID["userId"]
    ctx --> UNAME["username"]
    ctx --> VARS["vars"]
    ctx --> SID["sessionId"]
    ctx --> LANG["lang"]
    ctx --> CIP["clientIp"]
    ctx --> CPORT["clientPort"]
    ctx --> TRACE["traceId"]
    ctx --> MID["matchId (optional)"]
    ctx --> MNODE["matchNode (optional)"]
    ctx --> MLABEL["matchLabel (optional)"]
    ctx --> TICK["matchTickRate (optional)"]
```

Code injects this object via function `NewRuntimeJsContext` when running JS code so that scripts can query it dynamically for state and request metadata.

Sources: [server/runtime_javascript_context.go:45-85]()

## Logging from JavaScript

The runtime integrates Nakama's Zap logger into JavaScript via a `logger` object exposing:

- `logger.info(msg, ...)`
- `logger.warn(msg, ...)`
- `logger.error(msg, ...)`
- `logger.debug(msg, ...)`
- `logger.withField(key, value)` and `logger.withFields(map)`

This enables developers to perform structured and leveled logging directly from their JavaScript code.

Sources: [server/runtime_javascript_logger_test.go:26-195]()

---

## Summary

The Nakama JavaScript Runtime is a robust subsystem allowing server developers to write flexible game backend logic in a widely-used language. It abstracts Nakama’s core features via the `RuntimeJavascriptNakamaModule`, manages VM instances with pooling for efficient concurrency, and ensures safe context propagation for each request.

Its architecture balances performance, extensibility, and developer experience by enabling complex integrations such as matchmaking, storage indexing, real-time multiplayer, and third-party service communication via JavaScript code running inside the Nakama server process.

This runtime complements Nakama’s Lua and Go runtimes, offering choice and versatility for game backend development needs.

---

**Sources:**

- server/runtime_javascript.go:15-229  
- server/runtime_javascript_nakama.go:59-131,142-600  
- server/runtime_javascript_init.go:27-131,138-208  
- server/runtime_javascript_context.go:15-115  
- server/runtime_javascript_logger_test.go:15-197  
- internal/satori/satori.go:40-131  
- CHANGELOG.md:300-340,500-540,690-780

---

# Page: Go Runtime

# Go Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- go.mod
- go.sum
- internal/satori/satori.go
- internal/satori/satori_test.go
- sample_go_module/sample.go
- server/runtime.go
- server/runtime_go.go
- server/runtime_go_context.go
- server/runtime_go_logger.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_nakama.go
- vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go
- vendor/modules.txt

</details>



## Purpose and Scope

This document provides a detailed technical overview of the Go Runtime system within Nakama. It explains how Nakama integrates and executes custom server-side logic implemented as Go plugins. The focus includes plugin loading, registration and invocation of runtime functions, API interfaces exposed to Go modules, and their interaction with Nakama's core server components.

- For Lua scripting, see [Lua Runtime](#3.1).
- For JavaScript/TypeScript scripting, see [JavaScript Runtime](#3.2).
- For overall runtime architecture, see [Runtime Environment](#3).

---

## Overview

The Go Runtime enables Nakama developers to write server-side extension logic directly in Go, compiled into shared object (`.so`) plugins. These plugins are loaded during Nakama server startup, allowing integration of custom RPC functions, authoritative match handlers, and lifecycle hooks.

Key features include:

- Native Go execution for runtime functions, offering higher performance and seamless usage of the Go ecosystem.
- Capability to register RPCs, authoritative match handlers, hooks for API request lifecycle, matchmaking, tournament lifecycle, and storage index filters.
- Transparent integration using the `runtime.NakamaModule` interface for Nakama API access.
- Centralized lifecycle management via a shared initializer (`runtime.Initializer`) interface.

### Key Code Entity

- `RuntimeGoNakamaModule` — main Go runtime struct implementing server runtime functionality and Nakama runtime interfaces ([server/runtime_go_nakama.go:44-69]()).

---

## System Context

### Diagram: Go Runtime in the Nakama Server Architecture

```mermaid
flowchart TB
    subgraph NakamaServer
        NakamaCore["Nakama Core Server"]
        PluginLoader["Go Plugin Loader"]
        GoRuntime["Go Runtime (RuntimeGoNakamaModule)"]
        LuaRuntime["Lua Runtime"]
        JSRuntime["JavaScript Runtime"]
        GoPlugin["Go Plugin (.so) Modules"]
    end

    NakamaCore --> PluginLoader
    PluginLoader --> GoRuntime
    GoRuntime --> GoPlugin
    GoRuntime --> NakamaCore
    GoRuntime -->|implements| "runtime.NakamaModule"
    GoRuntime -->|implements| "runtime.Initializer"
```

This diagram illustrates that at server startup, Nakama core uses the PluginLoader to load Go plugins. These plugins run within the Go Runtime (`RuntimeGoNakamaModule`), which implements Nakama's runtime APIs and provides initialization for user-defined RPCs, matches, and hooks.

Sources: [server/runtime_go_nakama.go:44-69](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85]()

---

## Go Runtime Plugin Lifecycle

### 1. Plugin Discovery & Loading

- Nakama scans the directory specified by the `--runtime.path` flag for `.so` shared object files.
- Each `.so` file is loaded as a Go plugin using the `plugin` standard library package ([server/runtime_go.go:23-26]()).
- Nakama locates the exported `InitModule` function symbol within each plugin.

### 2. Plugin Initialization

- Nakama calls the plugin's `InitModule` exactly once on server startup.
- The signature must be:

  ```go
  func InitModule(
      ctx context.Context,
      logger runtime.Logger,
      db *sql.DB,
      nk runtime.NakamaModule,
      initializer runtime.Initializer,
  ) error
  ```

- Inside `InitModule`, the plugin uses the `initializer` interface to register:
  - RPC functions
  - Match handlers
  - Hook functions for before/after API requests
  - Other runtime features like storage index filters

### 3. Runtime Execution

- Registered runtime functions are invoked by Nakama in response to external or internal events.
- The Go runtime wraps calls with appropriate contextual data, such as user session info, request headers, and runtime environment variables.
- The plugin accesses Nakama services through `nk runtime.NakamaModule`.

### Diagram: Go Plugin Initialization and Handler Registration

```mermaid
sequenceDiagram
    participant NakamaServer
    participant PluginLoader
    participant GoPluginSO as "Go Plugin (.so)"
    participant InitModuleFunc as "InitModule()"
    participant InitializerInterface as "runtime.Initializer"

    NakamaServer->>PluginLoader: Scan runtime.path for .so files
    PluginLoader->>GoPluginSO: Load shared object plugin
    GoPluginSO->>InitModuleFunc: Locate InitModule()
    PluginLoader->>InitModuleFunc: Call InitModule(ctx, logger, db, nk, initializer)
    InitModuleFunc->>InitializerInterface: RegisterRpc(), RegisterMatch(), RegisterHook()
    InitializerInterface->>NakamaServer: Register handlers in runtime system
```

Sources: [server/runtime_go.go:23-128](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85]()

---

## Key Code Entities

| Symbol / Type                      | File                           | Description                                               |
|----------------------------------|--------------------------------|-----------------------------------------------------------|
| `RuntimeGoNakamaModule`           | server/runtime_go_nakama.go    | Main struct providing Nakama Go runtime functionality.    |
| `InitModule`                     | Plugin user code (plugin .so)  | Plugin entry point for module initialization.              |
| `runtime.NakamaModule`            | nakama-common/runtime/runtime.go | Interface exposing Nakama API methods to plugins.          |
| `runtime.Initializer`             | nakama-common/runtime/runtime.go | Interface for registering runtime handlers (RPC, matches).|
| `runtime.MatchHandler`            | nakama-common/runtime/runtime.go | Interface for authoritative multiplayer match logic.       |
| `RuntimeGoInitializer`            | server/runtime_go.go           | Internal struct handling plugin registration and wrappers.|

Sources: [server/runtime_go_nakama.go:44-95](), [server/runtime_go.go:42-135](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85]()

---

## Go Runtime API Surface

The Go runtime exposes a comprehensive set of APIs via the `runtime.NakamaModule` interface, passed to all registered handler functions. This includes:

- User authentication (multiple providers)
- Storage object manipulation
- Leaderboards and tournaments management
- Friends, groups, party messaging
- Notifications dispatch
- Custom metrics recording
- Event dispatching and session management

### Example API methods by capability area

| API Method                        | Purpose                                    |
|---------------------------------|--------------------------------------------|
| `AuthenticateApple`             | Authenticate with Apple sign-in token      |
| `AuthenticateCustom`            | Authenticate with custom external ID       |
| `StorageRead`                   | Read objects from storage                   |
| `StorageWrite`                  | Write objects to storage                    |
| `LeaderboardRecordsList`        | List leaderboard entries                    |
| `FriendsList`                   | List friends of a user                      |
| `NotificationSend`              | Send notifications to user(s)               |
| `MatchCreate`                  | Create a new authoritative match           |
| `MatchJoin`                    | Join an existing authoritative match       |
| `EventSend`                    | Send a custom event                         |
| `MetricsCounterAdd`            | Increment custom metrics                    |

These API bindings correspond directly to Nakama's backend services and data models, allowing fine-grained control and customization.

Sources: [server/runtime_go_nakama.go:97-433]()

---

## Example: Minimal Go Runtime Plugin

A minimal example plugin exports `InitModule` and registers an RPC function.

```go
package main

import (
    "context"
    "database/sql"
    "github.com/heroiclabs/nakama-common/runtime"
)

func InitModule(ctx context.Context, logger runtime.Logger, db *sql.DB, nk runtime.NakamaModule, initializer runtime.Initializer) error {
    logger.Info("Go runtime module loaded")
    err := initializer.RegisterRpc("get_time", getServerTime)
    return err
}

func getServerTime(ctx context.Context, logger runtime.Logger, db *sql.DB, nk runtime.NakamaModule, payload string) (string, error) {
    return fmt.Sprintf(`{"time": %d}`, time.Now().Unix()), nil
}
```

This pattern demonstrates:

- Initialization of the plugin on server startup
- Registration of an RPC function "get_time"
- RPC handler receiving full runtime context and Nakama API interfaces

Sources: [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85](), sample_go_module example snippet

---

## Go Runtime vs Other Scripting Runtimes

| Aspect                  | Go Runtime                          | Lua Runtime                         | JavaScript Runtime                   |
|-------------------------|-----------------------------------|-----------------------------------|------------------------------------|
| Execution               | Compiled Go plugins (`.so`)        | Interpreted Lua scripts            | Interpreted JavaScript/TypeScript  |
| Performance             | High (native Go code)               | Moderate                          | Moderate                          |
| Ecosystem               | Full Go ecosystem and packages     | Limited to Lua standard library   | Full JavaScript ecosystem via vm   |
| Development Iteration   | Requires build and server restart  | Hot reload supported              | Hot reload supported               |
| Type Safety             | Strong static typing                | Dynamic typing                   | Dynamic typing                    |
| Use Cases               | Complex logic, authoritative matches| Quick scripting, game logic       | Flexible scripting with rich APIs  |

The Go Runtime is ideal for advanced production plugins needing maximum performance and integration with existing Go libraries.

Sources: [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85](), [sample_go_module/README.md:5-7]()

---

## Advanced: Build and Deployment Notes

- Go plugins must be compiled with the exact Go version and architecture as the Nakama server.
- Windows native build of plugins is not supported; cross-compilation or Docker plugin builder image is recommended.
- Use the `--runtime.path` CLI argument to specify the directory containing `.so` plugins on Nakama startup.
  
Example build command:  
```sh
go build --buildmode=plugin -o ./modules/myplugin.so
```

---

## Bridging System Names to Code Entities

### Diagram: Go Runtime Code Entities Relationship

```mermaid
classDiagram
    class RuntimeGoNakamaModule {
        +AuthenticateApple(ctx, token, username, create) string, string, bool, error
        +AuthenticateCustom(ctx, id, username, create) string, string, bool, error
        +StorageRead(...)
        +LeaderboardRecordsList(...)
        +FriendsList(...)
        +NotificationSend(...)
        ...
    }
    class runtime.NakamaModule {
        <<interface>>
        <<Nakama server API interface>>
    }
    class runtime.Initializer {
        <<interface>>
        +RegisterRpc(id string, fn RuntimeRpcFunction) error
        +RegisterMatch(name string, fn MatchHandler) error
        +RegisterBeforeRt(...)
        +RegisterAfterRt(...)
        ...
    }
    class InitModule {
        +InitModule(ctx, logger, db, nk runtime.NakamaModule, initializer runtime.Initializer) error
    }
    class GoPluginSO {
        +.so shared object plugin
        +Exports InitModule symbol
    }

    GoPluginSO --> InitModule : exports
    InitModule ..> runtime.Initializer : uses for registration
    InitModule ..> runtime.NakamaModule : uses for Nakama API access
    RuntimeGoNakamaModule ..|> runtime.NakamaModule
    NakamaServer --> RuntimeGoNakamaModule : loads and invokes
```

In this mapping, we align natural language names like "Go Runtime" and "Plugin" to code entities like `RuntimeGoNakamaModule`, `InitModule`, and interfaces in Nakama's runtime common package.

Sources: [server/runtime_go_nakama.go:44-433](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85]()

---

## Summary

The Go Runtime in Nakama offers a native, high-performance environment for building custom server logic via compiled plugins. It follows a plugin lifecycle involving discovery, initialization (via `InitModule`), and execution of user-registered RPCs, matches, and hooks. The Go runtime exposes Nakama core APIs through the `runtime.NakamaModule` interface, enabling full access to backend services.

Using Go plugins facilitates leveraging the rich Go ecosystem for server logic, authoritative multiplayer management, and API hooking, suitable for advanced backend scenarios where performance and flexibility are paramount.

For plugin development details, consult Nakama's runtime docs and the included sample Go module. For runtime architecture in general, see the main [Runtime Environment](#3) page.

---

**Sources:**  
[server/runtime_go_nakama.go](), [server/runtime_go.go](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go](), [sample_go_module/README.md]()

---

# Page: Runtime Hooks

# Runtime Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- data/modules/runonce_check.lua
- server/pipeline_rpc.go
- server/runtime.go
- server/runtime_event.go
- server/runtime_go.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_context.go
- server/runtime_lua_nakama.go

</details>



Runtime hooks are a fundamental feature of Nakama that enable developers to intercept and customize the execution flow of API requests, realtime messages, remote procedure calls (RPC), and event handlers. These hooks provide extensibility to validate, transform, or augment data before core logic execution or after results are produced, allowing integration with external systems, enforcing custom business rules, or implementing additional lifecycle logic.

This page details the implementation of runtime hooks, their data flow, key function signatures, how they are registered in the three supported runtimes (Lua, JavaScript, and Go), and the internal execution pipeline. 

## Overview of Runtime Hooks

Nakama supports **before** and **after** hooks for:

- API HTTP/gRPC requests
- Realtime WebSocket messages
- RPC functions
- Custom event handlers
- System events like matchmaking, tournaments, leaderboards, server shutdown, and storage indexing

Hooks run in one of three **execution modes**: `Before`, `After`, or `RPC`. They receive contextual information to modify or inspect requests and responses.

### Hook Flow in the Nakama Server

```mermaid
flowchart TD
    Client["Game Client"]
    API["API Server"]
    RT["Realtime Server"]

    Client -->|HTTP/gRPC Request| API
    Client -->|WebSocket Message| RT

    subgraph API Flow
        API --> BeforeAPIHook["Before Hook"]
        BeforeAPIHook -->|Modify/Reject Request| APICore["Core API Logic"]
        APICore --> AfterAPIHook["After Hook"]
        AfterAPIHook --> ApiResponse["Response"]
        ApiResponse --> Client
    end

    subgraph Realtime Flow
        RT --> BeforeRTHook["Realtime Before Hook"]
        BeforeRTHook -->|Modify/Reject Message| RTCore["Realtime Core Logic"]
        RTCore --> AfterRTHook["Realtime After Hook"]
        AfterRTHook --> RtResponse["Realtime Response"]
        RtResponse --> Client
    end
```

This architectural overview shows how hooks interface with API and realtime message pipelines, allowing extensibility points both before and after core processing.

**Sources:**  
[server/runtime.go:42-48](), [server/runtime_lua_nakama.go:356-404](), [server/runtime_javascript_init.go:63-77]().

---

## Hook Types and Registration APIs

Nakama runtime hooks can be broadly classified into:

- **Before Hooks**: Execute before core logic; can modify or reject requests/messages.
- **After Hooks**: Execute after core logic; can modify responses or cause side effects.
- **Special event hooks**: Including matchmaking matched, tournament end/reset, leaderboard reset, shutdown, and storage index filters.

Each of the three runtimes exposes specific APIs for registering hooks. Below is a summary:

### Lua Runtime Registration Functions  
- `nakama.register_rpc(fn, id)` — Register an RPC function  
- `nakama.register_req_before(fn, id)` — Before hook for API request by method  
- `nakama.register_req_after(fn, id)` — After hook for API request by method  
- `nakama.register_rt_before(fn, id)` — Before hook for realtime message types  
- `nakama.register_rt_after(fn, id)` — After hook for realtime message types  
- `nakama.register_matchmaker_matched(fn)` — Matchmaker matched event  
- `nakama.register_tournament_end(fn)` — Tournament end event  
- `nakama.register_tournament_reset(fn)` — Tournament reset event  
- `nakama.register_leaderboard_reset(fn)` — Leaderboard reset event  
- `nakama.register_shutdown(fn)` — Server shutdown event  
- `nakama.register_storage_index_filter(indexName, fn)` — Storage index filter  

### JavaScript Runtime Registration Functions  
- `initializer.registerRpc(fn, id)`  
- `initializer.registerReqBefore(fn, id)`  
- `initializer.registerReqAfter(fn, id)`  
- `initializer.registerRtBefore(fn, id)`  
- `initializer.registerRtAfter(fn, id)`  
- `initializer.registerMatchmakerMatched(fn)`  
- `initializer.registerTournamentEnd(fn)`  
- `initializer.registerTournamentReset(fn)`  
- `initializer.registerLeaderboardReset(fn)`  
- `initializer.registerShutdown(fn)`  
- `initializer.registerStorageIndexFilter(indexName, fn)`  

### Go Runtime Registration Methods on `RuntimeGoInitializer`  
- `RegisterRpc(id string, fn RuntimeRpcFunction)`  
- `RegisterBeforeRt(id string, fn RuntimeBeforeRtFunction)`  
- `RegisterAfterRt(id string, fn RuntimeAfterRtFunction)`  
- `RegisterBeforeGetAccount(fn RuntimeBeforeGetAccountFunction)`  
- `RegisterAfterGetAccount(fn RuntimeAfterGetAccountFunction)`  
- ...and numerous others for specific API endpoints, events, and notifications  
- `RegisterShutdown(fn RuntimeShutdownFunction)`  
- `RegisterStorageIndexFilter(id string, fn RuntimeStorageIndexFilterFunction)`  

```mermaid
classDiagram
    class RuntimeHookRegister {
        +registerRpc()
        +registerReqBefore()
        +registerReqAfter()
        +registerRtBefore()
        +registerRtAfter()
        +registerMatchmakerMatched()
        +registerTournamentEnd()
        +registerTournamentReset()
        +registerLeaderboardReset()
        +registerShutdown()
        +registerStorageIndexFilter()
    }
    class LuaRuntime {
        +nakama.register_rpc(fn, id)
        +nakama.register_req_before(fn, id)
        +nakama.register_req_after(fn, id)
        +nakama.register_rt_before(fn, id)
        +nakama.register_rt_after(fn, id)
    }
    class JavaScriptRuntime {
        +initializer.registerRpc(fn, id)
        +initializer.registerReqBefore(fn, id)
        +initializer.registerReqAfter(fn, id)
        +initializer.registerRtBefore(fn, id)
        +initializer.registerRtAfter(fn, id)
    }
    class GoRuntime {
        +RegisterRpc(id, fn)
        +RegisterBeforeRt(id, fn)
        +RegisterAfterRt(id, fn)
        +RegisterBeforeGetAccount(fn)
        +RegisterAfterGetAccount(fn)
    }
    RuntimeHookRegister <|-- LuaRuntime
    RuntimeHookRegister <|-- JavaScriptRuntime
    RuntimeHookRegister <|-- GoRuntime
```

**Sources:**  
[server/runtime_lua_nakama.go:331-454](), [server/runtime_javascript_init.go:101-130](), [server/runtime_go.go:106-164]().

---

## Hook Execution Pipeline

The flow of executing hooks in Nakama during request handling is as follows:

```mermaid
sequenceDiagram
    participant Client
    participant Router as RequestRouter
    participant BeforeHook
    participant CoreLogic
    participant AfterHook

    Client->>Router: Send Request or RT Message
    Router->>BeforeHook: Invoke Before Hook(s)

    alt Hook Rejection
        BeforeHook-->>Router: Reject/Error Response
        Router-->>Client: Send Error Response
        Note over Router,Client: Stop Further Processing
    else Hook Accepts/Modifies Request
        BeforeHook-->>Router: (Possibly Modified) Request
        Router->>CoreLogic: Run Main Operation
        CoreLogic-->>Router: Result/Response
        Router->>AfterHook: Invoke After Hook(s)
        AfterHook-->>Router: (Possibly Modified) Response
        Router-->>Client: Send Final Response
    end
```

- Before hooks run first and may modify input or halt processing by returning errors.
- Core logic processes the request/message and produces a response.
- After hooks run last and can further adjust the response or observe outcomes.

**Sources:**  
[server/runtime.go:51-80](), [server/runtime_lua_nakama.go:356-454]().

---

## Detailed Hook Signatures

Hook functions differ by runtime but conform to expected signatures to receive necessary data and context.

| Hook Type               | Lua Signature                                     | JavaScript Signature                                  | Go Signature                                                                   |
|------------------------|-------------------------------------------------|-----------------------------------------------------|--------------------------------------------------------------------------------|
| **Before API**           | `function(ctx, payload)`                         | `function(ctx, logger, nk, data)`                   | `func(ctx, logger, userID, username, vars, expiry, clientIP, clientPort, in) (out, err, code)` |
| **After API**            | `function(ctx, payload)`                         | `function(ctx, logger, nk, data, response)`          | `func(ctx, logger, userID, username, vars, expiry, clientIP, clientPort, in) error`             |
| **Before Realtime**      | `function(ctx, envelope)`                        | `function(ctx, logger, nk, envelope)`                 | `func(ctx, logger, traceID, userID, username, vars, expiry, sessionID, clientIP, clientPort, lang, in) (*rtapi.Envelope, error)` |
| **After Realtime**       | `function(ctx, envelope)`                        | `function(ctx, logger, nk, out, in)`                   | `func(ctx, logger, traceID, userID, username, vars, expiry, sessionID, clientIP, clientPort, lang, out, in) error`  |
| **Shutdown**             | `function(ctx)`                                  | `function(ctx, logger, nk)`                            | `func(ctx, logger, db, nk) error`                                                |
| **Matchmaker Matched**   | `function(ctx, matched_users)`                   | `function(ctx, logger, nk, matched_users)`            | `func(ctx, logger, matched_users) (map[string]string, error)`                   |
| **Tournament End/Reset** | `function(ctx, tournament, end_time, reset_time)` | Similar                                               | Similar                                                                          |
| **Storage Index Filter** | `function(ctx, object)`                          | `function(ctx, object)`                                | `func(ctx, logger, object) (bool, error)`                                      |

**Notes:**  
- `ctx` provides execution context with environment, user, session, and logging handles.  
- API hooks receive typed requests/responses.  
- Realtime hooks operate on dynamic protobuf envelopes.

**Sources:**  
[server/runtime_lua_nakama.go:332-533](), [server/runtime_javascript_init.go:130-242](), [server/runtime.go:51-80]().

---

## Hook Registration and Invocation in Runtimes

### Lua Example

```lua
local nk = require("nakama")

-- Register Before API hook for "rpc_function"
nk.register_req_before(function(ctx, payload)
  -- Inspect/modify payload or return error to reject
  return payload
end, "rpc_function")

-- Register After API hook for "rpc_function"
nk.register_req_after(function(ctx, payload)
  -- Post-processing or side effects
end, "rpc_function")

-- Register Realtime Before hook for a given message type
nk.register_rt_before(function(ctx, envelope)
  -- Inspect/modify envelope or reject by returning error
  return envelope
end, "channel_message_send")

-- Register Shutdown hook to clean up resources
nk.register_shutdown(function(ctx)
  -- Perform cleanup
end)
```

### JavaScript Example

```javascript
initializer.registerReqBefore((ctx, logger, nk, data) => {
  // Validate or modify the request data
  return data;
}, "rpc_function");

initializer.registerReqAfter((ctx, logger, nk, data) => {
  // Post processing
});

initializer.registerRtBefore((ctx, logger, nk, envelope) => {
  // Modify or reject realtime message
  return envelope;
}, "channel_message_send");

initializer.registerShutdown((ctx, logger, nk) => {
  // Clean up
});
```

### Go Example

```go
initializer.RegisterRpc("rpc_function", func(ctx context.Context, logger runtime.Logger, db *sql.DB, nk runtime.NakamaModule, payload string) (string, error) {
    // Handle RPC
    return "response", nil
})

initializer.RegisterBeforeRt("channel_message_send", func(ctx context.Context, logger *zap.Logger, traceID, userID, username string,
    vars map[string]string, expiry int64, sessionID, clientIP, clientPort, lang string, envelope *rtapi.Envelope) (*rtapi.Envelope, error) {
    // Modify message or reject
    return envelope, nil
})

initializer.RegisterShutdown(func(ctx context.Context, logger *zap.Logger, db *sql.DB, nk runtime.NakamaModule) error {
    // Cleanup logic
    return nil
})
```

**Sources:**  
[server/runtime_lua_nakama.go:356-534](), [server/runtime_javascript_init.go:130-162](), [server/runtime_go.go:106-164]().

---

## Context Passed to Hooks

Each hook receives an execution context that embeds essential data for operation and tracing:

- **User context**: User ID, username, session ID, session expiry
- **Request context**: HTTP headers, query parameters, client IP and port, language
- **Server context**: Node name, runtime version, execution mode (before/after/rpc)
- **Trace ID**: For distributed tracing and logging correlation

The context allows hooks to access metadata and log actions with context-aware information.

### Lua Context Creation

Lua creates a special table with keys for environment, mode, user info, session, client IP etc.:

```go
func NewRuntimeLuaContext(l *lua.LState, node, version string, env *lua.LTable, mode RuntimeExecutionMode, headers, queryParams map[string][]string, traceID string, sessionExpiry int64, userID, username string, vars map[string]string, sessionID, clientIP, clientPort, lang string) *lua.LTable {
  // Creates Lua table with context fields accessible in hook functions
}
```

**Sources:**  
[server/runtime_lua_context.go:46-112](), [server/runtime.go:102-160]().

---

## Special Hook Types and Their Purposes

### Matchmaker Matched Hook

Fires when users are matched in matchmaking. Allows developers to override or reroute matched users to custom matches.

### Tournament Hooks

- **Tournament End Hook** — Fires at the end of a tournament.  
- **Tournament Reset Hook** — Fires when a tournament resets for a new round.

### Leaderboard Reset Hook

Fires when a leaderboard is reset for new competition windows.

### Shutdown Hook

Called during server shutdown when the configured grace period is active. Useful for cleaning up resources, flushing data, or notifying external systems.

### Storage Index Filter Hook

Filters storage objects for inclusion in specific storage index queries. Can selectively include/exclude objects at runtime based on criteria.

---

## Internal Dispatch Example: RPC Hook Call Flow

The Nakama server uses registered RPC runtime functions to handle websocket RPC messages. The rpc dispatcher flow in `pipeline_rpc.go`:

```mermaid
sequenceDiagram
    participant Session
    participant Pipeline
    participant Runtime

    Session->>Pipeline: Send RPC envelope
    Pipeline->>Runtime: Lookup RPC function by ID
    Runtime-->>Pipeline: RPC function or error
    Pipeline->>Runtime: Execute RPC with context and payload
    Runtime-->>Pipeline: Result or error
    Pipeline->>Session: Send response envelope with result
```

This flow ensures the RPC hooks are integrated transparently into the server's realtime message processing.

**Sources:**  
[server/pipeline_rpc.go:28-84]().

---

## Summary and Best Practices

- **Hooks enable customization:** They allow inspection and manipulation of requests and responses to extend core Nakama behavior.
- **Available at multiple points:** API requests, realtime messages, RPC calls, and system lifecycle events are extensible.
- **Runtime-specific APIs:** Lua, JavaScript, and Go modules offer similar but API-specific registration functions.
- **Context rich:** Hooks receive comprehensive context object with user, session, and request metadata.
- **Cautions:** Keep hooks fast and idempotent, avoid recursive calls, and properly handle errors to maintain server stability.

---

# Conclusion

Runtime hooks are a powerful Nakama feature that provide developers comprehensive control over game backend logic execution. By inserting code before and after key operations via hooks, developers can implement validation, custom workflows, integrations, and resource management in a clean and maintainable way. Understanding the hook registration APIs, execution context, and runtime-specific details enables effective utilization of this extensibility mechanism.

---

# References

- `server/runtime.go`
- `server/runtime_lua_nakama.go`
- `server/runtime_javascript_init.go`
- `server/runtime_go.go`
- `server/pipeline_rpc.go`
- `server/runtime_lua_context.go`

Sources:  
[server/runtime.go:42-80](), [server/runtime_lua_nakama.go:331-540](), [server/runtime_javascript_init.go:90-145](), [server/runtime_go.go:100-160](), [server/pipeline_rpc.go:20-85](), [server/runtime_lua_context.go:46-112]().

---

# Page: API and Protocol

# API and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apigrpc/apigrpc.pb.go
- apigrpc/apigrpc.pb.gw.go
- apigrpc/apigrpc.proto
- apigrpc/apigrpc.swagger.json
- apigrpc/apigrpc_grpc.pb.go
- vendor/github.com/heroiclabs/nakama-common/api/api.pb.go
- vendor/github.com/heroiclabs/nakama-common/api/api.proto
- vendor/github.com/heroiclabs/nakama-common/rtapi/realtime.pb.go

</details>



## Overview

Nakama exposes client-server communication through multiple protocols: REST, gRPC, and WebSocket. This multi-protocol architecture enables flexible integration options for game and app developers. All Nakama APIs are defined via Protocol Buffers (protobuf), providing uniform types and message formats across the interfaces while supporting JSON (REST), binary (gRPC), and real-time messaging (WebSocket).

This page provides a high-level introduction to Nakama's API and protocol design. For comprehensive details, refer to the child pages: [REST and gRPC APIs](#4.1) and [Realtime Protocol](#4.2).

## Architecture

The API layer is implemented atop a unified business logic core, with separate components handling different communication protocols:

```mermaid
flowchart TD
    subgraph "Clients"
        Mobile["Mobile Client"]
        Web["Web Client"]
        Game["Game Client"]
    end

    subgraph "API Gateways"
        REST["REST API Gateway\nHTTP/JSON (Port 7350)"]
        GRPC["gRPC Server\nProtobuf (Port 7349)"]
        WS["WebSocket Handler\n(/ws endpoint)"]
    end

    subgraph "Core Server Logic"
        ApiServer["ApiServer\nimplements NakamaServer (gRPC interface)"]
        Pipeline["Pipeline\nWebSocket message processing"]
        SessionRegistry["SessionRegistry\nconnection management"]
        Tracker["Tracker\npresence tracking"]
    end

    Clients -->|HTTP/JSON| REST
    Clients -->|gRPC| GRPC
    Clients -->|WebSocket| WS
    
    REST --> ApiServer
    GRPC --> ApiServer
    WS --> Pipeline

    ApiServer --> SessionRegistry
    Pipeline --> SessionRegistry
    WS --> SessionRegistry
    
    ApiServer --> Tracker
    Pipeline --> Tracker
    WS --> Tracker
```

- The `ApiServer` implements the Nakama gRPC service interface and serves as the core API handler for REST and gRPC clients.
- The WebSocket `/ws` endpoint accepts bi-directional streaming connections processed via the message `Pipeline`.
- `SessionRegistry` manages active client sessions and connection states.
- `Tracker` maintains presence and subscription data for matchmaking, chat channels, and real-time updates.

Sources: [server/api.go:72-95](), [server/api.go:97-337](), [server/socket_ws.go:29-137]()

## Protocol Definitions

Nakama's API contract is defined using Protocol Buffers, enabling:

- Language-neutral schema definitions
- Efficient binary serialization for gRPC
- JSON serialization for REST via gRPC-Gateway
- Strongly typed messages and services

Main protobuf files for external clients:

- `apigrpc.proto` — Defines RPC services, requests, and responses for REST and gRPC APIs
- `rtapi.proto` — Defines message formats for real-time WebSocket protocol

Both `.proto` files specify service methods, message structures, authentication tokens, and error codes.

Sources: [apigrpc/apigrpc.proto:15-19](), [apigrpc/apigrpc.proto:89-90](), [vendor/github.com/heroiclabs/nakama-common/rtapi/realtime.pb.go:15-35]()

## Authentication and Session Management

Nakama supports multiple authentication mechanisms integrated across REST, gRPC, and realtime APIs. Authentication generates JWT-based session tokens that clients use for subsequent authorized requests.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant ApiServer
    participant SecurityInterceptor as "securityInterceptorFunc"
    participant SessionCache
    participant DB as "Database"

    Client->>ApiServer: Authenticate (Device, Email, Custom, Apple, Facebook, etc.)
    ApiServer->>DB: Validate / Create Account
    DB-->>ApiServer: Return Account
    ApiServer->>ApiServer: Generate JWT session token
    ApiServer->>SessionCache: Cache session data
    ApiServer-->>Client: Return session token and refresh token

    Client->>ApiServer: Subsequent API calls with Bearer token
    ApiServer->>SecurityInterceptor: Validate token from context
    SecurityInterceptor->>SessionCache: Check session validity
    SessionCache-->>SecurityInterceptor: Valid session
    SecurityInterceptor->>ApiServer: Populate context with user info
    ApiServer->>ApiServer: Process request
    ApiServer-->>Client: Response
```

- `securityInterceptorFunc` middleware extracts and validates bearer tokens.
- Session tokens are JWTs signed with server keys.
- Session cache stores token metadata for quick validation and revocation handling.
- Authentication supports custom context variables passed as session metadata.

Sources: [server/api.go:352-474](), [server/api.go:507-534](), [server/api.go:476-485]()

### Supported Authentication Methods

| Method                   | Description                          | API Method                |
|--------------------------|----------------------------------|--------------------------|
| Email                    | Email and password                 | `AuthenticateEmail`       |
| Device                   | Device ID                        | `AuthenticateDevice`      |
| Custom                   | Custom identifier                 | `AuthenticateCustom`      |
| Apple                    | Sign in with Apple                | `AuthenticateApple`       |
| Facebook                 | Facebook OAuth                   | `AuthenticateFacebook`    |
| Google                   | Google Sign-In                   | `AuthenticateGoogle`      |
| GameCenter               | Apple's Game Center              | `AuthenticateGameCenter`  |
| Steam                    | Steam OAuth                     | `AuthenticateSteam`       |
| Facebook Instant Game    | FB Instant Games token           | `AuthenticateFacebookInstantGame` |

Each method returns a consistent `Session` object, containing a JWT token, refresh token, and user account details.

Sources: [apigrpc/apigrpc.proto:172-187](), [apigrpc/apigrpc.proto:157-171](), [apigrpc/apigrpc.proto:140-156]()

### Session Token Characteristics

```mermaid
flowchart TD
    Auth["Authenticate API Call"] --> JWT["JWT Session Token"]
    JWT --> Cache["Session Cache (sessionCache)"]
    Cache --> Validate["Validation on API/gRPC/WS Requests"]
    Validate --> Context["Context with User Data"]
    Auth --> Refresh["SessionRefresh API for token renewal"]
    Auth --> Logout["SessionLogout API for token invalidation"]
```

- JWT tokens include claims such as user ID, roles, expiration.
- Sessions are cached for performance and revocation checks.
- Tokens are HMAC-SHA256 signed.
- Clients can refresh or logout tokens via designated API calls.

Sources: [server/api.go:507-534](), [apigrpc/apigrpc.proto:100-114]()

## API Interfaces Overview

### REST API

- REST endpoints use HTTP/JSON with JSON bodies mapped to protobuf messages.
- Provided via `grpc-gateway` that ephemerally translates REST calls into internal gRPC calls.
- Listens on port 7350, path prefix `/v2/`.
- Handles CORS, compression, headers, OpenAPI/Swagger documentation generation.
- Supports GET and POST methods including query parameters translated to protobuf fields.

```mermaid
flowchart TD
    HTTPReq["Client HTTP Request (JSON)"] --> Router["mux.Router (grpc-gateway router)"]
    Router --> Middleware["Middleware chain (CORS, Compression)"]
    Middleware --> GRPCGW["grpc-gateway ServeMux"]
    GRPCGW --> Parse["JSON -> Protobuf"]
    Parse --> InternalGRPCCall["Call ApiServer gRPC handler internally"]
    InternalGRPCCall --> Response["Protobuf response"]
    Response --> JSONResp["JSON response sent to client"]
```

Sources: [server/api.go:171-201](), [server/api.go:231-287](), [server/api.go:307-316]()

### gRPC API

- High-performance protocol using HTTP/2 and protobuf binary serialization.
- Exposes `NakamaServer` interface implemented by `ApiServer`.
- Listens on port 7349.
- Offers unary and streaming RPC methods.
- Security enforced via interceptors verifying supplied JWT tokens.
- Lower overhead compared to REST; suited for native game clients.

```mermaid
flowchart TD
    GRPCReq["gRPC Request (protobuf)"] --> GRPCServer["grpc.Server"]
    GRPCServer --> SecurityInterceptor["securityInterceptorFunc"]
    SecurityInterceptor --> ValidateSession["Validate JWT + session cache"]
    ValidateSession --> ApiServer["ApiServer Implementation"]
    ApiServer --> GRPCResp["gRPC Response (protobuf)"]
```

Sources: [server/api.go:108-122](), [server/api.go:154-166](), [apigrpc/apigrpc_grpc.pb.go:40-123]()

### Realtime API (WebSocket)

- Dedicated `/ws` endpoint providing full-duplex WebSocket communication.
- Supports both JSON and Protobuf message formats.
- Managed via the `Pipeline` component that routes messages to internal handlers.
- Handles real-time features like chat channels, presence, matchmaking, and authoritative multiplayer matches.
- Provides message sequencing, ping/pong keepalive, and session persistence.
- WebSocket sessions implemented by `sessionWS` objects.

```mermaid
flowchart TD
    WSConn["WebSocket Connection (/ws)"] --> Acceptor["NewSocketWsAcceptor"]
    Acceptor --> Authenticate["Token Authentication"]
    Authenticate --> sessionWS["sessionWS (WebSocket session)"]
    sessionWS --> Read["Read incoming messages"]
    Read --> Pipeline["Pipeline (message routing & processing)"]
    Pipeline --> Write["Send responses/updates"]
    Write --> WSConn
```

For an in-depth explanation, see the child page [Realtime Protocol](#4.2).

Sources: [server/socket_ws.go:29-137](), [server/session_ws.go:37-528](), [server/pipeline.go:43-191]()

## Protocol to Code Entity Mapping

### API Protocols and Server Implementations

```mermaid
graph LR
    Proto[/"Protocol Buffers definitions"/] 
    Proto --> apigrpc["apigrpc.proto\n(REST & gRPC API)"]
    Proto --> rtapi["rtapi.proto\n(Real-time API)"]

    apigrpc --> ApiSrv["ApiServer struct\n(server/api.go)"]
    ApiSrv --> grpc_interface["NakamaServer interface\ngenerated from apigrpc.proto"]
    ApiSrv -.-> grpcGateway["grpc-gateway\n(http to gRPC translation)"]

    rtapi --> Pipeline["Pipeline struct\n(server/pipeline.go)"]
    Pipeline --> sessionWS["sessionWS struct\n(server/session_ws.go)"]
    Pipeline --> wsAcceptor["NewSocketWsAcceptor\n(server/socket_ws.go)"]
```

- `apigrpc.proto` defines the Nakama API services; compiled into gRPC Go server interfaces implemented by `ApiServer`.
- `grpc-gateway` generates RESTful endpoints from the same protobuf service.
- The `Pipeline` handles the realtime RTAPI protocol (`rtapi.proto`) messages read and written by WebSocket handlers.

Sources: [apigrpc/apigrpc.proto:1-90](), [server/api.go:72-337](), [server/pipeline.go:43-191](), [server/socket_ws.go:29-137]()

### Authentication and Session Validation Components

```mermaid
graph TD
    Client["Client (REST/gRPC/WS)"] --> ApiServer
    ApiServer --> securityInterceptorFunc["securityInterceptorFunc\n(server/api.go)"]
    securityInterceptorFunc --> parseBearerAuth["parseBearerAuth helper\n(server/api.go)"]
    securityInterceptorFunc --> sessionCache["sessionCache (in-memory)"]
    sessionCache --> DB["Database\n(persisted accounts and sessions)"]
```

- Access tokens are parsed and validated by `securityInterceptorFunc`.
- Session state cached in `sessionCache` for quick validation.
- Persistent user info stored in the database layer accessed behind the scenes.

Sources: [server/api.go:352-474]()

## Summary

Nakama implements a unified API system spanning multiple protocols, all defined via Protocol Buffers for consistency and ease of use:

- REST API: JSON + HTTP/1.1 with automatic gRPC translation via grpc-gateway.
- gRPC API: Protobuf + HTTP/2 RPC unary and streaming.
- Realtime API: WebSocket endpoint with custom binary/JSON protocol for real-time multiplayer and presence.

All protocols share common authentication and session management, relying on JWT token validation and caching.
WebSocket message routing is managed by the Pipeline subsystem for authoritative multiplayer and chat.

For full technical details on API methods, data schemas, and messaging formats, please visit the detailed child pages:

- [REST and gRPC APIs](#4.1)
- [Realtime Protocol](#4.2)

---

Sources:  
[apigrpc/apigrpc.proto:15-90]()  
[server/api.go:72-537]()  
[server/socket_ws.go:29-137]()  
[server/session_ws.go:37-528]()  
[server/pipeline.go:43-191]()  
[apigrpc/apigrpc_grpc.pb.go:40-123]()  
[vendor/github.com/heroiclabs/nakama-common/rtapi/realtime.pb.go:15-35]()

---

# Page: REST and gRPC APIs

# REST and gRPC APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apigrpc/apigrpc.pb.go
- apigrpc/apigrpc.pb.gw.go
- apigrpc/apigrpc.proto
- apigrpc/apigrpc.swagger.json
- apigrpc/apigrpc_grpc.pb.go
- main.go
- server/api.go
- server/api_rpc.go
- server/api_session.go
- server/config.go
- server/console.go
- server/core_session.go
- server/match_common_test.go
- server/metrics.go
- server/metrics_grpc_handler.go
- server/metrics_test.go
- server/status_handler.go
- vendor/github.com/heroiclabs/nakama-common/api/api.pb.go
- vendor/github.com/heroiclabs/nakama-common/api/api.proto
- vendor/github.com/heroiclabs/nakama-common/rtapi/realtime.pb.go

</details>



This page documents Nakama's REST and gRPC APIs, which are the primary interfaces for client-server communication. For WebSocket-based realtime communication, see page [4.2].

## Overview

Nakama exposes two primary API protocols:

- **REST API**: HTTP/JSON endpoints, typically accessible on port 7350.
- **gRPC API**: Protocol Buffers-based RPC, typically accessible on port 7349.

The REST API is implemented as a reverse proxy translation layer over the gRPC API using [gRPC-Gateway](https://github.com/grpc-ecosystem/grpc-gateway). This architecture ensures that REST and gRPC APIs share the same underlying implementation and feature parity. Clients can choose the protocol that best matches their environment.

### Diagram: API Protocol Flow and Code Entities

```mermaid
flowchart TD
    subgraph "Client Layer"
        "HTTPClient[HTTP Client (REST)]"
        "gRPCClient[gRPC Client]"
    end
    subgraph "API Gateway Layer"
        "apigrpc.pb.gw.go[apigrpc/apigrpc.pb.gw.go (gRPC-Gateway)]"
        "apigrpc_grpc.pb.go[apigrpc/apigrpc_grpc.pb.go (gRPC Server)]"
    end
    subgraph "Core Server Layer"
        "apigrpc.proto[apigrpc/apigrpc.proto (API Definitions)]"
        "apigrpc.pb.go[apigrpc/apigrpc.pb.go (API Messages)]"
    end

    "HTTPClient" -- "HTTP/JSON Requests" --> "apigrpc.pb.gw.go"
    "gRPCClient" -- "gRPC/Protocol Buffers" --> "apigrpc_grpc.pb.go"
    "apigrpc.pb.gw.go" -- "Translates REST to gRPC calls" --> "apigrpc_grpc.pb.go"
    "apigrpc_grpc.pb.go" -- "Implements service methods" --> "apigrpc.proto"
    "apigrpc.proto" -- "Defines service and messages" --> "apigrpc.pb.go"
```

Sources: [apigrpc/apigrpc.proto:15-84](), [apigrpc/apigrpc.pb.go:1-122](), [apigrpc/apigrpc.pb.gw.go:1-260](), [apigrpc/apigrpc_grpc.pb.go:1-123](), [apigrpc/apigrpc.swagger.json:1-26]()

## API Architecture

The single canonical source for Nakama's API definition is the protocol buffer file `apigrpc/apigrpc.proto`. This file defines the RPC service `Nakama` and all request/response message types.

From this `.proto` file, multiple code artifacts are generated and maintained:

- `apigrpc/apigrpc_grpc.pb.go`: The Go gRPC server interface and client stub.
- `apigrpc/apigrpc.pb.go`: Protobuf message structs used by both REST and gRPC.
- `apigrpc/apigrpc.pb.gw.go`: The gRPC-Gateway generated REST handler mapping HTTP calls to gRPC methods.
- `apigrpc/apigrpc.swagger.json`: The OpenAPI/Swagger documentation of all endpoints.

This approach guarantees consistency across protocols and provides comprehensive documentation and SDK generation capabilities.

### Diagram: API Definition to Generated Code and SDKs

```mermaid
flowchart TD
    "apigrpc/apigrpc.proto" --> "apigrpc/apigrpc_grpc.pb.go[gRPC service interfaces]"
    "apigrpc/apigrpc.proto" --> "apigrpc/apigrpc.pb.gw.go[gRPC-Gateway REST handlers]"
    "apigrpc/apigrpc.proto" --> "apigrpc/apigrpc.swagger.json[OpenAPI/Swagger docs]"
    "apigrpc/apigrpc_grpc.pb.go" --> "Nakama SDKs (multi-language)"
    "apigrpc/apigrpc.pb.gw.go" --> "REST SDKs & Clients"
    "apigrpc/apigrpc.swagger.json" --> "Developer API Documentation"
```

Sources: [apigrpc/apigrpc.proto:24-84](), [apigrpc/apigrpc_grpc.pb.go:1-123](), [apigrpc/apigrpc.pb.gw.go:1-260](), [apigrpc/apigrpc.swagger.json:1-26]()

## API Endpoint Sets

Nakama provides two main REST and gRPC API endpoint sets:

1. **Nakama API (Public)**: Used by game clients and servers for game backend functionality.
2. **Console API (Admin)**: Used by the Nakama Console administrative UI for server management.

---

### Nakama API (Public)

This API includes the complete spectrum of core backend services:

| Feature Category   | Example Endpoint(s)                  | Purpose                                |
|--------------------|------------------------------------|--------------------------------------|
| Authentication     | `/v2/account/authenticate/*`       | User sign-in and session creation    |
| User Account       | `/v2/account`                      | User profile management               |
| Friends            | `/v2/friend`                      | Friend and social graph management   |
| Groups             | `/v2/group/*`                     | Clan and group functionality          |
| Storage            | `/v2/storage/*`                   | Key-value storage                     |
| Leaderboards       | `/v2/leaderboard/*`               | Leaderboards                         |
| Tournaments        | `/v2/tournament/*`                | Tournament lifecycle management       |
| Matches            | `/v2/match/*`                     | Multiplayer match server features     |
| Custom RPC         | `/v2/rpc/{id}`                   | User-defined server logic             |

These endpoints accept and return JSON when used via REST and protobuf messages when used via gRPC.

Sources: [apigrpc/apigrpc.proto:89-760](), [apigrpc/apigrpc.swagger.json:27-405]()

---

### Console API (Admin)

This API is intended for administrative functionalities exposed through the Nakama Console web UI. It is NOT intended for game clients.

| Feature Category     | Example Endpoint(s)                 | Purpose                            |
|----------------------|-----------------------------------|----------------------------------|
| Authentication       | `/v2/console/authenticate`         | Console user login               |
| Player Account Admin | `/v2/console/account/*`             | Manage user accounts             |
| Storage Admin        | `/v2/console/storage/*`             | View and edit storage data       |
| API Exploration      | `/v2/console/api/endpoints/*`       | Test and browse API              |
| Monitoring & Status  | `/v2/console/status`                | Server health and status reporting|
| Configuration       | `/v2/console/config`                | Server configuration             |

Sources: [console/console.proto:78-469](), [console/console.swagger.json:27-200]()

## Authentication

### Supported Authentication Methods

Nakama supports a variety of authentication methods. These are exposed through dedicated RPC methods under the `/v2/account/authenticate/*` endpoints. Methods include:

- Device ID (`AuthenticateDevice`)
- Email+Password (`AuthenticateEmail`)
- Custom ID (`AuthenticateCustom`)
- Apple ID (`AuthenticateApple`)
- Facebook OAuth (`AuthenticateFacebook`)
- Facebook Instant Game (`AuthenticateFacebookInstantGame`)
- Google OAuth (`AuthenticateGoogle`)
- Steam OpenID (`AuthenticateSteam`)
- Apple Game Center (`AuthenticateGameCenter`)

Upon successful authentication, Nakama issues a JWT-based **session token**, which clients must include in future API requests for authorization.

### Token Use and Headers

Clients authenticate subsequent requests with:

- REST: 
  - Header `Authorization: Bearer <session-token>`
- gRPC: 
  - Metadata header `Authorization: Bearer <session-token>`

For trusted server-to-server communication or server RPC calls, Nakama supports an HTTP key authentication header or query parameter `http_key=<key>`.

### Diagram: Authentication Methods and Protobuf Messages

```mermaid
flowchart TD
    "apigrpc.proto" --> "AuthenticateDevice"
    "apigrpc.proto" --> "AuthenticateEmail"
    "apigrpc.proto" --> "AuthenticateCustom"
    "apigrpc.proto" --> "AuthenticateApple"
    "apigrpc.proto" --> "AuthenticateFacebook"
    "apigrpc.proto" --> "AuthenticateGoogle"
    "apigrpc.proto" --> "AuthenticateSteam"
    "apigrpc.proto" --> "AuthenticateGameCenter"
    "AuthenticateDevice" --> "api.AuthenticateDeviceRequest"
    "AuthenticateEmail" --> "api.AuthenticateEmailRequest"
    "AuthenticateCustom" --> "api.AuthenticateCustomRequest"
    "AuthenticateApple" --> "api.AuthenticateAppleRequest"
    "AuthenticateFacebook" --> "api.AuthenticateFacebookRequest"
    "AuthenticateGoogle" --> "api.AuthenticateGoogleRequest"
    "AuthenticateSteam" --> "api.AuthenticateSteamRequest"
    "AuthenticateGameCenter" --> "api.AuthenticateGameCenterRequest"
```

Sources: [apigrpc/apigrpc.proto:124-266](), [apigrpc/apigrpc.swagger.json:130-560]()

### Authentication Enforcement in API Server

The `ApiServer` struct in `server/api.go` enforces authentication on API calls using interceptors for gRPC and handlers for HTTP. The `securityInterceptorFunc()` validates JWT tokens using encryption keys configured in the server, verifies expiry, and caches session validity.

The REST `RpcFuncHttp` handler authenticates by inspecting the `Authorization` header or the `http_key` query parameter, rejecting unauthenticated or invalid tokens with HTTP 401. 

Sources: [server/api.go:74-179](), [server/api_rpc.go:46-188]()

## REST API Usage

The REST API provides HTTP JSON interfaces mapped 1:1 to gRPC services via gRPC-Gateway.

- **Base URL:** `http://<server-address>:7350/v2/`
- **HTTP Methods:** `GET`, `POST`, `PUT`, `DELETE`
- **Headers:**
  - `Authorization: Bearer <JWT token>`
  - `Content-Type: application/json`
  - `Accept: application/json`

Clients send JSON body payloads, with standard status codes used for errors.

### Example REST Authentication Endpoint

```
POST /v2/account/authenticate/device HTTP/1.1
Host: server:7350
Authorization: Basic <http-key or credentials>
Content-Type: application/json

{
  "id": "device1234",
  "vars": {
    "platform": "android"
  }
}
```

The server responds with JSON representing a session including a JWT token.

Sources: [apigrpc/apigrpc.swagger.json:17-25](), [server/api_rpc.go:46-188]()

## gRPC API Usage

The gRPC API is available on port 7349 by default and uses Protobuf messages for high-performance communication.

- **Service:** Implements `Nakama` service defined in `apigrpc.proto`.
- **Authentication:** Pass JWT token in the gRPC metadata `Authorization` header.
- **Communication:** Compact binary rather than JSON.
- **Client Stub:** Use generated gRPC client code from `apigrpc/apigrpc_grpc.pb.go`.

gRPC is recommended for game servers or clients where low latency and efficiency are paramount.

Sources: [apigrpc/apigrpc.proto:89-760](), [apigrpc/apigrpc_grpc.pb.go:40-123]()

## API Endpoint Structure and Data Flow

Each endpoint has a standard structure:

- URL path with optional path parameters (e.g., `/v2/group/{group_id}/add`)
- Query parameters for non-body filtering and pagination
- JSON (REST) or Protobuf (gRPC) request bodies

Upon receiving a REST request, the gRPC-Gateway handler `apigrpc.pb.gw.go` translates it into a gRPC call to the service implementation in `server/api.go` `ApiServer` methods.

### Diagram: REST Request Flow through Nakama API

```mermaid
flowchart TD
    ClientRequest["Client REST Request"]
    RESTHandler["apigrpc.pb.gw.go (gRPC-Gateway REST Handler)"]
    GRPCServer["apigrpc_grpc.pb.go gRPC Server"]
    GRPCService["apigrpc.proto Nakama gRPC Service"]
    HandlerLogic["ApiServer (server/api.go) - Business Logic"]
    BackendResponse["Response to Client"]

    ClientRequest --> RESTHandler
    RESTHandler --> GRPCServer
    GRPCServer --> GRPCService
    GRPCService --> HandlerLogic
    HandlerLogic --> BackendResponse
```

Sources: [apigrpc/apigrpc.pb.gw.go:36-260](), [apigrpc/apigrpc.proto:89-760](), [apigrpc/apigrpc.swagger.json:114-171]()

## Request and Response Formats

- **Success responses:** JSON objects for REST, protobuf messages for gRPC.
- **No content responses:** Empty JSON objects `{}` or protobuf `Empty`.
- **Error responses:** JSON and gRPC error codes with detailed messages and optional validation error details.

### Example Error Response Format

```json
{
  "code": 3,
  "message": "Invalid request parameter",
  "details": [
    {
      "@type": "type.googleapis.com/google.rpc.BadRequest",
      "fieldViolations": [
        {
          "field": "username",
          "description": "Must be unique"
        }
      ]
    }
  ]
}
```

- `code` aligns with gRPC status codes (`3` is InvalidArgument).
- Validation errors are conveyed in the `details` field.

Sources: [apigrpc/apigrpc.swagger.json:32-45]()

## API Explorer

The Nakama Console's API Explorer allows administrators to browse and invoke API endpoints interactively. It provides:

- List of all API endpoints.
- Ability to test HTTP GET/POST/PUT/DELETE requests.
- Custom RPC function invocation.
- Detailed documentation links per endpoint.

Endpoints for API Explorer are exposed under `/v2/console/api/endpoints` and `/v2/console/api/endpoints/rpc/{method}`.

Sources: [console/console.proto:310-342](), [console/console.swagger.json:926-1054]()

## SDK Support

Nakama provides officially supported client SDKs that encapsulate API call logic, session management, and authentication handling. Supported environments:

- Unity
- JavaScript/TypeScript (Web and Node.js)
- C++
- Unreal Engine
- Android (Java/Kotlin)
- Swift (iOS/macOS)
- Godot Engine

SDKs shield clients from raw API details and provide idiomatic language bindings.

Sources: [console/ui/src/app/console.service.ts:1-40]()

## Extending the API with Custom RPC Functions

Nakama supports custom server-side logic exposed as RPC functions accessible via `/v2/rpc/{id}`.

- Registered server-side in Lua/JS/Go runtime modules.
- Accept and return JSON in REST requests.
- Allow injection of game-specific business logic.

### Diagram: Custom RPC Invocation Flow

```mermaid
flowchart TD
    Client["Game Client or Server"]
    RpcEndpoint["/v2/rpc/{id} (REST or gRPC)"]
    ApiServer["ApiServer.RpcFuncHttp or gRPC RpcFunc"]
    Runtime["Server Runtime (Lua, JS, Go)"]
    CustomLogic["Custom RPC Function Implementation"]
    Response["RPC Response"]

    Client --> RpcEndpoint
    RpcEndpoint --> ApiServer
    ApiServer --> Runtime
    Runtime --> CustomLogic
    CustomLogic --> Response
    Response --> Client
```

Sources: [apigrpc/apigrpc.proto:573-595]()

---

## Summary

Nakama’s API design uses a robust approach combining a canonical protobuf definition with a dual REST and gRPC interface. This ensures flexibility, efficiency, and compatibility with a wide range of client technologies. The API is tightly integrated with Nakama’s runtime environment, enabling customization and extension through custom RPC functions. Comprehensive tooling including OpenAPI docs, SDKs, and an API Explorer further facilitate developer productivity.

---

# References

- `apigrpc/apigrpc.proto`
- `apigrpc/apigrpc.pb.go`
- `apigrpc/apigrpc_grpc.pb.go`
- `apigrpc/apigrpc.pb.gw.go`
- `apigrpc/apigrpc.swagger.json`
- `server/api.go`
- `server/api_rpc.go`
- `console/console.proto`
- `console/console.swagger.json`
- `console/ui/src/app/console.service.ts` (not shown but referenced)
- `main.go`

Sources:  
[apigrpc/apigrpc.proto:15-84](), [apigrpc/apigrpc.pb.go:1-122](), [apigrpc/apigrpc_grpc.pb.go:1-123](), [apigrpc/apigrpc.pb.gw.go:1-260](), [apigrpc/apigrpc.swagger.json:1-26](), [server/api.go:74-179](), [server/api_rpc.go:46-188](), [console/console.proto:78-469](), [console/console.swagger.json:27-200](), [main.go:70-189]()

---

# Page: Realtime Protocol

# Realtime Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/message_router.go
- server/pipeline.go
- server/session_registry.go
- server/session_ws.go
- server/socket_ws.go
- server/tracker.go
- vendor/github.com/heroiclabs/nakama-common/api/api.pb.go
- vendor/github.com/heroiclabs/nakama-common/api/api.proto
- vendor/github.com/heroiclabs/nakama-common/rtapi/realtime.pb.go
- vendor/github.com/heroiclabs/nakama-common/rtapi/realtime.proto

</details>



## Introduction

The Nakama Realtime Protocol provides a WebSocket-based, bidirectional communication channel between clients and the Nakama server. It enables real-time features such as chat, presence tracking, multiplayer matches, parties, live notifications, and RPC calls.

This page explains the protocol's implementation, data flow, key classes and functions, and internal message routing. For REST and gRPC APIs, see page 4.1.

Sources: [server/socket_ws.go:29-137](), [server/session_ws.go:37-179](), [server/pipeline.go:29-191](), [server/message_router.go:32-150](), [server/tracker.go:15-171](), [server/session_registry.go:15-184]()

---

## Protocol Overview

The Nakama Realtime Protocol uses WebSocket as the transport layer, supporting two encoding formats for messages: JSON and Protobuf. Clients connect to the Nakama server via WebSocket, sending and receiving messages encoded in `rtapi.Envelope` protobuf messages.

Each `rtapi.Envelope` embeds a client-supplied correlation ID (`cid`) and a `message` payload, which may be any real-time communication message type like channel joins, chat messages, match data, status updates, RPC calls, and more.

---

### Key Code Entities and Data Flow

The key code entities implementing the Realtime Protocol include:

- **WebSocket Acceptor (`NewSocketWsAcceptor`)**: Upgrades HTTP connections to WebSockets, authenticates clients, creates sessions.
- **Session (`sessionWS`)**: Represents a connected client’s WebSocket session. Reads and writes messages asynchronously.
- **Pipeline (`Pipeline`)**: Processes incoming envelopes, routes to handler functions, and manages before/after hooks.
- **Message Router (`MessageRouter`)**: Routes outgoing messages to specific sessions or broadcast to streams.
- **Presence Tracker (`Tracker`)**: Manages user presence in streams (channels, matches, parties).
- **Session Registry (`SessionRegistry`)**: Stores the currently connected sessions for lookup.

#### Diagram: Nakama Realtime Protocol Components and Data Flow

```mermaid
flowchart TD
    subgraph Client
        CApp["Game Client"]
        WS["WebSocket (JSON/Protobuf)"]
    end

    subgraph Server["Nakama Server"]
        SocketAcceptor["NewSocketWsAcceptor\n(server/socket_ws.go)"]
        SessWS["sessionWS\n(server/session_ws.go)"]
        Pipe["Pipeline\n(server/pipeline.go)"]
        MsgRouter["MessageRouter\n(server/message_router.go)"]
        Tracker["Tracker\n(server/tracker.go)"]
        SessRegistry["SessionRegistry\n(server/session_registry.go)"]
    end

    CApp <--> WS
    WS <--> SocketAcceptor
    SocketAcceptor --> SessWS
    SessWS --> Pipe
    Pipe --> MsgRouter
    Pipe --> Tracker
    SessWS --> SessRegistry
    MsgRouter --> SessRegistry
    Tracker --> SessRegistry
```

Sources: [server/socket_ws.go:29-137](), [server/session_ws.go:37-179](), [server/pipeline.go:29-191](), [server/message_router.go:32-150](), [server/tracker.go:15-171](), [server/session_registry.go:15-184]()

---

## Connection Lifecycle

### Establishing a WebSocket Connection

- A client performs an HTTP WebSocket handshake to the `/ws` endpoint.
- The server upgrades the HTTP connection to WebSocket using Gorilla WebSocket.
- The client must provide a valid JWT token for authentication (in header or query parameter).
- If authentication succeeds, a new `sessionWS` is created representing this client connection.
- The session is registered in the `SessionRegistry`.
- Initial presence tracking and status following are established for the session.
- The `sessionWS.Consume()` method is invoked to start reading incoming messages asynchronously.

#### Diagram: WebSocket Connection Establishment Flow

```mermaid
sequenceDiagram
    participant Client
    participant WS_Acceptor as "NewSocketWsAcceptor"
    participant Session as "sessionWS"
    participant SessReg as "SessionRegistry"

    Client->>WS_Acceptor: WebSocket handshake with token
    WS_Acceptor->>Session: NewSessionWS(...)
    Session->>SessReg: Add(session)
    Session->>Session: Consume() - read/write loop starts
```

Sources: [server/socket_ws.go:29-137](), [server/session_ws.go:81-135](), [server/session_registry.go:104-108]()

---

## Session Representation - `sessionWS`

The `sessionWS` struct represents a single WebSocket session from a connected client.

**Key fields:**

- `id` (UUID): Unique session identifier
- `userID` (UUID): User identifier
- `username` (atomic string): Current username
- `vars` (map): Session variables
- `conn`: Underlying Gorilla WebSocket connection
- `ctx`, `ctxCancelFn`: Context lifecycle for cancellation
- `outgoingCh`: Buffered channel for outgoing messages
- Timing and ping/pong durations configurable from server config
- References to registries and subsystems: `sessionRegistry`, `statusRegistry`, `matchmaker`, `tracker`, `pipeline`, `runtime`, `metrics`

**Key Methods:**

- `Consume()`: Main session loop reading messages from WebSocket, processing them with the pipeline, and sending responses asynchronously.
- `Send()`, `SendBytes()`: Used for sending outbound messages to the client, encoding according to session format (JSON or Protobuf).
- `Close()`: Gracefully closes the connection, unregisters session presence.

`Consume()` sets up WebSocket handlers, starts ping timer, and launches an outgoing message goroutine.

Sources: [server/session_ws.go:37-179]()

---

## Message Processing Pipeline

Incoming messages from `sessionWS` are decoded into `rtapi.Envelope` structures and passed to the `Pipeline`.

### Pipeline Overview

- The `Pipeline` processes envelopes to execute the appropriate application logic depending on the message type.
- Uses a type switch on `*rtapi.Envelope.Message` to route to specific handlers, such as `channelJoin`, `channelMessageSend`, `matchCreate`, `rpc`, and others.
- Supports before/after hooks for custom runtime logic (except RPC which manages its own hooks).
- Returns success boolean and an optional response envelope to send back.
- Handles error cases like missing payload, unrecognized message, or runtime function exceptions.

### Pipeline Structure

- Holds references to storages (DB), runtime, registries, matchmaker, and message router.
- Provides a single entry point method `ProcessRequest(logger, session, envelope)`.

#### Diagram: Realtime Message Pipeline Processing Flow

```mermaid
sequenceDiagram
    participant Sess as "sessionWS"
    participant Pipeline as "Pipeline.ProcessRequest"
    participant Handler as "Specific Handler (e.g. channelJoin)"
    participant DB as "Database (optional)"
    participant MsgRouter as "MessageRouter"

    Sess->>Pipeline: Process incoming Envelope
    Pipeline->>Handler: Call specific pipeline function
    Handler->>DB: Query/Update (optional)
    Handler->>MsgRouter: Route outbound messages
    Handler-->>Pipeline: Return success, response envelope
    Pipeline-->>Sess: Send response(s)
```

Sources: [server/pipeline.go:29-191]()

---

## Message Routing

The `MessageRouter` interface handles outgoing message delivery.

### Implementations

- `LocalMessageRouter` delivers messages to sessions on the local server node.

### Routing Functions

- `SendToPresenceIDs(logger, presenceIDs, envelope, reliable)`: Send to specific sessions identified by presence IDs.
- `SendToStream(logger, stream, envelope, reliable)`: Broadcast to all presences in a stream.
- `SendToAll(logger, envelope, reliable)`: Broadcast to all sessions.
- `SendDeferred(logger, deferredMessages)`: Send batched deferred messages.

### Message Encoding

- Marshals envelope in Protobuf or JSON according to each session’s format.
- Minimizes repeated marshalling for the same format.

Sources: [server/message_router.go:32-150]()

---

## Presence Tracking

Presence is the mechanism tracking which sessions are currently connected to which "streams". Streams correspond to channels, matches, parties, status subscriptions, and notification feeds.

### Presence Core Types

- `PresenceID`: `{Node string, SessionID UUID}` uniquely identifies a connection.
- `PresenceStream`: Describes a stream with `{Mode uint8, Subject UUID, Subcontext UUID, Label string}`.
- `PresenceMeta`: Metadata such as session format, if presence is hidden, username, status, disconnect reason.

### Tracker Interface

The `Tracker` is responsible for managing presences across streams and nodes.

Key methods:

- `Track(ctx, sessionID, stream, userID, meta) (success, newPresence bool)`: Adds presence.
- `Untrack(...)`: Removes presence.
- `Update(...)`: Updates metadata for presence.
- `ListPresenceIDByStream(stream) []*PresenceID`: Lists all presence IDs in a stream.
- `Count() int`, `CountByStream(...) int`: Presence counts.

### Implementation

- `LocalTracker` tracks presences on local server node.
- Supports events for joins and leaves, allowing other components to react.

#### Diagram: Presence Types and Relationships

```mermaid
classDiagram
    class PresenceID {
        +string Node
        +UUID SessionID
    }
    class PresenceStream {
        +uint8 Mode
        +UUID Subject
        +UUID Subcontext
        +string Label
    }
    class PresenceMeta {
        +SessionFormat Format
        +bool Hidden
        +bool Persistence
        +string Username
        +string Status
        +uint32 Reason
    }
    class Presence {
        +PresenceID ID
        +PresenceStream Stream
        +UUID UserID
        +PresenceMeta Meta
    }
    Presence --> PresenceID
    Presence --> PresenceStream
    Presence --> PresenceMeta
```

Sources: [server/tracker.go:45-171]()

---

## Channels and Messaging

Channels enable chat and messaging functionality in Nakama.

### Channel Types and Stream Modes

| Channel Type         | StreamMode Constant      | Description                     |
|----------------------|-------------------------|---------------------------------|
| Room Channel         | `StreamModeChannel`     | Public chat rooms               |
| Group Channel        | `StreamModeGroup`       | Group or clan chat              |
| Direct Message (DM)  | `StreamModeDM`          | One-to-one private messaging   |

### PresenceStream Uses for Channels

- `Mode=` stream mode for channel type.
- `Subject=` group ID or blank for room.
- `Subcontext=` unused or for DM partner.
- `Label=` channel name or empty.

### Channel Operations Supported

| Operation           | Envelope Type             | Pipeline Handler Function     |
|---------------------|---------------------------|------------------------------|
| Join Channel        | `ChannelJoin`             | `channelJoin`                 |
| Leave Channel       | `ChannelLeave`            | `channelLeave`                |
| Send Message        | `ChannelMessageSend`      | `channelMessageSend`          |
| Update Message      | `ChannelMessageUpdate`    | `channelMessageUpdate`        |
| Remove Message      | `ChannelMessageRemove`    | `channelMessageRemove`        |

### Channel Join Process

When a client requests to join a channel:

1. The pipeline’s `channelJoin` handler validates the request and determines the stream.
2. The presence tracker registers the user presence on this stream.
3. The list of presences in the channel is sent to the client.
4. Notifications or message synchronization may occur as needed (for DM channels, notifications are stored if the other user is offline).

```mermaid
sequenceDiagram
    participant Client
    participant Pipeline as "Pipeline.channelJoin"
    participant Tracker
    participant Session
    participant DB as "Database (optional)"

    Client->>Pipeline: ChannelJoin(target, type)
    Pipeline->>Tracker: Track(sesion, stream, userID)
    Pipeline->>Tracker: ListByStream(stream)
    Pipeline->>Session: Send Channel info + presences
    alt "DM channel with offline user"
       Pipeline->>DB: Store notification for other user
    end
```

Sources: [server/pipeline.go:67-191](), [server/pipeline_channel.go:48-167]()

---

### Sending Channel Messages

When sending a chat message:

1. The pipeline receives `channelMessageSend` with the message payload.
2. Validates user's membership in the channel and content format.
3. If message persistence is enabled, stores the message in the database.
4. Broadcasts message to all presences in the channel using `MessageRouter.SendToStream`.
5. Sends an acknowledgement (`ChannelMessageAck`) to the sender.

```mermaid
sequenceDiagram
    participant Client
    participant Pipeline as "Pipeline.channelMessageSend"
    participant Tracker
    participant DB as "Database"
    participant MsgRouter as "MessageRouter"
    participant Session

    Client->>Pipeline: ChannelMessageSend(channelId, content)
    Pipeline->>Tracker: GetLocalBySessionIDStreamUserID(sessionID, stream, userID)
    alt "Persistence enabled"
        Pipeline->>DB: Store message
    end
    Pipeline->>MsgRouter: SendToStream(stream, ChannelMessage)
    MsgRouter->>Session: Send(ChannelMessage)
    Pipeline->>Session: Send(ChannelMessageAck)
```

Sources: [server/pipeline_channel.go:189-231](), [server/core_channel.go:297-343]()

---

### Message Types and Codes

The protocol defines several message codes for channel message types, e.g., chat, update, remove, group join, kick, etc.

| Code | Name                      | Description                  |
|-------|--------------------------|------------------------------|
| 0     | ChannelMessageTypeChat    | Regular chat message         |
| 1     | ChannelMessageTypeChatUpdate | Chat message update          |
| 2     | ChannelMessageTypeChatRemove | Chat message removed          |
| 3     | ChannelMessageTypeGroupJoin  | User joined a group           |
| ...   | ...                      | ...                          |

Sources: [server/pipeline_channel.go:33-44]()

---

## Message Persistence and Retrieval

When enabled, channel messages are stored in the database for retrieval.

- Clients can retrieve paginated message history using channel message list RPCs.
- Messages include cursors for pagination.

```mermaid
sequenceDiagram
    participant Client
    participant ChannelMessagesList
    participant Database

    Client->>ChannelMessagesList: Request messages with cursor and limit
    ChannelMessagesList->>Database: Query messages
    Database-->>ChannelMessagesList: Return messages
    ChannelMessagesList-->>Client: Return paged messages
```

Sources: [server/core_channel.go:62-291]()

---

## Error Handling

Errors during message processing are communicated using `rtapi.Envelope_Error` messages.

Fields include:

- `code` (numeric) indicating error type (e.g., missing payload, invalid input, unknown message).
- `message` (string) describing the error.
- `cid` echoed back for correlation with client requests.

Example error response payload:

```json
{
  "cid": "client-provided-id",
  "message": {
    "error": {
      "code": 3,
      "message": "Invalid channel identifier"
    }
  }
}
```

Sources: [server/pipeline_channel.go:173-186](), [server/pipeline_channel.go:193-207]()

---

## Common Usage Sequences

### Joining a Channel and Sending a Message

```mermaid
sequenceDiagram
    participant Client
    participant Server

    Client->>Server: {"cid":"1","message":{"channel_join":{"type":1,"target":"roomname"}}}
    Server-->>Client: {"cid":"1","message":{"channel":{"id":"channelid","presences":[...]}}}

    Client->>Server: {"cid":"2","message":{"channel_message_send":{"channel_id":"channelid","content":"{\"message\":\"Hello\"}"}}}
    Server-->>Client: {"cid":"2","message":{"channel_message_ack":{"channel_id":"channelid","message_id":"msgid"}}}
    Server-->>Client: {"message":{"channel_message":{"channel_id":"channelid","message_id":"msgid","sender_id":"userid","content":"{\"message\":\"Hello\"}"}}}
```

### Updating and Removing a Message

```mermaid
sequenceDiagram
    participant Client
    participant Server

    Client->>Server: {"cid":"3","message":{"channel_message_update":{"channel_id":"channelid","message_id":"msgid","content":"{\"message\":\"Updated\"}"}}}
    Server-->>Client: {"cid":"3","message":{"channel_message_ack":{"channel_id":"channelid","message_id":"msgid"}}}
    Server-->>Client: {"message":{"channel_message":{"channel_id":"channelid","message_id":"msgid","code":1,"content":"{\"message\":\"Updated\"}"}}}

    Client->>Server: {"cid":"4","message":{"channel_message_remove":{"channel_id":"channelid","message_id":"msgid"}}}
    Server-->>Client: {"cid":"4","message":{"channel_message_ack":{"channel_id":"channelid","message_id":"msgid"}}}
    Server-->>Client: {"message":{"channel_message":{"channel_id":"channelid","message_id":"msgid","code":2,"content":"{}"}}}
```

Sources: [server/pipeline_channel.go:234-340]()

---

## Best Practices for Realtime Protocol Use

1. **Correct Message Format**: Send message content inside channel messages as valid JSON strings.
2. **Error Handling**: Handle protocol error messages, and implement retry or error display logic client-side.
3. **Join Before Messaging**: Always join a channel before sending messages to avoid rejections.
4. **Manage Presence**: Leave channels that are no longer needed in order to free server resources.
5. **Connection Keep-alive**: Respect ping/pong heartbeats to maintain connection health.
6. **Session Uniqueness**: Use single socket session mode to avoid multiple concurrent connections per user if desired.

---

## Conclusion

The Nakama Realtime Protocol provides a comprehensive, WebSocket-based messaging infrastructure powering all live multiplayer and social features. Understanding the session lifecycle, message routing via the pipeline, presence system, and channel mechanics enables advanced customization and efficient real-time communication in games and applications.

---

# Appendix: Key Code Classes and Functions

| Name                          | Location                     | Role                                      |
|-------------------------------|------------------------------|-------------------------------------------|
| `NewSocketWsAcceptor`          | server/socket_ws.go:29-137   | HTTP handler upgrading to WebSocket and creating sessions |
| `sessionWS`                   | server/session_ws.go:37-179  | Represents a single client WebSocket session |
| `sessionWS.Consume`            | server/session_ws.go:181-420 | Starts the read loop on the WebSocket connection |
| `Pipeline`                    | server/pipeline.go:29-191    | Core message processing pipeline           |
| `Pipeline.ProcessRequest`      | server/pipeline.go:67-191    | Processes incoming `rtapi.Envelope` messages and routes handlers |
| `MessageRouter`                | server/message_router.go:33-150 | Routes outbound messages to sessions or streams |
| `Tracker`                     | server/tracker.go:126-171    | Interface for presence tracking across streams |
| `LocalTracker`                | server/tracker.go:179-471    | Local node presence tracking implementation |
| `SessionRegistry`             | server/session_registry.go:63-184 | Stores active sessions and manages session lifecycle |

---

# References

- Nakama API protobuf: [vendor/github.com/heroiclabs/nakama-common/api/api.proto]()
- Nakama Realtime Protocol protobuf: [vendor/github.com/heroiclabs/nakama-common/rtapi/realtime.proto]()
- Nakama Server WebSocket session management: [server/session_ws.go:37-179]()
- Message processing pipeline: [server/pipeline.go:29-191]()
- WebSocket acceptance and handshake: [server/socket_ws.go:29-137]()
- Real-time presence tracking: [server/tracker.go:15-171]()
- Outgoing message routing: [server/message_router.go:32-150]()
- Session registry and management: [server/session_registry.go:63-184]()

---

# Page: Authentication and Users

# Authentication and Users

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/console_account.go
- server/core_account.go
- server/core_authenticate.go
- server/core_friend.go
- server/core_link.go
- server/core_notification.go
- server/core_user.go
- server/core_wallet_test.go
- social/social.go

</details>





## Overview

The Authentication and Users system in Nakama manages user identity, authentication, account lifecycle, and user-to-user relationships. It provides a unified interface for multiple authentication providers, session management, account linking/unlinking, and user search.

For details on authentication provider support, see [Authentication Methods](#5.1). For social features, see [Social Features](#5.2). For group management, see [Groups and Clans](#5.3). For user data storage, see [Storage System](#6.1).

Sources: [server/core_authenticate.go](), [server/core_account.go](), [server/core_user.go](), [social/social.go]()


## Authentication Flow

Nakama supports multiple authentication methods, allowing users to authenticate via various identity providers or custom credentials. The authentication system validates credentials, creates or retrieves user accounts, and issues session tokens for client sessions.

### Authentication System and Code Entities

**Diagram: Authentication Flow and Related Code Entities**

```mermaid
flowchart TD
    A["Client"] -->|API Request| B["ApiServer.Authenticate*()"]
    B -->|Dispatch| C["server/core_authenticate.go"]
    C -->|Validate Tokens| D["social.Client (social/social.go)"]
    C -->|User Lookup/Create| DB["users (DB table)"]
    C -->|Generate| E["SessionTokenClaims JWT"]
    E -->|Token| A
    B -->|Cache| F["sessionCache"]
```

- `ApiServer.Authenticate*()` methods handle various auth requests ([server/api_authenticate.go]()).
- `core_authenticate.go` contains core logic for user lookup, creation, and validation.
- `social.Client` validates social provider tokens ([social/social.go]()).
- User accounts reside in the `users` table in the database.
- Sessions generate JWT tokens (`SessionTokenClaims`) and are cached in-memory.

Sources: [server/api_authenticate.go](), [server/core_authenticate.go](), [social/social.go]()



### Authentication Process

1. **Client Request**: The client sends an authentication request with credentials (email/password, device ID, social token, custom ID, etc.).
2. **Provider Validation**: The server validates credentials or tokens. Social tokens use the `social.Client` to verify with the provider.
3. **Account Lookup or Creation**: The system searches for an existing user matching the credentials. If none found and user creation is allowed, a new user record is inserted.
4. **Session Token Generation**: On success, a JWT session token is generated with user identity claims and returned.
5. **Session Caching**: The session is cached server-side for quick validation and presence tracking.

Sources: [server/core_authenticate.go](), [social/social.go]()


### Supported Authentication Methods

The following authentication methods are implemented with corresponding core functions and external validations:

| Method                 | Core Function                     | External Validation (social.Client)        | Storage Field       |
|------------------------|----------------------------------|--------------------------------------------|---------------------|
| Email/Password         | `AuthenticateEmail`              | N/A (bcrypt password hash)                  | `email` + `password`|
| Device ID              | `AuthenticateDevice`             | N/A                                        | `user_device` table  |
| Custom ID              | `AuthenticateCustom`             | N/A                                        | `custom_id`          |
| Apple Sign-In          | `AuthenticateApple`              | `CheckAppleToken`                           | `apple_id`           |
| Facebook Login         | `AuthenticateFacebook`           | `GetFacebookProfile`                        | `facebook_id`        |
| Facebook Instant Game  | `AuthenticateFacebookInstantGame`| `ExtractFacebookInstantGameID`              | `facebook_instant_game_id` |
| Google ID Token        | `AuthenticateGoogle`             | `CheckGoogleToken`                          | `google_id`          |
| GameCenter            | `AuthenticateGameCenter`          | `CheckGameCenterID`                         | `gamecenter_id`      |
| Steam                  | `AuthenticateSteam`              | `GetSteamProfile`                           | `steam_id`           |

- All social authentication methods verify tokens via respective social client methods.
- New accounts are created only if allowed (`create` boolean).
- Passwords for email auth are securely hashed with bcrypt.

Sources: [server/core_authenticate.go](), [social/social.go]()



#### Example: Email/Password Authentication

- Exposes `ApiServer.AuthenticateEmail` API method.
- Calls `AuthenticateEmail` in `core_authenticate.go`.
- Compares bcrypt-hashed password.
- Creates user if none exists (based on `create` flag).

Sources: [server/core_authenticate.go:284-356](), [server/api_authenticate.go:282-382]()


#### Example: Device ID Authentication

- Uses device identifier as credential.
- Calls `AuthenticateDevice` core function.
- Device ID linked in the `user_device` table for uniqueness.

Sources: [server/core_authenticate.go:182-282](), [server/api_authenticate.go:210-280]()


#### Example: Social Authentication

- Apple, Facebook, Google, Steam, and others handled similarly:
  - Validate token via `social.Client` methods like `CheckAppleToken`, `GetFacebookProfile`.
  - Create or fetch user account.
- See `AuthenticateApple`, `AuthenticateFacebook`, and `AuthenticateGoogle`.

Sources: [server/core_authenticate.go:39-119](), [server/core_authenticate.go:395-757](), [social/social.go:221-935]()


## User Accounts

User accounts represent players and their authentication identifiers, profile, and social metadata.

### User Data Model and Code Mapping

**Diagram: User Data Model and Code Entities**

```mermaid
classDiagram
    class users {
      <<table>>
      +UUID id
      +string username
      +string display_name
      +string avatar_url
      +string email
      +string password (bcrypt)
      +timestamp create_time
      +timestamp update_time
      +timestamp disable_time
      +json metadata
      +json wallet
      +string custom_id
      +string facebook_id
      +string facebook_instant_game_id
      +string google_id
      +string gamecenter_id
      +string steam_id
      +string apple_id
      +int edge_count
      +string lang_tag
      +string location
      +string timezone
    }

    class user_device {
      <<table>>
      +string id
      +UUID user_id
    }

    class user_edge {
      <<table>>
      +UUID source_id
      +UUID destination_id
      +int state
      +int position
      +timestamp update_time
      +json metadata
    }

    users "1" -- "*" user_device : "owns"
    users "1" -- "*" user_edge : "connected to"

    class api_Account {
      <<struct>>
    }
    class api_User {
      <<struct>>
    }
    users <.. api_Account : maps to
    users <.. api_User : maps to
```

- `users` table contains core user profile, credentials, social IDs, and metadata.
- User devices are stored in `user_device` table linking device IDs to users.
- Social friend/edge relations stored in `user_edge` table.
- API structs `api.Account` and `api.User` map database fields to API responses.

Sources: [server/core_account.go:54-142](), [server/core_user.go:213-248]()


### Account Properties

- **ID**: UUID unique user identifier.
- **Username**: Unique username string.
- **Authentication Identifiers**: IDs for Apple, Facebook, Google, Steam, custom IDs, email.
- **Profile Data**: Display name, avatar URL, language tag, location, timezone.
- **Metadata**: JSON field for arbitrary user data.
- **Wallet**: JSON field storing virtual currency and assets.
- **Edge Count**: Number of social connections.

Sources: [server/core_account.go:55-142](), [server/api_account.go:30-73]()



## Session Management

After successful authentication, Nakama issues a JWT session token representing the user session. Sessions are cached to enable presence tracking and rapid validation.

### Session Token Structure and Code Mapping

**Diagram: Session Token Claims and Code Entities**

```mermaid
classDiagram
    class SessionTokenClaims {
      +string TokenId
      +string UserId
      +string Username
      +map[string]string Vars
      +int64 ExpiresAt
      +int64 IssuedAt
    }
    SessionTokenClaims <--| inherits from | jwt_Claims
```

- `SessionTokenClaims` define JWT contents signed to create a session token.
- Contains user ID, username, session metadata.
- Defined in [server/api_authenticate.go:38-65]().

Sources: [server/api_authenticate.go:38-65]()



## Friend System

Supports friend relationships with states such as request sent/received, friends, blocked.

### Friend Relationship States and Code Mapping

**Diagram: Friend Relationship State Machine and Code Entities**

```mermaid
stateDiagram-v2
    [*] --> "Friends (state=0)"
    [*] --> "Request Sent (state=1)"
    [*] --> "Request Received (state=2)"
    [*] --> "Blocked (state=3)"

    "Request Sent (state=1)" --> "Friends (state=0)" : Accept
    "Request Received (state=2)" --> "Friends (state=0)" : Accept
    "Friends (state=0)" --> [*] : Delete
    "Request Sent (state=1)" --> [*] : Delete/Reject
    "Request Received (state=2)" --> [*] : Delete/Reject
    "Blocked (state=3)" --> [*] : Unblock

    note right of "Friends (state=0)"
      Both users connected
    end note
    note right of "Request Sent (state=1)"
      Outgoing friend request
    end note
    note right of "Request Received (state=2)"
      Incoming friend request
    end note
    note right of "Blocked (state=3)"
      User blocked
    end note
```

- Friend states stored as `state` in `user_edge` table.
- Operations like add, delete, block performed via core functions in `core_friend.go`.
- Notifications sent to users upon friend events.

Sources: [server/core_friend.go:189-321](), [server/core_friend.go:538-574](), [server/core_notification.go:41-48]()



### Friend Management Operations

| Operation    | Core Function    | Description                              |
|--------------|------------------|------------------------------------------|
| Add Friend   | `AddFriends`     | Send or accept friend requests           |
| List Friends | `ListFriends`    | Retrieve friends and pending requests    |
| Delete Friend| `DeleteFriends`  | Remove friend or cancel request           |
| Block Friend | `BlockFriends`   | Block user from interacting              |

- All update the `user_edge` edges between users.
- Notifications inform users of friend request, acceptance, and removal.

Sources: [server/core_friend.go](), [server/api_friend.go]()



### Friend Notifications

Friend actions generate notifications sent to involved users.

**Diagram: Friend Request Notification Flow**

```mermaid
sequenceDiagram
    participant User1
    participant ApiServer
    participant FriendUser

    User1->>ApiServer: Send AddFriends request
    ApiServer->>core_friend.go: Update user_edge state to 1 (Request Sent)
    core_friend.go->>core_notification.go: Send friend request notification (-2)
    ApiServer->>FriendUser: Deliver notification

    FriendUser->>ApiServer: Accept friend request
    ApiServer->>core_friend.go: Update user_edge state to 0 (Friends)
    core_friend.go->>core_notification.go: Send friend accept notification (-3)
    ApiServer->>User1: Deliver notification
```

Sources: [server/core_friend.go:512-534](), [server/core_notification.go:39-105]()



## Account Linking and Unlinking

Users can link multiple authentication methods to a single account to enable flexible login options. Conversely, they can unlink methods if desired.

### Account Linking/Unlinking and Code Entities

**Diagram: Authentication Methods Linked to User Account**

```mermaid
flowchart TD
    subgraph AuthenticationMethods
      AEmail["Email/Password"]
      ACustomID["Custom ID"]
      ADeviceID["Device ID"]
      AAppleID["Apple ID"]
      AFacebookID["Facebook ID"]
      AGoogleID["Google ID"]
      AGameCenter["GameCenter"]
      ASteamID["Steam ID"]
      AFBInstantGame["FB Instant Game"]
    end

    UserAccount["users (DB table)"]

    AEmail -->|Link/Unlink| UserAccount
    ACustomID -->|Link/Unlink| UserAccount
    ADeviceID -->|Link/Unlink| UserAccount
    AAppleID -->|Link/Unlink| UserAccount
    AFacebookID -->|Link/Unlink| UserAccount
    AGoogleID -->|Link/Unlink| UserAccount
    AGameCenter -->|Link/Unlink| UserAccount
    ASteamID -->|Link/Unlink| UserAccount
    AFBInstantGame -->|Link/Unlink| UserAccount

    ApiServerLink["ApiServer.Link*()"] -.-> |Calls| CoreLink["core_link.go"]
    ApiServerUnlink["ApiServer.Unlink*()"] -.-> |Calls| CoreUnlink["core_unlink.go"]

    Note[Note: A user must always have at least one linked authentication method to retain access.]
```

- Linking functions implement validation and database updates.
- Unlinking ensures user account does not become inaccessible by removing last auth method.
- API endpoints call the core link/unlink functions.

Sources: [server/core_link.go:34-195](), [server/core_unlink.go:30-143](), [server/api_link.go](), [server/api_unlink.go]()


### Linking Process

1. Validate new credentials or token for the auth method.
2. Check if credentials are already linked to another account.
3. Update the user's `users` table record to link the new identifier.
4. Import additional info if provided (e.g., email on Apple ID link).

Sources: [server/core_link.go:34-82](), [server/core_link.go:84-111](), [server/core_link.go:113-158](), [server/core_link.go:160-210]()



### Unlinking Process

1. Verify the user has more than one linked authentication method.
2. Remove the specified authentication ID from the user record.
3. Reject the operation if unlinking would orphan the account (no login methods left).

Sources: [server/core_unlink.go:30-143](), [server/api_unlink.go]()



## User Search and Retrieval

Nakama exposes APIs and core functions to retrieve user information and explore social graphs.

| Operation       | API Method          | Core Function      | Description                         |
|-----------------|---------------------|-------------------|-----------------------------------|
| Get Users       | `ApiServer.GetUsers` | `GetUsers`        | Retrieve users by IDs, usernames, Facebook IDs |
| List Friends    | `ApiServer.GetFriends`| `ListFriends`     | Return friends and friend requests |
| Get Friend IDs  | `GetFriendIDs`      | `GetFriendIDs`     | User's friend UUIDs                |
| Random Users    | `GetRandomUsers`    | `GetRandomUsers`   | Fetch random user list             |

Sources: [server/core_user.go:29-90](), [server/core_friend.go:46-186](), [server/api_user.go]()



## Summary

Nakama's Authentication and Users subsystem provides robust multi-provider authentication, comprehensive account management, and friend/social connection support. It integrates multiple external identity providers and supports custom auth schemes, linking them flexibly to user accounts stored securely in the database.

Sessions are managed through JWT tokens and cached for performance. Social features including friend requests, blocking, and notifications complement the core user management, supporting rich multiplayer experiences.

Deep technical details for authentication providers, social features, and groups are covered in the respective child pages:
- [Authentication Methods](#5.1)
- [Social Features](#5.2)
- [Groups and Clans](#5.3)

Sources: All above cited files and lines.

---

# Page: Authentication Methods

# Authentication Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_account.go
- server/api_authenticate.go
- server/api_friend.go
- server/api_link.go
- server/api_unlink.go
- server/api_user.go
- server/core_authenticate.go
- server/core_friend.go
- server/core_link.go
- server/core_notification.go
- server/core_unlink.go
- server/core_wallet_test.go
- social/social.go

</details>



## Purpose and Scope

This documentation covers the authentication methods supported by Nakama server. It explains how users can authenticate with the server using various identity providers, and how to link or unlink these identities to a single account. For information about the overall user management system, see [Authentication and Users](#5).

## Overview of Authentication in Nakama

Nakama supports multiple authentication methods to accommodate different platforms and user preferences. Each authentication method allows users to identify themselves to the system, creating or accessing their account. Authentication is handled by a set of core functions and API endpoints, which interact with external identity providers and the internal user database.

**Authentication Methods and Code Entities**

```mermaid
flowchart TD
    "Client"["Client"] --> "ApiServer.Authenticate*()"["ApiServer.Authenticate*()"]
    "ApiServer.Authenticate*()" --> "core_authenticate.go"["core_authenticate.go"]
    "core_authenticate.go" --> "social.Client"["social.Client"]
    "core_authenticate.go" --> "users table"["users table (PostgreSQL)"]

    subgraph "Authentication Methods"
        "ApiServer.AuthenticateApple()"["AuthenticateApple()"]
        "ApiServer.AuthenticateCustom()"["AuthenticateCustom()"]
        "ApiServer.AuthenticateDevice()"["AuthenticateDevice()"]
        "ApiServer.AuthenticateEmail()"["AuthenticateEmail()"]
        "ApiServer.AuthenticateFacebook()"["AuthenticateFacebook()"]
        "ApiServer.AuthenticateFacebookInstantGame()"["AuthenticateFacebookInstantGame()"]
        "ApiServer.AuthenticateGameCenter()"["AuthenticateGameCenter()"]
        "ApiServer.AuthenticateGoogle()"["AuthenticateGoogle()"]
        "ApiServer.AuthenticateSteam()"["AuthenticateSteam()"]
    end

    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateApple()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateCustom()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateDevice()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateEmail()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateFacebook()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateFacebookInstantGame()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateGameCenter()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateGoogle()"
    "ApiServer.Authenticate*()" --> "ApiServer.AuthenticateSteam()"

    "ApiServer.AuthenticateApple()" -.-> "social.Client.CheckAppleToken()"
    "ApiServer.AuthenticateFacebook()" -.-> "social.Client.GetFacebookProfile()"
    "ApiServer.AuthenticateGoogle()" -.-> "social.Client.CheckGoogleToken()"
    "ApiServer.AuthenticateSteam()" -.-> "social.Client.GetSteamProfile()"
    "ApiServer.AuthenticateGameCenter()" -.-> "social.Client.CheckGameCenterID()"
```

Sources: [server/api_authenticate.go:66-1057](), [server/core_authenticate.go:39-820](), [social/social.go:220-797]()

## Authentication Flow

Each authentication method follows a similar pattern, implemented in the `ApiServer.Authenticate*` methods and corresponding core functions. The flow involves credential validation, optional external provider verification, user lookup or creation, and session token issuance.

**Authentication Sequence**

```mermaid
sequenceDiagram
    participant "Client"
    participant "ApiServer.Authenticate*()"
    participant "social.Client"
    participant "users table"

    "Client"->>"ApiServer.Authenticate*()": "Authenticate Request (credentials)"
    alt "Token-based (Apple, Facebook, Google, etc.)"
        "ApiServer.Authenticate*()"->>"social.Client": "Validate token"
        "social.Client"-->>"ApiServer.Authenticate*()": "Profile info"
    end
    "ApiServer.Authenticate*()"->>"users table": "Check for existing account"
    alt "Account found"
        "users table"-->>"ApiServer.Authenticate*()": "Account details"
        "ApiServer.Authenticate*()"->>"ApiServer.Authenticate*()": "Check if account is banned"
    else "Account not found"
        alt "Create = true"
            "ApiServer.Authenticate*()"->>"users table": "Create new account"
            "users table"-->>"ApiServer.Authenticate*()": "New account details"
        else "Create = false"
            "ApiServer.Authenticate*()"-->>"Client": "Error: Account not found"
        end
    end
    "ApiServer.Authenticate*()"->>"ApiServer.Authenticate*()": "Generate session token"
    "ApiServer.Authenticate*()"-->>"Client": "Session (token, refresh token)"
```

Sources: [server/api_authenticate.go:66-208](), [server/core_authenticate.go:39-193]()

## Authentication Session

When a user successfully authenticates, Nakama creates a session represented by a JWT token and a refresh token. The session is managed by the `SessionTokenClaims` struct and related logic [server/api_authenticate.go:38-45]().

**Session Token Contents:**

| Field         | Description                                 |
|---------------|---------------------------------------------|
| `TokenId`     | Unique session token ID (`tid`)             |
| `UserId`      | User's unique identifier (`uid`)            |
| `Username`    | Username associated with the account (`usn`)|
| `Vars`        | Custom variables (`vrs`)                    |
| `ExpiresAt`   | Expiration time (`exp`)                     |
| `IssuedAt`    | Issued time (`iat`)                         |

The session response also includes a `created` flag indicating if the account was newly created [server/api_authenticate.go:125-125]().

Sources: [server/api_authenticate.go:38-65](), [server/api_authenticate.go:120-125]()

## Supported Authentication Methods

Nakama provides several authentication methods. The following table summarizes the methods and their corresponding code entry points.

| Method                        | API Function                              | Core Function                        | External Provider      | Notes                                      |
|-------------------------------|-------------------------------------------|--------------------------------------|-----------------------|--------------------------------------------|
| Apple Sign In                 | `ApiServer.AuthenticateApple`             | `AuthenticateApple`                  | Apple                 | Uses Apple ID token [server/core_authenticate.go:42-42]() |
| Custom ID                     | `ApiServer.AuthenticateCustom`            | `AuthenticateCustom`                 | None                  | For custom server-side IDs [server/core_authenticate.go:123-123]() |
| Device ID                     | `ApiServer.AuthenticateDevice`            | `AuthenticateDevice`                 | None                  | For device-based guest accounts            |
| Email/Password                | `ApiServer.AuthenticateEmail`             | `AuthenticateEmail`                  | None                  | Uses `bcrypt` for hashing [server/core_authenticate.go:40-40]() |
| Facebook                      | `ApiServer.AuthenticateFacebook`          | `AuthenticateFacebook`               | Facebook              | Supports Limited Login [social/social.go:234-245]() |
| Facebook Instant Game         | `ApiServer.AuthenticateFacebookInstantGame`| `AuthenticateFacebookInstantGame`    | Facebook              | For Facebook Instant Games                 |
| Game Center                   | `ApiServer.AuthenticateGameCenter`        | `AuthenticateGameCenter`             | Apple Game Center     | Requires multiple credentials              |
| Google                        | `ApiServer.AuthenticateGoogle`            | `AuthenticateGoogle`                 | Google                | Supports JWT and Play Service profiles [social/social.go:130-191]() |
| Steam                         | `ApiServer.AuthenticateSteam`             | `AuthenticateSteam`                  | Steam                 | Uses Steam Web API [social/social.go:193-218]() |

**Key Implementation Details:**

- All methods validate input and check for existing accounts in the `users` table.
- Token-based methods use `social.Client` to validate tokens with external providers [social/social.go:43-61]().
- Account creation is controlled by the `create` parameter [server/core_authenticate.go:76-79]().
- Email authentication enforces a minimum password length and valid email format [server/api_authenticate.go:35-35]().

Sources: [server/api_authenticate.go:66-1057](), [server/core_authenticate.go:39-820](), [social/social.go:130-245]()

## Authentication Data Model

Authentication data is stored in the `users` table and the `user_device` table. Each authentication method maps to a specific column or table entry.

**Database Entity-Relationship Diagram**

```mermaid
erDiagram
    "users" {
        string "id" PK
        string "username"
        string "display_name"
        string "avatar_url"
        string "email"
        string "password"
        string "custom_id"
        string "apple_id"
        string "facebook_id"
        string "facebook_instant_game_id"
        string "google_id"
        string "gamecenter_id"
        string "steam_id"
        timestamp "create_time"
        timestamp "update_time"
        timestamp "disable_time"
    }
    "user_device" {
        string "id" PK
        string "user_id" FK
    }
    "users" ||--o{ "user_device" : "has"
```

Sources: [server/core_authenticate.go:51-51](), [server/core_authenticate.go:127-127](), [server/core_link.go:124-124]()

## Account Linking and Unlinking

Nakama allows users to link multiple authentication methods to a single account. Linking and unlinking are handled by dedicated API and core functions.

**Linking/Unlinking Code Entities and Flow**

```mermaid
flowchart TD
    "UserAccount"["users.id"]
    "UserAccount" --- "AppleID"["users.apple_id"]
    "UserAccount" --- "CustomID"["users.custom_id"]
    "UserAccount" --- "DeviceID"["user_device.id"]
    "UserAccount" --- "Email"["users.email"]
    "UserAccount" --- "FacebookID"["users.facebook_id"]
    "UserAccount" --- "FacebookInstantGameID"["users.facebook_instant_game_id"]
    "UserAccount" --- "GameCenterID"["users.gamecenter_id"]
    "UserAccount" --- "GoogleID"["users.google_id"]
    "UserAccount" --- "SteamID"["users.steam_id"]

    "ApiServer.Link*"["ApiServer.Link*()"] --> "core_link.go"["core_link.go"]
    "ApiServer.Unlink*"["ApiServer.Unlink*()"] --> "core_unlink.go"["core_unlink.go"]

    "ApiServer.LinkApple()" --> "LinkApple()"
    "ApiServer.LinkCustom()" --> "LinkCustom()"
    "ApiServer.LinkDevice()" --> "LinkDevice()"
    "ApiServer.LinkEmail()" --> "LinkEmail()"

    "ApiServer.UnlinkApple()" --> "UnlinkApple()"
    "ApiServer.UnlinkCustom()" --> "UnlinkCustom()"
    "ApiServer.UnlinkDevice()" --> "UnlinkDevice()"
    "ApiServer.UnlinkEmail()" --> "UnlinkEmail()"
```

Sources: [server/api_link.go:28-161](), [server/core_link.go:34-195](), [server/api_unlink.go:28-161](), [server/core_unlink.go:30-193]()

### Linking Process

When linking a new authentication method to an existing account:
1. Validate credentials for the new method [server/core_link.go:43-47]().
2. Check if the method is already in use by another account using `NOT EXISTS` subqueries [server/core_link.go:53-56]().
3. Update the user's account [server/core_link.go:50-51]().
4. Optionally import profile data like email [server/core_link.go:68-79]().

### Unlinking Process

When unlinking an authentication method:
1. Verify the user has other authentication methods to prevent lockout.
2. Remove the specified authentication method from the account by setting the column to `NULL` or deleting from `user_device`.

Sources: [server/core_link.go:34-195](), [server/core_unlink.go:30-193]()

## Best Practices

- **Username Handling**: Nakama generates a random username if none is provided [server/api_authenticate.go:101-101](). Usernames must not contain spaces or control characters [server/api_authenticate.go:33-34]().
- **Account Creation**: The `create` flag determines if a missing account should be initialized [server/core_authenticate.go:76-79]().
- **Banned Accounts**: Authentication fails if `disable_time` is set in the database [server/core_authenticate.go:68-71]().
- **Password Security**: Nakama uses `bcrypt` with a minimum recommended cost (currently 13) for password hashing [server/core_authenticate.go:40-40]().

Sources: [server/api_authenticate.go:33-101](), [server/core_authenticate.go:40-71]()

## API Reference Summary

| Method | Request | Response |
|--------|---------|----------|
| AuthenticateApple | `AuthenticateAppleRequest` | `Session` |
| AuthenticateCustom | `AuthenticateCustomRequest` | `Session` |
| LinkApple | `AccountApple` | `Empty` |
| LinkDevice | `AccountDevice` | `Empty` |
| UnlinkEmail | `AccountEmail` | `Empty` |

Sources: [server/api_authenticate.go:66-141](), [server/api_link.go:28-118](), [server/api_unlink.go:163-163]()

---

# Page: Social Features

# Social Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_account.go
- server/api_authenticate.go
- server/api_friend.go
- server/api_link.go
- server/api_unlink.go
- server/api_user.go
- server/console_account.go
- server/core_account.go
- server/core_authenticate.go
- server/core_friend.go
- server/core_link.go
- server/core_notification.go
- server/core_user.go
- server/core_wallet_test.go
- social/social.go

</details>



This page documents Nakama's social features, which provide the foundation for user-to-user relationships, blocking, friend requests, and social graph management. These features are implemented in the server core and exposed via gRPC and REST API endpoints.

For authentication methods, see page [5.1]. For group and clan management, see page [5.3].

## System Overview

Nakama's social subsystem includes:

- **Friend Relationships**: Bidirectional and stateful user connections managed via the `user_edge` table [server/core_friend.go:103-108]().
- **Social Graph**: Querying friends, friends-of-friends, and mutual connections [server/api_friend.go:94-148]().
- **Blocking**: Preventing interaction between users by setting a specific relationship state [server/core_user.go:200-211]().
- **Notifications**: Real-time and persistent notifications for social events like friend requests and acceptances [server/core_notification.go:41-51]().

### Social Features and Code Entities

```mermaid
%% Diagram: Social Features to Code Entities
graph TD
    "User_Client" --> ["server/api_friend.go"]
    "server/api_friend.go" --> ["server/core_friend.go"]
    ["server/core_friend.go"] --> "DB_user_edge_Table"
    ["server/core_friend.go"] --> ["server/core_notification.go"]
    ["server/core_notification.go"] --> "DB_notification_Table"
    "Admin_Console" --> ["server/console_account.go"]
    ["server/console_account.go"] --> ["server/core_friend.go"]
```
Sources:
- [server/api_friend.go:31-387]()
- [server/core_friend.go:46-810]()
- [server/core_notification.go:41-106]()
- [server/console_account.go:119-144]()

## Friend Relationships

Friend relationships are managed as bidirectional edges between users. Each relationship is represented by two rows in the `user_edge` table (Source -> Destination and Destination -> Source) to allow for asymmetrical states like pending invites or blocks [server/core_friend.go:472-537]().

### Friend Relationship States

Relationship states are represented by integers in the database [server/core_friend.go:41-43]():

| State ID | State Name      | Description                                      |
|----------|-----------------|--------------------------------------------------|
| 0        | Friend          | Accepted bidirectional friendship                |
| 1        | Invite Sent     | Outgoing friend request                          |
| 2        | Invite Received | Incoming friend request                          |
| 3        | Blocked         | User has blocked the other user                  |

#### Friend State Transitions

```mermaid
%% Diagram: Friend State Transitions
stateDiagram-v2
    [*] --> "InviteSent": "AddFriends() (Initiator)"
    "InviteSent" --> "Friend": "AddFriends() (Recipient accepts)"
    "InviteSent" --> [*]: "DeleteFriends()"
    [*] --> "InviteReceived": "AddFriends() (Recipient side)"
    "InviteReceived" --> "Friend": "AddFriends() (Accept)"
    "InviteReceived" --> [*]: "BlockUser() / DeleteFriends()"
    "Friend" --> [*]: "DeleteFriends()"
    [*] --> "Blocked": "BlockUser()"
    "Blocked" --> [*]: "DeleteFriends() (Unblock)"
```
Sources:
- [server/core_friend.go:472-537]()
- [server/api_friend.go:150-209]()

### Adding Friends and Requests

When a user adds another user, the system checks for existing states. If no relationship exists, it creates an "Invite Sent" state for the initiator and an "Invite Received" state for the target [server/core_friend.go:472-537]().

1. **Initiation**: `AddFriends` is called via API [server/api_friend.go:150]().
2. **Persistence**: The server updates or inserts rows into the `user_edge` table.
3. **Notification**: A persistent notification (Code -2) is sent to the target user [server/core_notification.go:43]().
4. **Acceptance**: If the target user calls `AddFriends` back, both edges are updated to state 0 (Friend) [server/core_friend.go:518-525]().

```mermaid
%% Diagram: Add Friend Sequence and Code Entities
sequenceDiagram
    participant A as "User A (Initiator)"
    participant S as "server/core_friend.go"
    participant DB as "Postgres (user_edge)"
    participant N as "server/core_notification.go"
    participant B as "User B (Target)"

    A->>S: "AddFriends(UserB)"
    S->>DB: "INSERT/UPDATE state=1 (A->B), state=2 (B->A)"
    S->>N: "NotificationSend(Code -2)"
    N-->>B: "Live/Persistent Notification"
    B->>S: "AddFriends(UserA)"
    S->>DB: "UPDATE state=0 (A->B), state=0 (B->A)"
    S->>N: "NotificationSend(Code -3)"
    N-->>A: "Friend Accepted Notification"
```
Sources:
- [server/core_friend.go:472-537]()
- [server/core_notification.go:58-106]()

## Social Graph Queries

Nakama allows users to query their social graph to find friends, pending invites, or blocked users.

### Listing Friends
The `ListFriends` function supports filtering by state (e.g., only show accepted friends or only show pending invites) and provides pagination via a base64 encoded cursor [server/core_friend.go:188-204]().

### Friends of Friends
The `ListFriendsOfFriends` API allows for social discovery by traversing the graph two levels deep [server/api_friend.go:94-148](). This is often used for "suggested friends" features.

Sources:
- [server/core_friend.go:188-321]()
- [server/api_friend.go:31-92]()

## Blocking and Privacy

Users can block others to prevent communication and visibility. Blocking is a one-way state (state 3) in the `user_edge` table [server/core_friend.go:41-43]().

- **Blocking Logic**: When User A blocks User B, User A's edge to B becomes state 3.
- **Validation**: The system frequently checks `UserExistsAndDoesNotBlock` to ensure that operations (like sending messages or notifications) are not performed if a block exists [server/core_user.go:200-211]().

Sources:
- [server/core_user.go:200-211]()
- [server/api_friend.go:243-302]()

## Social Notifications

The notification system (detailed in `core_notification.go`) is the primary way social events are communicated to clients.

### Social Notification Codes
Nakama uses reserved negative integers for system-level social notifications [server/core_notification.go:41-51]():

| Code | Type | Trigger |
|---|---|---|
| -2 | `Friend Request` | Sent when a user receives a friend invite [server/core_notification.go:43](). |
| -3 | `Friend Accept` | Sent when a friend request is accepted [server/core_notification.go:44](). |
| -6 | `Friend Join Game` | Sent when a friend starts a match [server/core_notification.go:47](). |
| -9 | `Friend Remove` | Sent when a friendship is terminated [server/core_notification.go:50](). |

Sources:
- [server/core_notification.go:41-51]()
- [server/core_friend.go:513-536]()

## Social Authentication Integration

Nakama can import social graphs from external providers during authentication or linking.

- **Facebook Friends**: When a user authenticates with Facebook, the `social.Client` can fetch the user's Facebook friends who also use the app [social/social.go:249-270]().
- **Steam Friends**: Similar functionality exists for Steam [social/social.go:314-332]().
- **Data Flow**: The `AuthenticateApple`, `AuthenticateCustom`, etc., functions in `core_authenticate.go` handle the initial account creation, while social graph import usually happens via specific runtime hooks or client-side triggers [server/core_authenticate.go:42-121]().

Sources:
- [social/social.go:249-270]()
- [social/social.go:314-332]()
- [server/core_authenticate.go:42-121]()

## Social Graph Data Model

The primary storage for social relationships is the `user_edge` table, which forms a directed graph.

```mermaid
erDiagram
    USERS ||--o{ USER_EDGE : "source_id"
    USERS ||--o{ USER_EDGE : "destination_id"
    USERS {
        uuid id PK
        string username
        string display_name
        string apple_id
        string facebook_id
        string google_id
        int edge_count
    }
    USER_EDGE {
        uuid source_id FK
        uuid destination_id FK
        int state "0:Friend, 1:Sent, 2:Recv, 3:Block"
        bigint position
        jsonb metadata
    }
```
Sources:
- [server/core_account.go:81-88]()
- [server/core_friend.go:103-108]()
- [server/core_user.go:30-34]()

---

# Page: Groups and Clans

# Groups and Clans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_group.go
- server/console_group.go
- server/core_group.go
- server/core_multi.go
- server/core_storage.go
- server/core_storage_test.go
- server/core_wallet.go
- server/leaderboard_rank_cache_test.go

</details>



Groups and Clans in Nakama provide a robust social framework that allows players to form communities, collaborate, and engage in group-based activities. This document explains the group system's architecture, data model, states, roles, and operations.

For information about other social features like friends and relationships, see [Social Features](#5.2).

## 1. Overview

The Groups system in Nakama enables developers to implement various social structures such as guilds, clans, factions, or any other form of player community. Groups can be either public (open) or private (closed), and feature a hierarchical membership system with different permission levels.

Key capabilities include:
- Creating and managing groups [server/core_group.go:70-147]()
- Controlling group visibility (open/closed) [server/core_group.go:75-78]()
- Managing hierarchical membership (superadmins, admins, members) [server/core_group.go:1246-1371]()
- Handling join requests for private groups [server/core_group.go:289-457]()
- Promoting, demoting, and banning members [server/core_group.go:774-944]()
- Group-specific chat channels [server/core_group.go:414-419]()

Sources: [server/core_group.go:70-147](), [server/core_group.go:149-255]()

## 2. Group System Architecture

**System-to-Code Mapping Diagram: Group System and Code Entities**

```mermaid
graph TB
    subgraph "Client Layer"
        "GameClients[Game Clients]"
        "AdminConsole[Admin Console]"
    end

    subgraph "API Gateway Layer"
        "REST[REST API]"
        "gRPC[gRPC API]"
    end

    subgraph "Core Server Layer"
        "ApiServer[ApiServer (server/api_group.go)]"
        "ConsoleServer[ConsoleServer (server/console_group.go)]"
    end

    subgraph "Business Logic Layer"
        "CreateGroup[CreateGroup (server/core_group.go)]"
        "UpdateGroup[UpdateGroup (server/core_group.go)]"
        "DeleteGroup[DeleteGroup (server/core_group.go)]"
        "JoinGroup[JoinGroup (server/core_group.go)]"
        "LeaveGroup[LeaveGroup (server/core_group.go)]"
        "AddGroupUsers[AddGroupUsers (server/core_group.go)]"
        "BanGroupUsers[BanGroupUsers (server/core_group.go)]"
        "KickGroupUsers[KickGroupUsers (server/core_group.go)]"
        "PromoteGroupUsers[PromoteGroupUsers (server/core_group.go)]"
        "DemoteGroupUsers[DemoteGroupUsers (server/core_group.go)]"
        "ListGroupUsers[ListGroupUsers (server/core_group.go)]"
    end

    subgraph "Infrastructure Layer"
        "Database[(PostgreSQL/CockroachDB)]"
    end

    "GameClients" --> "REST"
    "GameClients" --> "gRPC"
    "AdminConsole" --> "REST"
    "AdminConsole" --> "gRPC"
    "REST" --> "ApiServer"
    "gRPC" --> "ApiServer"
    "ApiServer" --> "CreateGroup"
    "ApiServer" --> "UpdateGroup"
    "ApiServer" --> "DeleteGroup"
    "ApiServer" --> "JoinGroup"
    "ApiServer" --> "LeaveGroup"
    "ApiServer" --> "AddGroupUsers"
    "ApiServer" --> "BanGroupUsers"
    "ApiServer" --> "KickGroupUsers"
    "ApiServer" --> "PromoteGroupUsers"
    "ApiServer" --> "DemoteGroupUsers"
    "ApiServer" --> "ListGroupUsers"
    "ConsoleServer" --> "CreateGroup"
    "ConsoleServer" --> "UpdateGroup"
    "ConsoleServer" --> "DeleteGroup"
    "ConsoleServer" --> "AddGroupUsers"
    "ConsoleServer" --> "PromoteGroupUsers"
    "ConsoleServer" --> "DemoteGroupUsers"
    "ConsoleServer" --> "ListGroupUsers"
    "CreateGroup" --> "Database"
    "UpdateGroup" --> "Database"
    "DeleteGroup" --> "Database"
    "JoinGroup" --> "Database"
    "LeaveGroup" --> "Database"
    "AddGroupUsers" --> "Database"
    "BanGroupUsers" --> "Database"
    "KickGroupUsers" --> "Database"
    "PromoteGroupUsers" --> "Database"
    "DemoteGroupUsers" --> "Database"
    "ListGroupUsers" --> "Database"
```

**Integration Points:**
- Notification system for group invites and join requests.
- Realtime system for group chat (see [7.3] Realtime Chat).
- User system for membership management (see [5.2] Social Features).

Sources: [server/core_group.go:1-48](), [server/api_group.go:15-27](), [server/console_group.go:15-39]()

## 3. Group Data Model

**Entity-Relationship Diagram: Group Tables and Membership**

```mermaid
erDiagram
    "groups" {
        uuid id PK
        uuid creator_id FK
        string name
        string description
        string avatar_url
        int state
        int edge_count
        string lang_tag
        int max_count
        string metadata
        timestamp create_time
        timestamp update_time
        timestamp disable_time
    }
    "group_edge" {
        uuid source_id FK "Group ID"
        uuid destination_id FK "User ID"
        int state "User Role"
        int64 position
        timestamp create_time
        timestamp update_time
    }
    "users" {
        uuid id PK
        string username
        string display_name
        string avatar_url
        string metadata
        int edge_count
    }
    "groups" ||--o{ "group_edge" : "has members"
    "users" ||--o{ "group_edge" : "belongs to"
```

**Table Descriptions:**

| Table        | Purpose                                      |
|--------------|----------------------------------------------|
| `groups`     | Stores group metadata and configuration      |
| `group_edge` | Stores user membership and role in a group   |
| `users`      | Stores user account information              |

**Key Fields:**

- `groups.id`: Unique group identifier [server/core_group.go:80]()
- `groups.creator_id`: User who created the group [server/core_group.go:80]()
- `groups.state`: 0=open, 1=closed [server/core_group.go:75-78]()
- `groups.edge_count`: Current member count [server/core_group.go:105]()
- `groups.max_count`: Maximum allowed members [server/core_group.go:92-96]()
- `group_edge.state`: User's role in the group (see next section) [server/core_group.go:130]()

Sources: [server/core_group.go:45-68](), [server/api_group.go:28-86]()

## 4. Group States and User Roles

### Group States

Groups can be in one of two states:
- **Open (state = 0)**: Anyone can join the group immediately [server/core_group.go:77]()
- **Closed (state = 1)**: Users must request to join, and admins must approve the request [server/core_group.go:75]()

### User Roles

Users can have one of five roles within a group, represented by the `state` field in `group_edge`:

| State | Role         | Description                                                    |
|-------|--------------|----------------------------------------------------------------|
| 0     | Superadmin   | Full control, can delete group and manage all members          |
| 1     | Admin        | Can manage members, approve join requests                      |
| 2     | Member       | Regular member                                                 |
| 3     | Join Request | User has requested to join a closed group                      |
| 4     | Banned       | User is banned from the group [server/core_group.go:49]()      |

**Role Hierarchy and State Transitions**

```mermaid
graph TB
    "Superadmin[Superadmin (0)]" --> "Admin[Admin (1)]" --> "Member[Member (2)]"
    "ClosedGroup[Closed Group (1)]" --> "JoinRequest[Join Request (3)]"
    "Superadmin[Superadmin (0)]" --> "Banned[Banned (4)]"
    "Admin[Admin (1)]" --> "Banned[Banned (4)]"
```

- Promotion: Member → Admin → Superadmin (decreasing state value) [server/core_group.go:1246-1306]()
- Demotion: Superadmin → Admin → Member (increasing state value) [server/core_group.go:1308-1371]()
- Join requests and bans are managed by changing the state accordingly [server/core_group.go:774-944]().

Sources: [server/core_group.go:45-65](), [server/core_group.go:456-500]()

## 5. Core Group Operations

### 5.1 Creating Groups

Groups are created with an initial configuration including name, description, and visibility settings. The creator automatically becomes a Superadmin.

```mermaid
sequenceDiagram
    participant Client
    participant API as API Layer (server/api_group.go)
    participant Core as Group Core (server/core_group.go)
    participant DB as Database
    
    Client->>API: CreateGroup(name, desc, open, ...)
    API->>Core: CreateGroup()
    Core->>DB: INSERT INTO groups
    Core->>DB: Add creator as Superadmin (state 0)
    DB-->>Core: Return group info
    Core-->>API: Return group
    API-->>Client: API Response
```

Key validations:
- Group name must be unique [server/core_group.go:114-117]()
- Maximum count must be greater than 0 if specified (defaults to 100) [server/api_group.go:61-67]()

Sources: [server/core_group.go:70-147](), [server/api_group.go:29-86]()

### 5.2 Updating Groups

Groups can be updated to change their properties such as name, description, avatar URL, open/closed status, and maximum member count.

```mermaid
sequenceDiagram
    participant Client
    participant API as API Layer (server/api_group.go)
    participant Core as Group Core (server/core_group.go)
    participant DB as Database
    
    Client->>API: UpdateGroup(groupID, ...)
    API->>Core: UpdateGroup()
    Core->>DB: Check user permissions (groupCheckUserPermission)
    DB-->>Core: User has permissions
    Core->>DB: UPDATE groups SET update_time = now(), ...
    DB-->>Core: Success
    Core-->>API: Success
    API-->>Client: API Response
```

Only Superadmins and Admins can update group properties [server/core_group.go:152-161]().

Sources: [server/core_group.go:150-255](), [server/api_group.go:88-161]()

### 5.3 Deleting Groups

Groups can be deleted by Superadmins.

```mermaid
sequenceDiagram
    participant Client
    participant API as API Layer (server/api_group.go)
    participant Core as Group Core (server/core_group.go)
    participant DB as Database
    participant Tracker as Presence Tracker
    
    Client->>API: DeleteGroup(groupID)
    API->>Core: DeleteGroup()
    Core->>DB: Check user permissions
    DB-->>Core: User is Superadmin
    Core->>DB: Delete group data
    DB-->>Core: Success
    Core->>Tracker: UntrackByStream(GroupID)
    Core-->>API: Success
    API-->>Client: API Response
```

When a group is deleted:
- All group memberships are removed.
- The group chat channel is closed.
- All related data is deleted.

Sources: [server/core_group.go:257-287](), [server/api_group.go:163-217]()

### 5.4 Joining and Leaving Groups

#### Joining a Group

```mermaid
sequenceDiagram
    participant Client
    participant API as API Layer (server/api_group.go)
    participant Core as Group Core (server/core_group.go)
    participant DB as Database
    participant RT as Realtime System
    
    Client->>API: JoinGroup(groupID)
    API->>Core: JoinGroup()
    Core->>DB: Check group state
    
    alt Open Group
        Core->>DB: Add user as Member (state 2)
        Core->>DB: Update edge_count
        Core->>DB: Add join message
        DB-->>Core: Success
        Core->>RT: Send channel message
    else Closed Group
        Core->>DB: Add user as Join Request (state 3)
        Core->>DB: Send notifications to admins
        DB-->>Core: Success
    end
    
    Core-->>API: Success
    API-->>Client: API Response
```

The join process differs based on group type:
- Open groups: User immediately becomes a Member.
- Closed groups: User is added as a Join Request, and admins receive notifications.

Sources: [server/core_group.go:289-457](), [server/api_group.go:219-276]()

#### Leaving a Group

```mermaid
sequenceDiagram
    participant Client
    participant API as API Layer (server/api_group.go)
    participant Core as Group Core (server/core_group.go)
    participant DB as Database
    participant RT as Realtime System
    
    Client->>API: LeaveGroup(groupID)
    API->>Core: LeaveGroup()
    Core->>DB: Check membership
    DB-->>Core: User is member
    
    alt Last Superadmin and Last Member
        Core->>Core: DeleteGroup()
    else Last Superadmin with Members
        Core-->>API: Error: Last Superadmin
    else Regular Member
        Core->>DB: Remove membership
        Core->>DB: Update edge_count
        Core->>DB: Add leave message
        DB-->>Core: Success
        Core->>RT: Send channel message
        Core->>RT: Remove user presence
    end
    
    Core-->>API: Success
    API-->>Client: API Response
```

Special cases when leaving:
- If the last member is a Superadmin, the group is deleted.
- If the last Superadmin tries to leave while members remain, an error is returned.

Sources: [server/core_group.go:459-601](), [server/api_group.go:278-333]()

### 5.5 Managing Group Membership

#### Adding Users

Admins and Superadmins can add users to a group using the `AddGroupUsers` function.

**Code-Flow Diagram: AddGroupUsers Operation**

```mermaid
sequenceDiagram
    participant "Client"
    participant "ApiServer (server/api_group.go)"
    participant "AddGroupUsers (server/core_group.go)"
    participant "Database"
    participant "MessageRouter"
    participant "NotificationSend"

    "Client"->>"ApiServer (server/api_group.go)": "AddGroupUsersRequest"
    "ApiServer (server/api_group.go)"->>"AddGroupUsers (server/core_group.go)": "AddGroupUsers()"
    "AddGroupUsers (server/core_group.go)"->>"Database": "Check admin permissions"
    "AddGroupUsers (server/core_group.go)"->>"Database": "Add user as Member"
    "AddGroupUsers (server/core_group.go)"->>"Database": "Update edge_count"
    "AddGroupUsers (server/core_group.go)"->>"Database": "Insert join message"
    "AddGroupUsers (server/core_group.go)"->>"NotificationSend": "Send notification"
    "AddGroupUsers (server/core_group.go)"->>"MessageRouter": "Send channel message"
    "AddGroupUsers (server/core_group.go)"-->>"ApiServer (server/api_group.go)": "Success"
    "ApiServer (server/api_group.go)"-->>"Client": "API Response"
```

Sources: [server/core_group.go:603-772](), [server/api_group.go:335-406]()

#### Banning Users

Admins and Superadmins can ban users from a group using the `BanGroupUsers` function.

**Code-Flow Diagram: BanGroupUsers Operation**

```mermaid
sequenceDiagram
    participant "Client"
    participant "ApiServer (server/api_group.go)"
    participant "BanGroupUsers (server/core_group.go)"
    participant "Database"
    participant "MessageRouter"
    participant "Tracker"
    participant "StreamManager"

    "Client"->>"ApiServer (server/api_group.go)": "BanGroupUsersRequest"
    "ApiServer (server/api_group.go)"->>"BanGroupUsers (server/core_group.go)": "BanGroupUsers()"
    "BanGroupUsers (server/core_group.go)"->>"Database": "Check admin permissions"
    loop For Each User
        "BanGroupUsers (server/core_group.go)"->>"Database": "Remove relationship"
        "BanGroupUsers (server/core_group.go)"->>"Database": "Add banned relationship (BANNED_CODE=4)"
        "BanGroupUsers (server/core_group.go)"->>"Database": "Update edge_count"
        "BanGroupUsers (server/core_group.go)"->>"Database": "Insert ban message"
    end
    "BanGroupUsers (server/core_group.go)"->>"MessageRouter": "Send channel messages"
    "BanGroupUsers (server/core_group.go)"->>"Tracker": "ListByStream"
    "BanGroupUsers (server/core_group.go)"->>"StreamManager": "UserLeave"
    "BanGroupUsers (server/core_group.go)"-->>"ApiServer (server/api_group.go)": "Success"
    "ApiServer (server/api_group.go)"-->>"Client": "API Response"
```

Banning a user:
- Removes them from the group.
- Adds a banned relationship (state=4) [server/core_group.go:49]().
- Prevents them from rejoining.
- Removes them from the group chat channel.

Sources: [server/core_group.go:774-944](), [server/api_group.go:408-474]()

#### Promoting and Demoting Users

Admins and Superadmins can promote or demote users within a group using `PromoteGroupUsers` and `DemoteGroupUsers`.

**Code-Flow Diagram: PromoteGroupUsers / DemoteGroupUsers**

```mermaid
sequenceDiagram
    participant "Client"
    participant "ApiServer (server/api_group.go)"
    participant "PromoteGroupUsers (server/core_group.go)"
    participant "DemoteGroupUsers (server/core_group.go)"
    participant "Database"
    participant "MessageRouter"

    "Client"->>"ApiServer (server/api_group.go)": "PromoteGroupUsersRequest / DemoteGroupUsersRequest"
    "ApiServer (server/api_group.go)"->>"PromoteGroupUsers (server/core_group.go)": "PromoteGroupUsers()"
    "ApiServer (server/api_group.go)"->>"DemoteGroupUsers (server/core_group.go)": "DemoteGroupUsers()"
    "PromoteGroupUsers (server/core_group.go)"->>"Database": "Check admin permissions"
    "DemoteGroupUsers (server/core_group.go)"->>"Database": "Check admin permissions"
    loop For Each User
        "PromoteGroupUsers (server/core_group.go)"->>"Database": "Update user state (decrement)"
        "DemoteGroupUsers (server/core_group.go)"->>"Database": "Update user state (increment)"
        "PromoteGroupUsers (server/core_group.go)"->>"Database": "Insert promote message"
        "DemoteGroupUsers (server/core_group.go)"->>"Database": "Insert demote message"
    end
    "PromoteGroupUsers (server/core_group.go)"->>"MessageRouter": "Send channel messages"
    "DemoteGroupUsers (server/core_group.go)"->>"MessageRouter": "Send channel messages"
    "PromoteGroupUsers (server/core_group.go)"-->>"ApiServer (server/api_group.go)": "Success"
    "DemoteGroupUsers (server/core_group.go)"-->>"ApiServer (server/api_group.go)": "Success"
    "ApiServer (server/api_group.go)"-->>"Client": "API Response"
```

- Promotion: Member (2) → Admin (1) → Superadmin (0) [server/core_group.go:1246-1306]().
- Demotion: Superadmin (0) → Admin (1) → Member (2) [server/core_group.go:1308-1371]().
- Cannot demote the last Superadmin [server/core_group.go:1342-1345]().
- Cannot promote or demote self [server/core_group.go:1247-1250]().

Sources: [server/core_group.go:1246-1371](), [server/api_group.go:544-615](), [server/console_group.go:258-526]()

## 6. Admin Console Operations

The Nakama Admin Console provides a UI for managing groups and their members, using the `ConsoleServer` code entities.

**Admin Console Group Management Diagram**

```mermaid
graph TB
    subgraph "ConsoleServer (server/console_group.go)"
        "ListGroups[ListGroups()]"
        "GetGroup[GetGroup()]"
        "UpdateGroup[UpdateGroup()]"
        "DeleteGroup[DeleteGroup()]"
        "ExportGroup[ExportGroup()]"
        "GetMembers[GetMembers()]"
        "AddGroupUsers[AddGroupUsers()]"
        "PromoteGroupMember[PromoteGroupMember()]"
        "DemoteGroupMember[DemoteGroupMember()]"
    end

    "ListGroups" --> "GetGroup"
    "GetGroup" --> "UpdateGroup"
    "GetGroup" --> "DeleteGroup"
    "GetGroup" --> "ExportGroup"
    "GetGroup" --> "GetMembers"
    "GetMembers" --> "AddGroupUsers"
    "GetMembers" --> "PromoteGroupMember"
    "GetMembers" --> "DemoteGroupMember"
```

**Key admin features:**
- List, view, and edit groups [server/console_group.go:46-165]().
- Manage group membership (add, promote, demote, remove).
- Export group data.
- Delete groups [server/console_group.go:168-181]().

The admin console can perform authoritative actions, bypassing some permission checks, and supports bulk and detailed operations.

Sources: [server/console_group.go:40-165](), [server/console_group.go:166-257]()

## 7. Best Practices and Use Cases

### Common Group Structures

1. **Guilds/Clans in MMOs**:
   - Closed groups with hierarchical leadership.
   - Superadmins as guild leaders, admins as officers, members as regular players.

2. **Public Communities**:
   - Open groups for topic-based communities.
   - Minimal hierarchy with few admins to moderate.

3. **Teams/Squads**:
   - Small groups with limited membership (low `max_count`).
   - Often used for matchmaking or cooperative gameplay.

### Implementation Guidelines

1. **Creating the right hierarchy**:
   - Start with a single Superadmin (creator).
   - Promote trusted members to Admins to help manage larger groups.
   - Keep the Superadmin role limited to maintain security.

2. **Managing group size**:
   - Set appropriate `max_count` based on your game's needs [server/api_group.go:61-67]().
   - Consider performance implications for very large groups.

3. **Security considerations**:
   - Protect against griefing by carefully assigning Admin privileges.
   - Use the ban feature to handle problematic users [server/core_group.go:774-944]().
   - Ensure the last Superadmin cannot leave without transferring ownership [server/core_group.go:502-505]().

Sources: [server/core_group.go:1-1371](), [server/api_group.go:1-615]()

## 8. Summary

The Groups and Clans system in Nakama provides a flexible framework for creating social structures in games and applications. With its hierarchical permission model, configurable visibility, and comprehensive membership management features, it can support a wide range of social gameplay mechanics.

Key benefits include:
- Ready-to-use social mechanics that reduce development time.
- Scalable design that can handle groups of various sizes.
- Integrated chat and notification systems.
- Comprehensive admin tools for management and moderation.

Sources: [server/core_group.go:1-1371](), [server/api_group.go:1-615](), [server/console_group.go:1-526]()

---

# Page: Storage and Data

# Storage and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_group.go
- server/console_group.go
- server/core_group.go
- server/core_leaderboard.go
- server/core_multi.go
- server/core_storage.go
- server/core_storage_test.go
- server/core_tournament.go
- server/core_wallet.go
- server/leaderboard_cache.go
- server/leaderboard_rank_cache_test.go

</details>



This document provides a technical overview of Nakama's storage and data management systems. Nakama implements several specialized storage mechanisms for different types of game data, all built on a unified data persistence layer. For details on specific subsystems, see [Storage System](#6.1), [Leaderboards](#6.2), [Tournaments](#6.3), and [In-App Purchases](#6.4).

## Storage and Data System Architecture

Nakama's storage and data architecture is centered on a flexible key-value storage model, with additional systems for virtual economies, leaderboards, and tournaments. All systems persist data to a relational database (PostgreSQL or CockroachDB).

**Diagram: Storage and Data System Architecture**

```mermaid
flowchart TD
    subgraph "ClientLayer"
        GameClients["Game Clients"]
        ConsoleUI["Console UI"]
    end

    subgraph "APIGatewayLayer"
        REST["REST API"]
        gRPC["gRPC API"]
        WebSocket["WebSocket API"]
    end

    subgraph "CoreServerLayer"
        ApiServer["ApiServer"]
        Runtime["Runtime (Lua/JS/Go)"]
    end

    subgraph "BusinessLogicLayer"
        StorageSystem["core_storage.go:Storage*"]
        WalletSystem["core_wallet.go:Wallet*"]
        LeaderboardSystem["core_leaderboard.go:Leaderboard*"]
        TournamentSystem["core_tournament.go:Tournament*"]
    end

    subgraph "InfrastructureLayer"
        DB["PostgreSQL/CockroachDB"]
        StorageIndex["StorageIndex"]
        LeaderboardCache["leaderboard_cache.go:LeaderboardCache"]
    end

    GameClients --> REST
    GameClients --> gRPC
    GameClients --> WebSocket
    ConsoleUI --> ApiServer

    REST --> ApiServer
    gRPC --> ApiServer
    WebSocket --> ApiServer

    ApiServer --> Runtime
    Runtime --> StorageSystem
    Runtime --> WalletSystem
    Runtime --> LeaderboardSystem
    Runtime --> TournamentSystem

    StorageSystem --> DB
    WalletSystem --> DB
    LeaderboardSystem --> DB
    TournamentSystem --> DB

    StorageSystem --> StorageIndex
    LeaderboardSystem --> LeaderboardCache
```

Sources: [server/core_storage.go:1-15]() [server/core_wallet.go:1-15]() [server/core_leaderboard.go:1-15]() [server/core_tournament.go:1-15]()

## Core Storage System

The core storage system in Nakama is implemented as a schema-less key-value store, with each object uniquely identified by a tuple of collection, key, and user ID. The system is designed for flexibility and fine-grained access control.

**Diagram: Storage System Code Entities**

```mermaid
classDiagram
    class "api.StorageObject" {
        +string Collection
        +string Key
        +string UserId
        +string Value
        +string Version
        +int32 PermissionRead
        +int32 PermissionWrite
        +timestamp CreateTime
        +timestamp UpdateTime
    }

    class "core_storage.go:StorageOpWrite" {
        +string OwnerID
        +api.WriteStorageObject Object
        +permissionRead()
        +permissionWrite()
        +expectedVersion()
    }

    class "core_storage.go:StorageOpDelete" {
        +string OwnerID
        +api.DeleteStorageObjectId ObjectID
    }

    class "core_storage.go:StorageReadObjects"
    class "core_storage.go:StorageWriteObjects"
    class "core_storage.go:StorageDeleteObjects"
    class "core_storage.go:StorageListObjects"

    "core_storage.go:StorageReadObjects" --> "api.StorageObject"
    "core_storage.go:StorageWriteObjects" --> "api.StorageObject"
    "core_storage.go:StorageDeleteObjects" --> "api.StorageObject"
    "core_storage.go:StorageListObjects" --> "api.StorageObject"
```

Sources: [server/core_storage.go:50-121]()

### Storage Object Structure

Each storage object in Nakama is defined by the following fields:

| Field            | Description                                                        |
|------------------|--------------------------------------------------------------------|
| Collection       | Logical grouping of objects (similar to a table name)              |
| Key              | Unique key within the collection and user scope                    |
| UserId           | Owner of the object (UUID)                                         |
| Value            | JSON-encoded data payload                                          |
| Version          | MD5 hash of the value, used for optimistic concurrency control     |
| PermissionRead   | Read access: 0 (none), 1 (owner only), 2 (public)                  |
| PermissionWrite  | Write access: 0 (none), 1 (owner only)                             |
| CreateTime       | Timestamp of object creation                                       |
| UpdateTime       | Timestamp of last update                                           |

This structure enables flexible, per-object access control and supports optimistic concurrency via MD5 hashing [server/core_storage.go:75-78]().

Sources: [server/core_storage.go:195-206]()

### Permissions Model

Nakama's storage system enforces access control at the object level using integer permission fields.

- `PermissionRead`: 0 = no access, 1 = owner only, 2 = public [server/core_storage.go:163-165]()
- `PermissionWrite`: 0 = no access, 1 = owner only [server/core_storage.go:67-72]()

Sources: [server/core_storage.go:59-72]()

### Storage Operations

The storage system exposes four primary operations:

| Operation   | Function Name                  | Description                                                                 |
|-------------|-------------------------------|-----------------------------------------------------------------------------|
| Read        | `StorageReadObjects`          | Retrieve objects by collection, key, and user ID.                           |
| Write       | `StorageWriteObjects`         | Create or update objects with version checks [server/core_storage.go:75-78]().|
| Delete      | `StorageDeleteObjects`        | Remove objects, enforcing write permissions.                                |
| List        | `StorageListObjects`          | Enumerate objects with pagination and permission filtering [server/core_storage.go:122-175]().|

For details, see [Storage System](#6.1).

## Wallet System

Nakama provides a wallet system for managing in-game virtual currencies. Each user has a wallet stored as a JSON object, and all changes are tracked in a wallet ledger for auditability.

**Diagram: Wallet System Code Entities**

```mermaid
classDiagram
    class "core_wallet.go:walletUpdate" {
        +uuid.UUID UserID
        +map[string]int64 Changeset
        +string Metadata
    }
    class "core_wallet.go:walletLedger" {
        +string ID
        +string UserID
        +map[string]int64 Changeset
        +map[string]interface{} Metadata
        +int64 CreateTime
        +int64 UpdateTime
    }
    class "core_wallet.go:UpdateWallets"
    class "core_wallet.go:updateWallets"

    "core_wallet.go:UpdateWallets" --> "core_wallet.go:updateWallets"
    "core_wallet.go:updateWallets" --> "core_wallet.go:walletUpdate"
    "core_wallet.go:updateWallets" --> "core_wallet.go:walletLedger"
```

Sources: [server/core_wallet.go:45-84]()

### Wallet Operations

The wallet system supports atomic updates that prevent negative balances.

- **UpdateWallets**: Wraps the update logic in a transaction [server/core_wallet.go:93-109]().
- **updateWallets**: Decodes the current JSON wallet from the `users` table, applies the `Changeset`, and encodes it back [server/core_wallet.go:133-211]().

Sources: [server/core_wallet.go:86-112]()

## Leaderboards and Tournaments

Nakama provides high-performance competitive features through leaderboards and tournaments.

- **Leaderboards**: Support various operators like `BEST`, `SET`, `INCREMENT`, and `DECREMENT` [server/core_leaderboard.go:61-67](). They use a `LeaderboardCache` for fast retrieval and a `LeaderboardRankCache` for ranking [server/leaderboard_cache.go:154-166]().
- **Tournaments**: Built on top of leaderboards, adding duration, reset schedules (cron), and join requirements [server/core_tournament.go:46-60]().

For details, see [Leaderboards](#6.2) and [Tournaments](#6.3).

## Atomic Multi-Operation Support

Nakama supports atomic multi-operation transactions via the `MultiUpdate` function. This allows combining account updates, storage writes/deletes, and wallet updates into a single transaction [server/core_multi.go:36-65]().

Sources: [server/core_multi.go:27-78]()

## In-App Purchases (IAP)

Nakama includes a system for validating receipts from various providers (Apple, Google, Facebook, Steam). This ensures that game progression or virtual currency awards are only granted after successful payment verification.

For details, see [In-App Purchases](#6.4).

## Summary

Nakama's storage systems provide a flexible foundation for game data management:

1. **Core Storage**: Schema-less object storage with granular access control.
2. **Wallet System**: Transactional storage for in-game economies.
3. **Leaderboards/Tournaments**: Specialized competitive data structures with in-memory caching.
4. **Atomic Operations**: Support for complex multi-system updates via `MultiUpdate`.

For more detailed information, refer to the specialized documents:

- [Storage System](#6.1)
- [Leaderboards](#6.2)
- [Tournaments](#6.3)
- [In-App Purchases](#6.4)

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- buf.yaml
- console/acl/acl.go
- server/api_group.go
- server/api_leaderboard.go
- server/api_notification.go
- server/api_storage.go
- server/api_tournament.go
- server/console_group.go
- server/console_storage.go
- server/console_storage_import.go
- server/core_group.go
- server/core_multi.go
- server/core_storage.go
- server/core_storage_test.go
- server/core_wallet.go
- server/leaderboard_rank_cache_test.go
- server/storage_index.go
- server/storage_index_test.go

</details>



The Storage System in Nakama is a key-value persistence layer for storing structured and unstructured data, with support for permissions, versioning, and indexing. It is used for player data, game state, inventories, and other custom objects. This page documents the internal architecture, code entrypoints, and operational details of the Storage System.

For related systems, see Leaderboards and Tournaments.

## System Architecture and Code Entry Points

The Storage System is implemented as a set of Go functions and types, primarily in `server/core_storage.go`, and is accessible via Nakama's API layer, console, and runtime environments.

### Diagram: Storage System Flow and Code Entities

```mermaid
flowchart TD
    "Client"["Client (Game, Web, etc)"] -->|"gRPC/REST"| "ApiServer"["ApiServer[server/api_storage.go]"]
    "Console"["Nakama Console"] -->|"Admin API"| "ConsoleServer"["ConsoleServer[server/console_storage.go]"]
    
    "ApiServer" -->|"StorageReadObjects"| "CoreStorage"["StorageReadObjects[server/core_storage.go:425]"]
    "ApiServer" -->|"StorageWriteObjects"| "CoreStorage"
    "ApiServer" -->|"StorageDeleteObjects"| "CoreStorage"
    "ApiServer" -->|"StorageListObjects"| "CoreStorage"

    "ConsoleServer" -->|"StorageReadObjects"| "CoreStorage"
    "ConsoleServer" -->|"StorageDeleteObjects"| "CoreStorage"

    "CoreStorage" -->|"SQL Query"| "Database[(PostgreSQL/CockroachDB)]"
    
    "CoreStorage" -->|"Write/Delete"| "StorageIndex[server/storage_index.go:39]"
    "StorageIndex" -->|"Search/List"| "BlugeIndex[(Bluge In-Memory Index)]"
```

**Sources:**  
[server/core_storage.go:119-172](), [server/core_storage.go:425-576](), [server/core_storage.go:578-608](), [server/core_storage.go:769-787](), [server/api_storage.go:30-155](), [server/console_storage.go:95-120](), [server/storage_index.go:39-82]()

### Storage Table Schema

The storage table is structured as follows:

| Column         | Type      | Description                        |
|----------------|-----------|------------------------------------|
| collection     | TEXT      | Logical namespace for objects      |
| key            | TEXT      | Unique key within collection       |
| user_id        | UUID      | Owner of the object                |
| value          | TEXT      | JSON or string data                |
| version        | TEXT      | Version hash for OCC               |
| read           | INT       | Read permission (0, 1, 2)          |
| write          | INT       | Write permission (0, 1)            |
| create_time    | TIMESTAMP | Creation time                      |
| update_time    | TIMESTAMP | Last update time                   |

**Sources:**  
[server/core_storage.go:365-417]()

## Storage Object Model

A storage object is uniquely identified by the tuple `(collection, key, user_id)`. The object structure is defined in the API and used throughout the codebase.

| Field            | Description                                 |
|------------------|---------------------------------------------|
| collection       | Namespace for grouping objects              |
| key              | Unique key within the collection            |
| user_id          | Owner of the object (UUID)                  |
| value            | Stored data (usually JSON-encoded string)   |
| version          | MD5 hash of value, used for OCC             |
| permission_read  | Read permission (0, 1, 2)                   |
| permission_write | Write permission (0, 1)                     |
| create_time      | Timestamp of creation                       |
| update_time      | Timestamp of last update                    |

The composite key `(collection, key, user_id)` is enforced at the database level.

**Sources:**  
[server/core_storage.go:425-576]()

## Permission Model

The Storage System enforces permissions for both read and write operations using integer fields. These are checked in the core storage functions.

### Diagram: Permission Levels and Code Checks

```mermaid
flowchart TD
    "ClientRequest"["Client Request"] --> "PermissionCheck"["Permission Check (core_storage.go)"]
    "RuntimeRequest"["Runtime Code"] --> "PermissionCheck"
    "PermissionCheck" -->|"read=0"| "AuthoritativeOnly"["Authoritative Only"]
    "PermissionCheck" -->|"read=1"| "OwnerOnly"["Owner Only"]
    "PermissionCheck" -->|"read=2"| "PublicRead"["Public Read"]
    "PermissionCheck" -->|"write=0"| "NoClientWrite"["No Client Write"]
    "PermissionCheck" -->|"write=1"| "OwnerWrite"["Owner Write"]
```

- **Read Permission (`permission_read`)**:
  - 0: Only accessible from server runtime (authoritative code) [server/core_storage.go:535-546]()
  - 1: Only the owner can read [server/core_storage.go:158-160]()
  - 2: Publicly readable [server/core_storage.go:163-164]()

- **Write Permission (`permission_write`)**:
  - 0: Only modifiable from server runtime [server/core_storage.go:694-703]()
  - 1: Only the owner can write [server/core_storage.go:67-72]()

Default is 1 for both if not specified.

**Sources:**  
[server/core_storage.go:56-72](), [server/core_storage.go:535-546](), [server/core_storage.go:694-703]()

## Storage Operations

The Storage System exposes four main operations, each implemented as a Go function and mapped to API endpoints.

### Read: `StorageReadObjects`

- Reads one or more storage objects by `(collection, key, user_id)`.
- Enforces permission checks for each object [server/core_storage.go:535-546]().
- Returns a list of objects with metadata.

**Sources:**  
[server/core_storage.go:425-576]()

### Write: `StorageWriteObjects`

- Creates or updates storage objects.
- Handles versioning (optimistic concurrency control).
- Checks write permissions.
- Updates the in-memory storage index after successful writes [server/core_storage.go:605-606]().

**Diagram: Write Operation Flow**

```mermaid
flowchart TD
    "WriteRequest"["Write Request"] --> "IsAuthoritative"{"Is Authoritative?"}
    "IsAuthoritative" -->|"Yes"| "VersionCheck"{"Has Version?"}
    "IsAuthoritative" -->|"No"| "WritePermCheck"{"Write Perm = 1?"}
    "WritePermCheck" -->|"No"| "RejectPerm"["Reject: Permission Denied"]
    "WritePermCheck" -->|"Yes"| "VersionCheck"
    "VersionCheck" -->|"No Version"| "InsertOrUpdate"["Insert/Update Object"]
    "VersionCheck" -->|"Version = *"| "CreateIfNotExists"["Create New Object"]
    "VersionCheck" -->|"Has Version"| "OCCCheck"{"Version Matches?"}
    "OCCCheck" -->|"Yes"| "UpdateObject"["Update Object"]
    "OCCCheck" -->|"No"| "RejectOCC"["Reject: Version Mismatch"]
    "InsertOrUpdate" --> "CompleteWrite"["Complete Write"]
    "CreateIfNotExists" --> "CompleteWrite"
    "UpdateObject" --> "CompleteWrite"
```

**Sources:**  
[server/core_storage.go:578-608](), [server/core_storage.go:610-681](), [server/core_storage.go:683-767]()

### Delete: `StorageDeleteObjects`

- Deletes storage objects by key.
- Authoritative deletes bypass permission checks.
- Client deletes require write permission and can be version-conditional.

**Sources:**  
[server/core_storage.go:769-787](), [server/core_storage.go:789-827]()

### List: `StorageListObjects`

- Lists objects in a collection, for a user, or public objects for a user.
- Supports pagination via base64 encoded cursors [server/core_storage.go:130-139]().
- Three main list modes:
  - `StorageListObjectsAll` [server/core_storage.go:177-228]()
  - `StorageListObjectsUser` [server/core_storage.go:230-268]()
  - `StorageListObjectsPublicReadUser` [server/core_storage.go:270-317]()

**Sources:**  
[server/core_storage.go:119-317]()

## Optimistic Concurrency Control (OCC)

OCC is implemented using a version hash (MD5 of the value). Clients can specify a version when writing; the write only succeeds if the current version matches.

### Diagram: OCC Write Flow

```mermaid
sequenceDiagram
    participant "Client"
    participant "StorageReadObjects"
    participant "Database"
    participant "StorageWriteObjects"

    "Client"->>"StorageReadObjects": Read Object (gets v1)
    "StorageReadObjects"->>"Database": SELECT ... FROM storage WHERE ...
    "Database"-->>"StorageReadObjects": Object (v1)
    "StorageReadObjects"-->>"Client": Object (v1)
    Note over "Client": Modify object value
    "Client"->>"StorageWriteObjects": Write Object (expecting v1)
    alt Version Matches
        "StorageWriteObjects"->>"Database": UPDATE ... WHERE version=v1
        "Database"-->>"StorageWriteObjects": Success
        "StorageWriteObjects"-->>"Client": Write OK (new v2)
    else Version Mismatch
        "Database"-->>"StorageWriteObjects": No rows affected
        "StorageWriteObjects"-->>"Client": Reject (Version Mismatch)
    end
```

The version is calculated as:

```go
hash := md5.Sum([]byte(op.Object.Value))
return hex.EncodeToString(hash[:])
```

**Sources:**  
[server/core_storage.go:75-78](), [server/core_storage.go:701-729]()

## Storage Index and Search

The Storage System maintains an in-memory index (Bluge-based) for fast search and filtering. The index is updated on successful writes and deletes.

### Diagram: Storage Index Update and Query

```mermaid
flowchart TD
    "StorageWriteObjects" -->|"storageIndexWrite"| "storageIndexWrite[server/core_storage.go:829]"
    "storageIndexWrite" -->|"Write"| "StorageIndex.Write[server/storage_index.go:83]"
    "StorageDeleteObjects" -->|"StorageIndex.Delete"| "StorageIndex.Delete[server/storage_index.go:197]"
    "StorageIndex" -->|"List/Search"| "StorageIndex.List[server/storage_index.go:237]"
```

- Indexes are defined per collection/key/fields [server/storage_index.go:44]().
- Supports full-text and field-based queries [server/storage_index.go:230-236]().
- Indexes are capped in size and evict oldest entries if over limit (10% threshold) [server/storage_index.go:167-191]().
- Custom filters can be registered via the runtime [server/storage_index.go:45]().

**Sources:**  
[server/core_storage.go:605-606](), [server/core_storage.go:784-786](), [server/core_storage.go:829-846](), [server/storage_index.go:39-250]()

## Wallet Integration

While distinct from the general storage system, the wallet system provides atomic updates for virtual currencies using the `UpdateWallets` core function. It maintains a `wallet` JSON column in the `users` table and optionally logs changes to a `wallet_ledger` [server/core_wallet.go:165-171]().

**Sources:**  
[server/core_wallet.go:86-112](), [server/core_wallet.go:114-250]()

## Multi-Operation Transactions

Nakama supports atomic multi-operation transactions (storage, wallet, account) via the `MultiUpdate` function. This ensures all-or-nothing updates across subsystems.

### Diagram: MultiUpdate Transaction

```mermaid
flowchart TD
    "MultiUpdate[server/core_multi.go]" --> "BeginTx[DB Transaction]"
    "BeginTx[DB Transaction]" --> "UpdateAccounts"
    "BeginTx[DB Transaction]" --> "StorageWriteObjects"
    "BeginTx[DB Transaction]" --> "StorageDeleteObjects"
    "BeginTx[DB Transaction]" --> "UpdateWallets"
    "BeginTx[DB Transaction]" -->|"Commit"| "UpdateStorageIndex"
```

**Sources:**  
[server/core_multi.go:27-78]()

## Performance Considerations

1. **Batch Operations**: Use bulk reads/writes (`StorageWriteObjects`, `StorageReadObjects`) to reduce database round-trips [server/core_storage.go:578]().
2. **Index Eviction**: Large indices will trigger eviction once they exceed `MaxEntries` by 10% [server/storage_index.go:167]().
3. **Optimistic Concurrency**: Version checks are performed at the database level using `WHERE version = $x` to prevent race conditions [server/core_storage.go:701]().
4. **Pagination**: Listing uses base64 encoded `gob` cursors to maintain state between requests [server/core_storage.go:130-139]().

**Sources:**  
[server/core_storage.go:119-172](), [server/core_storage.go:578-608](), [server/storage_index.go:167-191]()

---

# Page: Leaderboards

# Leaderboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/modules/tournament.lua
- server/api_leaderboard.go
- server/api_notification.go
- server/api_storage.go
- server/api_tournament.go
- server/core_leaderboard.go
- server/core_tournament.go
- server/leaderboard_cache.go
- server/leaderboard_rank_cache.go
- server/leaderboard_scheduler.go
- server/leaderboard_scheduler_test.go

</details>



This page documents the leaderboard system in Nakama, which provides competitive ranking functionality for players based on scores. Leaderboards are a core feature for tracking player achievements, supporting competitive gameplay, and enabling social features. For time-bounded competitions, see [6.3 Tournaments]().

## System Overview

Nakama's leaderboard system is designed for flexibility and performance. It supports:

- Configurable sorting (ascending/descending).
- Multiple score operators (best, set, increment, decrement).
- Optional periodic resets (via cron expressions).
- Custom metadata per leaderboard and per record.
- In-memory rank caching for fast lookups using skip lists.
- Pagination and efficient queries for large leaderboards.

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Client Space"
        Client["Client (Game/Web)"]
    end

    subgraph "Code Entity Space: API Layer"
        ApiServer["ApiServer (server/api_leaderboard.go)"]
    end

    subgraph "Code Entity Space: Core Logic"
        LeaderboardCore["core_leaderboard.go"]
        LeaderboardCache["LocalLeaderboardCache (server/leaderboard_cache.go)"]
        RankCache["LocalLeaderboardRankCache (server/leaderboard_rank_cache.go)"]
        Scheduler["LocalLeaderboardScheduler (server/leaderboard_scheduler.go)"]
    end

    subgraph "Persistence"
        DB[("PostgreSQL/CockroachDB")]
    end

    Client -- "WriteLeaderboardRecord" --> ApiServer
    ApiServer -- "LeaderboardRecordWrite" --> LeaderboardCore
    LeaderboardCore -- "Get()" --> LeaderboardCache
    LeaderboardCore -- "Insert/Get" --> RankCache
    LeaderboardCore -- "SQL: INSERT/UPDATE" --> DB
    Scheduler -- "Update/Reset" --> LeaderboardCache
    Scheduler -- "TrimExpired" --> RankCache
```

**Bridging Code Entities:**
- `ApiServer`: [server/api_leaderboard.go:32]()
- `LeaderboardRecordWrite`: [server/core_leaderboard.go:415]()
- `LeaderboardCache`: [server/leaderboard_cache.go:154]()
- `LeaderboardRankCache`: [server/leaderboard_rank_cache.go:34]()
- `LeaderboardScheduler`: [server/leaderboard_scheduler.go:36]()

Sources: [server/core_leaderboard.go:1-40](), [server/leaderboard_cache.go:154-166](), [server/leaderboard_rank_cache.go:34-42](), [server/leaderboard_scheduler.go:36-42]()

## Leaderboard Data Model

Each leaderboard is represented by a `Leaderboard` struct. This same structure is used for Tournaments, distinguished by the `Duration` field.

| Property | Type | Description |
| :--- | :--- | :--- |
| `Id` | `string` | Unique identifier. |
| `Authoritative` | `bool` | If true, only server-side code can submit scores. |
| `SortOrder` | `int` | `0` (Ascending) or `1` (Descending). |
| `Operator` | `int` | Logic for processing new scores (Best, Set, Incr, Decr). |
| `ResetSchedule` | `*cronexpr.Expression` | Parsed cron schedule for periodic resets. |
| `Metadata` | `string` | JSON blob for custom data. |
| `EnableRanks` | `bool` | Whether this leaderboard is tracked in the rank cache. |

```mermaid
classDiagram
    class Leaderboard {
        +string Id
        +bool Authoritative
        +int SortOrder
        +int Operator
        +cronexpr.Expression ResetSchedule
        +int Duration
        +bool EnableRanks
        +IsTournament() bool
    }
```

- `IsTournament()`: Returns true if `Duration > 0` ([server/leaderboard_cache.go:71-73]()).
- `SortOrder`: Constants `LeaderboardSortOrderAscending` (0) and `LeaderboardSortOrderDescending` (1) ([server/leaderboard_cache.go:38-41]()).

Sources: [server/leaderboard_cache.go:50-73]()

## Score Operators

When a player submits a new score, the `Operator` determines how the value is merged with existing data in `LeaderboardRecordWrite` ([server/core_leaderboard.go:450-489]()).

| Operator | Constant | Logic |
| :--- | :--- | :--- |
| **Best** | `LeaderboardOperatorBest` | Keeps the highest (desc) or lowest (asc) score. |
| **Set** | `LeaderboardOperatorSet` | Overwrites the previous score regardless of value. |
| **Increment** | `LeaderboardOperatorIncrement` | Adds the new value to the existing score. |
| **Decrement** | `LeaderboardOperatorDecrement` | Subtracts the new value from the existing score. |

Sources: [server/leaderboard_cache.go:43-48](), [server/core_leaderboard.go:450-489]()

## Rank Cache System

The `LeaderboardRankCache` provides O(log N) lookups for user ranks. It is an in-memory system that mirrors the database state for active leaderboards.

### Architecture and Data Flow

```mermaid
flowchart LR
    subgraph "LocalLeaderboardRankCache"
        CacheMap["map[LeaderboardWithExpiry]*RankCache"]
    end

    subgraph "RankCache"
        SkipList["skiplist.SkipList (Sorted Scores)"]
        Owners["map[uuid.UUID]cachedRecord (Owner Lookup)"]
    end

    CacheMap -- "Lookup by ID+Expiry" --> RankCache
    RankCache -- "Rank lookup" --> SkipList
    RankCache -- "Presence check" --> Owners
```

- **Initialization**: On startup, the cache loads records from the database using `leaderboardCacheInitWorker` ([server/leaderboard_rank_cache.go:155-167]()).
- **Blacklisting**: Specific leaderboards can be excluded from the rank cache via configuration to save memory ([server/leaderboard_rank_cache.go:136-138]()).
- **Operations**:
    - `Get(id, expiry, owner)`: Retrieves current rank ([server/leaderboard_rank_cache.go:207-237]()).
    - `Insert(...)`: Adds or updates a record in the skip list ([server/leaderboard_rank_cache.go:315-408]()).
- **Trimming**: A background goroutine calls `TrimExpired` every hour to remove data for leaderboards that have passed their expiry time ([server/leaderboard_scheduler.go:95-107]()).

Sources: [server/leaderboard_rank_cache.go:108-143](), [server/leaderboard_rank_cache.go:207-237](), [server/leaderboard_scheduler.go:95-107]()

## Reset Schedules and Lifecycle

The `LeaderboardScheduler` manages the temporal lifecycle of leaderboards and tournaments.

### Scheduling Logic

```mermaid
sequenceDiagram
    participant S as LocalLeaderboardScheduler
    participant C as LocalLeaderboardCache
    participant R as Runtime (Lua/Go/JS)

    Note over S: Update() loop
    S->>C: ListAll(1000)
    C-->>S: Leaderboards
    Note over S: Calculate next Reset/Expiry
    S->>S: Set endActiveTimer / expiryTimer
    
    Note over S: Timer Fires
    S->>S: invokeCallback()
    S->>R: fnLeaderboardReset / fnTournamentReset
```

- **Calculations**: Reset times are determined using the `ResetSchedule` cron expression. For tournaments, `calculateTournamentDeadlines` determines the active and expiry phases ([server/core_tournament.go:95]()).
- **Callbacks**: When a leaderboard resets, the scheduler can trigger custom logic in the runtime (e.g., `nk.register_leaderboard_reset`) ([server/leaderboard_scheduler.go:112-127](), [data/modules/tournament.lua:44-52]()).
- **Persistence**: Records are not deleted from the database immediately on reset; they are filtered out of active queries using `expiry_time` logic ([server/core_leaderboard.go:149-160]()).

Sources: [server/leaderboard_scheduler.go:178-252](), [server/core_leaderboard.go:149-160](), [data/modules/tournament.lua:44-52]()

## API Implementation

### Writing Records
The `WriteLeaderboardRecord` endpoint ([server/api_leaderboard.go:164]()) handles incoming score submissions.
1. **Hooks**: Executes `BeforeWriteLeaderboardRecord` runtime hooks.
2. **Validation**: Checks if the leaderboard exists and if `authoritative` constraints are met ([server/core_leaderboard.go:421-440]()).
3. **Write**: Calls `LeaderboardRecordWrite`, which performs a database UPSERT and updates the `LeaderboardRankCache` ([server/core_leaderboard.go:415-579]()).

### Listing Records
The `ListLeaderboardRecords` endpoint ([server/api_leaderboard.go:87]()) supports multiple query modes:
- **Global**: Top scores sorted by `score`, `subscore`, and `owner_id`.
- **Owner-centric**: Fetches records for a specific set of `owner_ids`.
- **Around Owner**: (Handled via `LeaderboardRecordsListAroundOwner`) finds the owner's rank and fetches the surrounding N records ([server/core_leaderboard.go:651-789]()).

### Pagination
Nakama uses cursor-based pagination for leaderboard listings. The `leaderboardRecordListCursor` struct is encoded into a base64 string and returned to the client ([server/core_leaderboard.go:48-58](), [server/core_leaderboard.go:367-379]()).

Sources: [server/api_leaderboard.go:87-218](), [server/core_leaderboard.go:415-579](), [server/core_leaderboard.go:651-789]()

## Performance Optimization

1. **Caching**: The `LocalLeaderboardCache` keeps all leaderboard definitions in memory, refreshed from the DB ([server/leaderboard_cache.go:199-254]()).
2. **Batching**: The scheduler and rank cache initialization process leaderboards in batches of 1,000 to minimize database pressure ([server/leaderboard_scheduler.go:202](), [server/leaderboard_rank_cache.go:174]()).
3. **Concurrency**: `RankCacheWorkers` configuration allows parallel loading of leaderboard data into the rank cache during startup ([server/leaderboard_rank_cache.go:155-167]()).
4. **Trimming**: Automatic cleanup of expired rank data prevents memory leaks in the `LocalLeaderboardRankCache` ([server/leaderboard_rank_cache.go:465-492]()).

Sources: [server/leaderboard_cache.go:199-254](), [server/leaderboard_rank_cache.go:155-174](), [server/leaderboard_scheduler.go:202]()

---

# Page: Tournaments

# Tournaments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/modules/iap_verifier.lua
- data/modules/iap_verifier_rpc.lua
- data/modules/tournament.lua
- server/core_leaderboard.go
- server/core_tournament.go
- server/leaderboard_cache.go
- server/leaderboard_scheduler.go
- server/leaderboard_scheduler_test.go

</details>



This document describes the Tournament system in Nakama, focusing on its architecture, lifecycle, API, and core implementation details. It covers how tournaments are created, managed, and interacted with, both from a high-level system perspective and in terms of the main code entities involved.

For information about general leaderboard functionality, see [Leaderboards](#6.2). For details on the underlying storage system, see [Storage System](#6.1).

---

## Purpose and Scope

The Tournament system in Nakama enables time-bounded, competitive events where players can submit scores, track rankings, and compete for rewards. Tournaments are built on top of the leaderboard infrastructure but add features such as scheduled resets, join requirements, attempt limits, and lifecycle management.

This document covers:

- Tournament creation, configuration, and scheduling.
- Tournament participation (joining, submitting scores, listing records).
- Tournament lifecycle and expiry.
- Core code entities and their relationships.
- API endpoints and their mapping to server logic.

---

## System Overview

Tournaments are a specialized form of leaderboard, distinguished by their time-bounded nature and additional configuration options. They are managed through a combination of in-memory caches, database tables, and a dedicated scheduler.

### Tournament System Architecture

```mermaid
flowchart TB
    subgraph "API Layer"
        "ApiServer.ListTournaments()"["ApiServer.ListTournaments()"]
        "ApiServer.JoinTournament()"["ApiServer.JoinTournament()"]
        "ApiServer.WriteTournamentRecord()"["ApiServer.WriteTournamentRecord()"]
        "ApiServer.ListTournamentRecords()"["ApiServer.ListTournamentRecords()"]
    end

    subgraph "Core Logic"
        "TournamentList()"["TournamentList()"]
        "TournamentJoin()"["TournamentJoin()"]
        "TournamentRecordWrite()"["TournamentRecordWrite()"]
        "TournamentRecordsList()"["TournamentRecordsList()"]
        "TournamentAddAttempt()"["TournamentAddAttempt()"]
    end

    subgraph "Scheduling & Cache"
        "LeaderboardCache"["LeaderboardCache"]
        "LeaderboardScheduler"["LeaderboardScheduler"]
        "LeaderboardRankCache"["LeaderboardRankCache"]
    end

    subgraph "Storage"
        "DB"["PostgreSQL"]
    end

    "ApiServer.ListTournaments()" --> "TournamentList()"
    "ApiServer.JoinTournament()" --> "TournamentJoin()"
    "ApiServer.WriteTournamentRecord()" --> "TournamentRecordWrite()"
    "ApiServer.ListTournamentRecords()" --> "TournamentRecordsList()"

    "TournamentList()" --> "LeaderboardCache"
    "TournamentJoin()" --> "DB"
    "TournamentJoin()" --> "LeaderboardRankCache"
    "TournamentRecordWrite()" --> "DB"
    "LeaderboardScheduler" --> "LeaderboardCache"
    "LeaderboardScheduler" --> "LeaderboardRankCache"
```
**Sources:**  
- [server/core_tournament.go:46-60]()  
- [server/leaderboard_cache.go:154-166]()  
- [server/leaderboard_scheduler.go:44-69]()  

---

## Tournament Data Model

Tournaments are represented as entries in the `leaderboard` table, with additional fields to support tournament-specific features. The in-memory `LeaderboardCache` maintains tournament state for efficient access.

### Tournament Fields

The `Leaderboard` struct [server/leaderboard_cache.go:50-69]() is used for both leaderboards and tournaments. A leaderboard is considered a tournament if `Duration != 0` [server/leaderboard_cache.go:71-73]().

| Field             | Description                                      |
|-------------------|--------------------------------------------------|
| `Id`              | Unique identifier for the tournament             |
| `Authoritative`   | If true, only server-authoritative writes allowed|
| `SortOrder`      | Score sorting order (0: Asc, 1: Desc)            |
| `Operator`        | Score operator (best, set, increment, decrement) |
| `ResetSchedule`  | Cron expression for periodic resets              |
| `Category`        | Integer category for filtering                   |
| `Description`     | Human-readable description                       |
| `Duration`        | Duration of each tournament period (seconds)     |
| `EndTime`        | Optional end time (Unix timestamp)               |
| `JoinRequired`   | If true, players must join before submitting     |
| `MaxSize`        | Maximum number of participants                   |
| `MaxNumScore`   | Maximum number of score submissions per player   |
| `Title`           | Human-readable title                             |
| `StartTime`      | Tournament start time (Unix timestamp)           |
| `EnableRanks`    | If false, disables rank calculation              |

**Sources:**  
- [server/leaderboard_cache.go:50-69]()  
- [server/leaderboard_cache.go:71-73]()  
- [server/leaderboard_cache.go:211-213]()  

---

## Tournament Lifecycle

Tournaments have a well-defined lifecycle managed by the `LeaderboardScheduler` [server/leaderboard_scheduler.go:44-69](). The scheduler tracks end-active times and expiry times to trigger runtime callbacks.

### Lifecycle Phases

1. **Creation**: `TournamentCreate` [server/core_tournament.go:46-60]() persists the tournament and updates the scheduler.
2. **Active Period**: The tournament is open for participation. The scheduler calculates deadlines using `calculateTournamentDeadlines` [server/core_tournament.go:713-774]().
3. **Reset**: When a period ends based on `ResetSchedule`, the `fnTournamentReset` callback is invoked [server/leaderboard_scheduler.go:118]().
4. **End**: When a tournament reaches its permanent `EndTime`, `fnTournamentEnd` is triggered [server/leaderboard_scheduler.go:119]().

#### Tournament Lifecycle Logic

```mermaid
flowchart TD
    "Start"["Tournament Created"] --> "CheckSchedule"{"Has Reset Schedule?"}
    "CheckSchedule" -- "Yes" --> "PeriodicReset"["LeaderboardScheduler triggers Reset Callback"]
    "CheckSchedule" -- "No" --> "SingleRun"["Active until EndTime"]
    "PeriodicReset" --> "EndCheck"{"Is EndTime reached?"}
    "SingleRun" --> "EndCheck"
    "EndCheck" -- "Yes" --> "TriggerEnd"["LeaderboardScheduler triggers End Callback"]
    "TriggerEnd" --> "Cleanup"["RankCache.TrimExpired()"]
```
**Sources:**  
- [server/leaderboard_scheduler.go:112-127]()  
- [server/leaderboard_scheduler.go:178-252]()  
- [server/core_tournament.go:713-774]()  

---

## Tournament API and Core Functions

The system maps API requests to core logic functions that interact with the database and caches.

| API Operation | Core Function | Description |
| :--- | :--- | :--- |
| Create | `TournamentCreate` | Creates a tournament and updates scheduler [server/core_tournament.go:46](). |
| Delete | `TournamentDelete` | Deletes tournament from cache and DB [server/core_tournament.go:62](). |
| Join | `TournamentJoin` | Validates entry and increments size [server/core_tournament.go:111](). |
| Add Attempt | `TournamentAddAttempt` | Manually increments allowed score submissions [server/core_tournament.go:77](). |
| Get | `TournamentsGet` | Retrieves multiple tournaments by ID [server/core_tournament.go:189](). |
| List | `TournamentList` | Filters tournaments by category and time [server/core_tournament.go:243](). |

---

### API to Code Entity Mapping

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        "T_Join"["TournamentJoin()"]
        "T_Create"["TournamentCreate()"]
        "T_List"["TournamentList()"]
        "T_Add"["TournamentAddAttempt()"]
        "L_Cache"["LocalLeaderboardCache"]
        "L_Sched"["LocalLeaderboardScheduler"]
    end

    "Client Request: Join" --> "T_Join"
    "Client Request: List" --> "T_List"
    "Runtime: Create" --> "T_Create"
    "T_Create" --> "L_Cache"
    "T_Create" --> "L_Sched"
    "T_Join" --> "L_Cache"
```
**Sources:**  
- [server/core_tournament.go:46-60]()  
- [server/core_tournament.go:111-187]()  
- [server/core_tournament.go:243-346]()  

---

## Tournament Participation

### Joining a Tournament
If `JoinRequired` is enabled, the server performs a transactional check:
1. Validates the tournament exists and is currently active [server/core_tournament.go:128-132]().
2. Inserts a record into `leaderboard_record` with `num_score` set to 0 [server/core_tournament.go:136-141]().
3. If `MaxSize` is set, it increments the `size` field in the `leaderboard` table, ensuring it does not exceed the limit [server/core_tournament.go:154-166]().

### Submitting Scores
Score submission is handled by `TournamentRecordWrite` (inherited logic from leaderboards with tournament-specific constraints):
- It checks if the current time is within the tournament's active duration [server/core_tournament.go:457-461]().
- It verifies if the user has joined (if required) and has remaining attempts (`max_num_score`) [server/core_tournament.go:474-482]().

### Attempt Management
The `TournamentAddAttempt` function allows increasing the `max_num_score` for a specific user, effectively granting them more tries in a limited-attempt tournament [server/core_tournament.go:77-109]().

---

## Scheduling and Resets

The `LocalLeaderboardScheduler` [server/leaderboard_scheduler.go:44-69]() is responsible for the temporal aspects of tournaments.

- **Callback Workers**: It starts a configurable number of workers to process tournament resets and ends [server/leaderboard_scheduler.go:122-124]().
- **Timer Management**: It maintains `endActiveTimer` and `expiryTimer` [server/leaderboard_scheduler.go:56-57](). When a timer fires, it identifies all leaderboards/tournaments that reset at that exact timestamp and queues them for processing [server/leaderboard_scheduler.go:264-325]().
- **Runtime Hooks**: It executes Lua/Go/JS functions registered via `nk.register_tournament_reset` or `nk.register_tournament_end` [server/leaderboard_scheduler.go:117-119]().

**Sources:**  
- [server/leaderboard_scheduler.go:112-127]()  
- [server/leaderboard_scheduler.go:264-325]()  
- [data/modules/tournament.lua:24-42]()  

---

## Error Handling

| Error Constant | Meaning |
| :--- | :--- |
| `ErrTournamentNotFound` | The requested ID is not a tournament or does not exist [server/core_tournament.go:85](). |
| `ErrTournamentOutsideDuration` | Submitting or joining outside of the calculated start/end active times [server/core_tournament.go:98](). |
| `ErrTournamentMaxSizeReached` | The tournament has reached its participant limit [server/core_tournament.go:164](). |
| `ErrTournamentWriteMaxNumScoreReached` | User has exhausted their allowed submission attempts [server/core_tournament.go:481](). |

---

## Summary

The Tournament system in Nakama provides a robust framework for time-bounded competitions. It leverages the leaderboard infrastructure, adds scheduling and participation controls, and exposes a comprehensive API for client and server interaction. The core logic is implemented in `core_tournament.go`, with the temporal lifecycle driven by the `LeaderboardScheduler`.

**Sources:**  
- [server/core_tournament.go]()  
- [server/leaderboard_cache.go]()  
- [server/leaderboard_scheduler.go]()  
- [server/core_leaderboard.go]()

---

# Page: In-App Purchases

# In-App Purchases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/modules/iap_verifier.lua
- data/modules/iap_verifier_rpc.lua
- iap/iap.go
- server/api_purchase.go
- server/api_subscription.go
- server/core_purchase.go
- server/core_subscription.go

</details>



This page documents Nakama's In-App Purchase (IAP) validation system, which provides receipt verification, storage, and management for purchases and subscriptions across multiple app stores.

## System Overview

Nakama's IAP system enables server-side validation of purchase receipts from supported app stores, persistent storage of validated transactions, and refund detection. The system is designed to be extensible via the Runtime environment for custom logic, such as granting in-game currency upon successful validation.

### System Architecture

```mermaid
flowchart TD
    subgraph "Client Layer"
        [ClientApp] -->| "api.ValidatePurchaseAppleRequest" | [ApiServer]
    end

    subgraph "Core Server Layer"
        [ApiServer] -->| "ValidatePurchasesApple" | [core_purchase.go]
        [ApiServer] -->| "ValidateSubscriptionApple" | [core_subscription.go]
        [core_purchase.go] -->| "upsertPurchases" | [Database]
        [core_subscription.go] -->| "upsertSubscription" | [Database]
    end

    subgraph "External Services"
        [core_purchase.go] -->| "httpc" | [Apple/Google/Huawei APIs]
        [iap.go] -->| "ValidateLegacyReceiptApple" | [Apple_VerifyReceipt]
    end

    subgraph "Database Layer"
        [Database] --> [purchase_table]
        [Database] --> [subscription_table]
    end
```

**Sources:**
- [server/core_purchase.go:15-47]()
- [server/api_purchase.go:27-80]()
- [server/core_subscription.go:15-59]()

## Supported Store Providers

Nakama supports validation for the following store providers:

| Store Provider           | Platform(s)                  | Code Identifier |
|-------------------------|------------------------------|-----------------|
| Apple App Store         | iOS, macOS, tvOS             | `APPLE_APP_STORE` |
| Google Play Store       | Android                      | `GOOGLE_PLAY_STORE` |
| Huawei App Gallery      | Huawei devices               | `HUAWEI_APP_GALLERY` |

**Sources:**
- [server/core_purchase.go:80-80]()
- [server/core_subscription.go:207-207]()

## Purchase and Subscription Validation

Nakama distinguishes between one-time purchases (consumables/non-consumables) and auto-renewable subscriptions.

### Apple Validation Flow
Apple receipts can be validated using the modern JWS format or the legacy `verifyReceipt` API. Nakama automatically detects the format:
1. **JWS Detection**: If the receipt string contains three segments separated by dots, it is treated as a JWS [server/core_purchase.go:48-52]().
2. **Signature Verification**: JWS signatures are verified using `iap.ValidateAppleJwsSignature` [server/core_purchase.go:54-56]().
3. **Legacy Fallback**: Otherwise, it calls `validateLegacyPurchaseReceiptApple` which communicates with Apple's `verifyReceipt` endpoint [server/core_purchase.go:50-51]().

### Google Validation Flow
Google validation requires a Service Account JSON key (client email and private key). The process involves:
1. Obtaining an OAuth2 access token [data/modules/iap_verifier.lua:82-116]().
2. Calling the Google Play Developer API for products or subscriptions [data/modules/iap_verifier.lua:149-154]().

### Entity Mapping: Natural Language to Code

```mermaid
classDiagram
    class "api.ValidatedPurchase" {
        UserId: string
        ProductId: string
        TransactionId: string
        Store: StoreProvider
        PurchaseTime: timestamp
        SeenBefore: bool
    }

    class "api.ValidatedSubscription" {
        UserId: string
        ProductId: string
        OriginalTransactionId: string
        ExpiryTime: timestamp
        Active: bool
    }

    class "storagePurchase" {
        userID: uuid.UUID
        store: api.StoreProvider
        productId: string
        transactionId: string
        purchaseTime: time.Time
    }

    class "storageSubscription" {
        userID: uuid.UUID
        store: api.StoreProvider
        productId: string
        originalTransactionId: string
        expireTime: time.Time
    }

    "api.ValidatedPurchase" <.. "storagePurchase" : maps to
    "api.ValidatedSubscription" <.. "storageSubscription" : maps to
```

**Sources:**
- [server/core_purchase.go:78-86]()
- [server/core_purchase.go:99-111]()
- [server/core_subscription.go:203-217]()

## Data Persistence

When `persist` is enabled in the validation request, Nakama stores the results in the database.

### Purchase Storage
The `upsertPurchases` function handles database insertion. It marks purchases as `seenBefore` if the `transaction_id` already exists for that store provider [server/core_purchase.go:110-110]().

### Subscription Storage
Subscriptions are tracked via `original_transaction_id`. The system calculates the `Active` status by checking if the `expire_time` is in the future and no `refund_time` is set [server/core_subscription.go:190-196]().

### Retrieval and Pagination
Both purchases and subscriptions support cursor-based pagination for history retrieval.
- `ListPurchases`: Uses `purchasesListCursor` [server/core_purchase.go:475-475]().
- `ListSubscriptions`: Uses `subscriptionsListCursor` [server/core_subscription.go:50-57]().

**Sources:**
- [server/core_purchase.go:88-94]()
- [server/core_subscription.go:59-148]()

## Runtime Integration

Developers can hook into the IAP flow using Before/After hooks or via the provided Lua/JS modules.

### API Hooks
The `ApiServer` executes hooks around validation calls:
- **Before Hook**: Can validate the request or block specific products [server/api_purchase.go:32-52]().
- **After Hook**: Ideal for granting rewards after Nakama has successfully verified the receipt with the store provider [server/api_purchase.go:69-76]().

### Lua IAP Module
Nakama provides a built-in Lua module `iap_verifier.lua` for manual validation within RPCs or other runtime logic.

| Function | Description |
| --- | --- |
| `verify_payment_apple` | Validates with Apple (Production, then Sandbox if 21007) |
| `verify_payment_google` | Validates with Google Play Developer API |

**Sources:**
- [data/modules/iap_verifier.lua:44-80]()
- [data/modules/iap_verifier.lua:142-169]()
- [server/api_purchase.go:81-137]()

## Configuration

Configuration is managed via the Nakama config file or environment variables.

### Apple IAP
Requires the Shared Secret for auto-renewable subscriptions.
```yaml
iap:
  apple:
    shared_password: "your_apple_shared_secret"
```

### Google IAP
Requires Service Account credentials.
```yaml
iap:
  google:
    client_email: "account@project.iam.gserviceaccount.com"
    private_key: "-----BEGIN PRIVATE KEY-----\n..."
```

**Sources:**
- [server/api_purchase.go:63-63]()
- [server/api_purchase.go:108-110]()
- [data/modules/iap_verifier_rpc.lua:51-51]()

---

# Page: Multiplayer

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

# Page: Matches

# Matches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/modules/clientrpc.lua
- data/modules/match.lua
- server/api_channel.go
- server/api_match.go
- server/match_handler.go
- server/match_presence.go
- server/match_registry.go
- server/pipeline_match.go
- server/runtime_go_match_core.go
- server/runtime_javascript_match_core.go
- server/runtime_lua_match_core.go

</details>



This document details Nakama's match system, which enables real-time multiplayer game sessions. Matches provide the foundation for players to interact in shared game environments with state management and synchronized communication. For information about pairing players together for matches, see Matchmaker.

## Overview

Nakama's match system enables real-time multiplayer sessions by managing the lifecycle, state, and communication of matches. There are two primary match types:

- **Authoritative Matches**: Server-executed logic, with the server as the source of truth for game state.
- **Relayed Matches**: The server only relays messages between clients; game state is managed client-side.

Both types use the same infrastructure for presence tracking, message routing, and match discovery, but differ in where the game logic and state reside.

Sources: [server/match_registry.go:87-126](), [server/pipeline_match.go:31-32]()

## Match Types

### Authoritative Matches

Authoritative matches execute custom server-side logic, written in Lua, JavaScript/TypeScript, or Go. The server maintains the canonical game state and enforces all rules. Key characteristics:

- Server runs the match loop at a configurable tick rate (1-60 Hz) [server/runtime_go_match_core.go:106-108]().
- All client actions are validated and processed by the server via `MatchJoinAttempt` and `MatchLoop`.
- Game state is updated and synchronized by the server.
- Server APIs (storage, leaderboards, etc.) are accessible via the `NakamaModule` provided to the match logic [server/runtime_javascript_match_core.go:80-84]().
- Identified by a match ID in the format: `UUID.node` (e.g., `"550e8400-e29b-41d4-a716-446655440000.node-1"`) [server/match_handler.go:150-150]().

### Relayed Matches

Relayed matches do not execute custom logic on the server. The server only relays messages between clients. Key characteristics:

- Minimal server resource usage.
- Game state and validation are handled by clients.
- Suitable for non-competitive or trusted environments.
- Identified by a match ID with an empty node suffix: `UUID.` (e.g., `"550e8400-e29b-41d4-a716-446655440000."`) [server/pipeline_match.go:80-80]().

Sources: [server/match_registry.go:87-126](), [server/pipeline_match.go:38-94]()

## Match System Architecture

**Diagram: High-Level Match System and Code Entities**

```mermaid
graph TD
    subgraph "Client Layer"
        Client1["rtapi.Envelope"]
        Client2["rtapi.Envelope"]
    end

    subgraph "Server Layer"
        Pipeline["Pipeline (server/pipeline_match.go)"]
        MatchRegistry["MatchRegistry (server/match_registry.go)"]
        MatchHandler["MatchHandler (server/match_handler.go)"]
        RuntimeLua["RuntimeLuaMatchCore (server/runtime_lua_match_core.go)"]
        RuntimeJS["RuntimeJavaScriptMatchCore (server/runtime_javascript_match_core.go)"]
        RuntimeGo["RuntimeGoMatchCore (server/runtime_go_match_core.go)"]
        Tracker["Tracker (server/tracker.go)"]
        Router["MessageRouter (server/router.go)"]
    end

    Client1 --> Pipeline
    Pipeline --> MatchRegistry
    Pipeline --> Router

    MatchRegistry --> MatchHandler
    MatchHandler --> RuntimeLua
    MatchHandler --> RuntimeJS
    MatchHandler --> RuntimeGo

    Router --> Client1
    Tracker -- "MatchPresence" --- MatchHandler
```

**Key Components:**

- `Pipeline`: Processes incoming WebSocket envelopes for `MatchCreate`, `MatchJoin`, and `MatchSendData` [server/pipeline_match.go:38-125]().
- `MatchRegistry`: The central authority for creating, finding, and routing data to matches [server/match_registry.go:87-126]().
- `MatchHandler`: A Go routine-backed actor that manages a single authoritative match's lifecycle and ticker [server/match_handler.go:79-116]().
- `Runtime*MatchCore`: Implementation wrappers that translate between Nakama's internal types and the specific language runtimes (Lua, JS, Go).
- `Tracker`: Manages the `PresenceStream` for each match to know which users are connected [server/match_handler.go:93-93]().

Sources: [server/match_registry.go:128-149](), [server/match_handler.go:79-116](), [server/pipeline_match.go:1-32]()

## Match Data Flow

**Diagram: Match Data Flow and Code Entities**

```mermaid
sequenceDiagram
    participant C as Client
    participant P as Pipeline (server/pipeline_match.go)
    participant MR as MatchRegistry (server/match_registry.go)
    participant MH as MatchHandler (server/match_handler.go)
    participant RC as RuntimeMatchCore (Lua/JS/Go)

    C->>P: MatchJoin (rtapi.MatchJoin)
    P->>MR: JoinAttempt(ctx, id, node, ...)
    MR->>MH: joinAttemptCh <- func
    MH->>RC: MatchJoinAttempt(tick, state, ...)
    RC-->>MH: allow, reason
    MH-->>MR: result
    MR-->>P: success
    P-->>C: rtapi.Match

    C->>P: MatchDataSend (rtapi.MatchDataSend)
    P->>MR: SendData(id, node, opCode, data, ...)
    MR->>MH: inputCh <- MatchDataMessage
    Note over MH: Buffered until next tick
    MH->>RC: MatchLoop(tick, state, inputCh)
    RC->>MH: broadcastMessage(...)
    MH->>C: MessageRouter.SendToPresenceIDs(...)
```

**Flow Summary:**

- Client requests are processed by the `Pipeline`.
- The `MatchRegistry` routes requests to the specific `MatchHandler` instance, which may reside on a different cluster node [server/match_registry.go:110-110]().
- The `MatchHandler` runs a dedicated loop. Incoming data messages are buffered in `inputCh` [server/match_handler.go:161-161]() and drained into the `MatchLoop` on every tick [server/runtime_go_match_core.go:176-186]().
- Match logic uses a `Dispatcher` (or the `MatchCore` interface) to broadcast state changes back to participants.

Sources: [server/match_handler.go:179-202](), [server/match_registry.go:110-121](), [server/pipeline_match.go:96-180]()

## Match Lifecycle

### Match Creation

Matches can be created by clients (Relayed or Authoritative) or by server-side code via `nk.match_create` (Lua/JS) or `MatchRegistry.CreateMatch` (Go).

Initialization steps:
1. `MatchRegistry.CreateMatch()` or `NewMatch()` is called [server/match_registry.go:89-91]().
2. The language-specific core (e.g., `RuntimeLuaMatchCore`) loads the module and validates required functions [server/runtime_lua_match_core.go:111-167]().
3. `MatchInit` is invoked, returning initial state and tick rate [server/match_handler.go:130-135]().
4. The `MatchHandler` starts a `time.Ticker` based on the returned rate [server/match_handler.go:176-176]().

Sources: [server/match_registry.go:88-91](), [server/match_handler.go:118-177](), [server/runtime_lua_match_core.go:69-124]()

### Join Process

The join process is a two-step handshake for authoritative matches:
1. **Join Attempt**: `MatchJoinAttempt` is called. Logic can inspect `metadata` (e.g., passwords, versions) and allow or deny the user [server/runtime_go_match_core.go:129-154]().
2. **Join**: If allowed, and the client successfully connects to the match stream, `MatchJoin` is called with the list of new presences [server/runtime_go_match_core.go:156-164]().

A `MatchJoinMarkerList` is used to track users who were accepted but haven't yet completed the handshake, with a configurable deadline [server/match_presence.go:67-80]().

Sources: [server/match_presence.go:62-108](), [server/match_handler.go:349-407](), [server/runtime_javascript_match_core.go:253-373]()

### Match Loop Execution

The match loop is the heartbeat of the game session.
1. The `MatchHandler` ticker fires [server/match_handler.go:186-190]().
2. The `MatchLoop` function is called with the current `tick`, `state`, and a slice of all `MatchData` messages received since the last tick [server/runtime_go_match_core.go:176-187]().
3. The match logic processes inputs and returns an updated `state`. If `nil` is returned, the match ends [server/runtime_lua_match_core.go:445-447]().
4. The handler increments the internal `tick` counter [server/match_handler.go:332-332]().

Sources: [server/match_handler.go:282-334](), [server/runtime_go_match_core.go:176-187]()

### Match Termination

Matches terminate when:
- The `match_loop` or other handler functions return `nil` for the state [server/runtime_lua_match_core.go:445-447]().
- The match is empty for longer than `maxEmptyTicks` [server/match_handler.go:319-325]().
- The server is shutting down [server/match_registry.go:105-105]().

Upon termination, `MatchTerminate` is called to allow for final state persistence (e.g., saving results to storage) [server/runtime_go_match_core.go:189-192]().

Sources: [server/match_handler.go:218-232](), [server/match_registry.go:318-340](), [server/runtime_go_match_core.go:189-192]()

## MatchHandler and RuntimeMatchCore

The `MatchHandler` is the Go-level manager, while `RuntimeMatchCore` is the interface for language-specific implementations.

| Field/Method | Description |
| :--- | :--- |
| `PresenceList` | Thread-safe list of current match participants [server/match_presence.go:111-136](). |
| `inputCh` | Channel for incoming data messages from clients [server/match_handler.go:101-101](). |
| `callCh` | Internal channel for serializing calls to the match core [server/match_handler.go:103-103](). |
| `deferredCh` | Queue for messages to be broadcast at the end of the tick [server/match_handler.go:109-109](). |

Sources: [server/match_handler.go:79-116](), [server/match_presence.go:111-136]()

## Match Implementation Languages

| Language | Interface Implementation | Required Handlers |
| :--- | :--- | :--- |
| **Go** | `RuntimeGoMatchCore` | `MatchInit`, `MatchJoinAttempt`, `MatchJoin`, `MatchLeave`, `MatchLoop`, `MatchTerminate`, `MatchSignal` |
| **Lua** | `RuntimeLuaMatchCore` | `match_init`, `match_join_attempt`, `match_join`, `match_leave`, `match_loop`, `match_terminate`, `match_signal` |
| **JS** | `RuntimeJavaScriptMatchCore` | `matchInit`, `matchJoinAttempt`, `matchJoin`, `matchLeave`, `matchLoop`, `matchTerminate`, `matchSignal` |

Sources: [server/runtime_go_match_core.go:33-59](), [server/runtime_lua_match_core.go:37-67](), [server/runtime_javascript_match_core.go:38-70]()

## MatchRegistry

The `LocalMatchRegistry` implements the `MatchRegistry` interface. It uses an in-memory `MapOf` to track local matches and a `bluge.Writer` to index match labels for searching [server/match_registry.go:128-149]().

**Match Discovery:**
Clients can find matches using `ListMatches`. This supports:
- **Filtering by Label**: Exact string match or complex queries via Bluge [server/match_registry.go:103-103]().
- **Size Filtering**: `min_size` and `max_size` based on current presence counts [server/api_match.go:67-75]().
- **Authoritative Toggle**: Filter for server-side vs relayed matches [server/api_match.go:60-65]().

Sources: [server/match_registry.go:151-180](), [server/api_match.go:27-96]()

## Best Practices

- **Label Management**: Keep match labels under 2048 bytes [server/match_registry.go:57-57](). Use labels to store metadata like "map_name", "game_mode", or "rank_requirement" for the matchmaker.
- **Tick Rate Tuning**: Most games run between 10-30Hz. 60Hz is the maximum supported rate [server/runtime_go_match_core.go:106-108]().
- **Deferred Broadcasting**: Use `broadcast_message_deferred` (in JS/Lua) to queue messages that should only be sent if the tick completes successfully.
- **Empty Match Cleanup**: Configure `max_empty_sec` in the server config to automatically reap abandoned matches [server/match_handler.go:160-160]().

Sources: [server/match_handler.go:160-160](), [server/match_registry.go:57-57](), [server/runtime_go_match_core.go:106-108]()

---

# Page: Matchmaker

# Matchmaker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_leaderboard_test.go
- server/api_rpc.go
- server/api_session.go
- server/api_test.go
- server/console_config.go
- server/core_session.go
- server/match_common.go
- server/match_common_test.go
- server/match_registry_test.go
- server/matchmaker.go
- server/matchmaker_process.go
- server/matchmaker_test.go
- server/metrics.go
- server/metrics_grpc_handler.go
- server/metrics_test.go
- server/runtime_test.go
- server/status_handler.go

</details>



## Overview

The Nakama Matchmaker is responsible for pairing players or parties into multiplayer matches based on configurable, query-driven criteria. It manages a pool of matchmaking tickets, each representing a player or group seeking a match, and periodically processes these tickets to form compatible groups.

The Matchmaker is separate from the Matches system, which manages the actual gameplay sessions after a match is formed.

Sources: [server/matchmaker.go:175-192]()

## Architecture

### Matchmaker System Design

**System-to-Code Entity Mapping Diagram**

```mermaid
graph TD
    "Client"["Client (Game Client)"] -->|"Add() call"| "LocalMatchmaker.Add"
    "LocalMatchmaker.Add" -->|"Indexes ticket"| "BlugeIndex (Bluge Writer)"
    "LocalMatchmaker" -->|"Tracks"| "sessionTickets (map)"
    "LocalMatchmaker" -->|"Tracks"| "partyTickets (map)"
    "LocalMatchmaker" -->|"Tracks"| "indexes (map)"
    "LocalMatchmaker" -->|"Tracks"| "activeIndexes (map)"
    "LocalMatchmaker" -->|"Tracks"| "revCache (MapOf)"
    "LocalMatchmaker" -->|"Notifies"| "MessageRouter.SendToPresenceIDs"
    "LocalMatchmaker" -->|"Executes"| "Runtime.MatchmakerMatched"
    "LocalMatchmaker" -->|"Processes"| "LocalMatchmaker.Process"
    "LocalMatchmaker" -->|"Updates"| "api.MatchmakerStats"
```

Sources: [server/matchmaker.go:240-273](), [server/matchmaker.go:275-326]()

### Data Flow

**Matchmaking Ticket Lifecycle and Processing**

```mermaid
sequenceDiagram
    participant "Client"
    participant "LocalMatchmaker"
    participant "BlugeIndex"
    participant "MessageRouter"
    participant "Runtime"

    "Client"->>"LocalMatchmaker.Add": "Add(properties, query, minCount, maxCount, ...)"
    "LocalMatchmaker"->>"BlugeIndex": "Index ticket"
    "LocalMatchmaker"-->>"Client": "Return ticket ID"

    loop "Every Interval (configurable)"
        "LocalMatchmaker"->>"LocalMatchmaker.Process": "Process()"
        "LocalMatchmaker"->>"BlugeIndex": "Query for matches"
        "LocalMatchmaker"->>"LocalMatchmaker": "Form match groups"
        alt "Matches found"
            "LocalMatchmaker"->>"Runtime.MatchmakerMatched": "Invoke hook"
            opt "Hook returns match ID"
                "Runtime"-->>"LocalMatchmaker": "Return match ID"
            end
            "LocalMatchmaker"->>"MessageRouter.SendToPresenceIDs": "Send MatchmakerMatched"
            "MessageRouter"-->>"Client": "MatchmakerMatched notification"
        end
    end
```

Sources: [server/matchmaker.go:349-548]()

## Core Components

### Matchmaker Interface and Implementation

The `Matchmaker` interface defines the contract for matchmaking operations. The main implementation is `LocalMatchmaker`.

```mermaid
classDiagram
    class "Matchmaker" {
        <<interface>>
        +Pause()
        +Resume()
        +Stop()
        +OnMatchedEntries(fn)
        +OnStatsUpdate(fn)
        +Add(ctx, presences, sessionID, partyId, query, minCount, maxCount, countMultiple, stringProperties, numericProperties)
        +Insert(extracts)
        +Extract()
        +RemoveSession(sessionID, ticket)
        +RemoveSessionAll(sessionID)
        +RemoveParty(partyID, ticket)
        +RemovePartyAll(partyID)
        +RemoveAll(node)
        +Remove(tickets)
        +GetStats()
        +SetStats(stats)
    }
    class "LocalMatchmaker" {
        +Process()
        +Add()
        +RemoveSession()
        +RemoveParty()
        +... (other methods)
    }
    "Matchmaker" <|-- "LocalMatchmaker"
```

Sources: [server/matchmaker.go:175-192](), [server/matchmaker.go:240-273]()

### Key Data Structures

The matchmaker uses several core data structures:

| Structure              | Description                                                                                  |
|------------------------|----------------------------------------------------------------------------------------------|
| `MatchmakerPresence`   | Represents a player in the matchmaking pool (user ID, session ID, username, node, etc.)      |
| `MatchmakerEntry`      | Represents a matchmaking ticket, including presence, properties, party ID, and create time   |
| `MatchmakerIndex`      | Indexes tickets for searching and matching; contains query, properties, and ticket metadata  |
| `MatchmakerExtract`    | Used for extracting and persisting matchmaking data across nodes                             |

Sources: [server/matchmaker.go:34-131]()

### LocalMatchmaker Implementation

`LocalMatchmaker` is the main in-memory implementation of the `Matchmaker` interface. It maintains:

- A Bluge search index for efficient ticket querying and matching via `indexWriter`.
- Maps for tracking tickets by session ID (`sessionTickets`) and party ID (`partyTickets`).
- `indexes` and `activeIndexes` for tracking all tickets and those currently eligible for processing.
- A reverse cache (`revCache`) used to optimize mutual match validation.
- Matchmaking statistics via `statsBuffer` and real-time metrics reporting.

Sources: [server/matchmaker.go:240-273](), [server/matchmaker.go:275-326]()

## Matchmaking Process

### Creating Tickets

To join matchmaking, a player or party calls `LocalMatchmaker.Add` with:

- Presence information (`MatchmakerPresence`)
- Session ID
- Party ID (optional)
- Query string (Bluge query syntax)
- Minimum and maximum player counts
- Count multiple (for group size constraints)
- String and numeric properties

The process:

1. Validates the query string and properties.
2. Generates a unique ticket ID.
3. Indexes the ticket in the Bluge search engine via `MapMatchmakerIndex`.
4. Updates session and party tracking maps.
5. Adds the ticket to `activeIndexes` for processing.

Sources: [server/matchmaker.go:550-673]()

### Matching Logic

The matchmaker processes tickets at regular intervals using `LocalMatchmaker.Process`. The core matching logic is handled in `processDefault`:

1. **Iteration**: Examines tickets in `activeIndexes`.
2. **Query Construction**: For each ticket, it builds a `bluge.BooleanQuery` that includes:
   - The ticket's own `ParsedQuery`.
   - Compatibility ranges for `min_count` and `max_count`.
   - Exclusion of the ticket's own `PartyId`.
3. **Search**: Executes a search against the Bluge index to find compatible hits.
4. **Validation**:
   - Checks for `sessionIdConflict` to ensure players from the same session don't match together.
   - Performs mutual match validation (ensuring Hit A's query matches Ticket B AND Ticket B's query matches Hit A) using `validateMatch`.
5. **Formation**: Groups tickets into `entryCombos` until `MaxCount` or `CountMultiple` requirements are met.
6. **Notification**: Notifies matched players via the `MessageRouter`.

Sources: [server/matchmaker_process.go:27-260]()

### Query Syntax

The matchmaker uses Bluge query syntax for ticket matching. Properties are prefixed with `properties.`.

| Query Example | Description |
|---------------|-------------|
| `*` | Matches all tickets |
| `+properties.skill:>=10 +properties.skill:<=20` | Matches tickets with skill between 10 and 20 |
| `+properties.game_mode:foo -properties.blocked:/.*player123.*/` | Matches game mode "foo" and excludes tickets blocking "player123" |

Sources: [server/matchmaker_test.go:163-379](), [server/match_common.go:262-275]()

### Match Formation

When a compatible group is found:

1. The system executes the runtime `MatchmakerMatched()` hook if registered.
2. The hook may return a match ID (e.g., from a newly created authoritative match).
3. If no match ID is returned, a signed JWT token is generated for the group.
4. All matched players receive a `MatchmakerMatched` notification containing the token/match ID and the list of users.

Sources: [server/matchmaker.go:477-542]()

## Performance Monitoring

The matchmaker provides metrics for monitoring via the `Metrics` interface:

| Metric Name                | Description                                      |
|----------------------------|--------------------------------------------------|
| `matchmaker_tickets`       | Total number of tickets in the system            |
| `matchmaker_active_tickets`| Number of active tickets being processed         |
| `matchmaker_process_time`  | Time taken to process the matchmaking cycle      |

Sources: [server/metrics.go:65](), [server/metrics.go:432-436]()

## Customizing Matchmaking

Custom match formation logic can be implemented by registering a `MatchmakerMatched()` function in the runtime. This function receives the matched entries and can create an authoritative match using `nk.MatchCreate`.

Sources: [server/matchmaker.go:482-494](), [server/match_common_test.go:51-75]()

---

# Page: Realtime Chat

# Realtime Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/api_channel.go
- server/api_match.go
- server/core_channel.go
- server/message_router.go
- server/pipeline_channel.go
- server/pipeline_status.go

</details>



The Realtime Chat system in Nakama provides real-time, channel-based messaging for games and applications. This page documents the architecture, main code entities, and operational flow of the chat system. For multiplayer gameplay, see page 7.1 (Matches) and 7.2 (Matchmaker).

## System Overview

Nakama's chat system enables users to join channels, send and receive messages in real time, and retrieve message history. The system supports multiple channel types (room, group, direct message), presence tracking, and message persistence.

**System-to-Code Mapping Diagram:**

```mermaid
%% System-to-Code Mapping: Realtime Chat
flowchart TD
    subgraph "Client Layer"
        Client["Client"]
    end
    subgraph "API Gateway Layer"
        WS["/ws (WebSocket Handler)"]
        GRPC["gRPC/REST (List Messages)"]
    end
    subgraph "Core Server Layer"
        Pipeline["Pipeline (server/pipeline.go)"]
        Tracker["Tracker (server/tracker.go)"]
        MessageRouter["MessageRouter (server/message_router.go)"]
        ApiServer["ApiServer (server/api_channel.go)"]
    end
    subgraph "Business Logic Layer"
        CoreChannel["core_channel.go"]
    end
    subgraph "Infrastructure Layer"
        DB["PostgreSQL (message table)"]
    end

    Client -- "WebSocket" --> WS
    Client -- "HTTP/gRPC" --> GRPC
    WS -- "SessionWS" --> Pipeline
    GRPC --> ApiServer
    ApiServer -- "ListChannelMessages" --> CoreChannel
    Pipeline -- "channelJoin/channelMessageSend/etc" --> CoreChannel
    Pipeline -- "Presence" --> Tracker
    CoreChannel -- "Persist/Query" --> DB
    CoreChannel -- "Broadcast" --> MessageRouter
    MessageRouter -- "Deliver" --> Pipeline
    Tracker -- "Presence Events" --> Pipeline
```
Sources: [server/pipeline.go](), [server/pipeline_channel.go](), [server/core_channel.go](), [server/tracker.go](), [server/message_router.go](), [server/api_channel.go]()

## Channel Types and Channel ID Structure

Nakama supports three main channel types defined by `StreamMode` constants. The `BuildChannelId` function converts client requests into internal stream representations.

| Channel Type | Mode Value | Subject         | Subcontext      | Label         | Use Case                |
|--------------|------------|-----------------|-----------------|---------------|-------------------------|
| Room         | 2          | (empty)         | (empty)         | Room name     | Public chat rooms       |
| Group        | 3          | Group UUID      | (empty)         | (empty)       | Group/clan chat         |
| Direct (DM)  | 4          | User UUID 1     | User UUID 2     | (empty)       | Private user-to-user DM |

**Channel ID Format:**  
`{mode}.{subject}.{subcontext}.{label}`

**Channel Structure Diagram:**

```mermaid
flowchart TD
    ChannelID["ChannelIdToStream()/StreamToChannelId()"]
    ChannelID --> "mode"
    ChannelID --> "subject"
    ChannelID --> "subcontext"
    ChannelID --> "label"

    "mode" -->|"StreamModeChannel (2)"| "Room"
    "mode" -->|"StreamModeGroup (3)"| "Group"
    "mode" -->|"StreamModeDM (4)"| "DM"

    "Room" -->|"label: room name"| "RoomProps"
    "Group" -->|"subject: group UUID"| "GroupProps"
    "DM" -->|"subject: user1, subcontext: user2"| "DMProps"
```

Sources: [server/core_channel.go:506-589](), [server/pipeline_channel.go:52-67]()

## Channel Lifecycle

### Joining Channels

- Users must join a channel before sending or receiving messages.
- Permission checks are enforced in `BuildChannelId` and `ChannelMessagesList`:
  - **Room**: Open to all.
  - **Group**: User must be a group member (checked via `groupCheckUserPermission`).
  - **DM**: User must be one of the two participants.

On join:
- The user's presence is tracked in the channel stream via `p.tracker.Track`.
- The user receives a list of current presences (excluding hidden ones).
- If it's a DM and the recipient is offline, a notification is sent using `NotificationSend`.

### Leaving Channels

- Users can leave a channel via `channelLeave`.
- Presence is removed from the stream using `p.tracker.Untrack`.

**Relevant Code Entities:**
- `Pipeline.channelJoin()` and `Pipeline.channelLeave()` [server/pipeline_channel.go:49-188]()
- `Tracker` interface [server/tracker.go]()

Sources: [server/pipeline_channel.go:49-188](), [server/core_channel.go:96-118]()

## Message Operations

### Message Types

Nakama uses integer codes to distinguish message types, allowing clients to handle system events vs. user chat.

| Code | Symbol                          | Description                       |
|------|---------------------------------|-----------------------------------|
| 0    | ChannelMessageTypeChat          | Regular chat message              |
| 1    | ChannelMessageTypeChatUpdate    | Updated chat message              |
| 2    | ChannelMessageTypeChatRemove    | Removed chat message              |
| 3-9  | Group-related (join, add, etc.) | Group membership notifications    |

Sources: [server/pipeline_channel.go:33-45]()

### Sending Messages

- Messages are sent via `channelMessageSend`.
- Content must be valid JSON and not exceed 4096 bytes.
- Messages are broadcast to all channel members using `MessageRouter.SendToStream`.
- If persistence is enabled, `ChannelMessageSend` performs an `INSERT` into the `message` table.

### Updating and Removing Messages

- Users can update or remove their own messages via `channelMessageUpdate` and `channelMessageRemove`.
- The server validates that the sender matches the original message owner.
- Updates/Removals are broadcast to all channel members using `MessageRouter.SendToStream`.

**Relevant Code Entities:**
- `Pipeline.channelMessageSend()`, `channelMessageUpdate()`, `channelMessageRemove()` [server/pipeline_channel.go:190-340]()
- `ChannelMessageSend()`, `ChannelMessageUpdate()`, `ChannelMessageRemove()` [server/core_channel.go:293-450]()

Sources: [server/pipeline_channel.go:190-340](), [server/core_channel.go:293-450]()

## Message Flow

**Realtime Chat Message Flow Diagram:**

```mermaid
sequenceDiagram
    participant "Client"
    participant "Pipeline.channelMessageSend"
    participant "Tracker"
    participant "core_channel.go:ChannelMessageSend"
    participant "MessageRouter"
    participant "DB (message table)"

    "Client"->>"Pipeline.channelMessageSend": "ChannelMessageSend (rtapi.Envelope)"
    "Pipeline.channelMessageSend"->>"Tracker": "Verify presence in stream"
    "Pipeline.channelMessageSend"->>"core_channel.go:ChannelMessageSend": "Store message"
    alt "Persistence enabled"
        "core_channel.go:ChannelMessageSend"->>"DB (message table)": "INSERT query"
    end
    "core_channel.go:ChannelMessageSend"->>"MessageRouter": "SendToStream"
    "MessageRouter"->>"Client": "Deliver rtapi.Envelope"
    "core_channel.go:ChannelMessageSend"->>"Pipeline.channelMessageSend": "Return ChannelMessageAck"
    "Pipeline.channelMessageSend"->>"Client": "Send Ack"
```

Sources: [server/pipeline_channel.go:190-232](), [server/core_channel.go:293-339](), [server/message_router.go:102-105]()

## Message Persistence and History

### Storing Messages

- Persistence is controlled by the `persistence` flag during join or send.
- Persistent messages are stored in the `message` table with fields for `stream_mode`, `stream_subject`, `stream_descriptor`, and `stream_label`.

### Retrieving Message History

- History is retrieved via `ApiServer.ListChannelMessages` (gRPC/REST) or `ChannelMessagesList` (Core).
- Supports forward/backward pagination using a `channelMessageListCursor`.
- Cursors are base64-encoded `gob` objects containing stream identifiers and timestamps.

**Relevant Code Entities:**
- `ChannelMessagesList()` [server/core_channel.go:62-291]()
- `ApiServer.ListChannelMessages()` [server/api_channel.go:29-100]()
- `channelMessageListCursor` [server/core_channel.go:51-60]()

Sources: [server/core_channel.go:62-291](), [server/api_channel.go:29-100]()

## Direct Message (DM) Notifications

When a user joins a DM channel, the server checks if the other participant is online. If not, a persistent notification is created.

- **Trigger**: `isNew && stream.Mode == StreamModeDM` in `channelJoin`.
- **Recipient**: The other user ID in the DM stream.
- **Notification Code**: `NotificationCodeDmRequest` (2).

Sources: [server/pipeline_channel.go:86-127]()

## Message Routing

The `MessageRouter` is responsible for abstracting the delivery of messages to connected sessions.

- `SendToStream`: Lists all `PresenceIDs` in a stream via the `Tracker` and routes to them.
- `SendToPresenceIDs`: Iterates through sessions and marshals the `rtapi.Envelope` into either Protobuf or JSON based on the session's format.

Sources: [server/message_router.go:33-150]()

---

# Page: Parties

# Parties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/console_match.go
- server/party_handler.go
- server/party_handler_test.go
- server/party_presence.go
- server/party_registry.go
- server/pipeline_matchmaker.go
- server/pipeline_party.go
- server/stream_manager.go
- server/stream_manager_test.go

</details>



This document describes the Parties system in Nakama, which provides a real-time, server-managed party/lobby feature for multiplayer games. It covers the architecture, core data flows, API surface, and the main code entities involved in party management and matchmaking.

**Scope:**  
- How parties are created, joined, managed, and closed.
- Party membership, leadership, join requests, and data messaging.
- Party-based matchmaking and party listing.
- Key code structures and their relationships.

---

## Purpose of Parties

Parties are temporary, real-time groups of users that can be used as pre-game lobbies, social squads, or teams. They support:
- Open or invite-only membership.
- Leadership and member management.
- Join requests and approvals.
- Broadcasting data/messages to all party members.
- Integration with the matchmaker for group matchmaking.
- Party listing and search.

Sources:
[server/party_handler.go:40-67](), [server/party_registry.go:49-71]()

---

## High-Level System Overview

The Parties system is implemented as a set of handlers and registries that manage party state, presence, and communication. The `PartyRegistry` acts as the management layer, while `PartyHandler` manages the lifecycle and state of an individual party instance.

### Diagram: Parties System in Nakama Server

```mermaid
flowchart TB
    subgraph "PipelineLayer"
        Pipeline["Pipeline (server/pipeline_party.go)"]
    end
    subgraph "ManagementLayer"
        PartyRegistry["LocalPartyRegistry (server/party_registry.go)"]
        PartyHandler["PartyHandler (server/party_handler.go)"]
    end
    subgraph "RealtimeCore"
        Tracker["Tracker (server/tracker.go)"]
        StreamManager["StreamManager (server/stream_manager.go)"]
        MessageRouter["MessageRouter (server/router.go)"]
    end
    subgraph "Matchmaking"
        Matchmaker["Matchmaker (server/matchmaker.go)"]
    end

    Pipeline -- "partyCreate, partyJoin, partyLeave" --> PartyRegistry
    PartyRegistry -- "Create, Join, Leave" --> PartyHandler
    PartyHandler -- "Track/Untrack" --> Tracker
    PartyHandler -- "UserJoin/UserLeave" --> StreamManager
    PartyHandler -- "SendToPresenceIDs" --> MessageRouter
    PartyHandler -- "Add/Remove Party" --> Matchmaker
```

Sources:
[server/pipeline_party.go:29-198](), [server/party_registry.go:73-93](), [server/party_handler.go:69-123]()

---

## Core Data Model

### Party Properties

| Property | Description | Code Entity |
| :--- | :--- | :--- |
| `IDStr` | Unique identifier string (`uuid.node`) | `PartyHandler.IDStr` |
| `Open` | If true, anyone can join without approval | `PartyHandler.Open` |
| `MaxSize` | Maximum number of members (up to 256) | `PartyHandler.MaxSize` |
| `Label` | JSON-encoded metadata for search/filtering | `PartyIndexEntry.LabelString` |
| `Leader` | The current party leader | `PartyHandler.leader` |
| `Members` | List of current party members | `PartyPresenceList` |
| `JoinRequests` | Pending join requests (if not open) | `PartyHandler.joinRequests` |

Sources:
[server/party_handler.go:40-67](), [server/party_registry.go:95-104](), [server/pipeline_party.go:33-40]()

---

## Party Lifecycle and Operations

### Diagram: Party Lifecycle and Handler Methods

```mermaid
stateDiagram-v2
    [*] --> NewPartyHandler : "partyCreate"
    NewPartyHandler --> Join : "Initial Leader"
    Join --> JoinRequest : "Non-leader Join"
    JoinRequest --> Accept : "Leader Approval"
    Accept --> Join : "Add to Party"
    Join --> MatchmakerAdd : "Group Matchmaking"
    Join --> PartyPromote : "Change Leader"
    Join --> Leave : "Member Exit"
    Leave --> Close : "Last Member Leaves"
    Close --> [*]
```

Sources:
[server/party_handler.go:69-123](), [server/party_handler.go:132-201](), [server/party_handler.go:203-269](), [server/party_handler.go:444-510]()

### Party Creation
Parties are created via the `partyCreate` handler. The creator is automatically tracked as the first user and leader. If the server configuration `SingleParty` is enabled, the user is removed from any other existing parties upon creation.

Sources:
[server/pipeline_party.go:29-96](), [server/party_registry.go:201-216]()

### Joining and Membership
- **Open Parties**: Join requests are automatically accepted if the party has space.
- **Closed Parties**: Join requests are stored in `PartyHandler.joinRequests` and a notification is sent to the leader.
- **Membership Tracking**: Members are stored in a `PartyPresenceList`, which uses an `atomic.Value` for lock-free reads of the presence list.

Sources:
[server/party_handler.go:132-201](), [server/party_presence.go:26-51]()

### Matchmaking Integration
The party leader can initiate matchmaking for the entire group. `PartyHandler.MatchmakerAdd` gathers all current member presences and submits them to the `Matchmaker` as a single unit. If any member leaves or the party composition changes, existing matchmaking tickets for that party are automatically removed.

Sources:
[server/party_handler.go:559-617](), [server/party_handler.go:154-154](), [server/pipeline_matchmaker.go:88-97]()

---

## Party Listing and Indexing

Nakama uses an in-memory `bluge` index to allow clients to search for parties based on labels and open/closed status.

- **Indexing**: The `LocalPartyRegistry` processes index updates in batches via `processUpdates`.
- **Labels**: Party labels must be valid JSON and are limited to 2048 bytes.
- **Search**: `PartyList` performs queries against the `indexWriter` and returns `api.Party` objects.

Sources:
[server/party_registry.go:107-128](), [server/party_registry.go:173-199](), [server/party_registry.go:208-214](), [server/party_registry.go:444-585]()

---

## API Surface

The system is exposed via the Realtime Pipeline (`Pipeline`).

| Pipeline Function | Message Type | Purpose |
| :--- | :--- | :--- |
| `partyCreate` | `rtapi.Envelope_PartyCreate` | Initializes a new party |
| `partyJoin` | `rtapi.Envelope_PartyJoin` | Requests entry to a party |
| `partyLeave` | `rtapi.Envelope_PartyLeave` | Member exits the party |
| `partyPromote` | `rtapi.Envelope_PartyPromote` | Leader transfers authority |
| `partyAccept` | `rtapi.Envelope_PartyAccept` | Leader approves a join request |
| `partyDataSend` | `rtapi.Envelope_PartyDataSend` | Broadcasts data to all members |
| `partyMatchmakerAdd` | `rtapi.Envelope_PartyMatchmakerAdd` | Starts group matchmaking |

Sources:
[server/pipeline_party.go:29-30](), [server/pipeline_party.go:98-99](), [server/pipeline_party.go:169-170](), [server/pipeline_party.go:200-201](), [server/pipeline_party.go:573-574]()

---

## Code Entity Mapping

### Diagram: Bridge from Natural Language to Code Entities

```mermaid
classDiagram
    class "Party Management" {
        LocalPartyRegistry
        NewPartyHandler()
        processUpdates()
    }
    class "Party Instance" {
        PartyHandler
        JoinRequest()
        MatchmakerAdd()
        DataSend()
    }
    class "State Tracking" {
        PartyPresenceList
        PresenceStream
        StreamModeParty
    }
    class "Matchmaking Logic" {
        Matchmaker
        Add()
        RemovePartyAll()
    }

    LocalPartyRegistry --> PartyHandler : "spawns"
    PartyHandler --> PartyPresenceList : "uses"
    PartyHandler --> Matchmaker : "interacts"
    PartyHandler --> PresenceStream : "identified by"
```

Sources:
[server/party_registry.go:73-93](), [server/party_handler.go:40-67](), [server/party_presence.go:26-33](), [server/stream_manager.go:73-73]()

---

## Summary of PartyHandler Methods

| Method | Description |
| :--- | :--- |
| `JoinRequest` | Evaluates if a user can join or needs leader approval. |
| `Join` | Finalizes the addition of members to the party stream. |
| `Promote` | Changes the `PartyLeader` reference to a new member. |
| `Accept` | Moves a user from `joinRequests` to the active `members` list. |
| `Remove` | Kicks a member or denies a pending join request. |
| `Close` | Shuts down the handler and untracks all members. |
| `MatchmakerAdd` | Submits the entire party presence list to the Matchmaker. |

Sources:
[server/party_handler.go:132-709]()

---

## Related Systems

- **Matches**: For authoritative game sessions. Parties often transition into Matches via the Matchmaker.
- **Matchmaker**: The engine that processes the tickets created by `PartyMatchmakerAdd`.
- **Tracker**: Responsible for maintaining the ephemeral state of which users are currently connected to the party stream.

Sources:
[server/console_match.go:30-54](), [server/pipeline_matchmaker.go:88-97](), [server/stream_manager.go:61-67]()

---

# Page: Console and Administration

# Console and Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- console/console.pb.go
- console/console.pb.gw.go
- console/console.proto
- console/console.swagger.json
- console/console_grpc.pb.go
- console/ui/dist/index.html
- console/ui/dist/index.html.gz
- server/console_authenticate.go
- server/console_user.go

</details>



The Nakama Console is a web-based and API-driven administration system for managing Nakama server deployments. It provides secure access to server management features, user and group administration, storage management, and system configuration.

## System Architecture

The Nakama Console consists of a web UI, a set of gRPC/REST endpoints, and a backend service layer. The console is exposed on a dedicated port (default: 7351) and is logically separated from the main client API endpoints.

**Console System and Code Entities**

```mermaid
%% Diagram: Console System and Code Entities
graph TD
    subgraph "Console Layer"
        ConsoleUI["\"console/ui/dist\" [Static Web UI]"]
        ConsoleAPI["\"console.proto\" [gRPC/REST API]"]
        ConsoleServer["\"server/console_user.go\" [ConsoleServer]"]
        ConsoleAuth["\"server/console_authenticate.go\" [ConsoleServer.Authenticate]"]
        ConsoleStorage["\"console.proto\" [Console Service Definition]"]
    end

    subgraph "Core Nakama"
        DB["\"PostgreSQL/CockroachDB\""]
        ConsoleTable["\"console_user\" Table"]
    end

    ConsoleUI -->|"HTTP/REST"| ConsoleAPI
    ConsoleAPI --> ConsoleServer
    ConsoleServer --> ConsoleAuth
    ConsoleServer --> ConsoleTable
    ConsoleServer --> DB
```

Sources: [console/console.proto:79-334](), [server/console_user.go:72-149](), [server/console_authenticate.go:93-161](), [console/ui/dist/index.html:10-14]()

## Console Authentication

The console uses a secure authentication system with support for Multi-Factor Authentication (MFA). Console users authenticate via the web UI or API, receive JWT tokens, and may be required to complete MFA depending on policy.

### Authentication Flow

```mermaid
%% Diagram: Console Authentication Flow (Code Entities)
sequenceDiagram
    participant "AdminUser" as "\"Console User\""
    participant "ConsoleUI" as "\"console/ui\""
    participant "POST_/v2/console/authenticate" as "\"/v2/console/authenticate\""
    participant "ConsoleServer.Authenticate" as "\"server/console_authenticate.go:93-270\""
    participant "DB" as "\"console_user\" table"

    "AdminUser"->>"ConsoleUI": "Enter username/password"
    "ConsoleUI"->>"POST_/v2/console/authenticate": "Send credentials"
    "POST_/v2/console/authenticate"->>"ConsoleServer.Authenticate": "AuthenticateRequest"
    "ConsoleServer.Authenticate"->>"DB": "Validate user, check MFA"
    alt "Invalid credentials"
        "DB"-->>"ConsoleServer.Authenticate": "Fail"
        "ConsoleServer.Authenticate"-->>"ConsoleUI": "401 Unauthorized"
    else "Valid credentials"
        "DB"-->>"ConsoleServer.Authenticate": "User data, MFA status"
        alt "MFA required"
            "ConsoleServer.Authenticate"-->>"ConsoleUI": "MFA required (403)"
            "ConsoleUI"->>"POST_/v2/console/authenticate": "Submit MFA code"
            "POST_/v2/console/authenticate"->>"ConsoleServer.Authenticate": "Validate MFA"
            "ConsoleServer.Authenticate"-->>"ConsoleUI": "ConsoleSession (JWT)"
        else "MFA not required"
            "ConsoleServer.Authenticate"-->>"ConsoleUI": "ConsoleSession (JWT)"
        end
    end
```

Sources: [server/console_authenticate.go:93-270](), [console/console.proto:80-91](), [console/console.swagger.json:28-126]()

### JWT Token Structure

Console authentication uses JWT tokens with the following claims:

| Claim | Description |
|-------|-------------|
| `id`  | User UUID |
| `usn` | Username |
| `ema` | Email address |
| `acl` | Base64 encoded Access Control List |
| `exp` | Expiration timestamp (Unix) |
| `cki` | Cookie identifier for session tracking |

Tokens are signed with HMAC SHA-256 using the `SigningKey` defined in the console configuration.

Sources: [server/console_authenticate.go:47-54](), [server/console_authenticate.go:75-91]()

## Console User Management and ACL

The console supports multiple administrative users, each with a fine-grained Access Control List (ACL) system. Unlike basic roles, Nakama uses specific resource permissions.

### ACL Resources

Permissions are defined for specific resources in the system:

| Resource Enum | Description |
|---------------|-------------|
| `ACCOUNT` | Individual user account management |
| `STORAGE` | Key-value storage management |
| `CONFIG` | Server configuration access |
| `RUNTIME` | Runtime environment information |
| `UNLINK` | Permission to unlink social accounts |

Sources: [console/console.pb.go:222-230](), [server/console_user.go:157-166]()

For more details on managing console users and configuring permissions, see [Console UI](#8.1).

## Multi-Factor Authentication (MFA)

The console supports TOTP-based MFA. MFA can be required globally for the admin account via `mfa.admin_account_on` or per-user.

**MFA Code Entities**
- `AuthenticateMFASetup`: RPC to configure MFA for a session [console/console.proto:102-107]().
- `mfa_required`: Database field in `console_user` table indicating if MFA is enforced [server/console_user.go:172-176]().
- `StatusHealth`: Enum used to report the health of external integrations during setup [console/console.pb.go:51-56]().

Sources: [server/console_authenticate.go:169-209](), [console/console.proto:102-107]()

## Administrative API

The console exposes a set of administrative endpoints via REST and gRPC, defined in `console.proto`. All endpoints require JWT authentication (Bearer token) or Basic Auth for the initial login.

**Key API Operations:**
- **Account Management**: List, delete, and export user accounts [console/console.swagger.json:28-126]().
- **Storage Management**: List collections and manage storage objects [console/console.proto:336-343]().
- **API Explorer**: Call any Nakama API or custom RPC directly from the console [console/console.proto:182-195]().
- **Server Status**: Monitor server health and connected nodes [console/console.proto:265-267]().

For a full reference of available endpoints and request/response formats, see [Admin API](#8.2).

## Console UI

The console UI is a modern web application (served from `console/ui/dist`) that provides a visual interface for the Admin API. It includes:
- **Dashboard**: Real-time server metrics and status.
- **Data Explorer**: Interface for searching and editing storage, accounts, and matches.
- **Configuration View**: Read-only view of the active server configuration.

Sources: [console/ui/dist/index.html:1-20](), [console/console.proto:258-260]()

## Summary

The Nakama Console provides a comprehensive administrative interface for managing Nakama server deployments. It bridges the gap between the raw database and the operational needs of developers and support staff through a secure, ACL-governed API and a user-friendly web interface.

For detailed information on the web interface, see [Console UI](#8.1).
For technical details on the management endpoints, see [Admin API](#8.2).

---

# Page: Console UI

# Console UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- buf.yaml
- console/acl/acl.go
- console/ui/dist/index.html
- console/ui/dist/index.html.gz
- migrate/sql/20250926112031-console-fine-grained-acl.sql
- migrate/sql/20251015150737-add-user-notes-audit-acl-templates.sql
- server/console_audit.go
- server/console_authenticate.go
- server/console_template.go
- server/console_user.go
- server/storage_index.go
- server/storage_index_test.go

</details>



The Console UI is a web-based administrative interface for the Nakama server, accessible by default on port 7351. It provides a graphical interface for managing users, storage, server configuration, and fine-grained access control. The Console UI interacts with the Nakama server via a dedicated set of admin gRPC endpoints implemented in the `ConsoleServer` Go type.

## System Architecture

The Console UI is a single-page application (SPA) that communicates with the Nakama server's admin API. The admin API is implemented in Go and exposed via gRPC and gRPC-Gateway. The Console UI is served as static files from the Nakama server process.

### Console UI and Admin API Integration

```mermaid
%% Diagram: Console UI and Admin API Integration
graph TB
    subgraph "Browser"
        ConsoleUI["Console UI (SPA)\n(console/ui/dist/index.html)"]
    end
    subgraph "Nakama Server"
        ConsoleServer["ConsoleServer (Go)\nserver/console_*.go"]
        AdminAPI["gRPC Admin API\n(server/console_*.go)"]
        ACL["ACL System\n(console/acl/acl.go)"]
        DB["PostgreSQL\n(console_user, console_audit_log, console_acl_template)"]
    end
    ConsoleUI -- "gRPC/HTTP" --> AdminAPI
    AdminAPI -- "Checks Permissions" --> ACL
    AdminAPI -- "Implements" --> ConsoleServer
    ConsoleServer -- "DB Queries" --> DB
```
Sources: [console/ui/dist/index.html:1-21](), [server/console_user.go:72-149](), [server/console_authenticate.go:93-161](), [console/acl/acl.go:144-181]()

## Technical Implementation

The Console UI is implemented as a static web application. It is distributed as pre-built static files and served by the Nakama server.

### Technology Stack and Serving
- **Entry Point**: The server provides `index.html` which loads the main JavaScript module `index-CW2IkEeN.js` [console/ui/dist/index.html:14-18]().
- **Configuration**: Global configuration is injected into the window object via `window.CONSOLE_CONFIG` [console/ui/dist/index.html:10-13]().
- **Compression**: Static assets are also provided in gzipped format for efficient delivery [console/ui/dist/index.html.gz:1-2]().

## Access Control List (ACL) System

Nakama implements a fine-grained ACL system for the console. Permissions are managed using a bitmap representation where specific bits correspond to resources and permission levels (Read, Write, Delete) [console/acl/acl.go:27-31]().

### ACL Structure and Data Flow

```mermaid
%% Diagram: ACL Data Flow and Logic
graph TD
    User["Console User"]
    Token["ConsoleTokenClaims\n(server/console_authenticate.go)"]
    Perm["Permission (Bitmap)\n(console/acl/acl.go)"]
    Check["CheckACL / CheckACLHttp\n(console/acl/acl.go)"]
    Resource["AclResources\n(console.proto)"]

    User -- "Authenticates" --> Token
    Token -- "Contains ACL String" --> Perm
    Perm -- "Validated by" --> Check
    Check -- "Maps Method/Path to" --> Resource
```
Sources: [server/console_authenticate.go:47-54](), [console/acl/acl.go:42-44](), [console/acl/acl.go:144-181](), [server/console_user.go:157-162]()

### Key ACL Components
- **Permission Levels**: Defined as `PermissionRead` (0), `PermissionWrite` (1), and `PermissionDelete` (2) [console/acl/acl.go:27-31]().
- **Bitmap Management**: Permissions are stored as a base64-encoded bitmap in the `console_user` table [server/console_user.go:172-176]().
- **ACL Templates**: Administrators can create `console_acl_template` entries to reuse permission sets across multiple users [server/console_template.go:31-73](), [migrate/sql/20251015150737-add-user-notes-audit-acl-templates.sql:47-56]().

## Audit Logging

Every state-changing operation performed through the Console UI is intercepted and logged for security auditing.

### Audit Log Interceptor
The `consoleAuditLogInterceptor` wraps gRPC calls to record the actor, the resource affected, the action (CREATE, UPDATE, DELETE, INVOKE), and the request metadata [server/console_audit.go:122-161]().

| Action | Resource | Description |
| :--- | :--- | :--- |
| `CREATE` | `USER` | Adding a new console user [server/console_audit.go:157-161]() |
| `UPDATE` | `ACCOUNT` | Banning a player account [server/console_audit.go:184-188]() |
| `DELETE` | `ACCOUNT_NOTES` | Deleting a player note [server/console_audit.go:199-203]() |
| `INVOKE` | `API_EXPLORER` | Testing an API or RPC endpoint [server/console_audit.go:204-210]() |

Sources: [server/console_audit.go:58-68](), [server/console_audit.go:122-216](), [migrate/sql/20251015150737-add-user-notes-audit-acl-templates.sql:32-45]()

## Authentication and MFA

The console uses JWT-based authentication. The `ConsoleTokenClaims` struct includes the user's ID, username, and their encoded ACL bitmap [server/console_authenticate.go:47-54]().

### MFA Workflow
1. **Requirement**: Users can be flagged as `mfa_required` [server/console_user.go:172]().
2. **Verification**: During `Authenticate`, if MFA is enabled, the server validates the provided code against the decrypted `mfa_secret` and `mfa_recovery_codes` [server/console_authenticate.go:171-193]().
3. **Storage**: MFA secrets are encrypted using the `StorageEncryptionKey` before being persisted to the `console_user` table [server/console_authenticate.go:175-191]().

Sources: [server/console_authenticate.go:93-161](), [server/console_user.go:151-185]()

## User and Template Management

### Adding Console Users
The `AddUser` function validates the username and email, assigns the initial ACL, and optionally subscribes the user to the Heroic Labs newsletter via an external HTTP request [server/console_user.go:72-121]().

### ACL Templates
Templates allow admins to define standard roles.
- `AddAclTemplate`: Persists a named set of permissions [server/console_template.go:31-73]().
- `ListAclTemplates`: Retrieves all available templates for selection in the UI [server/console_template.go:120-167]().

Sources: [server/console_user.go:72-149](), [server/console_template.go:1-178]()

## Storage Indexing
The console provides visibility into the `StorageIndex`. The `LocalStorageIndex` allows for listing and searching storage objects using Bluge-based indexing [server/storage_index.go:69-81]().
- **Write/Delete**: Indices are updated in real-time as storage objects are modified [server/storage_index.go:83-144]().
- **Eviction**: If an index exceeds its `MaxEntries` by 10%, the oldest entries are automatically evicted [server/storage_index.go:167-191]().

Sources: [server/storage_index.go:39-67](), [server/storage_index.go:83-195](), [server/storage_index_test.go:77-84]()

---

# Page: Admin API

# Admin API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- console/console.pb.go
- console/console.pb.gw.go
- console/console.proto
- console/console.swagger.json
- console/console_grpc.pb.go
- main.go
- server/api.go
- server/config.go
- server/console.go
- server/console_api_explorer.go
- server/console_leaderboard.go
- server/console_notification.go
- server/console_status.go

</details>



The Nakama Admin API is a set of HTTP and gRPC endpoints, exposed on port 7351 by default, that allow administrators to manage the Nakama server and its data. The Admin API is distinct from the client-facing API and is intended for trusted administrative tools, automation, and the web-based Console UI.

The `ConsoleServer` struct implements the `console.UnimplementedConsoleServer` interface and acts as the primary orchestrator for administrative operations.

Sources: [server/console.go:76-108](), [console/console.proto:79-487](), [console/console.swagger.json:1-1234]()

## Authentication and Authorization

The Admin API uses a separate authentication system from the main Nakama API. Admin users must authenticate with a username and password to receive a JWT session token.

### Authentication Flow

The authentication logic is handled in `server/console_authenticate.go`. The server validates credentials against the `console_user` table and generates a JWT with specific administrative claims.

```mermaid
sequenceDiagram
    title "Admin API Authentication Flow"
    participant "AdminClient" as "AdminClient"
    participant "ConsoleServer" as "ConsoleServer"
    participant "Database" as "Postgres (console_user)"
    participant "SessionCache" as "LocalSessionCache"

    AdminClient->>"ConsoleServer": "POST /v2/console/authenticate"
    ConsoleServer->>"Database": "SELECT id, password, role... FROM console_user WHERE username = $1"
    Database-->>ConsoleServer: "User record (hashed password)"
    ConsoleServer->>"ConsoleServer": "bcrypt.CompareHashAndPassword()"
    ConsoleServer->>"SessionCache": "Generate & store JWT session"
    ConsoleServer-->>AdminClient: "ConsoleSession (token)"
```

Sources: [server/console.go:127-128](), [server/config.go:183-185](), [console/console.proto:79-91]()

### JWT Claims and Roles

The JWT session token for the console includes claims for the user ID, username, email, and ACL role. These are stored in the request context by the `consoleAuthInterceptor`.

| Claim | Code Entity | Description |
|-------|-------------|-------------|
| `id` | `ctxConsoleUserIdKey` | Console user UUID |
| `usn` | `ctxConsoleUsernameKey` | Username |
| `rol` | `ctxConsoleUserAclKey` | ACL Role (Admin, Developer, etc.) |

Sources: [server/console.go:71-74](), [console/console.pb.go:219-245]()

## API Structure and Routing

The Admin API is served via a gRPC server and a gRPC-Gateway that provides a RESTful interface.

### Mapping: Request to Handler

```mermaid
graph TB
    subgraph "Entry Points"
        "HTTP_7351"["HTTP/JSON Port 7351"]
        "GRPC_7348"["gRPC Port 7348"]
    end

    subgraph "Server Core"
        "ConsoleServer"["ConsoleServer struct"]
        "AuthInterceptor"["consoleAuthInterceptor"]
        "AuditInterceptor"["consoleAuditLogInterceptor"]
    end

    subgraph "Service Implementation"
        "AccountHandler"["console_account.go"]
        "StorageHandler"["console_storage.go"]
        "LeaderboardHandler"["console_leaderboard.go"]
        "ExplorerHandler"["console_api_explorer.go"]
    end

    "HTTP_7351" --> "ConsoleServer"
    "GRPC_7348" --> "ConsoleServer"
    "ConsoleServer" --> "AuthInterceptor"
    "AuthInterceptor" --> "AuditInterceptor"
    "AuditInterceptor" --> "AccountHandler"
    "AuditInterceptor" --> "StorageHandler"
    "AuditInterceptor" --> "LeaderboardHandler"
    "AuditInterceptor" --> "ExplorerHandler"
```

Sources: [server/console.go:110-169](), [server/console.go:175-186]()

## Key Management Operations

### Account Management
The API provides deep visibility into game accounts. Administrators can list accounts with filters, view full exports, and manage bans.

| Operation | gRPC Method | Source File |
|-----------|-------------|-------------|
| List Accounts | `ListAccounts` | [console/console.proto:346-356]() |
| Get Account | `GetAccount` | [console/console.proto:236-238]() |
| Ban Account | `BanAccount` | [server/console_account.go:177-179]() |
| Export Account | `ExportAccount` | [console/console.proto:226-228]() |

### Storage Management
The `ConsoleServer` allows direct manipulation of the Nakama Storage Engine. It includes the ability to list all collections and inspect objects regardless of permissions set for clients.

| Operation | gRPC Method | Source File |
|-----------|-------------|-------------|
| List Storage | `ListStorage` | [server/console_storage.go:140-330]() |
| Write Storage | `WriteStorageObject` | [server/console_storage.go:332-385]() |
| List Collections | `ListStorageCollections` | [server/console_storage.go:119-138]() |

Sources: [server/console.go:92](), [console/console.proto:336-343]()

## API Explorer and Reflection

One of the most powerful administrative features is the API Explorer. It uses Go reflection to discover all available client API endpoints at runtime and allows administrators to "impersonate" users to test requests.

### API Discovery Logic
The `initRpcMethodCache` function scans the `ApiServer` using the `reflect` package to build a map of available methods.

```mermaid
graph TD
    "StartConsoleServer"["StartConsoleServer"] --> "initRpcMethodCache"
    "initRpcMethodCache" --> "reflect_ApiServer"["reflect.TypeOf(s.api)"]
    "reflect_ApiServer" --> "FilterMethods"["Filter Healthcheck/RpcFunc"]
    "FilterMethods" --> "rpcReflectCache"["Store in rpcReflectCache"]
    
    "CallApiEndpoint"["CallApiEndpoint Request"] --> "LookupCache"["Lookup Method in rpcReflectCache"]
    "LookupCache" --> "extractApiCallContext"["extractApiCallContext (Impersonate User)"]
    "extractApiCallContext" --> "reflect_Call"["method.Func.Call(args)"]
```

Sources: [server/console_api_explorer.go:186-205](), [server/console_api_explorer.go:58-110]()

### User Impersonation
When calling an endpoint via `CallApiEndpoint`, the server looks up the target `user_id` in the database and injects the user's UUID and username into the context. This allows the administrative call to execute as if it were coming from that specific game client.

Sources: [server/console_api_explorer.go:112-150]()

## Leaderboards and Tournaments

The Admin API provides endpoints to manage the lifecycle of leaderboards and tournaments, including resetting scores and deleting entire leaderboards.

- **ListLeaderboards**: Fetches from `leaderboardCache`. [server/console_leaderboard.go:36-79]()
- **DeleteLeaderboard**: Removes the leaderboard and cleans up the `leaderboardRankCache`. [server/console_leaderboard.go:185-197]()
- **ListLeaderboardRecords**: Allows viewing scores with optional expiry overrides. [server/console_leaderboard.go:148-183]()

## Notification Management

Administrators can inspect persistent notifications sent to users. The `ListNotifications` method supports complex pagination using a `notificationsCursor` that tracks `NotificationID`, `UserID`, and `CreateTime`.

Sources: [server/console_notification.go:37-42](), [server/console_notification.go:44-220]()

## Configuration and Status

The Admin API provides read-only access to the server's current running configuration (with sensitive keys redacted) and real-time performance metrics.

- **GetConfig**: Returns the current `Config` object. [console/console.proto:241-243]()
- **GetStatus**: Returns node-level status including CPU usage, memory, and connection counts via the `StatusRegistry`. [console/console.proto:276-278]()

Sources: [server/console.go:80-91](), [server/config.go:35-62]()

---

# Page: Database

# Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- console/ui.go
- migrate/migrate.go
- migrate/sql/20180103142001_initial_schema.sql
- migrate/sql/20180805174141-tournaments.sql
- migrate/sql/20201005180855-console.sql
- migrate/sql/20210416090601-purchase.sql
- server/db.go
- server/logger.go

</details>



This page documents Nakama's database system, focusing on the schema, migration system, and the data persistence layer. It explains how Nakama connects to PostgreSQL and CockroachDB, manages schema versions, and handles transactions. For details on the storage API, see page 6 ("Storage and Data").

## Supported Database Engines

Nakama supports two primary database engines:

| Engine        | Recommended Use                |
|---------------|-------------------------------|
| PostgreSQL    | Default, single-node or cluster|
| CockroachDB   | Distributed, multi-region      |

Both engines are accessed through a unified interface. Nakama auto-detects the engine type and adapts transaction handling accordingly.

**System-to-Code Mapping Diagram: Database Layer and Engine Detection**

```mermaid
flowchart TD
    subgraph "NakamaServer"
        [NakamaCore]
        [DBLayer]
    end
    subgraph "DatabaseEngines"
        [PostgreSQL]
        [CockroachDB]
    end
    [NakamaCore] --> [DBLayer]
    [DBLayer] -->|"Auto-detects engine"| [PostgreSQL]
    [DBLayer] -->|"Auto-detects engine"| [CockroachDB]
    [DBLayer] -->|"Uses"| DbConnect["server/db.go:DbConnect()"]
    [DBLayer] -->|"Uses"| MigrationSystem["migrate/migrate.go"]
```
Sources: [server/db.go:42-146](), [migrate/migrate.go:53-102]()

## Database Connection and Configuration

Nakama manages database connections using the `DbConnect` function in `server/db.go`. The process includes parsing the connection URL, resolving the database address via DNS, and establishing connection pools.

**Key Configuration Parameters:**

| Parameter            | Description                          | File Reference |
|----------------------|--------------------------------------|----------------|
| `MaxOpenConns`       | Max open connections                 | [server/db.go:132]() |
| `MaxIdleConns`       | Max idle connections                 | [server/db.go:133]() |
| `ConnMaxLifetimeMs`  | Max connection lifetime (ms)         | [server/db.go:131]() |
| `DnsScanIntervalSec` | DNS scan interval (seconds)          | [server/db.go:149]() |

**Engine Detection and Adaptation**

Nakama determines the database engine by querying `SELECT version()`. If the version string starts with "CockroachDB", the system sets `isCockroach = true`.

**Code-Entity Sequence Diagram: Engine Detection**

```mermaid
sequenceDiagram
    participant "server/db.go:DbConnect()" as DbConnect
    participant "Database"
    DbConnect->>Database: Connect
    DbConnect->>Database: Query ["SELECT version()"]
    Database-->>DbConnect: Return version string
    alt version starts with "CockroachDB"
        DbConnect->>DbConnect: set isCockroach = true
    else PostgreSQL
        DbConnect->>DbConnect: set isCockroach = false
    end
```
Sources: [server/db.go:135-146]()

## Database Schema

Nakama's schema is defined by SQL migration files. The initial schema establishes the foundation for users, storage, and social graphs.

**Main Tables and Their Purposes**

| Table               | Purpose                                 |
|---------------------|-----------------------------------------|
| `users`             | User account information                |
| `user_device`       | Device identifiers and push tokens      |
| `user_edge`         | User social relationships (friends)     |
| `storage`           | Key-value storage for user/game data    |
| `leaderboard`       | Leaderboard and tournament definitions  |
| `leaderboard_record`| Individual scores and rankings          |
| `message`           | Chat and stream message history         |
| `purchase`          | Validated in-app purchase records       |
| `console_user`      | Administrative console credentials      |

For a complete breakdown of tables and relationships, see [Schema](#9.1).

**Schema-to-Code Mapping Diagram: Table Definitions**

```mermaid
flowchart TD
    subgraph "migrate/sql/*.sql"
        Initial["20180103142001_initial_schema.sql"]
        Tournaments["20180805174141-tournaments.sql"]
        Console["20201005180855-console.sql"]
        Purchase["20210416090601-purchase.sql"]
    end
    Initial -->|"Defines"| T1["users"]
    Initial -->|"Defines"| T2["storage"]
    Initial -->|"Defines"| T3["leaderboard"]
    Tournaments -->|"Alters"| T3
    Console -->|"Defines"| T4["console_user"]
    Purchase -->|"Defines"| T5["purchase"]
```
Sources: [migrate/sql/20180103142001_initial_schema.sql:18-158](), [migrate/sql/20180805174141-tournaments.sql:18-31](), [migrate/sql/20201005180855-console.sql:18-45](), [migrate/sql/20210416090601-purchase.sql:20-33]()

## Migrations

Nakama uses an embedded migration system to manage schema evolution. Migrations are stored as SQL files in `migrate/sql/` and are tracked via the `migration_info` table.

**Migration Commands**

| Command   | Description                                 | Function Mapping |
|-----------|---------------------------------------------|------------------|
| `up`      | Apply all pending migrations                | `ms.up()`        |
| `down`    | Revert migrations                           | `ms.down()`      |
| `redo`    | Rollback and reapply latest migration       | `ms.redo()`      |
| `status`  | Show applied and pending migrations         | `ms.status()`    |

On startup, the server calls `Check()` to verify that the database schema matches the expected version for the current binary.

For details on the migration system and creating new migrations, see [Migrations](#9.2).

Sources: [migrate/migrate.go:31-32](), [migrate/migrate.go:53-80](), [migrate/migrate.go:104-152]()

---

# Page: Schema

# Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- migrate/sql/20180103142001_initial_schema.sql
- server/api_group.go
- server/console_group.go
- server/core_authenticate.go
- server/core_friend.go
- server/core_group.go
- server/core_link.go
- server/core_multi.go
- server/core_notification.go
- server/core_storage.go
- server/core_storage_test.go
- server/core_wallet.go
- server/core_wallet_test.go
- server/leaderboard_rank_cache_test.go
- social/social.go

</details>



This page documents the Nakama server's relational database schema, including table structures, relationships, and the mapping between schema entities and code. The schema underpins all persistent data for Nakama features such as user management, social graphs, storage, leaderboards, purchases, and administration.

For details on schema evolution and migration management, see page [9.2].

## Mapping Schema Entities to Code

The Nakama server core logic interacts with the database through a set of "core" functions that execute SQL queries against specific tables.

**Diagram: Schema Table to Code File Mapping**

```mermaid
graph TD
    "users"["users (table)"] -->|"managed by"| "core_authenticate.go"
    "users" -->|"linked in"| "core_link.go"
    "user_edge"["user_edge (table)"] -->|"managed by"| "core_friend.go"
    "notification"["notification (table)"] -->|"managed by"| "core_notification.go"
    "storage"["storage (table)"] -->|"managed by"| "core_storage.go"
    "groups"["groups (table)"] -->|"managed by"| "core_group.go"
    "wallet_ledger"["wallet_ledger (table)"] -->|"managed by"| "core_wallet.go"
    "console_user"["console_user (table)"] -->|"managed by"| "console_user.go"
```

Sources: [server/core_authenticate.go:51-55](), [server/core_storage.go:193-200](), [server/core_group.go:83-106](), [server/core_friend.go:47-49](), [server/core_notification.go:137-142](), [server/core_wallet.go:124-124]()

---

## Database Entity Relationship Diagram

Nakama's schema is implemented in PostgreSQL (or CockroachDB). The relationships are primarily defined by UUID foreign keys referencing the `users` table.

**Diagram: Core Table Relationships**

```mermaid
erDiagram
    "users" {
        UUID id PK
        VARCHAR username
        JSONB metadata
        JSONB wallet
        VARCHAR apple_id
        VARCHAR facebook_id
        VARCHAR google_id
        VARCHAR steam_id
        VARCHAR custom_id
        TIMESTAMPTZ create_time
        TIMESTAMPTZ update_time
        TIMESTAMPTZ disable_time
    }
    "user_edge" {
        UUID source_id PK,FK
        UUID destination_id FK
        SMALLINT state
        BIGINT position
        TIMESTAMPTZ update_time
    }
    "groups" {
        UUID id PK
        UUID creator_id FK
        VARCHAR name
        SMALLINT state
        INT edge_count
        INT max_count
        TIMESTAMPTZ create_time
    }
    "storage" {
        VARCHAR collection PK
        VARCHAR key PK
        UUID user_id PK,FK
        JSONB value
        VARCHAR version
        SMALLINT read
        SMALLINT write
    }
    "notification" {
        UUID id PK
        UUID user_id FK
        VARCHAR subject
        SMALLINT code
        TIMESTAMPTZ create_time
    }
    "wallet_ledger" {
        UUID id PK
        UUID user_id FK
        JSONB changeset
        TIMESTAMPTZ create_time
    }
    "users" ||--o{ "user_edge" : "source"
    "users" ||--o{ "groups" : "creates"
    "users" ||--o{ "storage" : "owns"
    "users" ||--o{ "notification" : "receives"
    "users" ||--o{ "wallet_ledger" : "transactions"
```

Sources: [migrate/sql/20180103142001_initial_schema.sql:18-43](), [migrate/sql/20180103142001_initial_schema.sql:60-72](), [migrate/sql/20180103142001_initial_schema.sql:89-102](), [migrate/sql/20180103142001_initial_schema.sql:158-168]()

---

## Core Tables and Data Models

### Users Table
The `users` table is the central entity. Authentication methods (Apple, Google, Custom, etc.) are stored as unique columns that map external IDs to internal Nakama UUIDs.

- **Authentication Lookup**: `AuthenticateApple` [server/core_authenticate.go:51-55](), `AuthenticateCustom` [server/core_authenticate.go:127-131]().
- **System User**: A special user with UUID `00000000-0000-0000-0000-000000000000` is used for system-generated actions [migrate/sql/20180103142001_initial_schema.sql:46-48]().

### Social Graph (user_edge)
Friendships and blocks are stored in the `user_edge` table. The `state` column defines the relationship type:
- `0`: Friend
- `1`: Invite Sent
- `2`: Invite Received
- `3`: Blocked

The system uses `ListFriends` [server/core_friend.go:188-218]() to query these relationships.

### Storage System
The `storage` table implements a multi-tenant key-value store. 
- **Concurrency**: It uses a `version` column (MD5 hash of the value) for optimistic locking [server/core_storage.go:75-78]().
- **Permissions**: `read` and `write` columns control client access (0: No Access, 1: Owner Only, 2: Public Read) [server/core_storage.go:59-72]().

### Groups
Groups are defined in the `groups` table [server/core_group.go:83-106](). Membership is managed via the same edge system (using a `group_edge` table defined in the initial migration).
- **Permissions**: `groupCheckUserPermission` [server/core_group.go:152-152]() validates if a user can modify group settings.

### Virtual Economy (Wallet)
User balances are stored in a `wallet` JSONB column in the `users` table for fast access. However, every change is audited in the `wallet_ledger` table [server/core_wallet.go:158-170]().
- **Transactionality**: `UpdateWallets` uses `ExecuteInTxPgx` to ensure that balance updates and ledger entries are atomic [server/core_wallet.go:93-109]().

## Data Flow and Persistence

When a client makes a request, the `ApiServer` [server/api_group.go:30-30]() typically invokes a "Core" function. These core functions are responsible for the SQL execution.

**Diagram: Data Flow from API to DB**

```mermaid
sequenceDiagram
    participant C as Client
    participant A as ApiServer
    participant G as core_group.go
    participant D as Database (Postgres)

    C->>A: CreateGroupRequest
    A->>G: CreateGroup(ctx, db, userID, name, ...)
    G->>D: BEGIN TRANSACTION
    G->>D: INSERT INTO groups (...) RETURNING id
    G->>G: groupAddUser(ctx, tx, groupID, userID, role=0)
    G->>D: INSERT INTO group_edge (...)
    G->>D: COMMIT
    D-->>G: Success
    G-->>A: *api.Group
    A-->>C: Group Response
```

Sources: [server/api_group.go:69-69](), [server/core_group.go:110-136]()

## Schema Metadata and Indexes

To ensure performance at scale, Nakama defines several specific indexes:
- **Storage**: `collection_read_key_user_id_idx` facilitates fast listing of public objects [migrate/sql/20180103142001_initial_schema.sql:104-104]().
- **Leaderboards**: Records are indexed by `leaderboard_id`, `expiry_time`, and `score` to allow rapid ranking [migrate/sql/20180103142001_initial_schema.sql:141-141]().
- **Notifications**: Indexed by `user_id` and `create_time` for chronological retrieval [migrate/sql/20180103142001_initial_schema.sql:75-77]().

Sources: [migrate/sql/20180103142001_initial_schema.sql:17-212]()

---

# Page: Migrations

# Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- console/ui.go
- migrate/migrate.go
- migrate/sql/20180805174141-tournaments.sql
- migrate/sql/20201005180855-console.sql
- migrate/sql/20210416090601-purchase.sql
- migrate/sql/20230222172540-purchases-not-null-uid-1.sql
- migrate/sql/20230222172540-purchases-not-null-uid-2.sql
- migrate/sql/20250926112031-console-fine-grained-acl.sql
- migrate/sql/20260319134532-add-display-name-index.sql
- server/db.go
- server/logger.go

</details>



This page documents Nakama's database migration system, which manages schema creation and evolution. Migrations ensure that the database schema is consistent and compatible with the running Nakama server version.

## Overview

Nakama uses a migration system to apply, revert, and track schema changes in a controlled and repeatable way. This system is critical for maintaining compatibility between the server and the underlying database, especially as Nakama evolves across versions.

### Migration System and Code Entities

```mermaid
flowchart TD
    subgraph "MigrationSystem"
        MigrateCmd["nakama migrate [subcommand]"]
        migrationService["migrationService (migrate/migrate.go)"]
        sqlMigrateFS["sqlMigrateFS (embedded SQL)"]
        sqlmigrate["sqlmigrate (github.com/heroiclabs/sql-migrate)"]
    end
    subgraph "Database"
        migration_info["migration_info (table)"]
        DBSchema["Database Schema"]
    end

    MigrateCmd --> migrationService
    migrationService --> sqlMigrateFS
    migrationService --> sqlmigrate
    migrationService --> migration_info
    sqlMigrateFS --> sqlmigrate
    sqlmigrate --> migration_info
    migrationService -->|applies| DBSchema
    migrationService -->|reverts| DBSchema
```
Sources: [migrate/migrate.go:12-152](), [migrate/migrate.go:31-34]()

## Migration Architecture

Nakama's migration system is implemented in Go and leverages the `sql-migrate` library. Migration files are embedded into the server binary using Go's `embed.FS`, ensuring that all required migrations are always available at runtime.

### Code-to-Concept Mapping

```mermaid
flowchart TD
    subgraph "CodeEntities"
        ms["migrationService (migrate/migrate.go)"]
        ms -->|"up()"| up["up(ctx, logger, db)"]
        ms -->|"down()"| down["down(ctx, logger, db)"]
        ms -->|"redo()"| redo["redo(ctx, logger, db)"]
        ms -->|"status()"| status["status(ctx, logger, db)"]
        ms -->|"parseParams()"| parse["parseParams(logger, cmd, loggerFormat)"]
        ms -->|"runMigration()"| run["runMigration(ctx, logger, db)"]
        
        fs["sqlMigrateFS (migrate/migrate.go)"] -->|"Embedded SQL"| sql["migrate/sql/*.sql"]
        
        sqlm["sqlmigrate (external)"]
        sqlm -->|"FindMigrations()"| find["FindMigrations()"]
        sqlm -->|"ExecMax()"| exec["ExecMax()"]
        sqlm -->|"GetMigrationRecords()"| get["GetMigrationRecords()"]
    end
    ms --> fs
    ms --> sqlm
```
Sources: [migrate/migrate.go:35-233]()

## Migration Table

Applied migrations are tracked in the `migration_info` table. This table records the history of schema changes applied to the specific database instance.

| Column | Description |
| :--- | :--- |
| `id` | Migration ID (typically the filename timestamp and name) |
| `applied_at` | Timestamp when the migration was successfully executed |

This tracking enables Nakama to determine which migrations are pending, applied, or unknown.

Sources: [migrate/migrate.go:31-34](), [migrate/migrate.go:39-44]()

## Migration Commands

Nakama exposes migration commands via the CLI. Each command is mapped to a method in the `migrationService` struct.

| Command | Description | Code Entry Point |
| :--- | :--- | :--- |
| `up` | Apply pending migrations | `[migrate/migrate.go:104-117]()` |
| `down` | Revert applied migrations | `[migrate/migrate.go:119-132]()` |
| `redo` | Revert and reapply the most recent migration | `[migrate/migrate.go:134-152]()` |
| `status` | Show migration status | `[migrate/migrate.go:154-200]()` |

### "up" Command

Applies all pending migrations, or up to a specified limit. It calls `sqlmigrate.ExecMax` with the `sqlmigrate.Up` direction [migrate/migrate.go:111-111]().

```mermaid
sequenceDiagram
    participant "CLI" as "nakama migrate up"
    participant "ms" as "migrationService.up"
    participant "sqlm" as "sqlmigrate.ExecMax"
    participant "DB" as "PostgreSQL/CockroachDB"
    "CLI"->>"ms": "Run"
    "ms"->>"sqlm": "Apply migrations (limit, Up)"
    "sqlm"->>"DB": "Execute SQL (+migrate Up)"
    "DB"-->>"sqlm": "Result"
    "sqlm"-->>"ms": "Applied count"
    "ms"-->>"CLI": "Report success/failure"
```
Sources: [migrate/migrate.go:104-117]()

### "down" Command

Reverts the most recent migration, or up to a specified limit. It uses `sqlmigrate.Down` to trigger the revert logic [migrate/migrate.go:126-126]().

```mermaid
sequenceDiagram
    participant "CLI" as "nakama migrate down"
    participant "ms" as "migrationService.down"
    participant "sqlm" as "sqlmigrate.ExecMax"
    participant "DB" as "PostgreSQL/CockroachDB"
    "CLI"->>"ms": "Run"
    "ms"->>"sqlm": "Revert migrations (limit, Down)"
    "sqlm"->>"DB": "Execute SQL (+migrate Down)"
    "DB"-->>"sqlm": "Result"
    "sqlm"-->>"ms": "Reverted count"
    "ms"-->>"CLI": "Report success/failure"
```
Sources: [migrate/migrate.go:119-132]()

### "redo" Command

Reverts and reapplies the most recent migration. It sequentially calls `ExecMax` with `Down` and then `Up`, both with a limit of 1 [migrate/migrate.go:141-147]().

Sources: [migrate/migrate.go:134-152]()

### "status" Command

Displays the status of all migrations, including which have been applied and when. It compares the local embedded migration files against the records in the `migration_info` table [migrate/migrate.go:159-167]().

Sources: [migrate/migrate.go:154-200]()

## Database Check at Startup

On server startup, Nakama checks the database schema version against the expected set of migrations via `migrate.Check` [migrate/migrate.go:53-53](). If the schema is outdated, the server will log a fatal error and refuse to start [migrate/migrate.go:74-75]().

```mermaid
sequenceDiagram
    participant "Server" as "Nakama Server"
    participant "Check" as "migrate.Check"
    participant "sqlm" as "sqlmigrate"
    participant "DB" as "Database"
    "Server"->>"Check": "Initialize DB Connection"
    "Check"->>"sqlm": "GetMigrationRecords(ctx, db)"
    "sqlm"->>"DB": "SELECT * FROM migration_info"
    "DB"-->>"sqlm": "Applied Records"
    "Check"->>"Check": "Compare count vs embedded migrations"
    alt "Count mismatch (Outdated)"
        "Check"-->>"Server": "Fatal: DB schema outdated"
    else "Count mismatch (Newer)"
        "Check"-->>"Server": "Warn: DB schema newer"
    else "Match"
        "Check"-->>"Server": "Success"
    end
```
Sources: [migrate/migrate.go:53-80]()

## Migration File Structure

Migration files are stored as SQL scripts in `migrate/sql/` and embedded into the Nakama binary [migrate/migrate.go:36-37](). Each file uses special annotations to separate the application and reversion logic.

*   `-- +migrate Up`: SQL statements to apply the change.
*   `-- +migrate Down`: SQL statements to revert the change.

### Example Migration Content
Migrations often include complex logic to handle differences between database providers, such as CockroachDB transaction limitations [migrate/sql/20250926112031-console-fine-grained-acl.sql:20-21]().

| Feature | Example SQL File |
| :--- | :--- |
| Tournaments | `[migrate/sql/20180805174141-tournaments.sql:1-56]()` |
| Console Users | `[migrate/sql/20201005180855-console.sql:18-30]()` |
| Concurrent Indexing | `[migrate/sql/20260319134532-add-display-name-index.sql:1-27]()` |

Sources: [migrate/migrate.go:36-37](), [migrate/sql/20180805174141-tournaments.sql:17-38]()

## Running Migrations

To manage migrations, use the Nakama CLI:

```bash
# Apply all pending migrations
nakama migrate up

# Revert the last 2 migrations
nakama migrate down --limit 2

# Check current status
nakama migrate status
```

The migration system also handles database creation. If the specified database does not exist, Nakama can attempt to create it during the connection process if the `create` flag is passed to `DbConnect` [server/db.go:80-114]().

Sources: [migrate/migrate.go:82-102](), [server/db.go:42-114]()

## Technical Implementation

*   **Logging**: Migrations support different logging formats, including `JSON` and `Stackdriver`, configured via `parseParams` [migrate/migrate.go:215-224]().
*   **Driver**: Uses `pgx/v5` as the underlying driver for PostgreSQL and CockroachDB compatibility [migrate/migrate.go:24-28]().
*   **Safety**: The `Check` function ensures the server does not run against an incompatible schema, preventing runtime data corruption or crashes [migrate/migrate.go:73-78]().

Sources: [migrate/migrate.go:12-233](), [server/db.go:140-145]()

## Conclusion

The migration system in Nakama provides a reliable way to manage database schema changes. It ensures that all Nakama instances maintain consistent database schemas and provides tools for administrators to apply, revert, and check the status of migrations.

For information about the database schema itself, see Schema.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/Dockerfile
- build/Dockerfile.dsym
- build/Dockerfile.local
- build/pluginbuilder/Dockerfile
- docker-compose-postgres.yml
- docker-compose-tests.yml
- docker-compose.yml

</details>



This page documents deployment strategies for Nakama, focusing on containerized and orchestrated environments. It covers Docker images, Docker Compose orchestration, database integration, plugin build environments, and production considerations. For server configuration, see page [2.1].

## Deployment Overview

Nakama is distributed as Docker images and is designed to run alongside a supported database (CockroachDB or PostgreSQL). Docker-based deployment is recommended for both development and production.

### Supported Deployment Modes

```mermaid
flowchart TB
    subgraph "DeploymentModes"
        DockerSingle["Docker Container"]
        DockerCompose["Docker Compose"]
        Kubernetes["Kubernetes (external)"]
    end

    subgraph "DatabaseBackends"
        CockroachDB["CockroachDB"]
        PostgreSQL["PostgreSQL"]
    end

    DockerSingle --> Nakama["nakama"]
    DockerCompose --> Nakama
    Kubernetes --> Nakama

    Nakama --> CockroachDB["cockroachdb/cockroach"]
    Nakama --> PostgreSQL["postgres"]
```

Sources: [docker-compose.yml:1-76](), [docker-compose-postgres.yml:1-53]()

## Docker Deployment

Nakama is distributed as Docker images via Docker Hub and the Heroic Labs registry. The images are based on Debian and include the full Nakama server. For details, see [Docker](#10.1).

### Official Docker Images

| Image | Description |
|-------|-------------|
| `heroiclabs/nakama` | Standard Nakama server image |
| `registry.heroiclabs.com/heroiclabs/nakama` | Alternative registry for the standard image |
| `heroiclabs/nakama-pluginbuilder` | Go plugin build environment |

### Container Ports

The Nakama container exposes the following ports:

| Port  | Purpose         |
|-------|-----------------|
| 7349  | gRPC API        |
| 7350  | HTTP API        |
| 7351  | Console UI      |

### Container and Code Entity Mapping

**Diagram: Nakama Container and Code Entities**

```mermaid
flowchart LR
    subgraph "NakamaContainer"
        NakamaBinary["/nakama/nakama (binary)"]
        DataVolume["/nakama/data (volume)"]
    end

    Client1["Game Client"] --> HttpApi["HTTP API (port 7350)"]
    Client2["Game Client"] --> GrpcApi["gRPC API (port 7349)"]
    Admin["Admin User"] --> Console["Console UI (port 7351)"]

    HttpApi --> NakamaBinary
    GrpcApi --> NakamaBinary
    Console --> NakamaBinary

    NakamaBinary <--> DataVolume
    NakamaBinary --> Database[("Database (CockroachDB/PostgreSQL)")]
```

Sources: [build/Dockerfile:58-61]()

### Docker Image Build Process

The Nakama Docker image uses a multi-stage build:

1. **Builder stage**: Compiles the Nakama binary from source using Go `1.26.3-bookworm`.
2. **Runtime stage**: Copies the binary into a minimal `debian:bookworm-slim` image.

The image includes a health check using the `nakama healthcheck` command.

Sources: [build/Dockerfile:18-65](), [build/Dockerfile.dsym:15-62]()

## Docker Compose Deployment

Docker Compose is recommended for orchestrating Nakama with its database and optional monitoring. For details, see [Docker Compose](#10.2).

### CockroachDB Example

The default `docker-compose.yml` uses CockroachDB and Prometheus:

**Diagram: docker-compose.yml Service Relationships**

```mermaid
flowchart TB
    subgraph "docker-compose.yml"
        CockroachDB["cockroachdb (service)"]
        CRDBData["data (volume)"]
        Nakama["nakama (service)"]
        NakamaData["/nakama/data (volume)"]
        Prometheus["prometheus (service)"]
    end

    Nakama -- "SQL (root@cockroachdb:26257)" --> CockroachDB
    CockroachDB <--> CRDBData
    Nakama <--> NakamaData
    Nakama -- "Prometheus metrics (9100)" --> Prometheus
    Prometheus -- "scrape_configs.nakama" --> Nakama

    Client["Game Client"] -- "API (7350/7349)" --> Nakama
```

- CockroachDB runs as a single node with persistent storage.
- Nakama mounts the local directory as `/nakama/data`.
- Prometheus scrapes Nakama metrics via `metrics.prometheus_port 9100`.

Sources: [docker-compose.yml:1-76]()

### PostgreSQL Example

The `docker-compose-postgres.yml` provides a PostgreSQL-based setup:

**Diagram: docker-compose-postgres.yml Service Relationships**

```mermaid
flowchart TB
    subgraph "docker-compose-postgres.yml"
        PostgreSQL["postgres (service)"]
        PgData["data (volume)"]
        Nakama["nakama (service)"]
        NakamaData["/nakama/data (volume)"]
    end

    Nakama -- "SQL (postgres:localdb@postgres:5432/nakama)" --> PostgreSQL
    PostgreSQL <--> PgData
    Nakama <--> NakamaData

    Client["Game Client"] -- "API (7350/7349)" --> Nakama
```

Sources: [docker-compose-postgres.yml:1-53]()

### Configuration via Entrypoint

Compose files configure Nakama using the `entrypoint` to perform migrations and set runtime flags:

- `migrate up`: Runs database migrations before starting the server.
- `--database.address`: Connection string for the DB backend.
- `--logger.level`: Verbosity of server logs.

Sources: [docker-compose.yml:21-26](), [docker-compose-postgres.yml:24-29]()

## Plugin Build Environment

For building Go plugins for Nakama's runtime, use the `heroiclabs/nakama-pluginbuilder` Docker image. This image provides the correct Go toolchain and dependencies for plugin compatibility.

**Diagram: Plugin Build and Load Flow with Code Entities**

```mermaid
flowchart LR
    subgraph "PluginBuild"
        PluginSource["Go source code (*.go)"]
        PluginBuilder["heroiclabs/nakama-pluginbuilder (Docker)"]
        GoCompiler["go build -buildmode=plugin"]
        PluginSO["plugin .so file"]
    end

    subgraph "NakamaServer"
        NakamaBinary["/nakama/nakama"]
        PluginLoader["Go runtime loader"]
    end

    PluginSource --> PluginBuilder
    PluginBuilder --> GoCompiler
    GoCompiler --> PluginSO
    PluginSO --> NakamaBinary
    NakamaBinary --> PluginLoader
```

- The plugin builder image uses `CGO_ENABLED=1` to support shared object compilation.
- Plugins must be built with the same Go version and OS/arch as the Nakama server image to avoid ABI mismatches.

Sources: [build/pluginbuilder/Dockerfile:18-44]()

## Testing Deployment

A dedicated Docker Compose file (`docker-compose-tests.yml`) is provided for integration and unit testing. It sets up:

- A PostgreSQL database (`db`)
- A Nakama server instance (`nakama`)
- A Go test runner container (`test`) using `golang:1.26.3`

**Diagram: Test Environment Service and Code Mapping**

```mermaid
flowchart TB
    subgraph "docker-compose-tests.yml"
        DB["db (PostgreSQL)"]
        Nakama["nakama (built from build/Dockerfile)"]
        TestRunner["test (golang:1.26.3)"]
    end

    TestRunner -- "go test ./..." --> Nakama
    TestRunner -- "TEST_DB_URL" --> DB
    Nakama -- "--database.address" --> DB
```

Sources: [docker-compose-tests.yml:1-67]()

## Production Deployment Considerations

### High Availability
- Use a clustered database (CockroachDB or PostgreSQL with replication).
- Deploy multiple Nakama instances behind a load balancer.
- Ensure all Nakama instances share the same database and configuration.

### Monitoring
- Nakama exposes Prometheus metrics on a configurable port (default `9100` in compose).
- The `docker-compose.yml` includes a Prometheus configuration to scrape the `/` path on the Nakama metrics port.

Sources: [docker-compose.yml:51-74]()

### Debugging Deployments
For debugging issues in production, a special Docker image with debug symbols (`Dockerfile.dsym`) is available. This image uses `-gcflags "all=-N -l"` to disable optimizations and inlining, facilitating easier stack trace analysis and debugging.

Sources: [build/Dockerfile.dsym:15-62]()

---

# Page: Docker

# Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/Dockerfile
- build/Dockerfile.dsym
- build/Dockerfile.local
- build/README.md
- build/do-marketplace/README.md
- build/do-marketplace/files/etc/systemd/system/nakama.service
- build/do-marketplace/files/etc/update-motd.d/99-one-click
- build/do-marketplace/files/var/lib/cloud/scripts/per-instance/001_onboot
- build/do-marketplace/marketplace-image.json
- build/do-marketplace/scripts/01-test
- build/do-marketplace/scripts/90-cleanup.sh
- build/do-marketplace/scripts/99-img_check.sh
- build/pluginbuilder/Dockerfile
- docker-compose-tests.yml

</details>



## Purpose and Scope

This page documents the Docker containerization of the Nakama server. It covers the official Docker images, their multi-stage build process, configuration, and the specialized builder environments. Nakama uses Docker to provide consistent environments for development, testing, and production deployments.

For multi-container orchestration and development environments, see Docker Compose.

Sources: [build/Dockerfile:1-13](), [build/pluginbuilder/Dockerfile:1-13](), [build/Dockerfile.dsym:1-13]()

## Official Docker Images

Nakama maintains several Docker image variants to support different stages of the software development lifecycle:

| Image | Purpose | Base OS |
|-------|---------|---------|
| `heroiclabs/nakama` | Production-ready server binary. | `debian:bookworm-slim` |
| `heroiclabs/nakama-dsym` | Server binary with debug symbols enabled for profiling/debugging. | `debian:bookworm-slim` |
| `heroiclabs/nakama-pluginbuilder` | Specialized environment for compiling Go runtime plugins. | `golang:1.26.3-bookworm` |

### Docker Image Architecture

**Diagram: Nakama Docker Images and Code Entities**

```mermaid
graph TD
    subgraph "NakamaDockerImages"
        NakamaImage["\"heroiclabs/nakama\""] --> NakamaBinary["\"/nakama/nakama\" binary"]
        NakamaImage --> HealthcheckCmd["\"/nakama/nakama healthcheck\""]
        NakamaImage --> ExposedPorts["\"Ports: 7349, 7350, 7351\""]
        PluginBuilderImage["\"heroiclabs/nakama-pluginbuilder\""] --> GoToolchain["\"go\" entrypoint"]
        PluginBuilderImage --> BuildArgs["\"CGO_ENABLED=1\""]
        DebugImage["\"heroiclabs/nakama-dsym\""] --> DebugFlags["\"-gcflags all=-N -l\""]
    end
    NakamaBinary -.-> ["build/Dockerfile"] 
    PluginBuilderImage -.-> ["build/pluginbuilder/Dockerfile"]
    DebugImage -.-> ["build/Dockerfile.dsym"]
```

Sources: [build/Dockerfile:38-61](), [build/pluginbuilder/Dockerfile:18-43](), [build/Dockerfile.dsym:35-58]()

## Nakama Server Image

The primary Nakama server image is built using a multi-stage Dockerfile to ensure the final artifact is minimal and secure.

### Multi-Stage Build Process

**Diagram: Nakama Server Dockerfile Build Stages and Code Entities**

```mermaid
graph TD
    subgraph "BuilderStage"
        BuilderBase["\"FROM golang:1.26.3-bookworm\""] --> InstallDeps["\"apt-get install gcc libc6-dev\""]
        InstallDeps --> WorkdirSet["\"WORKDIR /go/build/nakama\""]
        WorkdirSet --> CopySource["\"COPY . .\""]
        CopySource --> GoBuild["\"go build -o /go/build-out/nakama\""]
    end
    subgraph "FinalImage"
        FinalBase["\"FROM debian:bookworm-slim\""] --> MkdirModules["\"mkdir -p /nakama/data/modules\""]
        MkdirModules --> InstallRuntimeDeps["\"apt-get install tini ca-certificates tzdata\""]
        InstallRuntimeDeps --> WorkdirFinal["\"WORKDIR /nakama/\""]
        WorkdirFinal --> CopyBinary["\"COPY --from=builder /go/build-out/nakama\""]
        CopyBinary --> ExposePorts["\"EXPOSE 7349 7350 7351\""]
        ExposePorts --> Entrypoint["\"ENTRYPOINT [tini, --, /nakama/nakama]\""]
    end
    GoBuild --> CopyBinary
```

- **Builder Stage** ([build/Dockerfile:18-36]()):
  - Uses `golang:1.26.3-bookworm` as the base.
  - Sets `CGO_ENABLED=1` to support native extensions.
  - Executes `go build` with specific `ldflags` to inject the version and commit ID ([build/Dockerfile:36]()).
- **Final Stage** ([build/Dockerfile:38-61]()):
  - Uses `debian:bookworm-slim` to reduce the attack surface and image size.
  - Includes `tini` as an init zombie reaper for proper signal handling ([build/Dockerfile:53]()).
  - Creates the `/nakama/data/modules` directory for runtime logic ([build/Dockerfile:50]()).

Sources: [build/Dockerfile:18-61](), [build/Dockerfile.local:17-53]()

### Exposed Ports and Healthcheck

The container exposes three critical ports for communication:
- `7349`: gRPC API.
- `7350`: HTTP/REST API and WebSockets.
- `7351`: Nakama Console (Admin UI).

The image includes a native healthcheck using the Nakama binary itself:
`HEALTHCHECK --interval=30s --timeout=10s CMD /nakama/nakama healthcheck || exit 1`

Sources: [build/Dockerfile:59-64]()

## Plugin Builder Image

The `nakama-pluginbuilder` image provides a pre-configured Go environment that matches the exact compiler version and settings used to build the official Nakama binary. This is essential because Go plugins require an exact match of the toolchain and certain dependencies to load successfully.

- **Environment**: It sets `CGO_ENABLED=1` and installs `gcc` and `libc6-dev` ([build/pluginbuilder/Dockerfile:32-37]()).
- **Entrypoint**: The entrypoint is set to `go` ([build/pluginbuilder/Dockerfile:43]()), allowing it to be used as a drop-in replacement for the local `go` command in build scripts.

Sources: [build/pluginbuilder/Dockerfile:18-43]()

## Debug Symbols Image (dSYM)

For environments requiring deep inspection (e.g., using `pprof` or `gdb`), the `Dockerfile.dsym` variant is used.

- **Compiler Flags**: Unlike the standard build which uses `-s -w` to strip symbols, this variant uses `-gcflags "all=-N -l"` to disable optimizations and inlining ([build/Dockerfile.dsym:33]()).
- **Binary**: The resulting binary is significantly larger but provides full stack traces and variable inspection capabilities.

Sources: [build/Dockerfile.dsym:15-33]()

## Continuous Integration and Release

The build process is automated using `docker buildx` to support multi-platform images (specifically `linux/amd64` and `linux/arm64`).

- **Cross-Compilation**: The project uses `xgo` for cross-compiling binaries for Darwin, Linux, and Windows ([build/README.md:42]()).
- **Multi-Arch Builds**: The release script uses `docker buildx build --platform linux/amd64,linux/arm64` to create manifest lists for the container registry ([build/README.md:80]()).

Sources: [build/README.md:39-80]()

## Testing with Docker

Nakama uses Docker Compose to orchestrate integration tests. The `docker-compose-tests.yml` file defines a `test` service that runs the Go test suite against a live Nakama and PostgreSQL instance.

- **Service Dependencies**: The `test` service depends on both the `db` and `nakama` services being healthy ([docker-compose-tests.yml:55-59]()).
- **Environment**: It sets `GODEBUG=netdns=cgo` and provides the `TEST_DB_URL` to the test runner ([docker-compose-tests.yml:48-49]()).

Sources: [docker-compose-tests.yml:42-60]()

## Conclusion

The Docker infrastructure for Nakama is designed to support the full lifecycle of a game backend, from the initial compilation of Go plugins using the `pluginbuilder` to production deployment of the `slim` server image. By utilizing multi-stage builds and standardizing on `debian:bookworm`, Nakama ensures that deployments are both portable and performant.

Sources: [build/Dockerfile](), [build/pluginbuilder/Dockerfile](), [build/README.md]()

---

# Page: Docker Compose

# Docker Compose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/Dockerfile
- build/Dockerfile.dsym
- build/Dockerfile.local
- build/pluginbuilder/Dockerfile
- docker-compose-postgres.yml
- docker-compose-tests.yml
- docker-compose.yml

</details>



## Purpose and Scope

This document explains how to orchestrate Nakama and its dependencies using Docker Compose. It covers the structure and function of the provided Compose files, the relationship between services, and how these map to code entities and deployment scenarios. For details on individual Docker images and containerization, see page 10.1.

Sources: [docker-compose.yml:1-77](), [docker-compose-postgres.yml:1-53]()

## Overview of Docker Compose in Nakama

Docker Compose is used to define and run multi-container Nakama environments. The repository provides Compose files for different database backends and development scenarios.

### Diagram: Mapping Compose Files to Service Topology

```mermaid
flowchart TB
    subgraph "NakamaDockerComposeFiles"
        direction TB
        "docker-compose.yml"["docker-compose.yml"] -->|"CockroachDB, Nakama, Prometheus"| "CockroachStack"
        "docker-compose-postgres.yml"["docker-compose-postgres.yml"] -->|"PostgreSQL, Nakama"| "PostgresStack"
        "docker-compose-tests.yml"["docker-compose-tests.yml"] -->|"PostgreSQL, Nakama, TestRunner"| "TestStack"
    end
    subgraph "CockroachStack"
        "cockroachdb"["cockroachdb (service)"] <--> "nakama_cr"["nakama (service)"]
        "nakama_cr" <--> "prometheus"["prometheus (service)"]
    end
    subgraph "PostgresStack"
        "postgres"["postgres (service)"] <--> "nakama_pg"["nakama (service)"]
    end
    subgraph "TestStack"
        "db_test"["db (service)"] <--> "nakama_test"["nakama (service)"]
        "nakama_test" <--> "test_runner"["test (service)"]
    end
```

This diagram shows the relationship between Compose files and the services they define. Each service corresponds to a section in the Compose YAML and is referenced by name in the codebase and configuration.

Sources: [docker-compose.yml:1-77](), [docker-compose-postgres.yml:1-53](), [docker-compose-tests.yml:1-67]()

### Diagram: Nakama Service Entrypoint and Migration Flow

```mermaid
flowchart TB
    "nakama_service"["nakama (service)"] -->|"entrypoint: /bin/sh -ecx"| "migrate_up"["/nakama/nakama migrate up"]
    "migrate_up" -->|"--database.address"| "db_service"["cockroachdb or postgres"]
    "migrate_up" -->|"then exec"| "nakama_binary"["/nakama/nakama"]
    "nakama_binary" -->|"--database.address"| "db_service"
```

This diagram illustrates the startup sequence for the Nakama service, showing the explicit migration step before the main server process starts. The `--database.address` parameter is set according to the selected database backend.

Sources: [docker-compose.yml:21-26](), [docker-compose-postgres.yml:24-29]()

## Default Setup with CockroachDB

The default Compose file (`docker-compose.yml`) provisions three services: `cockroachdb`, `nakama`, and `prometheus`.

### Diagram: Service-to-Code Mapping for CockroachDB Setup

```mermaid
flowchart TB
    subgraph "docker-compose.yml"
        "cockroachdb"["cockroachdb (service)"] -->|"--database.address root@cockroachdb:26257"| "nakama"["nakama (service)"]
        "nakama" -->|"--metrics.prometheus_port 9100"| "prometheus"["prometheus (service)"]
    end
    "cockroachdb" -.->|"Healthcheck: curl /health"| "nakama"
    "nakama" -.->|"Healthcheck: /nakama/nakama healthcheck"| "prometheus"
```

#### Service Configuration Details

| Service      | Image/Entrypoint | Key Ports | Volumes | Healthcheck | Code/Config Reference |
|--------------|------------------|-----------|---------|-------------|----------------------|
| cockroachdb  | cockroachdb/cockroach:latest-v24.1, `start-single-node --insecure` | 26257, 8080 | data:/var/lib/cockroach | curl /health | [docker-compose.yml:2-18]() |
| nakama       | registry.heroiclabs.com/heroiclabs/nakama:3.37.0, runs `nakama migrate up` then `nakama` | 7349, 7350, 7351, 9100 | ./:/nakama/data | /nakama/nakama healthcheck | [docker-compose.yml:19-50]() |
| prometheus   | prom/prometheus, custom prometheus.yml | 9090 | none | n/a | [docker-compose.yml:51-74]() |

- The Nakama service runs migrations before starting the server [docker-compose.yml:25]().
- The Prometheus service is configured to scrape Nakama metrics at port 9100 [docker-compose.yml:69]().

Sources: [docker-compose.yml:1-77]()

### Nakama Service Parameters

The Nakama container is started with the following command:

```bash
/nakama/nakama --name nakama1 --database.address root@cockroachdb:26257 --logger.level DEBUG --session.token_expiry_sec 7200 --metrics.prometheus_port 9100
```

- `--name nakama1`: Sets the server node name [docker-compose.yml:26]().
- `--database.address root@cockroachdb:26257`: Connects to CockroachDB [docker-compose.yml:26]().
- `--logger.level DEBUG`: Enables debug logging [docker-compose.yml:26]().
- `--session.token_expiry_sec 7200`: Sets session token expiry to 2 hours [docker-compose.yml:26]().
- `--metrics.prometheus_port 9100`: Exposes Prometheus metrics [docker-compose.yml:26]().

Sources: [docker-compose.yml:21-26]()

## PostgreSQL Alternative

The `docker-compose-postgres.yml` file provides a Nakama + PostgreSQL stack.

### Diagram: Service-to-Code Mapping for PostgreSQL Setup

```mermaid
flowchart TB
    subgraph "docker-compose-postgres.yml"
        "postgres"["postgres (service)"] -->|"--database.address postgres:localdb@postgres:5432/nakama"| "nakama_pg"["nakama (service)"]
    end
    "postgres" -.->|"Healthcheck: pg_isready"| "nakama_pg"
    "nakama_pg" -.->|"Healthcheck: /nakama/nakama healthcheck"| "postgres"
```

#### Service Configuration Details

| Service   | Image/Entrypoint | Key Ports | Volumes | Healthcheck | Code/Config Reference |
|-----------|------------------|-----------|---------|-------------|----------------------|
| postgres  | postgres:16.8-alpine | 5432, 8080 | data:/var/lib/postgresql/data | pg_isready | [docker-compose-postgres.yml:2-20]() |
| nakama    | registry.heroiclabs.com/heroiclabs/nakama:3.37.0, runs `nakama migrate up` then `nakama` | 7349, 7350, 7351 | ./:/nakama/data | /nakama/nakama healthcheck | [docker-compose-postgres.yml:21-50]() |

- The Nakama service uses a PostgreSQL-specific connection string [docker-compose-postgres.yml:28-29]().
- The restart policy is set to `always` for Nakama in this configuration [docker-compose-postgres.yml:30]().

Sources: [docker-compose-postgres.yml:1-53]()

## Testing Environment

The `docker-compose-tests.yml` file is used for running the Nakama test suite in a containerized environment.

### Diagram: Code Entity Mapping for Test Suite

```mermaid
flowchart TB
    subgraph "docker-compose-tests.yml"
        "db_srv"["db (service)"]
        "nakama_srv"["nakama (service)"]
        "test_srv"["test (service)"]
    end
    "test_srv" -->|"TEST_DB_URL"| "db_srv"
    "test_srv" -->|"go test ./..."| "Nakama Source"
    "nakama_srv" -->|"migrate up"| "db_srv"
    
    "test_srv" -.->|"depends_on: healthy"| "nakama_srv"
    "nakama_srv" -.->|"depends_on: healthy"| "db_srv"
```

- **db**: Runs PostgreSQL 16.8-alpine with `max_connections=1000` [docker-compose-tests.yml:2-16]().
- **nakama**: Built from local context using `build/Dockerfile` [docker-compose-tests.yml:18-40]().
- **test**: Uses `golang:1.26.3` image to run `go test -vet=off -v -race ./...` [docker-compose-tests.yml:42-60]().

Sources: [docker-compose-tests.yml:1-67]()

## Deployment and Customization

### Custom Module Development

The volume mapping in Compose files:

```yaml
volumes:
  - ./:/nakama/data
```

This allows developers to mount the local directory into the container at `/nakama/data` [docker-compose.yml:36](). Nakama automatically looks for modules in `/nakama/data/modules` as defined in the Dockerfile [build/Dockerfile:50]().

### Port Exposure and Service Communication

| Service      | Port  | Purpose                | Source |
|--------------|-------|------------------------|--------|
| nakama       | 7349  | gRPC API               | [build/Dockerfile:59]() |
| nakama       | 7350  | HTTP API / WebSocket   | [build/Dockerfile:59]() |
| nakama       | 7351  | Console API            | [build/Dockerfile:59]() |
| nakama       | 9100  | Prometheus metrics     | [docker-compose.yml:41]() |
| cockroachdb  | 26257 | SQL interface          | [docker-compose.yml:12]() |
| cockroachdb  | 8080  | Admin UI               | [docker-compose.yml:13]() |
| postgres     | 5432  | SQL interface          | [docker-compose-postgres.yml:14]() |
| prometheus   | 9090  | Prometheus UI          | [docker-compose.yml:74]() |

### Health Checks

Compose files use health checks to coordinate service startup sequence via `depends_on` conditions [docker-compose.yml:30-34]().

| Service      | Healthcheck Command | Source |
|--------------|--------------------|--------|
| cockroachdb  | `curl -f http://localhost:8080/health?ready=1` | [docker-compose.yml:15]() |
| postgres     | `pg_isready -U postgres -d nakama` | [docker-compose-postgres.yml:17]() |
| nakama       | `/nakama/nakama healthcheck` | [build/Dockerfile:64]() |

Sources: [docker-compose.yml:1-77](), [docker-compose-postgres.yml:1-53](), [build/Dockerfile:63-64]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- go.mod
- go.sum
- internal/satori/satori.go
- internal/satori/satori_test.go
- sample_go_module/sample.go
- vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go
- vendor/modules.txt

</details>



This page provides technical guidance for developers working with Nakama, including how to set up a development environment, build and test the server, and extend its functionality. For details on writing custom server logic, see [Runtime Environment](#3) and [Extending Nakama](#11.2).

## Development Environment Setup

To develop or contribute to Nakama, you will need:

- Go toolchain (version 1.26.3 or later recommended) [go.mod:3]()
- Docker and Docker Compose (for integration testing and containerized builds)
- Git (for version control)

### Development Workflow

The typical workflow for Nakama development involves cloning the repository, building from source, and running the included test suite.

```mermaid
flowchart TD
    "CloneRepo[\"git clone heroiclabs/nakama\"]" --> "SetupEnv[\"Install Go 1.26.3+\"]"
    "SetupEnv" --> "BuildSource[\"go build -mod=vendor\"]"
    "BuildSource" --> "RunTests[\"go test ./...\"]"
    "RunTests" --> "ImplementChanges[\"Edit Go/Lua/JS Code\"]"
    "ImplementChanges" --> "TestChanges[\"Re-run Tests\"]"
    "TestChanges" --> "SubmitPR[\"Submit Pull Request\"]"
```

Sources: [go.mod:1-3](), [vendor/modules.txt:1-10]()

## Core Codebase Architecture

The Nakama codebase is organized into several core systems. The following diagram maps high-level system names to their main code entities and dependencies.

**Nakama Core System to Code Entity Mapping**
```mermaid
flowchart TD
    "ServerCore[\"Nakama Server\"]" --> "Runtime[\"Runtime (Lua/JS/Go)\"]"
    "ServerCore" --> "Social[\"Social & Auth\"]"
    "ServerCore" --> "Multiplayer[\"Matchmaker & Matches\"]"
    "Runtime" --> "GoRuntime[\"Go Plugin (nakama-common/runtime)\"]"
    "Runtime" --> "JsRuntime[\"Goja (dop251/goja)\"]"
    "Multiplayer" --> "Matchmaker[\"LocalMatchmaker\"]"
    "Multiplayer" --> "Tracker[\"LocalTracker\"]"
    "Social" --> "Satori[\"SatoriClient (internal/satori)\"]"
    "ServerCore" --> "Storage[\"Bluge Index (blugelabs/bluge)\"]"
```

Sources: [go.mod:6-10](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:86-100](), [internal/satori/satori.go:53-76]()

## Building Nakama from Source

Nakama uses Go modules and vendors its dependencies for reproducible builds.

### Simple Build

For most development, you can build Nakama directly using the vendored dependencies:

```bash
git clone "https://github.com/heroiclabs/nakama" nakama
cd nakama
go build -trimpath -mod=vendor
./nakama --version
```

Sources: [go.mod:1-38](), [vendor/modules.txt:1-20]()

### Full Source Build (with Code Generation)

If you need to regenerate protocol buffer, gRPC, or OpenAPI code, ensure you have the generator plugins installed:

1. Install required tools: `protoc-gen-go`, `protoc-gen-go-grpc`, and `protoc-gen-grpc-gateway`. [go.mod:18-35]()
2. Run `go generate ./...` to trigger the generation process.

**Nakama Build Pipeline**
```mermaid
flowchart TD
    "Protos[\"*.proto Definitions\"]" --> "Protoc[\"protoc\"]"
    "Protoc" --> "GoCode[\"Generated Go (API/RTAPI)\"]"
    "GoCode" --> "Vendor[\"Vendor Check\"]"
    "Vendor" --> "GoBuild[\"go build\"]"
    "GoBuild" --> "Binary[\"nakama executable\"]"
```

Sources: [go.mod:18-35](), [vendor/modules.txt:142-146]()

## Testing

Nakama includes a comprehensive test suite covering core logic, API endpoints, and the Satori integration.

For details, see [Testing](#11.1).

### Testing Infrastructure

The testing environment often requires a running database (PostgreSQL/CockroachDB). Nakama uses `pgx` for database connectivity in tests. [go.mod:22]()

| Utility Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Satori Client** | `SatoriClient` | Integration with Satori for live events and flags. [internal/satori/satori.go:55-76]() |
| **Common Runtime** | `nakama-common/runtime` | Interface for mocking server modules. [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37-43]() |
| **Logger** | `zap.Logger` | Structured logging used throughout tests. [internal/satori/satori_test.go:134-152]() |

Sources: [internal/satori/satori_test.go:32-62](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:16-35]()

## Extending Nakama with Custom Code

Nakama is designed to be extended via the `InitModule` entry point. Developers can register RPCs, hooks, and match handlers.

For details, see [Extending Nakama](#11.2).

**Go Runtime Plugin System Mapping**
```mermaid
flowchart TD
    "DeveloperCode[\"sample.go\"]" --> "InitModule[\"InitModule(ctx, logger, db, nk, initializer)\"]"
    "InitModule" --> "RegRPC[\"initializer.RegisterRpc()\"]"
    "InitModule" --> "RegMatch[\"initializer.RegisterMatch()\"]"
    "InitModule" --> "RegHook[\"initializer.RegisterBeforeRt()\"]"
    "RegRPC" --> "RpcEcho[\"rpcEcho()\"]"
    "RegMatch" --> "MatchObj[\"Match struct\"]"
    "MatchObj" --> "MatchLoop[\"MatchLoop()\"]"
```

Sources: [sample_go_module/sample.go:27-65](), [sample_go_module/sample.go:97-117](), [sample_go_module/sample.go:147-157]()

### Minimal Go Module Example

A Go module must implement the `InitModule` function to register its logic with the server core.

```go
// [sample_go_module/sample.go:27-43]()
func InitModule(ctx context.Context, logger runtime.Logger, db *sql.DB, nk runtime.NakamaModule, initializer runtime.Initializer) error {
	if err := initializer.RegisterRpc("go_echo_sample", rpcEcho); err != nil {
		return err
	}
    // ...
	return nil
}
```

Sources: [sample_go_module/sample.go:27-65](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37-43]()

## Contributing to Nakama

Contributions should follow the standard Go coding style and include tests. When modifying the Satori integration, ensure that `SatoriClient` configurations are validated. [internal/satori/satori.go:152-178]()

Key areas for contribution:
1. **Runtime Hooks**: Adding new `Before`/`After` hooks for API requests. [sample_go_module/sample.go:35-40]()
2. **Match Logic**: Enhancing the authoritative match engine. [sample_go_module/sample.go:119-166]()
3. **Internal Services**: Improving the Satori client or storage indexing. [internal/satori/satori.go:55-76]()

Sources: [internal/satori/satori.go:53-76](), [sample_go_module/sample.go:27-65]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/dockerhub-nakama-dsym.yaml
- .github/workflows/dockerhub-nakama.yaml
- .github/workflows/dockerhub-pluginbuilder.yaml
- .github/workflows/golanci-lint.yaml
- .github/workflows/tests.yaml
- build/Dockerfile
- build/Dockerfile.dsym
- build/Dockerfile.local
- build/pluginbuilder/Dockerfile
- docker-compose-tests.yml
- server/api_leaderboard_test.go
- server/api_rpc.go
- server/api_session.go
- server/api_test.go
- server/console_config.go
- server/core_session.go
- server/match_common.go
- server/match_common_test.go
- server/match_registry_test.go
- server/matchmaker.go
- server/matchmaker_process.go
- server/matchmaker_test.go
- server/metrics.go
- server/metrics_grpc_handler.go
- server/metrics_test.go
- server/runtime_test.go
- server/status_handler.go

</details>



This page documents the testing strategies, infrastructure, and code-level patterns used in the Nakama server codebase. It covers how to write and run tests, the test utilities provided, and how core systems are validated.

## Overview

Nakama uses Go's standard `testing` package for unit and integration tests. The codebase provides utilities and mocks to facilitate testing of API endpoints, runtime modules, matchmaker logic, storage, and server lifecycle events.

Testing is organized around the following areas:
- API and protocol testing
- Runtime environment and module testing
- Matchmaker and multiplayer system testing
- Storage and data layer testing
- Server lifecycle and shutdown testing

Sources: [server/api_test.go:15-291](), [server/runtime_test.go:15-1057]()

## Test Environment Setup

### Database Setup

Tests that require database access use the `NewDB` helper to connect to a test PostgreSQL or CockroachDB instance. The connection string can be overridden with the `TEST_DB_URL` environment variable.

- `NewDB(t *testing.T) *sql.DB`  
  [server/api_test.go:173-189]()

### Creating Test Users

Test users are created using the `InsertUser` helper, which inserts a user into the database if it does not already exist.

- `InsertUser(t *testing.T, db *sql.DB, uid uuid.UUID)`  
  [server/api_test.go:195-202]()

Sources: [server/api_test.go:173-202]()

## Test Components and Utilities

### Diagram: Mapping Test Utilities and Mocks to Code Entities

```mermaid
flowchart TB
    subgraph "TestUtilities"
        "NewDB[server.NewDB]" 
        "NewConsoleLogger[server.NewConsoleLogger]"
        "NewAPIServer[server.NewAPIServer]"
        "NewSession[server.NewSession]"
        "NewAuthenticatedAPIClient[server.NewAuthenticatedAPIClient]"
    end

    subgraph "MockComponents"
        "DummyMessageRouter[server.DummyMessageRouter]"
        "DummySession[server.DummySession]"
        "testMatchRegistry[server.testMatchRegistry]"
        "testMatch[server.testMatch]"
    end

    subgraph "TestCategories"
        "APITests[API Tests]"
        "RuntimeTests[Runtime Tests]"
        "MatchmakerTests[Matchmaker Tests]"
        "StorageTests[Storage Tests]"
        "ShutdownTests[Shutdown Tests]"
    end

    "NewDB" --> "APITests"
    "NewDB" --> "RuntimeTests"
    "NewDB" --> "StorageTests"
    "NewConsoleLogger" --> "APITests"
    "NewConsoleLogger" --> "RuntimeTests"
    "NewConsoleLogger" --> "StorageTests"
    "NewConsoleLogger" --> "ShutdownTests"
    "NewAPIServer" --> "APITests"
    "NewSession" --> "APITests"
    "NewAuthenticatedAPIClient" --> "APITests"
    "DummyMessageRouter" --> "APITests"
    "DummyMessageRouter" --> "RuntimeTests"
    "DummySession" --> "APITests"
    "DummySession" --> "RuntimeTests"
    "testMatch" --> "MatchmakerTests"
```

Sources: [server/api_test.go:61-71](), [server/api_test.go:72-145](), [server/api_test.go:223-234](), [server/api_test.go:236-258](), [server/api_test.go:260-275](), [server/match_common_test.go:82-86]()

## API and Protocol Testing

API tests validate server endpoints and request processing. The `NewAPIServer` function creates a test API server with all required dependencies, including a test database, session registry, and message router.

- `NewAPIServer(t *testing.T, runtime *Runtime) (*ApiServer, *Pipeline)`  
  [server/api_test.go:223-234]()

### Diagram: API Test Flow and Code Entities

```mermaid
sequenceDiagram
    participant "TestFunction" as "Test Function"
    participant "NewDB" as "server.NewDB"
    participant "NewAPIServer" as "server.NewAPIServer"
    participant "NewAuthenticatedAPIClient" as "server.NewAuthenticatedAPIClient"
    participant "ApiServer" as "server.ApiServer"
    participant "Pipeline" as "server.Pipeline"

    "TestFunction"->>"NewDB": call
    "TestFunction"->>"NewAPIServer": call with runtime
    "TestFunction"->>"NewAuthenticatedAPIClient": call with customID
    "NewAuthenticatedAPIClient"->>"ApiServer": API request
    "ApiServer"->>"Pipeline": process request
    "Pipeline"->>"ApiServer": response
    "ApiServer"->>"NewAuthenticatedAPIClient": API response
    "TestFunction"->>"TestFunction": assert results
    "TestFunction"->>"ApiServer": apiServer.Stop()
```

Sources: [server/api_test.go:223-234](), [server/api_test.go:260-275]()

### Authentication in API Tests

Helper functions are provided to create authenticated sessions and API clients for use in tests:

- `NewSession(t *testing.T, customID string) (*grpc.ClientConn, apigrpc.NakamaClient, *api.Session, context.Context)`
- `NewAuthenticatedAPIClient(t *testing.T, customID string) (*grpc.ClientConn, apigrpc.NakamaClient, *api.Session, context.Context)`

These helpers create a session with a custom ID and set up the correct authorization headers for test requests.

Sources: [server/api_test.go:236-258](), [server/api_test.go:260-275]()

## Runtime Environment and Module Testing

Nakama provides utilities for testing runtime modules in Lua, JavaScript, and Go. The following helpers are used to set up a runtime environment with specified code modules:

- `runtimeWithModules(t *testing.T, modules map[string]string) (*Runtime, *RuntimeInfo, error)`
- `runtimeWithModulesWithData(t *testing.T, modules map[string]string) (*Runtime, *RuntimeInfo, *testRuntimeData, error)`

These allow tests to inject code modules and validate their behavior in isolation.

### Diagram: Runtime Test Structure and Code Entities

```mermaid
flowchart TD
    "TestSetup[Setup Test Module]" --> "CreateRuntime[server.NewRuntime]"
    "CreateRuntime" --> "ExecuteFunction[Invoke RPC/Hook]"
    "ExecuteFunction" --> "AssertResults[Assert Results]"

    subgraph "ModuleTypes"
        "LuaModule[Lua Scripts]"
        "JSModule[JavaScript Modules]"
        "GoModule[Go Plugins]"
    end

    "LuaModule" --> "TestSetup"
    "JSModule" --> "TestSetup"
    "GoModule" --> "TestSetup"

    subgraph "TestCategories"
        "ModuleTests[Module Loading]"
        "RPCTests[server.api_rpc.go]"
        "HookTests[Runtime Hooks]"
        "HTTPTests[server.RpcFuncHttp]"
    end

    "ModuleTests" --> "TestSetup"
    "RPCTests" --> "ExecuteFunction"
    "HookTests" --> "ExecuteFunction"
    "HTTPTests" --> "ExecuteFunction"
```

Sources: [server/runtime_test.go:69-73](), [server/runtime_test.go:107-110](), [server/api_rpc.go:46-146]()

## Matchmaker and Multiplayer Testing

Multiplayer systems are tested using a combination of unit tests for the matchmaker logic and integration tests for authoritative matches.

### Matchmaker Testing
The matchmaker is tested for ticket addition, removal, and complex query matching using the `Matchmaker` interface.

- `TestMatchmakerAddOnly`: Validates basic ticket insertion. [server/matchmaker_test.go:37-63]()
- `TestMatchmakerPropertyRegexSubmatch`: Validates Bluge-based query filtering. [server/matchmaker_test.go:163-253]()

### Multiplayer Match Testing
Authoritative matches are tested using `testMatch`, a minimal implementation of `runtime.Match`.

- `createTestMatchRegistry`: Sets up a `LocalMatchRegistry` with a mock `MatchProvider`. [server/match_common_test.go:51-75]()
- `MatchInit`, `MatchJoin`, `MatchLoop`: Standard match lifecycle hooks implemented for testing. [server/match_common_test.go:88-138]()

Sources: [server/matchmaker.go:175-192](), [server/matchmaker_test.go:37-253](), [server/match_common_test.go:51-138]()

## Storage and Data Layer Testing

The storage index system maintains indexes of storage objects for efficient querying. Tests verify index creation, writing, listing, and deleting operations.

### Diagram: Storage Index Test Flow and Code Entities

```mermaid
flowchart TD
    "SetupTestDB[Setup Test DB & Users]" --> "CreateIndex[server.NewLocalStorageIndex]"
    "CreateIndex" --> "WriteObjects[Storage Write]"
    "WriteObjects" --> "QueryIndex[Storage Index Search]"
    "QueryIndex" --> "AssertResults[Assert Results]"

    subgraph "IndexParameters"
        "IndexName[Index Name]"
        "Collection[Collection]"
        "Key[Key]"
        "Fields[Fields to Index]"
    end

    "IndexName" --> "CreateIndex"
    "Collection" --> "CreateIndex"
    "Key" --> "CreateIndex"
    "Fields" --> "CreateIndex"
```

Sources: [server/api_test.go:57-58](), [server/match_registry_test.go:142-173]()

## Server Lifecycle and Shutdown Testing

Nakama provides tests for the server shutdown process, ensuring graceful termination and proper cleanup of matches and resources.

- `MatchTerminate`: Tests how matches handle server shutdown signals. [server/match_common_test.go:140-147]()
- `matchRegistry.Stop`: Tests the graceful stopping of the match registry. [server/match_registry_test.go:116-116]()

Sources: [server/match_common_test.go:140-147](), [server/match_registry_test.go:110-139]()

## Mock Components for Testing

Nakama provides several mock components to facilitate isolated and deterministic testing:

| Component              | Description                                      | Code Reference                        |
|------------------------|--------------------------------------------------|---------------------------------------|
| `DummyMessageRouter`   | Mock implementation of the message router        | [server/api_test.go:61-71]()          |
| `DummySession`         | Mock session implementation for tests            | [server/api_test.go:72-145]()         |
| `testMessageRouter`    | Message router for multiplayer testing           | [server/match_common_test.go:155-167]() |
| `testTracker`          | Mock presence tracker for matches                | [server/match_common_test.go:169-174]() |

Sources: [server/api_test.go:61-145](), [server/match_common_test.go:155-174]()

## Performance and Metrics Testing

Nakama includes infrastructure for benchmarking and tracking performance metrics during tests.

- `LocalMetrics`: The core metrics implementation used in both production and testing. [server/metrics.go:78-100]()
- `loggerForBenchmark`: Optimized logger for performance testing. [server/match_common_test.go:39-41]()

Sources: [server/metrics.go:78-197](), [server/match_common_test.go:39-41]()

---

# Page: Extending Nakama

# Extending Nakama

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/modules/clientrpc.lua
- data/modules/match.lua
- go.mod
- go.sum
- internal/satori/satori.go
- internal/satori/satori_context_cache.go
- internal/satori/satori_test.go
- internal/satori/satori_time_cache.go
- sample_go_module/sample.go
- server/runtime.go
- server/runtime_go.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_lua.go
- vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go
- vendor/modules.txt

</details>



Nakama is designed to be extended with custom server-side logic, integrations, and features. This page describes the supported extension mechanisms, the runtime environments, and the main extension points available to developers.

## Supported Runtime Environments

Nakama supports three runtime environments for custom server logic:

- **Go Runtime**: Native performance using Go plugins (`.so` files).
- **JavaScript Runtime**: Interpreted JavaScript (ES6) modules using the `goja` VM.
- **Lua Runtime**: Interpreted Lua scripts using the `gopher-lua` VM.

All runtimes expose a similar API surface and extension points, but differ in performance, deployment, and library ecosystems.

### Runtime Environment and Extension Points Mapping

```mermaid
flowchart TB
    subgraph "NakamaServer"
        NakamaServer["NakamaServer"]
        RuntimeManager["RuntimeProvider"]
        NakamaServer --> RuntimeManager
        RuntimeManager --> GoRuntime["RuntimeGoInitializer"]
        RuntimeManager --> JavaScriptRuntime["RuntimeProviderJS"]
        RuntimeManager --> LuaRuntime["RuntimeProviderLua"]
    end

    subgraph "ExtensionPoints"
        RPC["RegisterRpc / registerRpc / register_rpc"]
        Hooks["RegisterBefore / registerReqBefore / register_req_before"]
        Matches["RegisterMatch / registerMatch / register_match"]
        Events["RegisterEvent / registerEvent / register_tournament_end"]
        StorageIndex["StorageIndexList / storageIndexList / register_storage_index"]
    end

    GoRuntime --> RPC
    GoRuntime --> Hooks
    GoRuntime --> Matches
    GoRuntime --> Events
    GoRuntime --> StorageIndex

    JavaScriptRuntime --> RPC
    JavaScriptRuntime --> Hooks
    JavaScriptRuntime --> Matches
    JavaScriptRuntime --> Events
    JavaScriptRuntime --> StorageIndex

    LuaRuntime --> RPC
    LuaRuntime --> Hooks
    LuaRuntime --> Matches
    LuaRuntime --> Events
    LuaRuntime --> StorageIndex
```
Sources: [server/runtime_go.go:42-83](), [server/runtime_javascript.go:152-180](), [server/runtime_lua.go:91-116](), [server/runtime_javascript_init.go:101-150]()

| Feature | Go (Native) | JavaScript (goja) | Lua (gopher-lua) |
| :--- | :--- | :--- | :--- |
| **Performance** | Highest (Native) | Moderate (Interpreted) | Moderate (Interpreted) |
| **Hot Reload** | No (Requires Restart) | Yes | Yes |
| **Third-party Libs** | Standard Go Ecosystem | Limited (No Node.js C-ext) | Lua Modules |
| **File Extension** | `.so` | `.js` | `.lua` |
| **Entrypoint** | `InitModule` | `InitModule` | `InitModule` |

Sources: [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:15-85](), [server/runtime_javascript.go:46-46](), [server/runtime_lua.go:118-126]()

## Extension Loading and Initialization

Nakama loads extension modules at server startup. Each runtime environment scans the configured module directory, loads files, and invokes the module's initialization entrypoint.

### Module Initialization Flow

```mermaid
sequenceDiagram
    participant S as NakamaServer
    participant RM as RuntimeProvider
    participant MF as ModuleFile
    participant IM as InitModule
    participant RI as Initializer (Go/JS/Lua)

    S->>RM: Start initialization
    RM->>MF: Scan & Load files (.so, .js, .lua)
    MF->>IM: Invoke InitModule()
    IM->>RI: Call RegisterRpc, RegisterMatch, etc.
    RI->>RM: Store callback mappings
    RM->>S: Runtime ready
```
Sources: [server/runtime_go.go:108-150](), [server/runtime_javascript_init.go:101-116](), [server/runtime_lua.go:118-144]()

### Entrypoint Signatures

- **Go**: `func InitModule(ctx context.Context, logger runtime.Logger, db *sql.DB, nk runtime.NakamaModule, initializer runtime.Initializer) error` [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37-43]()
- **JavaScript**: `function InitModule(ctx, logger, nk, initializer) { ... }` [server/runtime_javascript_init.go:29-29]()
- **Lua**: `function InitModule(ctx, logger, nk, initializer) ... end` [server/runtime_lua.go:118-126]()

## Go Runtime

The Go runtime allows developers to write high-performance logic using the standard Go toolchain. Modules are compiled as plugins.

### Go Registration
The `RuntimeGoInitializer` provides methods to register various hooks and RPCs.

```go
func (ri *RuntimeGoInitializer) RegisterRpc(id string, fn func(ctx context.Context, logger runtime.Logger, db *sql.DB, nk runtime.NakamaModule, payload string) (string, error)) error
```
Sources: [server/runtime_go.go:108-128]()

### Satori Integration
The Go runtime provides native access to Satori for live-ops, including identity authentication and event publishing.
Sources: [internal/satori/satori.go:55-76](), [internal/satori/satori_test.go:32-62]()

## JavaScript Runtime

The JavaScript runtime uses `goja` to execute ES6 code. It defines a `RuntimeJS` struct to manage the VM state and callbacks.

### JavaScript Callbacks
The `RuntimeJavascriptCallbacks` struct stores the mapping between registration IDs and JavaScript function names.

| Field | Type | Description |
| :--- | :--- | :--- |
| `Rpc` | `map[string]string` | Mapping of RPC IDs to JS function names |
| `Before` | `map[string]string` | Before-hooks for API/RT messages |
| `After` | `map[string]string` | After-hooks for API/RT messages |
| `Matchmaker` | `string` | Matchmaker matched callback |

Sources: [server/runtime_javascript_init.go:63-77]()

### VM Management
Nakama maintains a pool of `RuntimeJS` instances to handle concurrent requests efficiently.
Sources: [server/runtime_javascript.go:48-59](), [server/runtime_javascript.go:172-175]()

## Lua Runtime

The Lua runtime is powered by `gopher-lua`. It uses a `RuntimeLuaCallbacks` struct to store `*lua.LFunction` references.

### Lua Callback Storage
Unlike JavaScript which stores function names as strings, the Lua runtime stores direct references to the compiled Lua functions.

```go
type RuntimeLuaCallbacks struct {
	RPC                *MapOf[string, *lua.LFunction]
	Before             *MapOf[string, *lua.LFunction]
	After              *MapOf[string, *lua.LFunction]
	Matchmaker         *lua.LFunction
    // ...
}
```
Sources: [server/runtime_lua.go:56-70]()

## Authoritative Multiplayer Matches

One of the most powerful ways to extend Nakama is through Authoritative Match Handlers. These handlers manage game state on the server.

### Match Handler Interface (Lua Example)
A match handler must implement several lifecycle functions.

| Function | Purpose |
| :--- | :--- |
| `match_init` | Initialize match state, tick rate, and label. |
| `match_join_attempt` | Validate if a user is allowed to join. |
| `match_join` | Called when users have successfully joined. |
| `match_loop` | The core game loop, called at the configured tick rate. |
| `match_leave` | Called when users leave the match. |
| `match_terminate` | Cleanup when the match ends. |

Sources: [data/modules/match.lua:37-51](), [data/modules/match.lua:103-109](), [data/modules/match.lua:158-163](), [data/modules/match.lua:214-219]()

## Runtime Context

Every extension function receives a `context.Context` (Go) or a context object (JS/Lua) containing metadata about the execution.

### Context Keys
The following constants define the keys available in the runtime context:

- `RUNTIME_CTX_ENV`: Environment variables.
- `RUNTIME_CTX_MODE`: Execution mode (e.g., "rpc", "before", "match").
- `RUNTIME_CTX_USER_ID`: The ID of the user triggering the logic.
- `RUNTIME_CTX_MATCH_ID`: The ID of the current match (if in match mode).
- `RUNTIME_CTX_CLIENT_IP`: The IP address of the client.

Sources: [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:102-163]()

## Technical Data Flow: RPC Invocation

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Nakama Server
    participant RP as RuntimeProviderJS/Lua
    participant VM as VM Instance
    participant JS as Custom Logic

    C->>S: POST /v2/rpc/{id}
    S->>RP: Rpc(ctx, id, payload)
    RP->>RP: Get VM from pool
    RP->>VM: SetContext(ctx)
    RP->>VM: InvokeFunction(id, payload)
    VM->>JS: Execute script
    JS-->>VM: Return result string
    VM-->>RP: Return result
    RP->>RP: Put VM back in pool
    RP-->>S: Return payload
    S-->>C: 200 OK (payload)
```
Sources: [server/runtime_javascript.go:181-229](), [server/runtime_lua.go:110-113]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- go.mod
- go.sum
- internal/satori/satori.go
- internal/satori/satori_test.go
- main.go
- server/api.go
- server/api_group.go
- server/config.go
- server/console.go
- server/console_group.go
- server/core_authenticate.go
- server/core_friend.go
- server/core_group.go
- server/core_leaderboard.go
- server/core_link.go
- server/core_multi.go
- server/core_notification.go
- server/core_storage.go
- server/core_storage_test.go
- server/core_tournament.go
- server/core_wallet.go
- server/core_wallet_test.go
- server/leaderboard_cache.go
- server/leaderboard_rank_cache_test.go
- server/match_handler.go
- server/match_registry.go
- server/pipeline_match.go
- server/runtime.go
- server/runtime_go.go
- server/runtime_go_match_core.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_javascript_match_core.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_match_core.go
- server/runtime_lua_nakama.go
- social/social.go
- vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go
- vendor/modules.txt

</details>



This glossary defines technical terms, domain concepts, and jargon specific to the Nakama codebase. It serves as a reference for onboarding engineers to understand how high-level game backend concepts map to specific Go types and internal systems.

## Core System Terms

### Session
A session represents a connected client. It is identified by a unique `session_id` and contains authentication context such as `user_id`, `username`, and custom `vars` [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:125-138](). 
*   **Code Entity:** `Session` interface and `sessionRegistry` which manages active connections [server/api.go:85-89]().
*   **Lifecycle:** Sessions are cached in the `SessionCache` and validated via a JWT token [server/api.go:84-85]().

### Runtime
The logic layer that allows developers to write custom server-side code in **Lua**, **JavaScript/TypeScript**, or **Go**. 
*   **Code Entity:** `Runtime` struct in [server/api.go:94]().
*   **Modules:** Language-specific modules like `RuntimeLuaNakamaModule` [server/runtime_lua_nakama.go:63-96]() and `RuntimeJavascriptNakamaModule` [server/runtime_javascript_nakama.go:60-90]() expose the Nakama API to the guest scripts.

### Hook
A mechanism to intercept and modify the behavior of Nakama's internal APIs. 
*   **Before Hooks:** Executed before an API request is processed [server/runtime_lua_nakama.go:138]().
*   **After Hooks:** Executed after an API request is processed [server/runtime_lua_nakama.go:139]().

## Multiplayer and Realtime

### Match
A single instance of a multiplayer game. Matches can be **Relayed** (client-to-client via server) or **Authoritative** (logic runs on the server).
*   **Match Handler:** For authoritative matches, this is the set of functions (`match_init`, `match_loop`, etc.) that govern the game state [server/match_handler.go:1-20]().
*   **Match Registry:** The central system that manages match lifecycles across the cluster [server/match_registry.go:1-30]().

### Presence
A record of a user being "present" on a specific stream (like a match, chat room, or notification feed).
*   **Tracker:** The system responsible for tracking presences and notifying other users of joins/leaves [server/api.go:89]().
*   **Stream:** A unique identifier for a communication channel [server/api.go:91]().

## Data and Economy

### Storage Object
A JSON document stored in the database, owned by a user or the system.
*   **Permissions:** Controlled via `read` and `write` flags (0 = no access, 1 = owner read/write, 2 = public read) [server/core_storage.go:1-50]().
*   **Storage Index:** A specialized system for indexing and searching storage objects [server/api.go:81]().

### Leaderboard / Tournament
Systems for tracking scores and rankings.
*   **Leaderboard Cache:** An in-memory cache of leaderboard metadata to avoid frequent DB lookups [server/leaderboard_cache.go:1-20]().
*   **Rank Cache:** A specialized cache for calculating user ranks in real-time [server/api.go:83]().
*   **Tournament:** A leaderboard with a duration, reset schedule, and optional join requirements [server/core_tournament.go:46-60]().

## Code Entity Mapping

The following diagram bridges natural language concepts to the specific Go types and files used in the Nakama core.

### System Entry Points
"This diagram shows how a request flows from the network into the core Go entities."

```mermaid
graph TD
    subgraph "Network Space"
        A["Client Request"]
    end

    subgraph "Code Entity Space"
        B["ApiServer"]
        C["grpcServer"]
        D["grpcGatewayServer"]
        E["SessionRegistry"]
        F["Pipeline"]
    end

    A -->|"gRPC/REST"| B
    B -->|"Registers"| C
    B -->|"Registers"| D
    B -->|"Validates"| E
    B -->|"Processes RT"| F
```
Sources: [server/api.go:74-97](), [server/api.go:158-180]()

### Runtime Integration
"This diagram associates the abstract 'Runtime' concept with the multi-language implementation files."

```mermaid
graph LR
    subgraph "Natural Language"
        R["Runtime Engine"]
        H["Hooks & RPCs"]
    end

    subgraph "Code Entity Space"
        R -->|"Implementation"| L["RuntimeLuaNakamaModule"]
        R -->|"Implementation"| J["RuntimeJavascriptNakamaModule"]
        R -->|"Implementation"| G["RuntimeGoNakamaModule"]
        
        L --- L_File["server/runtime_lua_nakama.go"]
        J --- J_File["server/runtime_javascript_nakama.go"]
        G --- G_File["server/runtime_go_nakama.go"]
        
        H -->|"Registry"| Init["Initializer"]
    end
```
Sources: [server/runtime_lua_nakama.go:63](), [server/runtime_javascript_nakama.go:60](), [server/runtime_go_nakama.go:44](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37]()

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSN** | Database Source Name. The connection string used to connect to Postgres/CockroachDB. | [main.go:157-158]() |
| **IAP** | In-App Purchase. Systems for validating receipts from Apple, Google, etc. | [server/config.go:52]() |
| **MFA** | Multi-Factor Authentication. | [server/config.go:56]() |
| **Satori** | Heroic Labs' Live-ops platform integrated into Nakama. | [internal/satori/satori.go:1-20]() |
| **Protobuf** | Protocol Buffers. The serialization format used for gRPC and internal state. | [server/api.go:54]() |
| **JSONPB** | The Nakama-specific marshaler for converting Protobuf messages to/from JSON. | [main.go:57-65]() |
| **Cron** | A standard format for scheduling tournament resets or leaderboard rotations. | [server/core_tournament.go:30]() |

## Domain Logic Constants

*   **Execution Modes:** The context in which runtime code is running. Common modes include `rpc`, `before`, `after`, `match`, and `matchmaker` [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:109-111]().
*   **Context Keys:** Standard keys used to extract metadata from the Go `context.Context` object, such as `user_id`, `username`, and `vars` [server/api.go:63-71]().

Sources: [server/api.go:1-100](), [main.go:1-100](), [server/runtime_lua_nakama.go:1-150](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:100-163]()