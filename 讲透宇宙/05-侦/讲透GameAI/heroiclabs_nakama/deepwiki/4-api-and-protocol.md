<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 4 API and Protocol · fetched 2026-11-12 -->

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

