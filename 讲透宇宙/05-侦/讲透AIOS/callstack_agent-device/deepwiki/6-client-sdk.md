<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 6 Client SDK · fetched 2026-11-16 -->

# Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0034-provider-plugin-registry.md](docs/adr/0034-provider-plugin-registry.md)
- [packages/contracts/src/client-gesture.ts](packages/contracts/src/client-gesture.ts)
- [packages/contracts/src/facades/client.ts](packages/contracts/src/facades/client.ts)
- [src/__tests__/agent-device-client-gesture-tap.test.ts](src/__tests__/agent-device-client-gesture-tap.test.ts)
- [src/agent-device-client.ts](src/agent-device-client.ts)
- [src/client/client-types.ts](src/client/client-types.ts)
- [src/commands/command-input.ts](src/commands/command-input.ts)
- [src/commands/interaction/index.test.ts](src/commands/interaction/index.test.ts)
- [src/commands/interaction/index.ts](src/commands/interaction/index.ts)
- [src/commands/interaction/metadata.ts](src/commands/interaction/metadata.ts)
- [src/host.test.ts](src/host.test.ts)
- [src/host.ts](src/host.ts)
- [src/mcp/__tests__/command-tools-gesture-tap.test.ts](src/mcp/__tests__/command-tools-gesture-tap.test.ts)
- [src/sdk/index.test.ts](src/sdk/index.test.ts)
- [src/sdk/index.ts](src/sdk/index.ts)
- [test/integration/installed-package-metro.test.ts](test/integration/installed-package-metro.test.ts)
- [website/docs/docs/client-api.md](website/docs/docs/client-api.md)

</details>



The **Client SDK** provides a programmatic TypeScript interface for interacting with the `agent-device` daemon [website/docs/docs/client-api.md:7-9](). It abstracts the underlying transport layers into a structured, type-safe API [website/docs/docs/client-api.md:7-8]() for controlling physical and virtual devices across supported platforms [src/sdk/index.ts:7-10]().

## Overview

The SDK is designed around the `AgentDeviceClient` interface, which organizes functionality into logical namespaces such as devices, applications, and interactions. It handles session lifecycle, command routing, and result normalization [src/agent-device-client.ts:78-154]().

### System Mapping: Client to Daemon

The following diagram illustrates how the Client SDK entities map to the execution pipeline within the Daemon.

**Client-to-Daemon Execution Flow**
```mermaid
graph TD
  subgraph "Client SDK (Code Entity Space)"
    A["createAgentDeviceClient()"] -- "creates" --> B["AgentDeviceClient"]
    B -- "calls" --> C["execute()"]
    C -- "uses" --> D["createDaemonTransport()"]
  end

  subgraph "Daemon (Code Entity Space)"
    D -- "HTTP POST" --> E["createDaemonHttpServer()"]
    E -- "routes" --> F["createRequestHandler()"]
    F -- "executes" --> G["COMMAND_DESCRIPTORS"]
  end

  subgraph "Natural Language Space"
    direction LR
    H["User Script"] --> I["Command Request"]
    I --> J["Device Action"]
  end

  A -.-> H
  C -.-> I
  G -.-> J
```
Sources: [src/agent-device-client.ts:78-83](), [src/agent-device-client.ts:116-151](), [src/sdk/index.ts:3-10]()

## Key Components

### AgentDeviceClient API
The primary entry point is the `createAgentDeviceClient` factory [website/docs/docs/client-api.md:33](). It returns an object with namespaced methods that cover the entire command surface.
*   **Typed Results**: The SDK uses typed result maps to provide specific TypeScript types for command outputs [website/docs/docs/client-api.md:18]().
*   **Normalizers**: Raw JSON responses from the daemon are processed by normalizer modules [src/agent-device-client.ts:36-53]() to provide consistent object shapes.
*   **Response Levels**: Supports `digest`, `default`, and `full` views to control the verbosity of data returned by the daemon [src/agent-device-client.ts:112-115]().

For details, see [AgentDeviceClient API](#6.1).

Sources: [website/docs/docs/client-api.md:33-48](), [src/agent-device-client.ts:36-53](), [src/agent-device-client.ts:112-115]()

### Configuration and Transport
The client is configured via `AgentDeviceClientConfig`, which includes connection details, session preferences, and platform-specific paths [website/docs/docs/client-api.md:44]().

| Configuration Field | Description |
| :--- | :--- |
| `daemonBinding` | Authentication and instance pinning configuration [src/agent-device-client.ts:86-88](). |
| `daemonLifecycle` | Management policy for embedded or remote daemon processes [website/docs/docs/client-api.md:93-103](). |
| `responseLevel` | Response verbosity control (`digest`, `default`, `full`) [src/agent-device-client.ts:112-115](). |
| `signal` | AbortSignal for request cancellation [src/agent-device-client.ts:127-130](). |

Sources: [src/agent-device-client.ts:78-151](), [packages/contracts/src/facades/client.ts:31-43]()

### Metro and React Native Integration
The SDK includes specialized support for React Native development via integration helpers [src/agent-device-client.ts:64-108](). This includes:
*   **Companion Tunnel**: Establishing a bridge between the local Metro bundler and the remote device [test/integration/installed-package-metro.test.ts:167-189]().
*   **Reloading**: Programmatic triggering of Metro reloads [src/agent-device-client.ts:91]().
*   **Session Runtime**: Reading and recording Metro session runtime hints [src/agent-device-client.ts:97-108]().

For details, see [Metro and React Native Integration](#6.2).

Sources: [src/agent-device-client.ts:64-108](), [test/integration/installed-package-metro.test.ts:167-189]()

### Remote Daemon, Proxy, and Artifact Handling
When interacting with remote daemons or device clouds, the SDK manages artifact uploads and downloads [website/docs/docs/client-api.md:75-89]().
*   **Cloud Artifacts**: Retrieving session videos, logs, and outputs from cloud providers [website/docs/docs/client-api.md:75-89]().
*   **Artifact Adapters**: Local artifact handling through `createLocalArtifactAdapter` [website/docs/docs/client-api.md:37]().

For details, see [Remote Daemon, Proxy, and Artifact Handling](#6.3).

Sources: [website/docs/docs/client-api.md:37](), [website/docs/docs/client-api.md:75-89]()

## Command Pipeline Architecture

The SDK transforms high-level method calls into structured request objects that are sent over the transport layer [src/agent-device-client.ts:116-151]().

**Request Transformation Diagram**
```mermaid
graph TD
  subgraph "Client Side"
    A["client.apps.open()"] -- "prepares request" --> B["InternalRequestOptions"]
    B -- "buildRequestFlags" --> C["DaemonRequest"]
  end

  subgraph "Wire Protocol"
    C -- "transport()" --> D["Daemon Transport"]
  end

  subgraph "Daemon Side"
    D -- "HTTP POST" --> E["createDaemonHttpServer()"]
    E -- "dispatch" --> F["Handler Chain"]
  end
```
Sources: [src/agent-device-client.ts:116-151](), [src/commands/command-flags.ts:1-10]() (referenced)

## Related Pages
*   [AgentDeviceClient API](#6.1) — Detailed breakdown of client namespaces, factory options, and normalizers.
*   [Metro and React Native Integration](#6.2) — Deep dive into the Metro companion, tunneling, and CDP interfaces.
*   [Remote Daemon, Proxy, and Artifact Handling](#6.3) — Technical details on remote proxies, uploads, and artifact management.

---

