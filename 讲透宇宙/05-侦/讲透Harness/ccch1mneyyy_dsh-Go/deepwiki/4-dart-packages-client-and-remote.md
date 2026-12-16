<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 4 Dart Packages: Client and Remote · fetched 2026-11-13 -->

# Dart Packages: Client and Remote

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/lib/state/connection_state.dart](app/lib/state/connection_state.dart)
- [app/test/chat/stop_reconnect_test.dart](app/test/chat/stop_reconnect_test.dart)
- [app/test/remote/local_connection_test.dart](app/test/remote/local_connection_test.dart)
- [app/test/remote/local_http_startup_test.dart](app/test/remote/local_http_startup_test.dart)
- [app/test/remote/support/ready_mux.dart](app/test/remote/support/ready_mux.dart)
- [app/test/state/host_label_l10n_test.dart](app/test/state/host_label_l10n_test.dart)
- [packages/dsh_client/lib/src/providers_api.dart](packages/dsh_client/lib/src/providers_api.dart)
- [packages/dsh_client/test/providers_api_test.dart](packages/dsh_client/test/providers_api_test.dart)

</details>



## Purpose and Scope

The `packages/dsh_client` and `packages/dsh_remote` packages form the core communication layer connecting the DSH Go Flutter application to local or remote DeepSeek Harness (DSH) engine instances. This page provides a high-level architectural overview of how the client application interacts with engines over RPC, multiplexed WebSocket streams, and secure transport layers. 

For granular technical specifications, see the child pages:
- [dsh_client API Surface](#4.1)
- [dsh_remote Transport](#4.2)

---

## Client Architecture and Engine Bridge

The DSH client architecture abstracts whether an engine runs locally inside the Android application sandbox (via a managed proot runtime) or remotely over SSH or relay links. The UI layer communicates exclusively through `HostConnection` and `DshClient` wrappers [app/lib/state/connection_state.dart:21-50]().

```mermaid
graph TD
  subgraph "UI Layer"
    UI["Flutter Riverpod UI"]
  end
  subgraph "Connection State"
    HC["HostConnection\napp/lib/state/connection_state.dart"]
  end
  subgraph "Client Package"
    DC["DshClient\npackages/dsh_client"]
    MUX["DshMux\npackages/dsh_client"]
  end
  subgraph "Transport Layer"
    CAR["DshCarrier / DshHttpCarrier\npackages/dsh_remote"]
  end
  
  UI --> HC
  HC --> DC
  DC --> MUX
  MUX --> CAR
```
*Diagram 1: Natural Language to Code Entity Space mapping the connection stack.*

Sources: [app/lib/state/connection_state.dart:21-50](), [app/test/chat/stop_reconnect_test.dart:38-79]()

---

## Local and Remote Engine Lifecycles

The application manages connections differently depending on the host kind. Local connections initialize once the native local runtime reports a running phase and provides a base URI and auth token [app/lib/state/connection_state.dart:62-83](). Remote connections establish links over SSH transports or relays.

```mermaid
graph TD
  subgraph "Initialization"
    LR["LocalRuntimeController\napp/lib/runtime/runtime_bridge.dart"]
    LCC["LocalConnectionController\napp/lib/state/connection_state.dart"]
  end
  subgraph "Client Connection"
    CON["LocalClientConnector\napp/lib/state/connection_state.dart"]
    CLI["DshClient.connect\npackages/dsh_client"]
  end
  subgraph "Mux Verification"
    MX["DshMux.ready\npackages/dsh_client"]
  end
  
  LR -->|BaseUri & Token| LCC
  LCC --> CON
  CON --> CLI
  CLI --> MX
```
*Diagram 2: Local engine connection lifecycle mapping natural events to controllers.*

Sources: [app/lib/state/connection_state.dart:62-123](), [app/test/remote/local_http_startup_test.dart:141-173]()

---

## Child Pages Overview

For complete technical documentation on each subsystem, refer to the dedicated child pages:

- **[dsh_client API Surface](#4.1)**: Covers the RPC/mux/connection layer, session APIs, files, workspace, plugins, model provider configurations (such as `llm-pi-ai` custom gateways), scheduled tasks, and incremental transcript streaming.
- **[dsh_remote Transport](#4.2)**: Covers remote host connectivity, carriers, channels, transport crypto, account and server protocols, local HTTP startup sequences, and application reconnection behavior.

---

