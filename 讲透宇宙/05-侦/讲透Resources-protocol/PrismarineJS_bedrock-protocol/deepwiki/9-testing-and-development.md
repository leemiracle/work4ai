<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 9 Testing and Development · fetched 2026-11-16 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [examples/relay.js](examples/relay.js)
- [test/internal.js](test/internal.js)
- [test/internal.test.js](test/internal.test.js)
- [test/proxy.js](test/proxy.js)
- [test/proxy.test.js](test/proxy.test.js)
- [test/util.js](test/util.js)
- [test/vanilla.js](test/vanilla.js)
- [test/vanilla.test.js](test/vanilla.test.js)
- [tools/genPacketDumps.js](tools/genPacketDumps.js)
- [tools/startVanillaServer.js](tools/startVanillaServer.js)
- [types/Item.js](types/Item.js)

</details>



This document provides an overview of the testing infrastructure, development tools, and workflows for the `bedrock-protocol` library. It covers the test framework architecture, different test suites, packet dump generation, and development practices for contributors.

For information about the protocol compilation process, see [Protocol Compilation](#8.1). For details on CI/CD automation and version tracking, see [CI and Automation](#9.3).

## Overview

The `bedrock-protocol` library employs a multi-layered testing strategy that validates functionality across three dimensions:

1.  **Internal Tests** - Self-contained server and client instances running in the same process, using pre-recorded packet dumps from vanilla servers.
2.  **Vanilla Tests** - Client connections to actual Minecraft Bedrock Server instances to validate real-world compatibility.
3.  **Proxy Tests** - Relay/proxy functionality tests that verify packet forwarding and interception capabilities.

All tests are executed via Jest and run against multiple protocol versions defined in the `testedVersions` array to ensure backward compatibility across Minecraft Bedrock releases.

## Test Framework Architecture

The testing infrastructure consists of coordinated components that share common utilities and data sources:

**Natural Language to Code Entity Space: Testing Components**

```mermaid
graph TB
    subgraph "Test Runners (Jest)"
        InternalTestRunner["test/internal.test.js"]
        VanillaTestRunner["test/vanilla.test.js"]
        ProxyTestRunner["test/proxy.test.js"]
    end
    
    subgraph "Test Implementation"
        InternalImpl["test/internal.js<br/>startTest(), timedTest()"]
        VanillaImpl["test/vanilla.js<br/>clientTest()"]
        ProxyImpl["test/proxy.js<br/>proxyTest()"]
    end
    
    subgraph "Test Data"
        PacketDumps["data/VERSION/sample/<br/>packets/*.json<br/>chunks/*.bin"]
        GenDumps["tools/genPacketDumps.js<br/>dumpPackets(), hasDumps()"]
    end
    
    subgraph "Utilities"
        TestUtil["test/util.js<br/>getPort()"]
        VanillaServer["tools/startVanillaServer.js<br/>startServerAndWait2()"]
        WaitFor["src/datatypes/util.js<br/>waitFor(), sleep()"]
    end
    
    subgraph "Library Components"
        ServerClass["Server (src/server.js)"]
        ClientClass["Client (src/client.js)"]
        RelayClass["Relay (src/relay.js)"]
    end
    
    subgraph "Version Config"
        TestedVersions["src/options.js<br/>testedVersions"]
        CurrentVersion["src/options.js<br/>CURRENT_VERSION"]
    end
    
    InternalTestRunner --> InternalImpl
    VanillaTestRunner --> VanillaImpl
    ProxyTestRunner --> ProxyImpl
    
    InternalImpl --> ServerClass
    InternalImpl --> ClientClass
    InternalImpl --> PacketDumps
    InternalImpl --> GenDumps
    
    VanillaImpl --> ClientClass
    VanillaImpl --> VanillaServer
    
    ProxyImpl --> ServerClass
    ProxyImpl --> ClientClass
    ProxyImpl --> RelayClass
    
    GenDumps --> VanillaServer
    GenDumps --> ClientClass
    GenDumps --> PacketDumps
    
    InternalImpl --> TestUtil
    VanillaImpl --> TestUtil
    ProxyImpl --> TestUtil
    
    InternalImpl --> WaitFor
    VanillaImpl --> WaitFor
    ProxyImpl --> WaitFor
    
    InternalTestRunner --> TestedVersions
    VanillaTestRunner --> TestedVersions
    ProxyTestRunner --> TestedVersions
    
    InternalImpl --> CurrentVersion
```

**Sources:** [test/internal.test.js:1-19](), [test/vanilla.test.js:1-17](), [test/proxy.test.js:1-18](), [test/internal.js:1-13](), [test/vanilla.js:1-6](), [test/proxy.js:1-3](), [src/options.js:4-5]()

### Version Test Matrix

Each test suite iterates over the `testedVersions` array to validate compatibility across multiple protocol versions. The test runners use Jest's `describe` and `it` blocks to create individual test cases for each version:

| Test Suite | File | Test Function | Purpose |
| :--- | :--- | :--- | :--- |
| Internal | `test/internal.test.js` | `timedTest(version)` | In-process server/client with packet dumps |
| Vanilla | `test/vanilla.test.js` | `clientTest(version)` | Client against real Minecraft server |
| Proxy | `test/proxy.test.js` | `proxyTest(version)` | Relay forwarding validation |

The test matrix is controlled by the `testedVersions` array in `src/options.js`, which can be filtered in CI environments to skip intermediate versions and optimize build times.

**Sources:** [test/internal.test.js:8-19](), [test/vanilla.test.js:7-17](), [test/proxy.test.js:6-18](), [src/options.js:4-5]()

## Internal Tests

Internal tests create both a `Server` and `Client` instance within the same process, using pre-recorded packet dumps from vanilla servers to simulate realistic server behavior without requiring an external Minecraft server.

### Internal Test Flow

```mermaid
sequenceDiagram
    participant Test as "test/internal.test.js"
    participant Prepare as "prepare(version)"
    participant Dumps as "tools/genPacketDumps.js"
    participant Server as "Server instance"
    participant Client as "Client instance"
    participant SampleData as "data/VERSION/sample/"
    
    Test->>Prepare: prepare(version)
    Prepare->>Dumps: dumpPackets(version)
    
    alt Dumps exist
        Dumps-->>Prepare: Skip generation
    else Dumps missing
        Dumps->>Dumps: Start vanilla server
        Dumps->>Dumps: Connect test client
        Dumps->>Dumps: Capture all packets
        Dumps->>SampleData: Write JSON/binary files
    end
    
    Test->>Server: new Server({offline: true})
    Test->>Server: server.listen()
    Test->>Client: new Client({offline: true})
    
    Client->>Server: connect()
    Server->>Server: on('connect', client)
    Client->>Server: login packets
    Server->>Client: on('join')
    
    loop Load packet dumps
        Server->>SampleData: require('packets/*.json')
        Server->>Client: client.queue(packet)
    end
    
    Server->>Client: play_status: 'player_spawn'
    Client->>Client: emit('spawn')
    Client->>Test: Close connections
    Test->>Test: ok()
```

**Sources:** [test/internal.js:11-163](), [tools/genPacketDumps.js:11-108]()

### Key Components

#### Test Preparation

The `prepare()` function ensures packet dumps exist before running tests:

*   Calls `dumpPackets(version)` from `tools/genPacketDumps.js`. [test/internal.js:11-13]()
*   Checks if dumps already exist using `hasDumps(version)`. [tools/genPacketDumps.js:11-19]()
*   Skips generation if sufficient packet dumps are present (>10 files). [tools/genPacketDumps.js:14-16]()

#### Server Implementation

The test server in `test/internal.js` [test/internal.js:19-119]():
*   Creates a `Server` instance with `offline: true` mode. [test/internal.js:19]()
*   Listens on a random available port using `getPort()`. [test/internal.js:18-30]()
*   Handles `'connect'` event when clients join. [test/internal.js:42]()
*   Loads pre-recorded packets from `data/VERSION/sample/packets/` directory. [test/internal.js:21-27]()
*   Uses `client.queue()` for batched packet sending to replicate real server behavior. [test/internal.js:64-96]()
*   Sends sequence: resource packs → network settings → start game → biomes → chunks → play status. [test/internal.js:46-108]()

#### Client Implementation

The test client in `test/internal.js` [test/internal.js:122-163]():
*   Creates a `Client` instance connecting to the local server. [test/internal.js:122-128]()
*   Handles `'resource_packs_info'` to complete resource pack negotiation. [test/internal.js:132-148]()
*   Queues `'client_cache_status'` and `'request_chunk_radius'` packets. [test/internal.js:145-146]()
*   Sends periodic `'tick_sync'` packets to maintain connection. [test/internal.js:147]()
*   Waits for `'spawn'` event indicating successful join. [test/internal.js:150]()

#### Chunk Generation

The `requestChunks()` function [test/internal.js:165-208]() generates synthetic chunk data using `bedrock-provider`:
*   Creates `ChunkColumn` instances for the requested radius. [test/internal.js:180]()
*   Encodes chunks using `networkEncodeNoCache()`. [test/internal.js:195]()
*   Returns an array of `level_chunk` packet payloads. [test/internal.js:196-203]()

**Sources:** [test/internal.js:15-163]()

## Vanilla Server Tests

Vanilla tests validate the library against actual Minecraft Bedrock Server instances, ensuring real-world compatibility and detecting protocol changes.

### Vanilla Test Architecture

**Natural Language to Code Entity Space: Vanilla Integration**

```mermaid
graph TB
    subgraph "Test Process"
        TestRunner["test/vanilla.test.js"]
        TestImpl["test/vanilla.js clientTest()"]
    end
    
    subgraph "Server Management"
        StartServer["tools/startVanillaServer.js"]
        BedrockServer["minecraft-bedrock-server (npm package)"]
        ServerProcess["Bedrock Server Process (spawned)"]
    end
    
    subgraph "Client Connection"
        Client["Client instance (src/client.js)"]
        ConnectionFlow["Connection lifecycle (src/client.js)"]
        SpawnEvent["'spawn' event"]
    end
    
    subgraph "Network"
        PortAlloc["test/util.js getPort()"]
        RakNet["RakNet layer (jsp-raknet/raknet-native)"]
    end
    
    TestRunner --> TestImpl
    TestImpl --> StartServer
    StartServer --> BedrockServer
    BedrockServer --> ServerProcess
    
    TestImpl --> PortAlloc
    PortAlloc --> RakNet
    
    TestImpl --> Client
    Client --> RakNet
    RakNet --> ServerProcess
    
    Client --> ConnectionFlow
    ConnectionFlow --> SpawnEvent
    SpawnEvent --> TestImpl
    
    TestImpl --> ServerProcess
    TestImpl -.kills.-> ServerProcess
```

**Sources:** [test/vanilla.js:1-74](), [tools/startVanillaServer.js:1-11]()

### Test Execution

The `clientTest()` function [test/vanilla.js:7-72]() performs the following steps:

1.  **Server Startup**: Uses `startServerAndWait2(version, timeout, options)` to launch a Minecraft Bedrock Server process. [test/vanilla.js:13]()
    *   Allocates random ports for IPv4 and IPv6 using `getPort()`. [test/vanilla.js:11]()
    *   Configures server properties: `'server-port'`, `'server-portv6'`. [test/vanilla.js:13]()
    *   Waits up to 220 seconds for the server to accept connections. [test/vanilla.js:13]()
2.  **Client Connection**: Creates a `Client` instance with `raknetBackend: 'raknet-native'` for compatibility. [test/vanilla.js:16-23]()
3.  **Resource Pack Negotiation**: Handles `'resource_packs_info'` and `'resource_pack_stack'` events. [test/vanilla.js:31-42]()
4.  **Tick Synchronization**: Establishes periodic tick sync at 200ms intervals. [test/vanilla.js:48-50]()
5.  **Spawn Detection**: Waits for `'spawn'` event indicating successful join, then kills the server process. [test/vanilla.js:59-64]()

**Sources:** [test/vanilla.js:7-74]()

## Proxy Tests

Proxy tests validate the `Relay` class functionality, ensuring correct packet forwarding and interception between clients and upstream servers.

### Proxy Test Topology

```mermaid
graph LR
    subgraph "Test Client"
        TestClient["createClient()<br/>port: CLIENT_PORT"]
    end
    
    subgraph "Relay Instance"
        RelayServer["Relay (src/relay.js)<br/>listen: CLIENT_PORT<br/>destination: SERVER_PORT"]
        RelayLogic["Packet forwarding<br/>downQ/upQ"]
    end
    
    subgraph "Backend Server"
        BackendServer["Server (src/server.js)<br/>listen: SERVER_PORT"]
        ServerLogic["on('connect')<br/>on('join')<br/>disconnect()"]
    end
    
    TestClient -->|"RakNet"| RelayServer
    RelayServer -->|"Intercept & Forward"| RelayLogic
    RelayLogic -->|"RakNet"| BackendServer
    BackendServer --> ServerLogic
    ServerLogic -.disconnect.-> RelayLogic
    RelayLogic -.disconnect.-> TestClient
```

**Sources:** [test/proxy.js:1-68]()

### Test Execution Flow

The `proxyTest()` function [test/proxy.js:5-64]() establishes a three-component setup:

1.  **Backend Server** [test/proxy.js:10-27](): Creates a `Server` instance that disconnects the client on `'join'`.
2.  **Relay/Proxy** [test/proxy.js:32-46](): Creates a `Relay` instance that forwards packets bidirectionally.
3.  **Test Client** [test/proxy.js:51-62](): Connects to the relay and validates the disconnect message received from the backend server. [test/proxy.js:55-56]()

**Sources:** [test/proxy.js:5-68]()

## Packet Dump Generation

The packet dump system captures real packets from vanilla Minecraft servers to provide authentic test data for internal tests.

### Dump Tool Implementation

**`hasDumps(version)`** [tools/genPacketDumps.js:11-19]():
*   Checks if `data/VERSION/sample/packets/` directory exists and has at least 10 files. [tools/genPacketDumps.js:14]()

**`dump(version, force=true)`** [tools/genPacketDumps.js:23-100]():
*   Starts a vanilla server using `startServerAndWait2()`. [tools/genPacketDumps.js:28]()
*   Creates a test client to capture all packets received. [tools/genPacketDumps.js:70]()
*   Writes binary files for `level_chunk` packets. [tools/genPacketDumps.js:73-76]()
*   Serializes all other packets to JSON files. [tools/genPacketDumps.js:79-82]()

**Sources:** [tools/genPacketDumps.js:11-108]()

## Running Tests

### Local Development

Execute all test suites:
```bash
npm test
```

### Manual Packet Dump Generation

Generate packet dumps manually for the current version:
```bash
node tools/genPacketDumps.js
```

**Sources:** [tools/genPacketDumps.js:102-106]()

---

For details on the specific test framework implementation, see [Test Framework](#9.1).
For details on the structure and usage of packet dumps, see [Packet Dumps](#9.2).
For details on automated testing and CI workflows, see [CI and Automation](#9.3).

---

