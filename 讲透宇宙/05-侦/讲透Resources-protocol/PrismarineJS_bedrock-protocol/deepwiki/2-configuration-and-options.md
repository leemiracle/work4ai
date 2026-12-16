<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 2 Configuration and Options · fetched 2026-11-16 -->

# Configuration and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/API.md](docs/API.md)
- [index.d.ts](index.d.ts)
- [src/createClient.js](src/createClient.js)
- [src/createServer.js](src/createServer.js)
- [src/options.js](src/options.js)

</details>



This page documents all configuration options available when creating clients, servers, and relay proxies in `bedrock-protocol`. It covers default values, validation rules, version management, and how options affect system behavior.

---

## Overview

Configuration options in `bedrock-protocol` control protocol versioning, network behavior, authentication, compression, and RakNet backend selection. Options are defined in `src/options.js` and merged with user-provided options during client/server creation.

**Sources:** [src/options.js:14-36](), [src/createClient.js:10-12](), [src/createServer.js:3-5]()

### Configuration Flow

The following diagram illustrates how user options are processed by `validateOptions` and applied to the connection lifecycle.

**Configuration Processing Pipeline**
```mermaid
graph TB
    UserCode["User Code<br/>createClient(options)"]
    UserCode --> Merge["Merge with defaultOptions"]
    
    Merge --> Validate["validateOptions()<br/>src/options.js"]
    
    Validate --> CheckVersion{"version in<br/>Versions?"}
    CheckVersion -->|No| ThrowError["Throw Error:<br/>Unsupported version"]
    CheckVersion -->|Yes| SetProtocolVersion["Set protocolVersion<br/>from Versions map"]
    
    SetProtocolVersion --> CheckMinVersion{"protocolVersion >=<br/>MIN_VERSION?"}
    CheckMinVersion -->|No| ThrowError2["Throw Error:<br/>Too old"]
    CheckMinVersion -->|Yes| ApplyBackend["Apply raknetBackend<br/>from useNativeRaknet"]
    
    ApplyBackend --> CreateInstance["Create Client/Server<br/>Instance"]
    CreateInstance --> UseOptions["Options used throughout<br/>connection lifecycle"]
    
    UseOptions --> LoadProtocol["createProtocol(version)"]
    UseOptions --> InitRakNet["Initialize RakNet backend"]
    UseOptions --> ConfigureCompression["Configure compression"]
    UseOptions --> SetupAuth["Setup authentication"]
```

**Sources:** [src/options.js:38-51](), [src/createClient.js:10-12]()

---

## Default Options

The `defaultOptions` object defines baseline configuration values. These are applied unless explicitly overridden by user-provided options.

**Default Options Structure**
```mermaid
graph LR
    subgraph "defaultOptions Object"
        Version["version:<br/>CURRENT_VERSION"]
        AutoInit["autoInitPlayer:<br/>true"]
        Offline["offline:<br/>false"]
        Timeout["connectTimeout:<br/>9000ms"]
        Backend["raknetBackend:<br/>'raknet-native'"]
        Workers["useRaknetWorkers:<br/>true"]
        CompAlg["compressionAlgorithm:<br/>'deflate'"]
        CompLevel["compressionLevel:<br/>7"]
        CompThreshold["compressionThreshold:<br/>512"]
    end
```

| Option | Default Value | Type | Applies To | Description |
|--------|--------------|------|------------|-------------|
| `version` | `CURRENT_VERSION` (26.10) | string | Client, Server, Relay | The Minecraft version string to use. |
| `autoInitPlayer` | `true` | boolean | Client | Automatically send `SetPlayerInitialized` after spawn. |
| `offline` | `false` | boolean | Client, Server | If true, disables Xbox Live authentication. |
| `connectTimeout` | `9000` | number | Client | Milliseconds to wait before aborting connection. |
| `raknetBackend` | `'raknet-native'` | string | Client, Server, Relay | The RakNet implementation to use. |
| `useRaknetWorkers` | `true` | boolean | Client (jsp-raknet) | Whether to use Web Workers for the JS RakNet implementation. |
| `compressionAlgorithm` | `'deflate'` | string | Server | Algorithm: `none`, `deflate`, or `snappy`. |
| `compressionLevel` | `7` | number | Client, Server | Zlib compression level (1-9). |
| `compressionThreshold` | `512` | number | Server | Minimum payload size to trigger compression. |

