<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 11 Development · fetched 2026-11-12 -->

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

