<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 12 External APIs and SDKs · fetched 2026-11-13 -->

# External APIs and SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-harness-api-server/Cargo.toml](crates/jcode-harness-api-server/Cargo.toml)
- [crates/jcode-harness-api-server/src/lib.rs](crates/jcode-harness-api-server/src/lib.rs)
- [crates/jcode-harness-api-server/src/translate.rs](crates/jcode-harness-api-server/src/translate.rs)
- [crates/jcode-harness-api-server/src/translate_tests.rs](crates/jcode-harness-api-server/src/translate_tests.rs)
- [crates/jcode-harness-api/examples/harness_repl.rs](crates/jcode-harness-api/examples/harness_repl.rs)
- [crates/jcode-harness-api/src/events.rs](crates/jcode-harness-api/src/events.rs)
- [crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs](crates/jcode-harness-api/src/harness_api_tests/schema_snapshot.rs)
- [crates/jcode-harness-api/src/lib.rs](crates/jcode-harness-api/src/lib.rs)
- [crates/jcode-harness-api/src/requests.rs](crates/jcode-harness-api/src/requests.rs)
- [crates/jcode-sdk/src/client.rs](crates/jcode-sdk/src/client.rs)
- [crates/jcode-sdk/src/lib.rs](crates/jcode-sdk/src/lib.rs)
- [crates/jcode-sdk/src/sdk_tests/parity.rs](crates/jcode-sdk/src/sdk_tests/parity.rs)
- [crates/jcode-sdk/tests/client_behavior.rs](crates/jcode-sdk/tests/client_behavior.rs)
- [crates/jcode-sdk/tests/lifecycle_events.rs](crates/jcode-sdk/tests/lifecycle_events.rs)
- [sdk/typescript/src/client.ts](sdk/typescript/src/client.ts)
- [sdk/typescript/src/protocol.ts](sdk/typescript/src/protocol.ts)
- [sdk/typescript/test/client.test.ts](sdk/typescript/test/client.test.ts)

</details>



The external boundary of the `jcode` agent runtime is defined by a stable, versioned protocol and officially supported SDKs in Rust and TypeScript [crates/jcode-harness-api/src/lib.rs:1-15](), [crates/jcode-sdk/src/lib.rs:1-11](). While internal subsystems and communication protocols may evolve rapidly, external clients rely on the Harness API envelope and the `jcode-harness-api-server` bridge to interact safely with the agent daemon [crates/jcode-harness-api-server/src/lib.rs:1-11](), [crates/jcode-sdk/src/client.rs:1-12]().

