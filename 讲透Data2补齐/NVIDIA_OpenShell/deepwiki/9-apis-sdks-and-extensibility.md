<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 9 APIs, SDKs and Extensibility · fetched 2026-11-22 -->

# APIs, SDKs and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openshell-cli/src/main.rs](crates/openshell-cli/src/main.rs)
- [crates/openshell-cli/src/run.rs](crates/openshell-cli/src/run.rs)
- [crates/openshell-cli/tests/ensure_providers_integration.rs](crates/openshell-cli/tests/ensure_providers_integration.rs)
- [crates/openshell-cli/tests/mtls_integration.rs](crates/openshell-cli/tests/mtls_integration.rs)
- [crates/openshell-cli/tests/provider_commands_integration.rs](crates/openshell-cli/tests/provider_commands_integration.rs)
- [crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs](crates/openshell-cli/tests/sandbox_create_lifecycle_integration.rs)
- [crates/openshell-cli/tests/sandbox_name_fallback_integration.rs](crates/openshell-cli/tests/sandbox_name_fallback_integration.rs)
- [crates/openshell-server/src/grpc/mod.rs](crates/openshell-server/src/grpc/mod.rs)
- [crates/openshell-server/src/grpc/policy.rs](crates/openshell-server/src/grpc/policy.rs)
- [crates/openshell-server/src/grpc/provider.rs](crates/openshell-server/src/grpc/provider.rs)
- [crates/openshell-server/src/grpc/sandbox.rs](crates/openshell-server/src/grpc/sandbox.rs)
- [crates/openshell-server/src/storage_proto.rs](crates/openshell-server/src/storage_proto.rs)
- [crates/openshell-server/tests/common/mod.rs](crates/openshell-server/tests/common/mod.rs)
- [crates/openshell-server/tests/supervisor_relay_integration.rs](crates/openshell-server/tests/supervisor_relay_integration.rs)
- [docs/how-it-works/sandboxes/overview.mdx](docs/how-it-works/sandboxes/overview.mdx)
- [proto/openshell.proto](proto/openshell.proto)
- [sdk/go/proto/openshellv1/openshell.pb.go](sdk/go/proto/openshellv1/openshell.pb.go)
- [skills/openshell-cli/SKILL.md](skills/openshell-cli/SKILL.md)

</details>



This page provides a high-level overview of OpenShell's API surface, the available Software Development Kits (SDKs), and various extension points within the system. OpenShell is designed to be extensible, allowing users to integrate with existing systems and build custom functionalities. Detailed technical information for each topic is provided in dedicated child pages.

## gRPC API and Protobuf Definitions

OpenShell exposes its core functionalities through a gRPC API defined using Protocol Buffers (Protobuf) [proto/openshell.proto:1-14](). The Protobuf definitions serve as the canonical source of truth, specifying the `OpenShell` service, RPC methods, and data structures used for communication between clients and the gateway [proto/openshell.proto:23-29](). These definitions include core resource models like `Sandbox`, `Provider`, and `Policy`, alongside specialized extensions for compute drivers, supervisor middleware, and inference routing.

For details, see [gRPC API and Protobuf Definitions](#9.1).

### API Contract Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        PublicAPI["Public API Gateway"]
        DataModel["Core Data Structures"]
    end

    subgraph "Code Entity Space"
        ProtoService["service OpenShell"]
        ProtoFile["proto/openshell.proto"]
        DataModelProto["datamodel.proto"]
    end

    PublicAPI --> ProtoService
    ProtoService --> ProtoFile
    DataModel --> DataModelProto
    ProtoFile --> DataModelProto
```
Sources: [proto/openshell.proto:1-14](), [proto/openshell.proto:23-29]()

## Python, Go, TypeScript and Rust SDKs

Official SDKs are provided for Python, Go, TypeScript, and Rust to simplify interaction with the OpenShell gateway. These client libraries wrap the underlying gRPC APIs, managing connection state, authentication providers, and TLS configuration via structures like `TlsOptions` [crates/openshell-cli/src/run.rs:40-42](). They support execution streaming, command handling, and built-in conformance tests to guarantee cross-language compatibility.

For details, see [Python, Go, TypeScript and Rust SDKs](#9.2).

### SDK Client Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        LanguageClients["Language SDKs"]
        ClientAuth["TLS and Auth Handling"]
    end

    subgraph "Code Entity Space"
        GoProto["sdk/go/proto/openshellv1/openshell.pb.go"]
        CliRun["crates/openshell-cli/src/run.rs"]
        TlsOpts["crates/openshell-cli/src/tls.rs"]
    end

    LanguageClients --> GoProto
    ClientAuth --> CliRun
    ClientAuth --> TlsOpts
```
Sources: [sdk/go/proto/openshellv1/openshell.pb.go:10-13](), [crates/openshell-cli/src/run.rs:40-42]()

## Gateway Interceptors

Gateway interceptors provide a mechanism to customize and extend gateway behavior at the gRPC request level. Interceptors handle tasks such as validating incoming requests, injecting JWT extension tokens for authorization, enforcing binding policies, and sourcing provider profile catalogs. The `governance-interceptor` serves as a primary reference implementation for custom enforcement logic.

For details, see [Gateway Interceptors](#9.3).

Sources: [crates/openshell-server/src/grpc/mod.rs:1-18]()

## Supervisor Middleware

The supervisor middleware chain enables deep customization of sandbox runtime behaviors. Defined via extension kinds such as `EXTENSION_KIND_SUPERVISOR_MIDDLEWARE` [sdk/go/proto/openshellv1/openshell.pb.go:33-41](), the middleware protocol supports remote and built-in handlers. This extension point facilitates advanced features like custom header manipulation, WebSocket connection handling, and content inspection.

For details, see [Supervisor Middleware](#9.4).

Sources: [sdk/go/proto/openshellv1/openshell.pb.go:33-41]()

---

