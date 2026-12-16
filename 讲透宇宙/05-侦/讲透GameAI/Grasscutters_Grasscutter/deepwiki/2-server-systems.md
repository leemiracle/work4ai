<!-- source: DeepWiki mcp.deepwiki.com · repo Grasscutters/Grasscutter · page 2 Server Systems · fetched 2026-11-12 -->

# Server Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dockerfile
- build.gradle
- entrypoint.sh
- src/handbook/data/README.md
- src/main/java/emu/grasscutter/net/packet/BasePacket.java
- src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java
- src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java
- src/main/java/emu/grasscutter/server/game/GameSession.java
- src/main/java/emu/grasscutter/server/http/HttpServer.java
- src/main/java/emu/grasscutter/server/http/Router.java
- src/main/java/emu/grasscutter/server/http/documentation/GachaMappingRequestHandler.java
- src/main/java/emu/grasscutter/server/http/documentation/RootRequestHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/AnnouncementsHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java
- src/main/java/emu/grasscutter/server/http/handlers/GenericHandler.java
- src/main/java/emu/grasscutter/server/http/objects/HttpJsonResponse.java
- src/main/java/emu/grasscutter/server/http/objects/WebStaticVersionResponse.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetPlayerTokenRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java
- src/main/java/emu/grasscutter/utils/Crypto.java
- src/main/java/emu/grasscutter/utils/algorithms/KahnsSort.java
- src/main/java/emu/grasscutter/utils/algorithms/MersenneTwister64.java

</details>



This page documents the core server systems of Grasscutter, including the main server components, their initialization process, communication mechanisms, and configuration options. This encompasses the Dispatch Server, Game Server, HTTP Server, and the way these components interact to serve clients. 

