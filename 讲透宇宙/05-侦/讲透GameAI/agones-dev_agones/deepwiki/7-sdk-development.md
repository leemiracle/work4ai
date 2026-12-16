<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 7 SDK Development · fetched 2026-11-12 -->

# SDK Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/includes/sdk.mk
- cmd/sdk-server/main.go
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/sdkserver/localsdk.go
- pkg/sdkserver/localsdk_test.go
- pkg/sdkserver/sdkserver.go
- pkg/sdkserver/sdkserver_test.go
- pkg/util/apiserver/apiserver.go
- pkg/util/apiserver/apiserver_test.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- test/sdk/go/sdk-client-test.go
- test/sdk/nodejs/.gitignore
- test/sdk/restapi/http-api-test.go

</details>



This page provides guidance for developers working on Agones SDKs across different programming languages. It covers SDK versioning, the build system, protobuf code generation, local development, and conformance testing. 

For information about the runtime SDK architecture and how the SDK sidecar integrates with GameServers in production, see [SDK Architecture](#2.3).

---

## SDK Version Synchronization

All Agones SDKs maintain synchronized version numbers across all language implementations. The authoritative version is defined in the root Makefile and propagated to all SDK packages during the build process.

### Version Definition Flow

```mermaid
graph TB
    BaseVersion["build/Makefile<br/>base_version = 1.57.0"]
    
    subgraph "SDK Packages"
        NodeJS["sdks/nodejs/package.json<br/>version: 1.57.0-dev"]
        CSharp["sdks/csharp/sdk/csharp-sdk.csproj<br/>Version: 1.57.0-dev"]
        Rust["sdks/rust/Cargo.toml<br/>version: 1.57.0-dev"]
        Unity["sdks/unity/package.json<br/>version: 1.57.0-dev"]
        Go["pkg/sdk (Go module)<br/>Versioned via Git tags"]
    end
    
    subgraph "Build Artifacts"
        NPM["npm: @google-cloud/agones-sdk"]
        NuGet["NuGet: AgonesSDK"]
        CratesIO["crates.io: agones"]
        UnityPkg["Unity Package Manager"]
        GoMod["Go Modules"]
    end
    
    BaseVersion -->|"VERSION variable"| NodeJS
    BaseVersion -->|"VERSION variable"| CSharp
    BaseVersion -->|"VERSION variable"| Rust
    BaseVersion -->|"VERSION variable"| Unity
    BaseVersion -->|"Git tag"| Go
    
    NodeJS -->|publish| NPM
    CSharp -->|publish| NuGet
    Rust -->|publish| CratesIO
    Unity -->|publish| UnityPkg
    Go -->|tag| GoMod
```

**Sources:** [build/Makefile:27](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/rust/Cargo.toml:17](), [sdks/unity/package.json:3]()

### Version Variables

| Variable | Definition | Usage |
|----------|------------|-------|
| `base_version` | Next release version (e.g., `1.57.0`) | Defined in [build/Makefile:27]() |
| `VERSION` | Full version with dev suffix | `$(base_version)-dev-$(git hash)` for development builds |
| `RELEASE_VERSION` | Clean version for releases | `$(base_version)` without dev suffix |

The version flows from `build/Makefile` to all SDK packages through environment variables during the build process. Release scripts update all package manifests simultaneously to maintain synchronization.

**Sources:** [build/Makefile:27-35]()

---

## SDK Languages and Structure

Agones provides SDKs in multiple languages, each with language-specific build tooling and package distribution.

| Language | SDK Path | Package Name | Registry |
|----------|----------|--------------|----------|
| **Go** | `sdks/go/` | `agones.dev/agones/pkg/sdk` | Go Modules |
| **Node.js** | `sdks/nodejs/` | `@google-cloud/agones-sdk` | npm |
| **C#** | `sdks/csharp/` | `AgonesSDK` | NuGet |
| **Rust** | `sdks/rust/` | `agones` | crates.io |
| **C++** | `sdks/cpp/` | (header-only) | In-tree |
| **Unity** | `sdks/unity/` | `com.googleforgames.agones` | Unity Package Manager |
| **REST API** | `sdks/restapi/` | (OpenAPI spec) | In-tree |

### Common SDK Interface

All SDKs implement the same gRPC-based interface defined in protobuf files:

- **Stable API**: `proto/sdk/sdk.proto` - Ready, Health, Shutdown, SetLabel, SetAnnotation, etc.
- **Alpha API**: `proto/sdk/alpha/alpha.proto` - Player tracking APIs
- **Beta API**: `proto/sdk/beta/beta.proto` - Counters and Lists APIs

**Sources:** [build/includes/sdk.mk:69-87](), [sdks/nodejs/package.json](), [sdks/csharp/sdk/csharp-sdk.csproj](), [sdks/rust/Cargo.toml]()

---

## SDK Build System

The SDK build system uses Docker-based build images to ensure consistent builds across languages. Each SDK has a dedicated build image with language-specific tooling.

### Build Image Hierarchy

```mermaid
graph TB
    GRPCRelease["gRPC Release<br/>v1.76.0"]
    
    BaseImage["agones-build-sdk-base<br/>build-sdk-images/tool/base/Dockerfile<br/>Contains: grpc, protoc, protobuf"]
    
    subgraph "Language Build Images"
        GoImage["agones-build-sdk-go<br/>build-sdk-images/go/Dockerfile"]
        NodeImage["agones-build-sdk-node<br/>build-sdk-images/node/Dockerfile"]
        CSharpImage["agones-build-sdk-csharp<br/>build-sdk-images/csharp/Dockerfile"]
        RustImage["agones-build-sdk-rust<br/>build-sdk-images/rust/Dockerfile"]
        CppImage["agones-build-sdk-cpp<br/>build-sdk-images/cpp/Dockerfile"]
    end
    
    subgraph "Build Commands"
        Gen["gen.sh<br/>Generate gRPC code from proto"]
        Build["build.sh<br/>Build SDK artifacts"]
        Test["test.sh<br/>Run unit tests"]
        SDKTest["sdktest.sh<br/>Run conformance tests"]
    end
    
    GRPCRelease -->|"GRPC_RELEASE_TAG"| BaseImage
    BaseImage -->|"BASE_IMAGE arg"| GoImage
    BaseImage -->|"BASE_IMAGE arg"| NodeImage
    BaseImage -->|"BASE_IMAGE arg"| CSharpImage
    BaseImage -->|"BASE_IMAGE arg"| RustImage
    BaseImage -->|"BASE_IMAGE arg"| CppImage
    
    GoImage -.-> Gen
    GoImage -.-> Build
    GoImage -.-> Test
    GoImage -.-> SDKTest
```

**Sources:** [build/includes/sdk.mk:23-26](), [build/includes/sdk.mk:102-109]()

### Build Image Versioning

Build images are versioned based on the SHA hash of their Dockerfile contents plus the gRPC release tag. This ensures builds are reproducible and cacheable:

```makefile
build_sdk_base_version = $(call sha,$(build_path)/build-sdk-images/tool/base/Dockerfile)_$(grpc_release_tag)
build_sdk_base_tag = agones-build-sdk-base:$(build_sdk_base_version)
build_sdk_version = $(call sha_dir,$(build_path)/build-sdk-images/$(SDK_FOLDER)/*)
SDK_IMAGE_TAG = agones-build-sdk-$(SDK_FOLDER):$(build_sdk_version)
```

**Sources:** [build/includes/sdk.mk:23-36]()

### Make Targets for SDK Development

| Target | Description | Example |
|--------|-------------|---------|
| `gen-all-sdk-grpc` | Generate gRPC code for all SDKs | `make gen-all-sdk-grpc` |
| `gen-sdk-grpc` | Generate gRPC code for one SDK | `make gen-sdk-grpc SDK_FOLDER=node` |
| `build-sdks` | Build all SDK packages | `make build-sdks` |
| `build-sdk` | Build one SDK package | `make build-sdk SDK_FOLDER=rust` |
| `test-sdks` | Run unit tests for all SDKs | `make test-sdks` |
| `test-sdk` | Run unit tests for one SDK | `make test-sdk SDK_FOLDER=csharp` |
| `run-sdk-conformance-test` | Run conformance tests | `make run-sdk-conformance-test SDK_FOLDER=go` |

**Sources:** [build/includes/sdk.mk:42-87]()

---

## Protobuf Code Generation

SDKs communicate with the SDK Server sidecar via gRPC. The protocol definitions are in protobuf files, and language-specific code is generated using `protoc` and gRPC plugins.

### Proto File Structure

```
proto/
├── sdk/
│   ├── sdk.proto           # Stable SDK API
│   ├── alpha/
│   │   └── alpha.proto     # Alpha features (PlayerTracking)
│   └── beta/
│       └── beta.proto      # Beta features (Counters, Lists)
└── googleapis/             # Google API common protos
```

### Code Generation Process

```mermaid
graph LR
    subgraph "Proto Files"
        SDK["proto/sdk/sdk.proto"]
        Alpha["proto/sdk/alpha/alpha.proto"]
        Beta["proto/sdk/beta/beta.proto"]
    end
    
    subgraph "Build Image"
        Protoc["protoc compiler"]
        GRPCPlugin["gRPC plugin<br/>(language-specific)"]
    end
    
    subgraph "Generated Code"
        GoGen["sdks/go/pkg/sdk/sdk.pb.go<br/>sdks/go/pkg/sdk/sdk_grpc.pb.go"]
        NodeGen["sdks/nodejs/lib/sdk_pb.js<br/>sdks/nodejs/lib/sdk_grpc_pb.js"]
        CSharpGen["sdks/csharp/sdk/generated/"]
        RustGen["sdks/rust/src/grpc/"]
    end
    
    SDK --> Protoc
    Alpha --> Protoc
    Beta --> Protoc
    
    Protoc --> GRPCPlugin
    
    GRPCPlugin -->|"--go_out<br/>--go-grpc_out"| GoGen
    GRPCPlugin -->|"--js_out<br/>--grpc_out"| NodeGen
    GRPCPlugin -->|"Grpc.Tools"| CSharpGen
    GRPCPlugin -->|"tonic-build"| RustGen
```

**Sources:** [build/includes/sdk.mk:61-66](), [sdks/csharp/sdk/csharp-sdk.csproj:34](), [sdks/rust/Cargo.toml:42-45]()

### Language-Specific Code Generation

Each SDK has a `gen.sh` script in its build image directory that invokes protoc with language-specific plugins:

**Node.js Example:**
```bash
# build-sdk-images/node/gen.sh
protoc --plugin=protoc-gen-grpc=$(which grpc_tools_node_protoc_plugin) \
  --js_out=import_style=commonjs:./sdks/nodejs/lib \
  --grpc_out=grpc_js:./sdks/nodejs/lib \
  -I ./proto -I ./proto/googleapis \
  proto/sdk/sdk.proto proto/sdk/alpha/alpha.proto proto/sdk/beta/beta.proto
```

**C# Example:**
The C# SDK uses the `Grpc.Tools` NuGet package which automatically generates code during build:
```xml
<Protobuf Include="../proto/sdk/sdk.proto;../proto/sdk/alpha/alpha.proto;../proto/sdk/beta/beta.proto" 
          AdditionalImportDirs="../proto/googleapis" 
          GrpcServices="Client" />
```

**Rust Example:**
Rust uses `tonic-build` in a `build.rs` file to generate code at compile time.

**Sources:** [sdks/csharp/sdk/csharp-sdk.csproj:34](), [sdks/rust/Cargo.toml:42-45]()

---

## Local SDK Server for Development

The Local SDK Server (`LocalSDKServer`) enables SDK development and testing without requiring a Kubernetes cluster. It simulates the production SDK Server sidecar but runs as a standalone process.

### Local vs Production SDK Server

```mermaid
graph TB
    subgraph "Production Environment"
        GamePod["GameServer Pod"]
        GameContainer["Game Container<br/>(uses SDK client)"]
        SDKSidecar["SDK Server Sidecar<br/>pkg/sdkserver/sdkserver.go<br/>SDKServer"]
        K8sAPI["Kubernetes API<br/>GameServer CRD"]
        
        GameContainer -->|"gRPC: 9357<br/>HTTP: 9358"| SDKSidecar
        SDKSidecar -->|"PATCH GameServer"| K8sAPI
    end
    
    subgraph "Local Development"
        LocalGame["Game Process<br/>(uses SDK client)"]
        LocalSDK["Local SDK Server<br/>pkg/sdkserver/localsdk.go<br/>LocalSDKServer"]
        GSFile["gameserver.yaml<br/>(optional file)"]
        
        LocalGame -->|"gRPC: 9357<br/>HTTP: 9358"| LocalSDK
        GSFile -.->|"fsnotify watches"| LocalSDK
    end
    
    style SDKSidecar fill:#e8f5e9
    style LocalSDK fill:#fff4e1
```

**Sources:** [pkg/sdkserver/localsdk.go:42-46](), [cmd/sdk-server/main.go:108-119]()

### LocalSDKServer Features

The `LocalSDKServer` provides a simulated environment for SDK testing:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **In-Memory GameServer** | `defaultGs()` returns mock GameServer | No K8s required |
| **File Watching** | `fsnotify.Watcher` monitors `gameserver.yaml` | Dynamic updates during development |
| **Test Mode** | `SetTestMode(true)` enables request recording | Verify SDK call sequences |
| **Conformance Testing** | Validates SDK behavior against spec | Ensure SDK correctness |

**Sources:** [pkg/sdkserver/localsdk.go:48-85](), [pkg/sdkserver/localsdk.go:123-154]()

### Starting the Local SDK Server

The SDK Server binary supports a `--local` flag to run in local mode:

```bash
# Start local SDK server
./bin/sdk-server.linux.amd64 --local

# With custom GameServer file
./bin/sdk-server.linux.amd64 --local --file=./gameserver.yaml

# For conformance testing
./bin/sdk-server.linux.amd64 --test=ready,health,shutdown
```

**Sources:** [cmd/sdk-server/main.go:50-70](), [cmd/sdk-server/main.go:108-119]()

### Local SDK Server Request Flow

```mermaid
sequenceDiagram
    participant SDK as SDK Client
    participant Local as LocalSDKServer
    participant FS as gameserver.yaml
    
    SDK->>Local: Ready()
    Local->>Local: recordRequest("ready")
    Local->>Local: gs.Status.State = "Ready"
    Local-->>SDK: Empty{}
    
    SDK->>Local: SetLabel(key, value)
    Local->>Local: gs.ObjectMeta.Labels[key] = value
    Local->>Local: Send update notification
    Local-->>SDK: Empty{}
    
    FS->>Local: File changed (fsnotify)
    Local->>Local: Reload GameServer from file
    Local->>Local: Notify WatchGameServer observers
    
    SDK->>Local: WatchGameServer()
    Local-->>SDK: Stream GameServer updates
```

**Sources:** [pkg/sdkserver/localsdk.go:247-258](), [pkg/sdkserver/localsdk.go:123-154]()

---

## SDK Conformance Testing

SDK conformance tests verify that each SDK implementation correctly implements the Agones SDK protocol. Tests run against a local SDK Server sidecar to ensure SDK behavior matches the specification.

### Conformance Test Categories

```mermaid
graph TB
    subgraph "Stable API Tests"
        Ready["ready<br/>SDK.Ready()"]
        Allocate["allocate<br/>SDK.Allocate()"]
        Health["health<br/>SDK.Health()"]
        Shutdown["shutdown<br/>SDK.Shutdown()"]
        SetLabel["setlabel<br/>SDK.SetLabel()"]
        SetAnnotation["setannotation<br/>SDK.SetAnnotation()"]
        GameServer["gameserver<br/>SDK.GameServer()"]
        Watch["watch<br/>SDK.WatchGameServer()"]
        Reserve["reserve<br/>SDK.Reserve()"]
    end
    
    subgraph "Alpha API Tests"
        GetPlayerCap["getplayercapacity"]
        SetPlayerCap["setplayercapacity"]
        PlayerConnect["playerconnect"]
        PlayerDisconnect["playerdisconnect"]
        GetPlayerCount["getplayercount"]
        IsPlayerConnected["isplayerconnected"]
        GetConnectedPlayers["getconnectedplayers"]
    end
    
    subgraph "Beta API Tests (Counters & Lists)"
        GetCounter["getcounter"]
        UpdateCounter["updatecounter"]
        SetCountCounter["setcountcounter"]
        SetCapacityCounter["setcapacitycounter"]
        GetList["getlist"]
        UpdateList["updatelist"]
        AddListValue["addlistvalue"]
        RemoveListValue["removelistvalue"]
    end
```

**Sources:** [build/includes/sdk.mk:37-40]()

### Conformance Test Constants

```makefile
DEFAULT_CONFORMANCE_TESTS = ready,allocate,setlabel,setannotation,gameserver,health,shutdown,watch,reserve

ALPHA_CONFORMANCE_TESTS = getplayercapacity,setplayercapacity,playerconnect,playerdisconnect,getplayercount,isplayerconnected,getconnectedplayers

COUNTS_AND_LISTS_TESTS = getcounter,updatecounter,setcountcounter,setcapacitycounter,getlist,updatelist,addlistvalue,removelistvalue
```

**Sources:** [build/includes/sdk.mk:37-40]()

### Conformance Test Architecture

```mermaid
graph TB
    subgraph "Test Execution"
        MakeTarget["make run-sdk-conformance-test<br/>SDK_FOLDER=go"]
        BuildTest["Build SDK test binary<br/>COMMAND=build-sdk-test"]
        StartSidecar["Start SDK Server Sidecar<br/>docker run agones-sdk:VERSION<br/>Ports 9357 (gRPC), 9358 (HTTP)"]
        RunTest["Run SDK Test Client<br/>COMMAND=sdktest<br/>TESTS=ready,health,shutdown"]
    end
    
    subgraph "SDK Test Client"
        TestClient["test/sdk/{language}/<br/>SDK client test binary"]
        TestSequence["Execute test sequence:<br/>1. WatchGameServer<br/>2. Ready<br/>3. SetLabel<br/>4. Allocate<br/>etc."]
    end
    
    subgraph "SDK Server Sidecar"
        Sidecar["agones-sdk container"]
        ConformanceMode["TEST env var<br/>specifies tests to run"]
        Validation["Validates SDK behavior"]
    end
    
    MakeTarget --> BuildTest
    BuildTest --> StartSidecar
    BuildTest --> RunTest
    
    RunTest -->|"AGONES_SDK_GRPC_PORT=9357<br/>AGONES_SDK_HTTP_PORT=9358"| TestClient
    StartSidecar --> Sidecar
    
    TestClient -->|"gRPC/HTTP"| Sidecar
    Sidecar --> ConformanceMode
    ConformanceMode --> Validation
```

**Sources:** [build/includes/sdk.mk:129-163](), [test/sdk/go/sdk-client-test.go]()

### Running Conformance Tests

Per-SDK conformance test targets:

```bash
# Go SDK (includes Beta features)
make run-sdk-conformance-test-go

# Node.js SDK (includes Beta features)
make run-sdk-conformance-test-node

# Rust SDK (includes Beta features)
make run-sdk-conformance-test-rust

# C++ SDK
make run-sdk-conformance-test-cpp

# REST API
make run-sdk-conformance-test-rest

# C# SDK
make run-sdk-conformance-test-csharp
```

**Sources:** [build/includes/sdk.mk:173-202]()

### Test Client Example (Go)

The Go SDK conformance test demonstrates the expected test sequence:

```go
// test/sdk/go/sdk-client-test.go

sdk, err := goSdk.NewSDK()

// Watch for GameServer updates
sdk.WatchGameServer(func(gs *pkgSdk.GameServer) {
    log.Println("Received GameServer update")
})

// Ready
sdk.Ready()

// Reserve
sdk.Reserve(5 * time.Second)

// Allocate
sdk.Allocate()

// Health
sdk.Health()

// GetGameServer
gs, _ := sdk.GameServer()

// SetLabel with GameServer metadata
sdk.SetLabel("creationTimestamp", strconv.FormatInt(gs.ObjectMeta.CreationTimestamp, 10))

// SetAnnotation
sdk.SetAnnotation("UID", uid)

// Alpha: Player tracking (if enabled)
sdk.Alpha().SetPlayerCapacity(10)
sdk.Alpha().PlayerConnect("player1")

// Beta: Counters and Lists (if enabled)
sdk.Beta().UpdateCounter("rooms", &beta.CounterUpdateRequest{CountDiff: 1})
sdk.Beta().AppendListValue("players", "player1")
```

**Sources:** [test/sdk/go/sdk-client-test.go:34-174]()

---

## SDK Implementation Checklist

When implementing or updating an SDK, ensure the following are complete:

### Required Files and Structure

- [ ] **Package Manifest**: Version synchronized with [build/Makefile:27]()
  - Node.js: `package.json` with `version` field
  - C#: `.csproj` with `<Version>` element
  - Rust: `Cargo.toml` with `version` field
  - Unity: `package.json` with `version` field

- [ ] **Build Scripts** in `build-sdk-images/{language}/`:
  - [ ] `gen.sh` - Generates gRPC code from proto files
  - [ ] `build.sh` - Builds SDK package
  - [ ] `test.sh` - Runs unit tests
  - [ ] `sdktest.sh` - Runs conformance tests

- [ ] **Dockerfile** in `build-sdk-images/{language}/Dockerfile`
  - Must inherit from `agones-build-sdk-base`
  - Install language-specific tools and dependencies

### SDK API Implementation

- [ ] **Stable API** (`sdk.proto`):
  - [ ] `Ready()`
  - [ ] `Health()`
  - [ ] `Shutdown()`
  - [ ] `Allocate()`
  - [ ] `Reserve(duration)`
  - [ ] `SetLabel(key, value)`
  - [ ] `SetAnnotation(key, value)`
  - [ ] `GameServer()` - Get current GameServer
  - [ ] `WatchGameServer(callback)` - Stream updates

- [ ] **Alpha API** (`alpha.proto`) - if `FeaturePlayerTracking` enabled:
  - [ ] `GetPlayerCapacity()`
  - [ ] `SetPlayerCapacity(count)`
  - [ ] `PlayerConnect(playerID)`
  - [ ] `PlayerDisconnect(playerID)`
  - [ ] `IsPlayerConnected(playerID)`
  - [ ] `GetConnectedPlayers()`
  - [ ] `GetPlayerCount()`

- [ ] **Beta API** (`beta.proto`) - if `FeatureCountsAndLists` enabled:
  - [ ] `GetCounter(key)`
  - [ ] `UpdateCounter(key, request)`
  - [ ] `GetList(key)`
  - [ ] `UpdateList(key, request)`
  - [ ] Additional Counter/List operations

### Testing

- [ ] **Unit Tests**: Cover SDK client logic
- [ ] **Conformance Tests**: Pass all applicable conformance tests
  - Default tests for stable API
  - Alpha tests if feature enabled
  - Beta tests if feature enabled
- [ ] **Integration Tests**: Test against local SDK server

### Documentation

- [ ] **README**: Installation and usage instructions
- [ ] **API Reference**: Document all public methods
- [ ] **Examples**: Working example in `examples/{language}-simple/`

**Sources:** [build/includes/sdk.mk:42-87](), [build/includes/sdk.mk:173-202]()

---

## Development Workflow

### Common Development Tasks

**Generate gRPC code after proto changes:**
```bash
make gen-sdk-grpc SDK_FOLDER=node
```

**Build SDK package:**
```bash
make build-sdk SDK_FOLDER=rust
```

**Run unit tests:**
```bash
make test-sdk SDK_FOLDER=csharp
```

**Run conformance tests:**
```bash
make run-sdk-conformance-test SDK_FOLDER=go
```

**Test with local SDK server:**
```bash
# Terminal 1: Start local SDK server
make run-sdk-conformance-local TESTS=ready,health,shutdown

# Terminal 2: Run your SDK client
./my-game-server
```

**Sources:** [build/includes/sdk.mk:42-87](), [build/includes/sdk.mk:129-153]()

### Feature Gate Support

SDKs must respect feature gates to enable alpha/beta features. Feature gates are passed via the `FEATURE_GATES` environment variable:

```bash
# Test with alpha features enabled
make run-sdk-conformance-test SDK_FOLDER=go \
  FEATURE_GATES="PlayerTracking=true"

# Test with beta features enabled
make run-sdk-conformance-test SDK_FOLDER=node \
  TESTS=ready,health,getcounter,updatecounter \
  FEATURE_GATES="CountsAndLists=true"
```

The SDK Server sidecar checks feature gates at runtime and returns errors for disabled features.

**Sources:** [build/Makefile:71-76](), [pkg/sdkserver/sdkserver.go:187-191]()

---

