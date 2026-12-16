<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/PROTOCOL.md](docs/PROTOCOL.md)
- [src/muse_cli/cli.py](src/muse_cli/cli.py)
- [src/muse_cli/gateway.py](src/muse_cli/gateway.py)
- [tests/test_gateway.py](tests/test_gateway.py)

</details>



## Purpose and Scope

This page provides precise technical definitions for codebase-specific terms, architectural primitives, protocol components, and data structures used across `muse-cli`. Each entry details its architectural role, behavior, data flow, and code pointers to the relevant implementation modules.

---

## 1. Authentication and Credential Terms

### hatch_sess
The primary session cookie required by the muse.ai gateway to authenticate API calls and WebSocket connections. It must be present in the local cookie file (`~/.config/muse-cli/cookies.txt`) before any gateway commands can be executed.
- **Code Pointer:** `[src/muse_cli/cli.py:144-145]()`, `[src/muse_cli/gateway.py:132-136]()`
- **Sources:** `[src/muse_cli/cli.py:144-145]()`, `[src/muse_cli/gateway.py:132-136]()`

### Safe Storage key
The cryptographic key retrieved from the macOS Keychain (stored under entries like "Chrome Safe Storage") used by Chromium browsers to encrypt and decrypt stored session cookies on macOS.
- **Code Pointer:** `[src/muse_cli/browsers.py:1-40]()` (referenced in AGENTS overview)
- **Sources:** `[AGENTS.md:24-25]()`

### agent-browser
An external helper tool or automation script utilized on Linux and Windows platforms to interact with a running Chrome instance via remote debugging ports to extract authentication cookies when direct SQLite database reads (such as on macOS) are unavailable.
- **Code Pointer:** `[src/muse_cli/cli.py:68-122]()`
- **Sources:** `[src/muse_cli/cli.py:68-122]()`, `[AGENTS.md:21-23]()`

---

## Diagram: Natural Language to Code Entity Space (Authentication Flow)

```mermaid
graph TD
    sub5["Natural Language Space"] --> sub6["Code Entity Space"]
    sub5_1[""Export login cookies from browser""] --> sub6_1[""cli.cmd_auth_export()""]
    sub5_2[""Verify authentication token""] --> sub6_2[""gateway.fetch_access_token()""]
    sub5_3[""Discover assigned personal VM""] --> sub6_3[""gateway.fetch_session_info()""]
    sub5_4[""Obtain hatch connection token""] --> sub6_4[""gateway.fetch_hatch_token()""]

    sub6_1 --> sub6_2
    sub6_2 --> sub6_3
    sub6_3 --> sub6_4

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
```
Sources: `[src/muse_cli/cli.py:5-7]()`, `[src/muse_cli/gateway.py:101-168]()`

---

## 2. Gateway and Protocol Layer Terms

### Noise-XX
The cryptographic handshake and transport encryption protocol (`Noise_XX_25519_AESGCM_SHA256`) used over WebSockets to secure communication between `muse-cli` and the user's personal virtual machine (VM) gateway.
- **Code Pointer:** `[docs/PROTOCOL.md:18-34]()`, `[src/muse_cli/gateway.py:18-185]()`
- **Sources:** `[docs/PROTOCOL.md:18-34]()`, `[src/muse_cli/gateway.py:18-185]()`

### NoiseTransportFrame
A protobuf message structure (`ingress_rev_proxy.NoiseTransportFrame`) that wraps service request and response payloads, handling multiplexing, chunking indices, total chunks, and binary transport payload containers.
- **Code Pointer:** `[src/muse_cli/gateway.py:38-40]()`, `[tests/test_gateway.py:34-36]()`
- **Sources:** `[src/muse_cli/gateway.py:38-40]()`, `[tests/test_gateway.py:34-36]()`

### stream_id
An integer identifier assigned to multiplexed application requests and responses flowing over the encrypted Noise tunnel, allowing concurrent or interleaved traffic segregation.
- **Code Pointer:** `[docs/PROTOCOL.md:43-45]()`, `[tests/test_gateway.py:26-31]()`
- **Sources:** `[docs/PROTOCOL.md:43-45]()`, `[tests/test_gateway.py:26-31]()`

### chunk_id
An 64-bit integer identifier (`chunk_id`) used to track fragmented payloads split across multiple transport frames when messages exceed standard Noise message limits (65,535 bytes).
- **Code Pointer:** `[docs/PROTOCOL.md:35-42]()`, `[tests/test_gateway.py:34-36]()`
- **Sources:** `[docs/PROTOCOL.md:35-42]()`, `[tests/test_gateway.py:34-36]()`

### hatch
The shared gateway infrastructure host (`hatch.metaaivm.com`) and VM management architecture that orchestrates authentication, token issuance, and secure WebSocket proxying to individual personal VMs.
- **Code Pointer:** `[docs/PROTOCOL.md:29-31]()`, `[src/muse_cli/gateway.py:24-25]()`
- **Sources:** `[docs/PROTOCOL.md:29-31]()`, `[src/muse_cli/gateway.py:24-25]()`

### yolk
Service ID `5` within the gateway protocol, representing auxiliary daemon functions or internal service hooks exposed over the encrypted transport layer.
- **Code Pointer:** `[src/muse_cli/gateway.py:47]()`, `[tests/test_gateway.py:123-128]()`
- **Sources:** `[src/muse_cli/gateway.py:47]()`, `[tests/test_gateway.py:123-128]()`

