<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/android/src/services/cursor.ts](apps/android/src/services/cursor.ts)
- [apps/android/tests/cursor-frame.test.ts](apps/android/tests/cursor-frame.test.ts)
- [docs/plugin-integration.md](docs/plugin-integration.md)
- [docs/protocol.md](docs/protocol.md)
- [packages/client-core/src/acp-client.ts](packages/client-core/src/acp-client.ts)
- [packages/plugin/README.md](packages/plugin/README.md)
- [packages/plugin/src/acp/gateway.ts](packages/plugin/src/acp/gateway.ts)
- [packages/plugin/src/acp/method-policy.ts](packages/plugin/src/acp/method-policy.ts)
- [packages/plugin/src/acp/virtual-contract.ts](packages/plugin/src/acp/virtual-contract.ts)
- [packages/plugin/src/acp/virtual-harness.ts](packages/plugin/src/acp/virtual-harness.ts)
- [packages/plugin/src/server-api.ts](packages/plugin/src/server-api.ts)
- [packages/plugin/src/server-connection.ts](packages/plugin/src/server-connection.ts)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/plugin/tests/acp-gateway.test.ts](packages/plugin/tests/acp-gateway.test.ts)
- [packages/plugin/tests/acp-method-policy.test.ts](packages/plugin/tests/acp-method-policy.test.ts)
- [packages/plugin/tests/acp-virtual-harness.test.ts](packages/plugin/tests/acp-virtual-harness.test.ts)
- [packages/plugin/tests/server-api.test.ts](packages/plugin/tests/server-api.test.ts)
- [packages/plugin/tests/server-connection.test.ts](packages/plugin/tests/server-connection.test.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)
- [packages/webrtc/src/adaptive-transport.ts](packages/webrtc/src/adaptive-transport.ts)
- [packages/webrtc/tests/relay-transport.test.ts](packages/webrtc/tests/relay-transport.test.ts)

</details>



## Purpose and Scope

This glossary defines core architectural concepts, security primitives, protocol elements, transport mechanisms, and agent integration domains used across the `ds-harness-remote` codebase. It serves as a reference linking natural language domain concepts to their concrete code entities, classes, and file paths.

Sources: [README.md:1-124](), [docs/protocol.md:1-65]()

---

## 1. Core System & Entity Terms

### Host
The computer running DeepSeek Harness alongside the remote plugin runtime (`HostPluginRuntime`). It acts as a secure server that exposes local workspaces, terminals, and agent tools to authorized clients without requiring a public IP or listening port.
- Code entity: `HostPluginRuntime` [packages/plugin/src/service.ts:64-579]()

### Client
A remote controller application (such as the DSH Desktop plugin sidebar, Web application, or Android native app) that connects to a Host via an end-to-end encrypted channel to control sessions and workspaces.
- Code entity: `HostConnectedClient` [packages/plugin/src/service.ts:43-48]()

### Peer
A cryptographic and organizational record representing a trusted remote device (Host or Client) bound by account membership and a public identity key.
- Code entity: `TrustedPeer` [packages/plugin/src/identity-store.ts:1-50]()

### Connection Controller
The runtime component responsible for managing multiple concurrent client connections, enforcing multi-client isolation, and dispatching events per connection.
- Code entity: `ConnectionController` [packages/plugin/src/connection-controller.ts:1-100]()

### RpcRouter
The message router that multiplexes incoming remote procedure call (RPC) requests from a connected peer and routes them to appropriate domain handlers (such as Harness bridges, Codex, ACP, or file viewers).
- Code entity: `RpcRouter` [packages/plugin/src/rpc-router.ts:1-80]()

Sources: [packages/plugin/src/service.ts:43-64](), [packages/plugin/src/connection-controller.ts:1-100](), [packages/plugin/src/rpc-router.ts:1-80]()

---

## 2. Cryptography & Security Terms

### Noise IK
The fixed cryptographic handshake and secure channel protocol (`Noise_IK_25519_ChaChaPoly_SHA256`) used for all end-to-end encrypted business traffic between Client and Host.
- Code entity: `NoiseIkSession` [packages/crypto/src/noise.ts:1-120]()

### SecureMessageCodec
The codec responsible for framing, encryption, decryption, and fragmentation of business messages over the transport layer.
- Code entity: `SecureMessageCodec` [packages/crypto/src/codec.ts:1-100]()

### HostServerApi
The REST client used by the Host plugin to authenticate with the remote control server, fetch device metadata, and manage credentials.
- Code entity: `HostServerApi` [packages/plugin/src/server-api.ts:1-100]()

Sources: [packages/crypto/src/noise.ts:1-120](), [packages/crypto/src/codec.ts:1-100](), [packages/plugin/src/server-api.ts:1-100]()

---

## 3. Transport & Networking Terms

### Adaptive Transport
The multi-tier fallback connection mechanism that negotiates network paths in the order of `LAN -> P2P -> TURN -> Relay`.
- Code entity: `AdaptiveTransport` [packages/webrtc/src/adaptive-transport.ts:1-150]()

### Relay
An opaque server-side fallback mechanism that forwards encrypted control frames and data payloads when direct P2P or TURN connections cannot be established.
- Code entity: `RelayPayload`, `HostServerConnection` [packages/plugin/src/server-connection.ts:65-90]()

