<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 2 Protocol and Cryptography · fetched 2026-11-13 -->

# Protocol and Cryptography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol.md](docs/protocol.md)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)

</details>



This page covers section 2 of the `ds-harness-remote` wiki, providing an overview of DSH Remote Protocol v1, its control plane framing, and the secure communication channel [docs/protocol.md:1]().

## Purpose and Scope

The DSH Remote Protocol v1 defines the interoperability boundary between Host Plugins, DSH Remote Servers, and Remote Clients [docs/protocol.md:30](). It governs device registration, account membership, control channel WebSocket handshakes, WebRTC signaling, and the encrypted end-to-end secure channel [docs/protocol.md:30](). 

As a parent page, this document provides a high-level architectural view of the protocol layers and cryptographic design. Detailed technical specifications, schemas, golden vectors, and conformance tests are maintained in the child pages linked below.

## Protocol Layers

The protocol architecture is layered from transport signaling up to Harness business logic tunnels:

```mermaid
graph TD
    subgraph "Natural Language Space: Protocol Layers"
        HTTPS["HTTPS REST API"] --> WSS["WSS Control Channel"]
        WSS --> SecureChannel["Noise IK Secure Channel"]
        SecureChannel --> RemoteProtocol["Remote Protocol (RPC / Events)"]
        RemoteProtocol --> BusinessTunnel["Harness Business Tunnel"]
    end
    subgraph "Code Entity Space"
        HTTPS_Code["HostServerApi / server-api.ts"] --> WSS_Code["HostServerConnection / server-connection.ts"]
        WSS_Code --> Crypto_Code["SecureMessageCodec / crypto.ts"]
        Crypto_Code --> Protocol_Code["RpcRouter / rpc-router.ts"]
        Protocol_Code --> Bridge_Code["HarnessRemoteBridge / harness-remote-bridge.ts"]
    end
    HTTPS -.-> HTTPS_Code
    WSS -.-> WSS_Code
    SecureChannel -.-> Crypto_Code
    RemoteProtocol -.-> Protocol_Code
    BusinessTunnel -.-> Bridge_Code

    style HTTPS fill:none,stroke:#000,stroke-width:1px
    style WSS fill:none,stroke:#000,stroke-width:1px
    style SecureChannel fill:none,stroke:#000,stroke-width:1px
    style RemoteProtocol fill:none,stroke:#000,stroke-width:1px
    style BusinessTunnel fill:none,stroke:#000,stroke-width:1px
    style HTTPS_Code fill:none,stroke:#000,stroke-width:1px
    style WSS_Code fill:none,stroke:#000,stroke-width:1px
    style Crypto_Code fill:none,stroke:#000,stroke-width:1px
    style Protocol_Code fill:none,stroke:#000,stroke-width:1px
    style Bridge_Code fill:none,stroke:#000,stroke-width:1px
```

*Sources: [docs/protocol.md:66-81](), [packages/protocol/src/index.ts:1](), [packages/plugin/src/service.ts:1]() *

## Sub-Topics and Child Pages

- [Control Frames, RPC and Schemas](#2.1) — Covers `packages/protocol` schemas, control frame encoding/decoding (`parseControlFrame`), RPC request/response structures, close semantics, frame size limits, and error codes [packages/protocol/src/index.ts:34-150]().
- [Noise IK Secure Channel](#2.2) — Covers the `packages/crypto` `Noise_IK_25519_ChaChaPoly_SHA256` implementation, cryptographic golden vectors, and `SecureMessageCodec` payload fragmentation [packages/protocol/tests/protocol.test.ts:73-92]().
- [Conformance Fixtures](#2.3) — Covers `fixtures/protocol` and `fixtures/crypto` manifests, loaders, and automated test harnesses verifying protocol compliance.

---
Sources: [docs/protocol.md:1](), [packages/protocol/src/index.ts:34-150](), [packages/protocol/tests/protocol.test.ts:73-92]()

---