### routes.json
A generated JSON file containing the 402 reverse-engineered gateway API methods, paths, and associated service mappings extracted from the muse.ai web application bundles.
- **Code Pointer:** `[src/muse_cli/routes.json:1-1]()` (loaded at `[src/muse_cli/gateway.py:44-45]()`)
- **Sources:** `[AGENTS.md:44-46]()`, `[src/muse_cli/gateway.py:44-45]()`

### desc0.bin / desc1.bin
Compiled protobuf FileDescriptorProto binary files used by `descriptor_pool` to dynamically construct message classes (`_msg()`) for framing, service requests, and responses without static stub compilation.
- **Code Pointer:** `[src/muse_cli/gateway.py:26-36]()`
- **Sources:** `[AGENTS.md:44-46]()`, `[src/muse_cli/gateway.py:26-36]()`

### Trusted Network
The secure internal network topology or access authorization context enforced by the personal VM gateway for routing authenticated instructions.
- **Code Pointer:** `[docs/PROTOCOL.md:1-25]()`
- **Sources:** `[docs/PROTOCOL.md:1-25]()`

---

## Diagram: Natural Language to Code Entity Space (Gateway Framing)

```mermaid
graph TD
    sub3["Natural Language Space"] --> sub4["Code Entity Space"]
    sub3_1[""Read incoming encrypted transport frame""] --> sub4_1[""gateway.Gateway._read_frame()""]
    sub3_2[""Reassemble chunked payloads""] --> sub4_2[""gateway.NoiseTransportFrame""]
    sub3_3[""Dispatch service application request""] --> sub4_3[""gateway.Gateway._open()""]
    sub3_4[""Parse method route table""] --> sub4_4[""gateway.ROUTES""]

    sub4_1 --> sub4_2
    sub4_1 --> sub4_3
    sub4_3 --> sub4_4

    style sub3 fill:none,stroke:#000,stroke-width:1px
    style sub4 fill:none,stroke:#000,stroke-width:1px
```
Sources: `[src/muse_cli/gateway.py:38-46]()`, `[tests/test_gateway.py:40-59]()`

---

## 3. Data and Application Concepts

### sandbox://
A virtual URI scheme (`sandbox://workspace/...`) used by the agent to reference files located inside the agent's sandboxed workspace storage. These are mapped directly to `/media/raw/` paths for binary retrieval.
- **Code Pointer:** `[src/muse_cli/gateway.py:55-75]()`, `[docs/PROTOCOL.md:82-88]()`
- **Sources:** `[src/muse_cli/gateway.py:55-75]()`, `[docs/PROTOCOL.md:82-88]()`

### side chat
A secondary, isolated chat thread scoped by a specific `session_id` parameter, allowing parallel conversations with the agent apart from the main transcript.
- **Code Pointer:** `[docs/PROTOCOL.md:58-59]()`, `[src/muse_cli/gateway.py:151-168]()`
- **Sources:** `[docs/PROTOCOL.md:58-59]()`, `[src/muse_cli/cli.py:1-10]()`

### feed unit
An individual item, post, or reaction unit in the personal agent feed stream supporting interactions like likes, loves, or dislikes.
- **Code Pointer:** `[docs/PROTOCOL.md:116-117]()`
- **Sources:** `[docs/PROTOCOL.md:116-117]()`

### idea card
Structured interactive cards or prompts executed via API endpoints (`api.idea-cards.execute`) to trigger specialized workflows or agent tasks.
- **Code Pointer:** `[docs/PROTOCOL.md:118-120]()`
- **Sources:** `[docs/PROTOCOL.md:118-120]()`

### Muse Mail
Messaging and email integration channels handled via the personal agent environment.
- **Code Pointer:** `[docs/PROTOCOL.md:1-25]()`
- **Sources:** `[docs/PROTOCOL.md:1-25]()`

### DYI export
The Do-It-Yourself data export mechanism invoked via service requests to bundle and download user workspace archives or account data streams.
- **Code Pointer:** `[src/muse_cli/gateway.py:118-122]()`, `[tests/test_gateway.py:131-143]()`
- **Sources:** `[src/muse_cli/gateway.py:118-122]()`, `[tests/test_gateway.py:131-143]()`

### presentation event
A specialized history event (`delta.presentation`) carrying rich widgets, images, files, or external links rendered by the agent following text replies.
- **Code Pointer:** `[docs/PROTOCOL.md:89-101]()`
- **Sources:** `[docs/PROTOCOL.md:89-101]()`

---

## 4. User Interface Architecture Terms

### OpenTUI
The TypeScript full-screen TUI framework built with React and Bun used for rendering interactive terminal dashboards and user interfaces.
- **Code Pointer:** `[AGENTS.md:33-37]()` (implemented in `src/muse_cli/tui/`)
- **Sources:** `[AGENTS.md:33-37]()`

### bridge
The JSON-lines protocol over stdio pipes that facilitates communication between the Python CLI launcher and the TypeScript OpenTUI process.
- **Code Pointer:** `[src/muse_cli/bridge.py:1-10]()` (referenced in `[AGENTS.md:35-37]()`)
- **Sources:** `[AGENTS.md:35-37]()`