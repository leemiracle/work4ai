<!-- source: DeepWiki mcp.deepwiki.com · repo ubcctf/lumina-binja · page 2 Lumina Client and Protocol · fetched 2026-11-16 -->

# Lumina Client and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.py](client.py)

</details>



The Lumina client layer handles network communication, socket management, authentication, and RPC serialization between Binary Ninja and a remote IDA Lumina server. Implemented via the `LuminaClient` class in `[client.py:14-19]`, the client abstracts raw TCP/TLS socket streams into structured RPC operations. 

```mermaid
graph TD
    Client["LuminaClient [client.py:14]"] --> Init["__init__ [client.py:15]"]
    Init --> Recon["reconnect [client.py:44]"]
    Client --> Send["send_and_recv_rpc [client.py:23]"]
    Client --> Pull["pull_all_mds [client.py:96]"]
    Client --> Push["push_all_mds [client.py:122]"]

    Sources: client.py:14-139
```

---

## 2.1 Connection Lifecycle and Authentication

For details, see [Connection Lifecycle and Authentication](#2.1).

The connection lifecycle is managed by `reconnect()` in `[client.py:44-90]`, which reads Binary Ninja settings for host, port, TLS certificates, and Hex-Rays license paths. It opens a standard socket connection, optionally wraps it in an `ssl.SSLContext` client stream, and parses local Hex-Rays license files to extract the 6-byte binary identifier (`id`). Following socket setup, it executes an `RPC_HELO` handshake to validate protocol compatibility and authentication parameters with the server.

```mermaid
graph TD
    Settings["Settings [client.py:45]"] --> Socket["socket.connect [client.py:54]"]
    Socket --> TLS["ssl.SSLContext [client.py:58]"]
    TLS --> License["HexraysLicense [client.py:68]"]
    License --> Helo["RPC_HELO [client.py:79]"]

    Sources: client.py:44-90
```

---

## 2.2 RPC Dispatch and Error Recovery

For details, see [RPC Dispatch and Error Recovery](#2.2).

All remote procedure calls are channeled through `send_and_recv_rpc()` defined in `[client.py:23-41]`. Thread-safety is enforced using a reentrant lock (`threading.RLock`) declared in `[client.py:17]` to prevent race conditions during concurrent requests or reconnect sequences. The method serializes requests into binary packets, exchanges them over the socket, and implements single-retry error handling upon encountering a `ConnectionError` or `con.StreamError`.

```mermaid
graph TD
    Call["send_and_recv_rpc [client.py:23]"] --> Lock["threading.RLock [client.py:17]"]
    Lock --> Build["rpc_message_build [client.py:26]"]
    Build --> SendRecv["socket.send / parse [client.py:28-30]"]
    SendRecv --> ErrorCheck["StreamError [client.py:33]"]
    ErrorCheck -->|Retry| Recon["reconnect [client.py:36]"]

    Sources: client.py:17-41
```

---

## 2.3 Pull and Push Workflows

For details, see [Pull and Push Workflows](#2.3).

Bulk and single-function metadata operations are offloaded to background threads using Binary Ninja's `BackgroundTaskThread` API to maintain UI responsiveness. Methods like `pull_all_mds()` (`[client.py:96-120]`) and `push_all_mds()` (`[client.py:122-139]`) iterate over binary functions, batching requests through parsing helpers and evaluating `ResultType` return statuses to report success metrics to the user log.

```mermaid
graph TD
    Workflow["WorkflowDispatch"] --> PullAll["pull_all_mds [client.py:96]"]
    Workflow --> PushAll["push_all_mds [client.py:122]"]
    PullAll --> Thread["BackgroundTaskThread [client.py:102]"]
    PushAll --> PushThread["BackgroundTaskThread [client.py:127]"]
    Thread --> Result["ResultType [client.py:115]"]
    PushThread --> PushResult["ResultType [client.py:136]"]

    Sources: client.py:96-139
```

---

