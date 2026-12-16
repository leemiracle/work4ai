<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 3 Gateway and Protocol Layer · fetched 2026-11-16 -->

# Gateway and Protocol Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/gateway.py](src/muse_cli/gateway.py)
- [tests/test_gateway.py](tests/test_gateway.py)

</details>



The Gateway and Protocol Layer establishes an authenticated, end-to-end encrypted transport channel between `muse-cli` and the user's personal virtual machine (VM) gateway [docs/PROTOCOL.md:1-25](). It handles credential exchange, WebSocket connection initialization using the Noise-XX protocol, protobuf framing, route resolution, and request/response serialization without requiring an active browser session [src/muse_cli/gateway.py:1-6]().

```mermaid
graph TD
    CLI["muse-cli Gateway Client"] -->|"fetch_access_token()"| AuthCheck["/api/auth/check"]
    AuthCheck -->|"fetch_hatch_token()"| HatchToken["/api/hatch/token"]
    HatchToken -->|"fetch_session_info()"| Session["/api/session"]
    Session -->|"WebSocket Connect"| NoiseTunnel["wss://hatch.metaaivm.com/v1/noise"]
    NoiseTunnel -->|"NoiseTransportFrame"| PersonalVM["Personal VM Gateway"]
```
Sources: `src/muse_cli/gateway.py:101-180`, `docs/PROTOCOL.md:1-25`

---

## 3.1. Authentication and Token Flow

Authentication relies on exported browser cookies (`hatch_sess`) to query `muse.ai` endpoints for short-lived access tokens and VM-specific hatch tokens [docs/PROTOCOL.md:14-15](). The client discovers the assigned personal VM identifier, checks availability, and manages `AuthError` exceptions when cookies expire [src/muse_cli/gateway.py:101-168]().

For deep technical details, see [Authentication and Token Flow](#3.1).
Sources: `docs/PROTOCOL.md:14-16`, `src/muse_cli/gateway.py:101-168`

---

## 3.2. Noise-XX Transport and Protobuf Framing

Communication with the personal VM runs over a WebSocket connection to `hatch.metaaivm.com` using the `Noise_XX_25519_AESGCM_SHA256` protocol handshake [docs/PROTOCOL.md:17-18](). Payload delivery uses `NoiseTransportFrame` protobuf structures, implementing chunking, reassembly for payloads exceeding 64KB, and thread-safe receive locks [docs/PROTOCOL.md:35-42]().

For deep technical details, see [Noise-XX Transport and Protobuf Framing](#3.2).
Sources: `docs/PROTOCOL.md:17-42`, `src/muse_cli/gateway.py:38-41`

---

## 3.3. Route Table and Descriptors

The protocol layer uses compiled protocol buffer descriptors (`desc0.bin`, `desc1.bin`) loaded into a shared descriptor pool to parse binary envelopes [src/muse_cli/gateway.py:26-32](). High-level application verbs and HTTP-like paths map to numeric service IDs (`daemon`, `sentinel`, `vault`, `authd`, `ssh_access`, `yolk`) using `routes.json` [docs/PROTOCOL.md:43-54](), [src/muse_cli/gateway.py:44-47]().

```mermaid
graph TD
    GatewayClass["Gateway"] -->|"_open()"| ServiceRequest["ServiceRequest"]
    ServiceRequest -->|"ServiceFrame"| ApplicationRequest["ApplicationRequest"]
    GatewayClass -->|"_read_frame()"| NoiseTransportFrame["NoiseTransportFrame"]
    NoiseTransportFrame -->|"Decrypt & Parse"| ServiceResponse["ServiceResponse"]
    ServiceResponse -->|"request_to() / call_json()"| CallJson["call_json() / NDJSON"]
```
Sources: `src/muse_cli/gateway.py:170-182`, `tests/test_gateway.py:14-106`

For deep technical details, see [Route Table and Descriptors](#3.3).
Sources: `docs/PROTOCOL.md:21-55`, `src/muse_cli/gateway.py:26-47`

---

## 3.4. Requests, Subscriptions and Downloads

Interactions are driven by unary requests (`call_json`), streaming file downloads (`request_to`, `media_path`), newline-delimited JSON (`NDJSON`) event subscriptions, and timeout management wrapped by `GatewayError` status handling [docs/PROTOCOL.md:43-52](), [src/muse_cli/gateway.py:55-82](), [tests/test_gateway.py:130-159]().

For deep technical details, see [Requests, Subscriptions and Downloads](#3.4).
Sources: `docs/PROTOCOL.md:43-52`, `src/muse_cli/gateway.py:55-82`, `tests/test_gateway.py:130-159`

---

