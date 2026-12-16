<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 3 Transport Layer · fetched 2026-11-13 -->

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/services/secure-transport.ts](apps/android/src/services/secure-transport.ts)
- [docs/plugin-integration.md](docs/plugin-integration.md)
- [packages/plugin/src/client-secure-transport.ts](packages/plugin/src/client-secure-transport.ts)
- [packages/plugin/src/server-api.ts](packages/plugin/src/server-api.ts)
- [packages/plugin/src/server-connection.ts](packages/plugin/src/server-connection.ts)
- [packages/plugin/tests/client-secure-transport.test.ts](packages/plugin/tests/client-secure-transport.test.ts)
- [packages/plugin/tests/server-api.test.ts](packages/plugin/tests/server-api.test.ts)
- [packages/plugin/tests/server-connection.test.ts](packages/plugin/tests/server-connection.test.ts)
- [packages/webrtc/src/adaptive-transport.ts](packages/webrtc/src/adaptive-transport.ts)
- [packages/webrtc/src/index.ts](packages/webrtc/src/index.ts)
- [packages/webrtc/tests/relay-transport.test.ts](packages/webrtc/tests/relay-transport.test.ts)

</details>



The Transport Layer manages the connectivity, routing, and data transmission infrastructure between DeepSeek Harness hosts and remote clients. It implements an adaptive transport strategy prioritizing direct LAN and P2P (WebRTC) channels, falling back through TURN relay servers to a WebSocket-based relay carrier when direct traversal fails. Control messages flow over a persistent WebSocket connection authenticated via device tokens, while encrypted application payloads traverse secure channels established via Noise IK.

Sources: `packages/plugin/src/server-connection.ts:92-120`(), `packages/webrtc/src/adaptive-transport.ts:89-98`()

---

## 3.1 Host Server Connection and Server API

The host-side server connection runtime manages the primary control channel WebSocket connecting the host plugin to the remote signaling server. It handles authentication lifecycle events through `HostServerApi`, processes incoming connection requests, and coordinates credential rotation or recovery when tokens expire.

For details, see [Host Server Connection and Server API](#3.1).

Sources: `packages/plugin/src/server-connection.ts:92-185`(), `packages/plugin/src/server-api.ts:69-93`()

---

## 3.2 WebRTC Data Channels and Chunking

WebRTC integration is driven by browser and Node-side adapters leveraging `werift` for peer-to-peer data channels. The transport stack handles SDP offer/answer exchanges, ICE candidate gathering, connection state diagnostics, and message chunking to fit within data channel size constraints.

For details, see [WebRTC Data Channels and Chunking](#3.2).

Sources: `packages/webrtc/src/adaptive-transport.ts:26-38`(), `packages/webrtc/src/index.ts:21-26`()

---

## 3.3 Adaptive Transport, Relay and Reconnection

The client-side `AdaptiveTransport` coordinates the connection fallback chain (`LAN -> P2P -> TURN -> Relay`). If direct WebRTC connection attempts time out or fail, it seamlessly attaches to the assigned WebSocket relay channel, manages control lease recovery, and executes automatic client reconnection logic.

For details, see [Adaptive Transport, Relay and Reconnection](#3.3).

Sources: `packages/webrtc/src/adaptive-transport.ts:89-139`(), `packages/webrtc/src/index.ts:39-60`()

---

## 3.4 Bundled WebSocket Implementation

The plugin distribution relies on a bundled, `ws`-derived WebSocket implementation handling frame encoding, decoding, receiver/sender state machines, and per-message deflate compression within the compiled plugin artifacts.

For details, see [Bundled WebSocket Implementation](#3.4).

Sources: `packages/plugin/src/server-connection.ts:54-63`(), `packages/webrtc/src/websocket-backpressure.ts:1-20`()

---

### Diagram: Transport Layer Architecture to Code Mapping

```mermaid
graph TD
    Client["Client App"] -->|AdaptiveTransport| Adaptive["AdaptiveTransport (packages/webrtc/src/adaptive-transport.ts)"]
    Adaptive -->|Control Ch| Server["Signaling Server"]
    Adaptive -->|P2P / TURN| RTC["RtcDataChannelTransport (packages/webrtc/src/rtc-data-channel.ts)"]
    Adaptive -->|Relay Fallback| Relay["RelayTransport (packages/webrtc/src/index.ts)"]
    Host["Host Plugin"] -->|Control Loop| HConn["HostServerConnection (packages/plugin/src/server-connection.ts)"]
    HConn -->|REST / Auth| HApi["HostServerApi (packages/plugin/src/server-api.ts)"]
```
Sources: `packages/webrtc/src/adaptive-transport.ts:89-139`(), `packages/plugin/src/server-connection.ts:92-120`(), `packages/plugin/src/server-api.ts:69-93`()

---

### Diagram: Adaptive Fallback and Security Flow

```mermaid
graph TD
    Start[ConnectRequest] --> TryLAN["Try LAN / P2P"]
    TryLAN -->|Success| RTCOpen["Open DataChannel"]
    TryLAN -->|Timeout / Fail| TryTURN["Try TURN Relay"]
    TryTURN -->|Success| RTCOpen
    TryTURN -->|Fail| TryRelay["WebSocket Relay Attach"]
    RTCOpen --> Noise["Noise_IK Secure Channel (packages/crypto)"]
    TryRelay --> Noise
    Noise --> AppReady["Encrypted Remote Transport Ready"]
```
Sources: `packages/webrtc/src/adaptive-transport.ts:89-98`(), `packages/plugin/src/client-secure-transport.ts:8-57`()

---