This section provides a high-level overview of the harness API envelope, the bridge server, and the dual-language SDK ecosystem. For deep technical details, refer to the child pages linked below:
* [Harness API and Bridge Server](#12.1)
* [Rust SDK (jcode-sdk)](#12.2)
* [TypeScript SDK](#12.3)

---

## 12.1 Harness API and Bridge Server

The `jcode-harness-api` and `jcode-harness-api-server` crates establish a versioned, newline-delimited JSON (NDJSON) communication channel [crates/jcode-harness-api/src/lib.rs:1-15](), [crates/jcode-harness-api-server/src/lib.rs:1-11](). The bridge server listens on a dedicated Unix socket or named pipe (`~/.jcode/jcode-api.sock`), translating public `ApiRequest` and `ApiEvent` structures into the internal daemon protocol [crates/jcode-harness-api-server/src/lib.rs:1-11](), [crates/jcode-harness-api/src/events.rs:5-8]().

Key architectural components include version negotiation via the `Hello` handshake [sdk/typescript/src/protocol.ts:157-157](), the stateless `BridgeState` translation logic handled by `api_request_to_legacy` and `legacy_event_to_api` [crates/jcode-harness-api-server/src/translate.rs:10-15](), [crates/jcode-harness-api-server/src/translate.rs:117-120](), and capability coverage snapshot tests [crates/jcode-harness-api/src/lib.rs:43-50]().

Diagram: Harness API Translation Boundary (Code Entity Space)
```mermaid
graph TD
    subgraph "External API Surface"
        CF["ClientFrame"]
        SF["ServerFrame"]
        Req["ApiRequest"]
        Ev["ApiEvent"]
    end

    subgraph "Bridge and Translation Layer"
        Bridge["BridgeState"]
        Trans["translate.rs"]
        Socket["api_socket_path()"]
    end

    subgraph "Internal Daemon"
        Legacy["Legacy Daemon Socket"]
        Agent["Agent Runtime"]
    end

    CF -->|"Wraps"| Req
    Req -->|"Mapped by api_request_to_legacy()"| Trans
    Trans -->|"Outbound::Legacy"| Legacy
    Legacy -->|"Processes Turn"| Agent
    Agent -->|"Internal Event"| Legacy
    Legacy -->|"legacy_event_to_api()"| Trans
    Trans -->|"Produces"| Ev
    Ev -->|"Wrapped in"| SF
    Socket -->|"Listens on"| Bridge
```
Sources: [crates/jcode-harness-api/src/lib.rs:56-78](), [crates/jcode-harness-api-server/src/translate.rs:94-115](), [crates/jcode-harness-api-server/src/lib.rs:36-40]()

For complete details on version negotiation, schema coverage, and the reference REPL implementation, see [Harness API and Bridge Server](#12.1).

---

## 12.2 Rust SDK (`jcode-sdk`)

The `jcode-sdk` crate provides a robust, thread-safe Rust client interface (`JcodeClient`) that mirrors the TypeScript SDK's feature set capability-for-capability [crates/jcode-sdk/src/client.rs:1-12](), [crates/jcode-sdk/src/lib.rs:1-11](). It handles connection lifecycle management via `UnixTransport`, request correlation over multiplexed streams, event fan-out through `EventStream`, and structured output parsing [crates/jcode-sdk/src/client.rs:30-80](), [crates/jcode-sdk/src/client.rs:153-157]().

The SDK also supports remote connections via SSH (`SshConnectOptions`), worktree management, and built-in error diagnostics [crates/jcode-sdk/src/lib.rs:114-126]().

Diagram: Rust SDK Client Architecture (Code Entity Space)
```mermaid
graph LR
    subgraph "jcode-sdk"
        Client["JcodeClient"]
        Stream["EventStream"]
        UnixTrans["UnixTransport"]
        Auth["AuthClient"]
    end

    subgraph "External Bridge"
        API["api_socket_path()"]
    end

    Client -->|"Connects via"| UnixTrans
    UnixTrans -->|"Streams frames"| API
    Client -->|"Fans out events"| Stream
    Client -->|"Manages tokens"| Auth
```
Sources: [crates/jcode-sdk/src/client.rs:30-80](), [crates/jcode-sdk/src/lib.rs:128-153]()

For details on client connection options, session tool callbacks, and diagnostics, see [Rust SDK (jcode-sdk)](#12.2).

---

## 12.3 TypeScript SDK

The `@1jehuang/jcode-sdk` npm package delivers native TypeScript and JavaScript access to the harness API over Unix sockets or Windows named pipes [sdk/typescript/src/client.ts:5-120](). It implements the client transport framing (`NdjsonDecoder`), protocol definitions (`ApiRequest`/`ApiEvent`), and launch subsystems (`launchInstance`) [sdk/typescript/src/protocol.ts:1-15](), [sdk/typescript/src/client.ts:1-38]().

Parity tests guarantee that every capability exposed in the TypeScript package matches its counterpart in the Rust crate [crates/jcode-sdk/src/sdk_tests/parity.rs:28-82]().

Diagram: TypeScript SDK Module Structure (Code Entity Space)
```mermaid
graph TD
    subgraph "@1jehuang/jcode-sdk"
        TSClient["client.ts: JcodeClient"]
        Protocol["protocol.ts: ApiRequest/ApiEvent"]
        Framing["framing.ts: NdjsonDecoder"]
        Launch["launch.ts: launchInstance"]
    end

    subgraph "Transport"
        Socket["net.createConnection()"]
    end

    TSClient -->|"Uses framing"| Framing
    Framing -->|"Parses"| Protocol
    TSClient -->|"Dials socket"| Socket
    TSClient -->|"Spawns daemon via"| Launch
```
Sources: [sdk/typescript/src/client.ts:1-20](), [sdk/typescript/src/protocol.ts:1-15]()

For details on the npm package layout, platform binary distribution, parity suites, and E2E testing, see [TypeScript SDK](#12.3).

---