### Control Lease
A lease management mechanism that tracks connection liveness and preserves state during temporary network disconnections or session recovery windows.
- Code entity: `ControlLease` [packages/webrtc/src/lease.ts:1-80]()

### HostServerConnection
The persistent WebSocket control connection maintained by the Host plugin to receive incoming client connection requests, handle WebRTC signaling, and coordinate transport selection.
- Code entity: `HostServerConnection` [packages/plugin/src/server-connection.ts:92-140]()

Sources: [packages/webrtc/src/adaptive-transport.ts:1-150](), [packages/plugin/src/server-connection.ts:65-140]()

---

## 4. Harness Business & Agent Integration Terms

### Typert Remote carrier
The official session and transport protocol carrier (`v3`) used to tunnel DeepSeek Harness RPC calls, streams, and events over the secure channel.
- Code entity: `HarnessRemoteBridge` [packages/plugin/src/harness-remote-bridge.ts:1-100]()

### ACP (Agent Client Protocol)
The protocol (`agent.acp.v1`) and integration gateway that enables native remote workspace and tool access for external AI coding tools (such as Cursor, Claude, Hermes, and OpenCode).
- Code entity: `AcpRemoteGateway` [packages/plugin/src/acp/gateway.ts:1-100]()

### Virtual Harness
A browser-safe, in-memory Harness projection layer that maps non-Harness backend workspaces (like ACP or Codex) onto the native DSH workspace, session, and composer UI surface.
- Code entity: `AcpVirtualHarness` [packages/plugin/src/acp/virtual-harness.ts:45-85]()

### Workspace
A project or directory container managed either by DeepSeek Harness or projected through an ACP/Codex backend integration.
- Code entity: `AcpVirtualWorkspaceView` [packages/plugin/src/acp/virtual-catalog.ts:1-50]()

### Trajectory (Session History)
Bounded conversation histories, event streams, and transcripts read or synchronized from active remote sessions.
- Code entity: `AcpLiveProjection` [packages/plugin/src/acp/virtual-live.ts:1-60]()

### Bot mode
A specialized mobile client execution mode powered by external companion integrations to streamline automated prompts and responses.
- Code entity: `README.md` [README.md:106-110]()

### CodexRemoteDomain
The domain manager and app-server client that projects Codex project threads and workspaces into the remote control UI.
- Code entity: `CodexRemoteDomain` [packages/plugin/src/codex/domain.ts:1-80]()

### LoopbackHost
A security-governed proxy service that exposes authorized local development-service previews through the remote session.
- Code entity: `LoopbackHost` [packages/plugin/src/loopback-host.ts:1-70]()

### FileViewerBridge
The bridge component that exposes workspace file hierarchies, directory stats, and bounded read-only file content previews to remote clients.
- Code entity: `RemoteFileViewerBridge` [packages/plugin/src/file-viewer-bridge.ts:1-60]()

Sources: [packages/plugin/src/harness-remote-bridge.ts:1-100](), [packages/plugin/src/acp/gateway.ts:1-100](), [packages/plugin/src/acp/virtual-harness.ts:45-85](), [packages/plugin/src/codex/domain.ts:1-80](), [packages/plugin/src/loopback-host.ts:1-70](), [packages/plugin/src/file-viewer-bridge.ts:1-60]()

---

## 5. Architectural & Entity Mapping Diagrams

### Diagram 1: Control Plane and Routing Architecture
This diagram maps high-level control concepts (HostServerConnection, ConnectionController, RpcRouter) to their concrete codebase implementation classes.

```mermaid
graph TD
    subgraph "Control Plane"
        HSC["HostServerConnection"] --> CC["ConnectionController"]
        CC --> AC["AuthenticatedPeerChannel"]
    end
    subgraph "Routing and Isolation"
        AC --> RR["RpcRouter"]
        RR --> HRB["HarnessRemoteBridge"]
        RR --> CRD["CodexRemoteDomain"]
        RR --> ARG["AcpRemoteGateway"]
        RR --> RFB["RemoteFileViewerBridge"]
    end
    classDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/plugin/src/service.ts:64-154](), [packages/plugin/src/server-connection.ts:92-140](), [packages/plugin/src/connection-controller.ts:1-100](), [packages/plugin/src/rpc-router.ts:1-80]()

### Diagram 2: Agent and Workspace Projection Pipeline
This diagram illustrates how external agent backends and virtual harness projections bridge natural language concepts to runtime classes like `AcpVirtualHarness` and `CodexWorkspaceBridge`.

```mermaid
graph TD
    subgraph "Agent Integration Space"
        ACP["AcpRemoteGateway"] --> AVH["AcpVirtualHarness"]
        AVH --> ALP["AcpLiveProjection"]
        AVH --> AEC["AcpEventCarrier"]
    end
    subgraph "Codex Domain Space"
        CDX["CodexRemoteDomain"] --> CWB["CodexWorkspaceBridge"]
    end
    AVH --> Rer["RemoteTypertGatewayTarget"]
    CWB --> Rer
    classDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/plugin/src/service.ts:75-99](), [packages/plugin/src/acp/virtual-harness.ts:45-140](), [packages/plugin/src/codex-workspace-bridge.ts:1-16]()