For information about the database system specifically, see [Database System](#2.1). For details on the command system, see [Command System](#2.2). For details on the networking protocols and packet handling, see [Network and HTTP Layer](#2.3).

## Server Architecture Overview

Grasscutter operates with a flexible server architecture that can run in different modes (HYBRID, DISPATCH_ONLY, or GAME_ONLY) [src/main/java/emu/grasscutter/Grasscutter.java:362-366](). The server systems consist of several key components that work together to provide a complete game server experience.

### Server Components Diagram

```mermaid
flowchart TD
    subgraph "Grasscutter Main"
        Grasscutter["Grasscutter (Main Entrypoint)"]
        Config["Configuration"]
    end

    subgraph "Core Servers"
        GameServer["GameServer"]
        DispatchServer["DispatchServer (WS)"]
        HttpServer["HttpServer (Javalin)"]
    end

    subgraph "Server Entities"
        GameSession["GameSession"]
        Player["Player"]
        Account["Account"]
    end

    subgraph "Handlers & Routers"
        PacketHandler["PacketHandler (KCP)"]
        Router["Router (HTTP)"]
        GachaHandler["GachaHandler"]
    end

    Grasscutter --> |"initializes"| GameServer
    Grasscutter --> |"initializes"| HttpServer
    Grasscutter --> |"initializes"| DispatchServer
    Grasscutter --> |"initializes"| Config

    HttpServer --> |"registers"| Router
    Router <|-- GachaHandler

    GameServer --> |"manages"| GameSession
    GameSession --> |"owns"| Player
    GameSession --> |"owns"| Account
    
    GameSession --> |"dispatches to"| PacketHandler
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:101-188](). [src/main/java/emu/grasscutter/server/game/GameSession.java:19-45](). [src/main/java/emu/grasscutter/server/http/HttpServer.java:23-64](). [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:22-41]().

## Server Initialization Flow

The server initialization process follows a specific sequence to ensure all components are properly loaded. Grasscutter uses a Gradle-based build system [build.gradle:21-35]() and is primarily a Java 17 application [build.gradle:57-58]().

### Server Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant Main as Grasscutter.main()
    participant Crypto as Crypto
    participant DB as DatabaseHelper
    participant Game as GameServer
    participant Http as HttpServer
    participant Dispatch as DispatchServer
    
    Main->>+Crypto: loadKeys()
    Main->>+DB: (Database Initialization)
    
    alt RunMode = HYBRID
        Main->>+Game: new GameServer()
        Main->>+Http: new HttpServer()
    else RunMode = DISPATCH_ONLY
        Main->>+Http: new HttpServer()
        Main->>+Dispatch: new DispatchServer()
    end
    
    Main->>+Http: addRouter(GachaHandler.class)
    Main->>+Http: start()
    Main->>+Game: start()
```

Sources: [src/main/java/emu/grasscutter/Grasscutter.java:101-188](). [src/main/java/emu/grasscutter/utils/Crypto.java:29-60](). [src/main/java/emu/grasscutter/server/http/HttpServer.java:137-151]().

## Core Server Components

### Game Server & Sessions

The Game Server manages the KCP-based communication with the game client. Every connected client is represented by a `GameSession` [src/main/java/emu/grasscutter/server/game/GameSession.java:19]().

- **Packet Handling**: Packets are received via KCP, decrypted using `Crypto.xor` [src/main/java/emu/grasscutter/server/game/GameSession.java:165](), and processed by `GameServerPacketHandler` [src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java:47-82]().
- **State Management**: Sessions transition through states like `WAITING_FOR_TOKEN`, `WAITING_FOR_LOGIN`, and `ACTIVE` [src/main/java/emu/grasscutter/server/game/GameServerPacketHandler.java:53-76]().
- **Authentication**: The server validates tokens via `DispatchUtils.authenticate` during the `GetPlayerTokenReq` phase [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java:28]().

### Dispatch Server (Internal)

The `DispatchServer` is a WebSocket-based internal communication server [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:22](). It handles:
- **Token Validation**: `validateToken` checks if a client's token matches the database record [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:69-84]().
- **Account Fetching**: `fetchAccount` retrieves account details by ID [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:92-100]().
- **Internal Messaging**: Uses `PacketIds` like `LoginNotify` and `TokenValidateReq` [src/main/java/emu/grasscutter/server/dispatch/DispatchServer.java:37-40]().

### HTTP Server (Javalin)

The `HttpServer` uses the Javalin framework [build.gradle:122]() to handle various game-related web requests.

- **Routing**: Handlers implement the `Router` interface [src/main/java/emu/grasscutter/server/http/Router.java:7](). Examples include `GachaHandler` [src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java:20]() and `AnnouncementsHandler`.
- **Region Info**: Handles the initial client request for server addresses via `RegionHandler` [src/main/java/emu/grasscutter/server/packet/send/PacketPlayerLoginRsp.java:50]().
- **Gacha System**: Serves gacha records and details via HTML templates [src/main/java/emu/grasscutter/server/http/handlers/GachaHandler.java:27-61]().

## Networking and Security

Grasscutter implements a complex encryption layer to match the game client's requirements.

- **Keys**: Loads various RSA and XOR keys from the `/keys/` directory [src/main/java/emu/grasscutter/utils/Crypto.java:29-60]().
- **Packet Encryption**: Uses a combination of a fixed `DISPATCH_KEY` and dynamic session-based `encryptKey` generated using a `MersenneTwister64` algorithm [src/main/java/emu/grasscutter/utils/Crypto.java:78-96]().
- **XOR Cipher**: The primary encryption for KCP packets is a rolling XOR [src/main/java/emu/grasscutter/utils/Crypto.java:62-70]().

For details, see [Network and HTTP Layer](#2.3).

## Data and Persistence

Grasscutter uses MongoDB as its primary database, mapped via Morphia [build.gradle:108]().

- **DatabaseHelper**: A utility class providing static methods for data access (e.g., `getPlayerByAccount`, `getAccountById`) [src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerTokenReq.java:79]().
- **Models**: Data is stored in `Account` and `Player` objects which are persisted to the database.

For details, see [Database System](#2.1).

## Development and Tools

The project includes several utilities for developers:
- **Docker**: An `entrypoint.sh` and `Dockerfile` are provided for containerized deployment [entrypoint.sh:1]().
- **CI/CD**: GitHub Actions are configured to automatically build the server JAR [build.yml:1-51]().
- **Logging**: Uses SLF4J and Logback for structured logging [build.gradle:79-81]().

Sources: [build.gradle:1-185](). [src/main/java/emu/grasscutter/Grasscutter.java:1-367](). [src/main/java/emu/grasscutter/server/game/GameSession.java:1-160]().

---

