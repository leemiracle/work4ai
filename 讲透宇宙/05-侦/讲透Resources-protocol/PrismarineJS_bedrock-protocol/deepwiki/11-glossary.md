<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [index.d.ts](index.d.ts)
- [package.json](package.json)
- [src/client.js](src/client.js)
- [src/datatypes/minecraft.js](src/datatypes/minecraft.js)
- [src/options.js](src/options.js)
- [src/rak.js](src/rak.js)
- [src/relay.js](src/relay.js)
- [src/serverPlayer.js](src/serverPlayer.js)
- [src/transforms/encryption.js](src/transforms/encryption.js)
- [src/transforms/serializer.js](src/transforms/serializer.js)
- [tools/compileProtocol.js](tools/compileProtocol.js)

</details>



This glossary defines codebase-specific terms, jargon, and architectural components used within `bedrock-protocol`. It is intended to help onboarding engineers navigate the intersection of the Minecraft Bedrock protocol and the library's implementation.

## Core Concepts

### RakNet
The underlying UDP-based transport protocol used by Minecraft Bedrock. It provides reliability, ordering, and congestion control over UDP.
*   **Backends**: The library supports multiple RakNet implementations: `raknet-native` (C++ bindings), `jsp-raknet` (Pure JS), and `raknet-node`.
*   **Reliability**: Most Minecraft packets are sent as `RELIABLE_ORDERED` [src/rak.js:93-93]().
*   **Pong**: A heartbeat mechanism used for server discovery (pinging). The pong data contains the `ServerAdvertisement`.

### ProtoDef
A framework used to define and compile binary protocols using JSON/YAML schemas.
*   **Compiler**: The library compiles these schemas into optimized JavaScript functions (`read`, `write`, `sizeOf`) at runtime or build-time [src/transforms/serializer.js:31-43]().
*   **mcpe_packet**: The top-level ProtoDef type used to encapsulate all Bedrock packets [src/transforms/serializer.js:62-67]().

### XUID
**Xbox User ID**. A unique, permanent 64-bit integer (represented as a string in JS) assigned by Xbox Live to identify a player. It differs from the UUID, which can change if the player is in offline mode [src/serverPlayer.js:109-109]().

### ClientStatus
An internal state machine tracking the lifecycle of a connection [index.d.ts:65-70]().
*   `Disconnected`: No active connection.
*   `Authenticating`: Exchanging JWTs and performing ECDH key exchange.
*   `Initializing`: Logged in, but waiting for world data/spawn.
*   `Initialized`: Fully spawned in the world and ready for regular gameplay.

---

## Data Flow & Packaging

### BatchPacket (Framer)
Bedrock Edition does not send individual Minecraft packets over RakNet. Instead, it wraps one or more packets into a "Batch".
1.  **Queueing**: Packets are added to a queue via `client.queue()` [index.d.ts:83-83]().
2.  **Compression**: The batch is compressed (typically via `deflate` or `snappy`) [src/options.js:30-31]().
3.  **Encapsulation**: The compressed payload is prefixed with a `batchHeader` (usually `0xfe`) [src/client.js:29-29]().

### Compression Algorithms
*   **Deflate**: The standard Zlib compression used in older versions and as a default [src/options.js:31-33]().
*   **Snappy**: A high-performance compression algorithm supported in newer versions.
*   **None**: Used during the initial handshake (1.19.30+) before network settings are negotiated [src/client.js:26-26]().

### JWT Chains
Authentication is handled via a chain of **JSON Web Tokens**.
*   **Identity Chain**: Contains the player's Xbox Live profile, including XUID and Gamertag [src/client.js:146-159]().
*   **Client Chain**: Contains metadata about the client device (e.g., `DeviceModel`, `SkinData`) [src/client.js:167-167]().

---

## System Architecture Diagrams

### Connection Initialization Flow
The following diagram maps the natural language "Handshake" to specific code entities and packet names.

**Handshake Logic Flow**
```mermaid
graph TD
    subgraph "Client Space"
        C_Init["client.init() [src/client.js:42]"] --> C_Rak["RakClient.connect() [src/rak.js:79]"]
        C_Rak --> C_ReqNet["Packet: request_network_settings [src/client.js:115]"]
    end

    subgraph "Server Space"
        S_ReqNet["Player.readPacket() [src/serverPlayer.js:174]"] --> S_NetSet["Player.sendNetworkSettings() [src/serverPlayer.js:45]"]
        S_NetSet --> S_Login["Packet: login [src/serverPlayer.js:181]"]
    end

    C_ReqNet -- "UDP (RakNet)" --> S_ReqNet
    S_NetSet -- "UDP (RakNet)" --> C_Init
    S_Login --> S_Verify["LoginVerify() [src/handshake/loginVerify.js]"]
```
*Sources: [src/client.js:42-58](), [src/serverPlayer.js:45-55](), [src/serverPlayer.js:161-190]()*

### Relay Architecture
The Relay acts as both a `Server` (to the actual user) and a `Client` (to the destination server).

**Relay Entity Mapping**
```mermaid
graph LR
    subgraph "Downstream (Client to Proxy)"
        Client["External Game Client"] -- "readPacket()" --> RP["RelayPlayer [src/relay.js:9]"]
    end

    subgraph "Upstream (Proxy to Backend)"
        RP -- "upstream.queue()" --> UC["Upstream Client [src/relay.js:186]"]
        UC -- "readUpstream()" --> RP
    end

    subgraph "Logic"
        RP -- "emit('clientbound')" --> Interceptor["User Middleware"]
        RP -- "emit('serverbound')" --> Interceptor
    end

    UC -- "UDP" --> Remote["Vanilla Server"]
```
*Sources: [src/relay.js:9-37](), [src/relay.js:117-158](), [src/relay.js:186-210]()*

---

## Jargon Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MOTD** | Message of the Day; the text shown in the server browser. | `ServerOptions.motd` [index.d.ts:56-61]() |
| **ServerAdvertisement** | The structured object used to generate the RakNet pong string. | `Server.getAdvertisement()` [src/rak.js:106-106]() |
| **tick_sync** | A legacy packet used to synchronize client/server time; deprecated in 1.21+. | [HISTORY.md:80-80]() |
| **Framer** | Internal logic (often in `Connection`) that handles batching and compression. | `Connection.startQueue()` [src/client.js:84-84]() |
| **ECDH** | Elliptic-curve Diffie–Hellman; used to derive the `secretKeyBytes` for encryption. | `KeyExchange()` [src/handshake/keyExchange.js]() |
| **NBT** | Named Binary Tag; the format used for complex data like items and level chunks. | `readNbt` [src/datatypes/minecraft.js:23-25]() |

## Encryption Details
Bedrock uses **AES-256** for traffic encryption.
*   **AES-256-CFB8**: Used in versions prior to 1.16.220 [src/transforms/encryption.js:29-29]().
*   **AES-256-GCM**: Used in modern versions (1.16.220+) [src/transforms/encryption.js:31-31]().
*   **Checksum**: An 8-byte SHA-256 hash (truncated) appended to each packet before encryption [src/transforms/encryption.js:16-25]().

*Sources: [src/transforms/encryption.js:1-105](), [src/options.js:1-52](), [index.d.ts:1-170]()*