<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 8 Version Support · fetched 2026-11-16 -->

# Version Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/options.js](src/options.js)

</details>



This page documents the multi-version protocol support system in `bedrock-protocol`, including version validation, protocol loading mechanisms, and version lifecycle management. The library maintains compatibility with multiple Minecraft Bedrock versions simultaneously by mapping version strings to protocol version numbers and loading version-specific protocol implementations.

For information about the protocol compilation process that generates version-specific code, see [Protocol Compilation](#8.1). For details on authentication version requirements, see [Authentication](#4.1).

## Version Configuration System

The version support system is centralized in `src/options.js`, which defines version boundaries, maintains version mappings, and provides validation logic.

### Core Version Constants

The library enforces minimum and maximum supported versions through two key constants:

```javascript
const MIN_VERSION = '1.16.201'
const CURRENT_VERSION = '26.10'
```

[src/options.js:4-6]()

The `MIN_VERSION` acts as a hard floor—clients attempting to connect with protocol versions below this threshold are rejected during validation. The `CURRENT_VERSION` serves as the default when no version is explicitly specified in client or server options. Note that `CURRENT_VERSION` may sometimes use internal protocol naming (e.g., `26.10`) reflecting the latest supported data in `minecraft-data`.

### Versions Object Mapping

The `Versions` object provides a bidirectional mapping between Minecraft version strings (e.g., `'1.21.130'`) and numeric protocol versions (e.g., `748`):

**Bedrock Version Mapping Logic**
```mermaid
graph LR
    subgraph "Versions Object"
        V1["'1.16.201'"] --> P1["448"]
        V2["'1.17.0'"] --> P2["465"]
        V3["'1.19.50'"] --> P3["560"]
        V4["'1.21.130'"] --> P4["748"]
        Dots["..."] --> DotsP["..."]
    end
    
    subgraph "Source Data"
        McData["minecraft-data<br/>bedrock versions"] --> Filter["Filter releaseType<br/>= 'release'"]
        Filter --> Map["Map minecraftVersion<br/>to version"]
        Map --> V1
        Map --> V2
        Map --> V3
        Map --> V4
        Map --> Dots
    end
```
Sources: [src/options.js:8]()

This mapping is constructed at module load time by filtering `minecraft-data` entries to include only release versions.

### Version Validation Flow

When a client or server is created, the specified version undergoes validation through `validateOptions()`:

**validateOptions Logic Flow**
```mermaid
graph TB
    Start["validateOptions(options)"] --> CheckExists{"Versions[options.version]<br/>exists?"}
    CheckExists -->|No| LogVersions["console.warn<br/>supported versions"]
    LogVersions --> ThrowUnsupported["throw Error<br/>'Unsupported version'"]
    
    CheckExists -->|Yes| SetProtocolVersion["options.protocolVersion =<br/>Versions[options.version]"]
    SetProtocolVersion --> CheckMinVersion{"protocolVersion <<br/>MIN_VERSION?"}
    
    CheckMinVersion -->|Yes| ThrowTooOld["throw Error<br/>'Protocol version too old'"]
    CheckMinVersion -->|No| HandleRaknetOption["Handle useNativeRaknet<br/>option (backward compat)"]
    HandleRaknetOption --> Success["Validation complete"]
    
    ThrowUnsupported --> End["Connection rejected"]
    ThrowTooOld --> End
    Success --> ConnectionProceed["Connection proceeds"]
```
Sources: [src/options.js:38-50]()

The validation process:
1. Checks if the version string exists in the `Versions` mapping. [src/options.js:39-42]()
2. Maps the version string to its numeric protocol version. [src/options.js:44]()
3. Ensures the protocol version meets the `MIN_VERSION` requirement. [src/options.js:45-47]()
4. Handles backward compatibility for RakNet backend selection. [src/options.js:48-49]()

### Version Testing Matrix

The library maintains a `testedVersions` array that determines which versions are validated in CI/CD pipelines. To optimize CI speed, certain "middle" versions are skipped using `skippedVersionsOnGithubCI`.

[src/options.js:11-12]()

## Protocol Loading Mechanisms

The library supports two protocol loading strategies: pre-compiled protocols for faster startup, and runtime compilation for flexibility.

### Protocol Loading Decision Tree

```mermaid
graph TB
    CreateProto["createProtocol(version)"] --> TryCompiled{"Try require<br/>data/VERSION/size.js"}
    
    TryCompiled -->|Success| UseCompiled["getProtocol(version)"]
    TryCompiled -->|Fail| RuntimeCompile["Runtime compilation"]
    
    UseCompiled --> LoadSize["Load size.js"]
    UseCompiled --> LoadWrite["Load write.js"]
    UseCompiled --> LoadRead["Load read.js"]
    
    LoadSize --> CreateCompiled["new CompiledProtodef<br/>(sizeOf, write, read)"]
    LoadWrite --> CreateCompiled
    LoadRead --> CreateCompiled
    
    RuntimeCompile --> LoadMinecraftData["require('minecraft-data')<br/>('bedrock_' + version)"]
    LoadMinecraftData --> GetProtocol["protocol.types"]
    GetProtocol --> ProtoDefCompiler["new ProtoDefCompiler()"]
    
    CreateCompiled --> ReturnProto["Return protocol instance"]
    ProtoDefCompiler --> ReturnProto
```
Sources: [src/options.js:14-16](), [README.md:85-86]()

### Pre-Compiled Protocol Loading

When pre-compiled protocol files exist (typically in `data/VERSION/`), the library loads them directly. This approach provides optimal performance since the code is already generated. For details on how these files are generated, see [Protocol Compilation](#8.1).

### Runtime Protocol Compilation

If pre-compiled files are unavailable, the system falls back to runtime compilation by loading the protocol schema from `minecraft-data` for the specified version and compiling it using `ProtoDefCompiler`.

## Supported Versions List

The library currently supports a wide range of Minecraft Bedrock versions. As of the current release, supported versions include:

| Version String | Status |
|----------------|--------|
| 1.16.201 | Minimum supported |
| 1.17.x - 1.20.x | Supported |
| 1.21.0 - 1.21.130 | Supported |
| 1.26.0 - 1.26.10 | Supported |
| 26.10 | Current/Latest |

Sources: [README.md:14](), [src/options.js:4-6]()

The complete list is dynamically maintained through `minecraft-data` and includes approximately 50+ versions.

## Version Option Configuration

### Default Version Behavior

When creating a client or server without specifying a version, the library defaults to `CURRENT_VERSION`:

```javascript
const bedrock = require('bedrock-protocol')
const client = bedrock.createClient({
  host: 'localhost',
  // version: '26.10' is used by default
})
```
Sources: [src/options.js:14-16]()

### Explicit Version Selection

To connect to a server running a specific version, provide the `version` string in the options:

```javascript
const server = bedrock.createServer({
  host: '0.0.0.0',
  port: 19132,
  version: '1.17.10', // Explicitly set version
})
```
Sources: [README.md:82-86]()

### Backward Compatibility

The library maintains backward compatibility for certain configuration flags during the validation phase, such as mapping `useNativeRaknet` to the modern `raknetBackend` option.

Sources: [src/options.js:48-49]()

---

