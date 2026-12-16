<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 13 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/mod.rs](src/api/mod.rs)
- [src/api/schema.rs](src/api/schema.rs)
- [src/cli.rs](src/cli.rs)
- [tests/api_ping.rs](tests/api_ping.rs)
- [tests/client_mode.rs](tests/client_mode.rs)
- [tests/cross_area.rs](tests/cross_area.rs)
- [tests/detach_reattach.rs](tests/detach_reattach.rs)
- [tests/multi_client.rs](tests/multi_client.rs)
- [tests/server_headless.rs](tests/server_headless.rs)
- [tests/support/mod.rs](tests/support/mod.rs)

</details>



Herdr's testing infrastructure is engineered to ensure the robustness and correctness of the client-server boundary, JSON-RPC API, and terminal session persistence through restarts and live handoff scenarios. It employs an approach blending unit testing with deep integration tests that spawn actual `herdr` binaries within isolated environments. This rigorous setup exercises real IPC mechanisms, terminal synchronization, and protocol interactions under authentic runtime conditions.

The test suite resides under the `tests/` directory and organizes tests by feature area and functionality, using a shared test support harness for process control and environment isolation.

For detailed technical depth on specific subsets, see the child pages:
- For API test suites, real server spin-ups, event subscriptions, and protocol guards, see [Integration and API Tests](#13.1).
- For multi-client coordination, cross-area persistence, headless server operation, surface-interest deltas, and live handoffs, see [Client and Server Tests](#13.2).

---

## Test Support Harness

The test support harness underpins all integration and end-to-end tests, offering critical lifecycle and isolation services:

- **Process Lifecycle Management:** Registers spawned PIDs globally to guarantee all child `herdr` server and client processes are terminated post-test, mitigating resource leakage even if tests fail or panic during execution [tests/support/mod.rs:29-55]().
- **Isolated Environment Setup:** Generates unique temporary directories per test execution that serve as isolated `XDG_CONFIG_HOME` and `XDG_RUNTIME_DIR` [tests/api_ping.rs:19-25](), [tests/support/mod.rs:70-81]().
- **Unix Socket and File Polling:** Provides utilities that block until expected Unix domain sockets or files appear, synchronizing test initiation with server readiness signals [tests/support/mod.rs:116-136]().
- **Message Framing and Binary Encoding:** Implements varint encoding, framing, and decoding routines to facilitate binary protocol testing reliably [tests/support/mod.rs:138-214]().

### Test Support Initialization and Process Isolation

```mermaid
graph TD
  subgraph "Test Execution"
    TestFunc["unique_test_dir"]
    UniqueDir["unique_test_dir()"]
  end
  subgraph "Support Module"
    RegRuntime["support::register_runtime_dir"]
    RegPid["support::register_spawned_herdr_pid"]
    StopProc["support::stop_spawned_herdr"]
  end
  subgraph "OS & Filesystem"
    RuntimeDir["XDG_RUNTIME_DIR"]
    ServerChild["portable_pty::Child"]
  end

  TestFunc --> UniqueDir
  UniqueDir --> RegRuntime
  RegRuntime --> RuntimeDir
  TestFunc --> ServerChild
  ServerChild --> RegPid
  TestFunc --> StopProc
  StopProc --> ServerChild
```

Sources: [tests/support/mod.rs:29-81](), [tests/api_ping.rs:19-52]()

---

## Integration and API Tests

Integration tests exercise the full JSON-RPC API exposed by the `herdr server`. They spawn the server binary with fresh configuration and runtime paths and communicate via the API socket (`HERDR_SOCKET_PATH`). The tests send JSON-encoded RPC requests over a Unix stream, validating responses and server event broadcasts.

Key mechanisms covered include:
- **Method Variant Coverage:** Every method of the API `Method` enumeration is tested across workspaces, tabs, panes, agents, and server controls [src/api/schema.rs:35-130]().
- **Event Subscription Verification:** Clients subscribe to server event streams through the `EventHub`, confirming asynchronous notifications [src/api/mod.rs:2-11](), [tests/api_ping.rs:164-214]().
- **Protocol Compatibility Guard:** Protocol versions are enforced and tested for compatibility [tests/api_ping.rs:59-75]().

For detailed flows and test implementations, see [Integration and API Tests](#13.1).

### Server Spawn and JSON-RPC Request Flow

```mermaid
graph TD
  subgraph "Test Code"
    SpawnHerdr["api_ping::spawn_herdr"]
    JsonReader["JsonLineReader::connect"]
  end

  subgraph "Process Core"
    HerdrServer["herdr server binary"]
    UnixSock["UnixStream socket"]
  end

  subgraph "API Subsystem"
    ReqStruct["schema::Request"]
    MethodEnum["schema::Method enum"]
    EventHub["api::EventHub"]
  end

  SpawnHerdr --> HerdrServer
  HerdrServer --> UnixSock
  JsonReader --> UnixSock
  UnixSock --> ReqStruct
  ReqStruct --> MethodEnum
  MethodEnum --> EventHub
```

Sources: [tests/api_ping.rs:89-214](), [src/api/schema.rs:35-41](), [src/api/mod.rs:2-11]()

---

## Client and Server Tests

This category addresses the interactive binary protocol relationship between the `herdr client` and `herdr server`. These tests verify multi-client synchronization, headless server operation, rendering deltas, and live PTY handoff mechanisms.

Highlights include:
- **Multi-Client Attach/Detach:** Spawning multiple client processes and verifying state synchronization across clients [tests/multi_client.rs:36-136]().
- **Live Handoff:** Server restarts and seamless live PTY descriptor handoff via `server.live_handoff` [src/api/schema.rs:48-48](), [tests/detach_reattach.rs:87-142]().
- **Headless Server Mode:** Validating server operation without an attached terminal UI [tests/server_headless.rs:101-143]().
- **Surface Interest & Deltas:** Assessing how clients receive pane surface updates and deltas [tests/client_mode.rs:85-150]().

For a thorough exploration, see [Client and Server Tests](#13.2).

### Client-Server Interaction and Multi-Client Management

```mermaid
graph LR
  subgraph "Test Suites"
    MultiClientTest["tests/multi_client.rs"]
    ClientModeTest["tests/client_mode.rs"]
    DetachTest["tests/detach_reattach.rs"]
  end

  subgraph "Helpers"
    SpawnServer["spawn_server"]
    SpawnClient["spawn_client"]
  end

  subgraph "Executables"
    ServerBin["herdr server"]
    ClientBin["herdr client"]
  end

  MultiClientTest --> SpawnServer
  MultiClientTest --> SpawnClient
  ClientModeTest --> SpawnServer
  DetachTest --> SpawnServer
  SpawnServer --> ServerBin
  SpawnClient --> ClientBin
```

Sources: [tests/multi_client.rs:78-136](), [tests/client_mode.rs:85-150](), [tests/detach_reattach.rs:87-142]()

---

## CLI Tests and Fixture Sessions

CLI tests validate proper command integration with the backend API by spawning client or server binaries with controlled environment variables and fixtures.

### Key Fixture and Environment Settings

| Fixture / Config | Purpose |
|-----------------|--------------------------------------------------------------------------|
| `HERDR_SOCKET_PATH` | Overrides the server API socket path to a unique test runtime directory |
| `onboarding = false` | Disables onboarding UI flow to prevent test hangs |
| `HERDR_DISABLE_SOUND` | Disables audio notifications during tests |
| `XDG_CONFIG_HOME` | Isolates config files to a fresh directory per test |
| `XDG_RUNTIME_DIR` | Isolates runtime and socket files uniquely per test |

Sources: [tests/api_ping.rs:118-155](), [tests/client_mode.rs:125-141]()

---

## Summary of Testing Files

| File | Responsibility |
|-----------------------------|-----------------------------------------------------------------------------------|
| `tests/api_ping.rs` | Core JSON-RPC API integration: method coverage, event subscriptions, protocol guard |
| `tests/client_mode.rs` | Thin client mode: binary protocol, rendering, input processing |
| `tests/multi_client.rs` | Multi-client attach/detach behavior and synchronization |
| `tests/detach_reattach.rs` | Session lifecycle: detach, reattach, live handoff |
| `tests/server_headless.rs` | Headless server mode tests |
| `tests/cross_area.rs` | End-to-end persistence flows and cross-area navigation |
| `tests/support/mod.rs` | Common test utilities: lifecycle management, directory isolation, socket polling |

Sources: [tests/api_ping.rs:1-218](), [tests/client_mode.rs:1-219](), [tests/multi_client.rs:1-207](), [tests/detach_reattach.rs:1-218](), [tests/server_headless.rs:1-213](), [tests/cross_area.rs:1-216](), [tests/support/mod.rs:1-215]()

---