**Sources:** [src/options.js:14-36]()

---

## Client Options

Options specific to `createClient()` that control client connection behavior, authentication, and packet handling.

### Connection Options

| Option | Required | Type | Default | Description |
|--------|----------|------|---------|-------------|
| `host` | Conditional* | string | `127.0.0.1` | Server hostname or IP address. |
| `port` | Optional | number | `19132` | Server port to connect to. |
| `username` | Required | string | - | Profile name (online) or display name (offline). |
| `skipPing` | Optional | boolean | `false` | Skip pinging server for version/port before connecting. |
| `followPort` | Optional | boolean | `true`† | Update port from server advertisement data. |
| `connectTimeout` | Optional | number | `9000` | Milliseconds to wait before aborting connection. |

*Not required when using `realms` option.  
†Defaults to `true` unless `realms` is specified.

**Sources:** [docs/API.md:8-30](), [src/createClient.js:10-12](), [index.d.ts:30-51]()

### Authentication Options

| Option | Required | Type | Default | Description |
|--------|----------|------|---------|-------------|
| `offline` | Optional | boolean | `false` | Disable Microsoft/Xbox Live authentication. |
| `onMsaCode` | Optional | function | - | Callback for device code authentication flow. |
| `profilesFolder` | Optional | string | `.minecraft/` | Directory for cached authentication tokens. |
| `authTitle` | Optional | string | - | Game edition to sign in as (some servers verify this). |

**Sources:** [docs/API.md:14-18](), [index.d.ts:35-48]()

### Realms Options

The `realms` object enables connecting to Minecraft Realms without specifying host/port.

| Property | Type | Description |
|----------|------|-------------|
| `realmId` | string | The ID of the Realm to join. |
| `realmInvite` | string | Invite link or code for the Realm. |
| `pickRealm` | function | Callback receiving array of available Realms, must return one. |

**Sources:** [docs/API.md:26-29](), [src/createClient.js:33-34](), [index.d.ts:46]()

---

## Server Options

Options specific to `createServer()` that control server behavior and client handling.

| Option | Required | Type | Default | Description |
|--------|----------|------|---------|-------------|
| `host` | Required | string | `0.0.0.0` | Host to bind server to. |
| `port` | Optional | number | `19132` | Port to bind server to. |
| `version` | Optional | string | `CURRENT_VERSION` | Minimum client version; older clients are kicked. |
| `offline` | Optional | boolean | `false` | Disable Xbox Live authentication enforcement. |
| `maxPlayers` | Optional | number | `3` | Maximum number of concurrent players. |
| `motd` | Optional | object | - | Server message of the day configuration. |
| `advertisementFn` | Optional | function | - | Custom function returning `ServerAdvertisement` for pong. |

**Sources:** [docs/API.md:52-64](), [src/createServer.js:3-5](), [index.d.ts:53-63]()

### MOTD Configuration

The `motd` object configures server list appearance:

```javascript
{
  motd: 'Funtime Server',  // Top-level message in server list
  levelName: 'Wonderland'  // Sub-level header (level name)
}
```

**Sources:** [docs/API.md:80-84](), [index.d.ts:56-61]()

---

## Version Management

The library maintains version constants and mappings to support multiple Minecraft Bedrock versions.

