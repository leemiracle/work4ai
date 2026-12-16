<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 10 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FAQ.md](docs/FAQ.md)
- [src/options.js](src/options.js)

</details>



This document provides solutions to common issues encountered when using `bedrock-protocol`, including installation problems, connection failures, authentication errors, and debugging techniques.

## Installation and Dependencies

### npm Update Issues

When updating `bedrock-protocol` or its dependencies, a standard `npm update` may not be sufficient due to nested dependency trees involving `minecraft-data` and RakNet backends.

**Issue**: Outdated protocol definitions or backends after running `npm update`.

**Solution**: Use deep dependency updates as recommended in the documentation: [README.md:37]().
```bash
npm update --depth 9999
```

### RakNet Backend Selection

The library supports multiple RakNet implementations. By default, it attempts to use `raknet-native` [src/options.js:26]().

**Issue**: Native compilation failures (C++/Rust) during installation.

**Solution**: Switch to the pure JavaScript implementation `jsp-raknet`, which requires no compilation [src/options.js:49]().
```javascript
const client = bedrock.createClient({
  host: 'localhost',
  raknetBackend: 'jsp-raknet' // Options: 'raknet-native', 'jsp-raknet', 'raknet-node'
})
```

**Sources**: [src/options.js:25-26](), [src/options.js:48-50]()

## Connection Issues

### Windows Local Connection (Loopback)

**Issue**: Cannot connect to a server running on `localhost` from the Minecraft Windows 10/11 Edition client.

**Explanation**: UWP apps like Minecraft are restricted from making local network connections (loopback) by default [docs/FAQ.md:1-2]().

**Solution**: Run PowerShell as Administrator and exempt the Minecraft package [docs/FAQ.md:3-7]().
```powershell
CheckNetIsolation LoopbackExempt -a -n="Microsoft.MinecraftUWP_8wekyb3d8bbwe"
```

**Sources**: [docs/FAQ.md:1-22](), [README.md:79]()

### Replit Connectivity

**Issue**: Connections fail or timeout when hosted on Replit.

**Explanation**: Replit environment often restricts outbound UDP connections required for the RakNet protocol [docs/FAQ.md:23-25]().

**Solution**: Use alternative cloud environments like Gitpod or GitHub Codespaces [docs/FAQ.md:27-32]().

**Sources**: [docs/FAQ.md:23-34]()

### Connection Timeout

**Issue**: Client fails to connect with a timeout error.

**Configuration**: The default `connectTimeout` is 9000ms [src/options.js:24](). If you are on a slow network or connecting to a distant server, increase this value in the `createClient` options.

**Sources**: [src/options.js:23-24]()

## Authentication and JWT Errors

### "JWT Not Active" Error

**Issue**: Clients are kicked with the message "jwt not active" [docs/FAQ.md:40]().

**Cause**: This typically occurs when the system time on the server or client is incorrect, causing the "Not Before" (`nbf`) claim in the JWT to be in the "future" relative to the validator [docs/FAQ.md:42]().

**Solution**: Synchronize the system clock on the machine running the protocol library [docs/FAQ.md:42]().

**Sources**: [docs/FAQ.md:40-42]()

### Authentication Kicks

**Issue**: Being kicked immediately during the login sequence.

**Solution**: Some servers require a specific `authTitle`. Ensure this is set if the server expects a specific client ID (e.g., Nintendo Switch vs. PC) [docs/FAQ.md:38-39]().

**Sources**: [docs/FAQ.md:35-39]()

## Version Compatibility

### Unsupported Version Error

**Issue**: `Error: Unsupported version X`.

**Explanation**: `bedrock-protocol` validates the version string against `minecraft-data`. If the version is not found in the `Versions` object, it throws an error [src/options.js:39-42]().

**Solution**: 
1. Ensure the version is supported (Minimum: `1.16.201`) [src/options.js:4]().
2. Check the `Versions` map for valid strings [src/options.js:8]().

**Sources**: [src/options.js:3-9](), [src/options.js:38-47]()

### Version Testing Matrix

To ensure stability, only a subset of versions is tested in CI to speed up builds [src/options.js:10-12]().

#### Diagram: Version Validation Flow

```mermaid
flowchart TD
    Start["bedrock.createClient(options)"] --> Validate["validateOptions(options)"]
    Validate --> CheckExists{"options.version in Versions?"}
    CheckExists -- "No" --> Warn["Console Warn & Throw Error"]
    CheckExists -- "Yes" --> CheckMin{"Protocol Version < MIN_VERSION?"}
    CheckMin -- "Yes" --> ThrowOld["Throw 'Protocol version too old'"]
    CheckMin -- "No" --> Success["Proceed with Connection"]

    subgraph "Code Entities"
        Versions["Versions Map (src/options.js)"]
        MIN_VERSION["MIN_VERSION (1.16.201)"]
    end
```

**Sources**: [src/options.js:4-12](), [src/options.js:38-50]()

## Debugging Techniques

### Enabling Debug Logs

The library uses the `debug` utility. You can enable verbose logging to see packet flows and internal state changes.

**Method**: Set the `DEBUG` environment variable to `minecraft-protocol` [README.md:125-127]().

```javascript
// At the very top of your entry file
process.env.DEBUG = 'minecraft-protocol'
```

**Sources**: [README.md:123-128](), [docs/FAQ.md:36]()

### Analyzing Packet Flow

If a client or server is misbehaving, monitoring the packet events is the first step.

#### Diagram: Debugging Data Flow

```mermaid
sequenceDiagram
    participant Net["Network (UDP/RakNet)"]
    participant Framer["Framer (src/transforms/framer.js)"]
    participant Serializer["Serializer (ProtoDef)"]
    participant Client["Client (src/client.js)"]

    Net->>Framer: Encapsulated Data
    Framer->>Serializer: Decompressed Batch
    Note over Serializer: If DEBUG='minecraft-protocol'
    Serializer-->>Client: Emit Packet Event
    Client->>Client: client.on('packet_name', ...)
```

**Sources**: [README.md:123-128](), [src/options.js:30-35]()

### Common Configuration Defaults

When troubleshooting behavior, verify if the issue stems from default settings [src/options.js:14-36]().

| Option | Default | Purpose |
| :--- | :--- | :--- |
| `autoInitPlayer` | `true` | Sends `SetPlayerInitialized` automatically [src/options.js:20]() |
| `compressionAlgorithm` | `'deflate'` | Default algorithm for server packets [src/options.js:31]() |
| `compressionThreshold` | `512` | Minimum size before compression is applied [src/options.js:35]() |
| `useRaknetWorkers` | `true` | Offloads RakNet processing to worker threads (Client only) [src/options.js:28]() |

**Sources**: [src/options.js:14-36]()

---