**Version Resolution and Validation**
```mermaid
graph TB
    subgraph "Version Constants"
        MinVersion["MIN_VERSION<br/>'1.16.201'"]
        CurrentVersion["CURRENT_VERSION<br/>'26.10'"]
    end
    
    subgraph "Version Mapping"
        VersionsObj["Versions Object<br/>Map string → protocol number"]
        VersionsObj --> Example1["'1.16.201' → 431"]
        VersionsObj --> Example2["'26.10' → 766"]
    end
    
    subgraph "Test Configuration"
        TestedVersions["testedVersions Array"]
        TestedVersions --> CICheck{"CI Environment?"}
        CICheck -->|Yes| SkipVersions["Skip intermediate<br/>versions for speed"]
        CICheck -->|No| AllVersions["Test all versions"]
    end
    
    MinecraftData["minecraft-data<br/>bedrock versions"] --> VersionsObj
    
    ValidationFlow["validateOptions()"] --> CheckVersion["Check version in<br/>Versions object"]
    CheckVersion --> CheckMin["Check >= MIN_VERSION"]
```

**Sources:** [src/options.js:1-12]()

### Version Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIN_VERSION` | `'1.16.201'` | Oldest supported version; clients below are rejected. |
| `CURRENT_VERSION` | `'26.10'` | Latest supported version; default if not specified. |

### Versions Object

The `Versions` object maps Minecraft version strings to protocol version numbers. It is generated from `minecraft-data` release versions.

**Sources:** [src/options.js:3-8]()

---

## RakNet Backend Selection

The library supports multiple RakNet implementations via the `raknetBackend` option.

**Backend Implementation Architecture**
```mermaid
graph TB
    RaknetOption["raknetBackend Option"]
    
    RaknetOption --> Native["raknet-native<br/>(default)"]
    RaknetOption --> JSP["jsp-raknet<br/>(JavaScript port)"]
    RaknetOption --> Node["raknet-node<br/>(Rust implementation)"]
    
    Native --> NativeDesc["Original C++ implementation<br/>Requires C++ build tools<br/>Best performance"]
    JSP --> JSPDesc["Pure JavaScript<br/>No build dependencies<br/>useRaknetWorkers option"]
    Node --> NodeDesc["Rust-based native module<br/>Requires Rust toolchain<br/>Alternative native option"]
    
    LegacyOption["useNativeRaknet<br/>(deprecated)"] -->|true| Native
    LegacyOption -->|false| JSP
```

| Backend | Language | Performance | Worker Support |
|---------|----------|-------------|----------------|
| `raknet-native` | C++ | Excellent | N/A |
| `jsp-raknet` | JavaScript | Good | Yes (via `useRaknetWorkers`) |
| `raknet-node` | Rust | Excellent | N/A |

**Sources:** [src/options.js:25-28](), [docs/API.md:23-31](), [index.d.ts:21-23]()

---

## Option Validation

The `validateOptions()` function performs validation and normalization of configuration options before use.

### Validation Steps

1. **Existence Check**: The `version` must exist in the `Versions` object. If not, it throws `"Unsupported version {version}"`.
2. **Protocol Assignment**: Sets `options.protocolVersion` based on the version string.
3. **Minimum Version Check**: Ensures `options.protocolVersion` is not less than `MIN_VERSION`.
4. **Legacy Normalization**: Converts deprecated `useNativeRaknet` boolean to `raknetBackend` string.

**Sources:** [src/options.js:38-51]()

---

## Usage Examples

### Client Joining a Realm

```js
const bedrock = require('bedrock-protocol')
const client = bedrock.createClient({
  realms: {
    pickRealm: (realms) => realms[0] // Pick the first available Realm
  }
})
```
**Sources:** [README.md:69-75]()

### Server with Custom MOTD

```js
const bedrock = require('bedrock-protocol')
const server = bedrock.createServer({
  host: '0.0.0.0',
  port: 19132,
  motd: {
    motd: 'Prismarine Server',
    levelName: 'Survival'
  }
})
```
**Sources:** [docs/API.md:80-84]()

---

