<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 4 Transport Layer · fetched 2026-11-19 -->

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/security/api_key_authentication.md](docs/design/security/api_key_authentication.md)
- [docs/design/v1/multiprocess/transport/request_transport.md](docs/design/v1/multiprocess/transport/request_transport.md)
- [docs/source/cli/server.rst](docs/source/cli/server.rst)
- [docs/source/mp/request_transport.rst](docs/source/mp/request_transport.rst)
- [lmcache/v1/client/transport/factory.py](lmcache/v1/client/transport/factory.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/__init__.py](lmcache/v1/multiprocess/transport/grpc_impl/__init__.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/auth.py](lmcache/v1/multiprocess/transport/grpc_impl/auth.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server_handlers.py](lmcache/v1/multiprocess/transport/grpc_impl/server_handlers.py)
- [lmcache/v1/multiprocess/transport/server_factory.py](lmcache/v1/multiprocess/transport/server_factory.py)
- [lmcache/v1/multiprocess/transport/zmq_impl/mq.py](lmcache/v1/multiprocess/transport/zmq_impl/mq.py)
- [tests/v1/multiprocess/test_client.py](tests/v1/multiprocess/test_client.py)
- [tests/v1/multiprocess/test_grpc_auth.py](tests/v1/multiprocess/test_grpc_auth.py)
- [tests/v1/multiprocess/test_protocols.py](tests/v1/multiprocess/test_protocols.py)
- [tests/v1/multiprocess/test_transport_factory.py](tests/v1/multiprocess/test_transport_factory.py)

</details>



## Purpose and Scope

The Transport Layer manages low-level request and response routing between serving engines (such as vLLM and SGLang) and the multiprocess (MP) cache server. It abstracts the underlying wire protocol through a shared RPC contract, allowing clients to transparently select between ZeroMQ (ZMQ) and gRPC (including synchronous, asynchronous, and native Rust-backed variants). 

For further details, consult the child pages:
- [ZMQ Message Queue Transport](#4.1)
- [gRPC Transports](#4.2)
- [Authentication and Package Boundaries](#4.3)

```mermaid
title "Transport Layer Client-Server Selection Architecture"
graph TD
    Engine["Serving Engine Integration"] --> Factory["RequestClientFactory\n(lmcache/v1/client/transport/factory.py)"]
    Factory -->|ZMQ Scheme| ZMQClient["ZmqMultiprocessClient\n(lmcache/v1/client/transport/zmq_impl/client.py)"]
    Factory -->|gRPC Scheme| GrpcClient["GrpcMultiprocessClient\n(lmcache/v1/client/transport/grpc_impl/client.py)"]
    
    ZMQClient -->|"TCP/IPC/Inproc"| ZMQServer["MessageQueueServer\n(lmcache/v1/multiprocess/transport/zmq_impl/server.py)"]
    GrpcClient -->|"HTTP/2 gRPC"| GrpcServer["GrpcMultiprocessServer\n(lmcache/v1/multiprocess/transport/grpc_impl/server.py)"]
```
Sources: [docs/design/v1/multiprocess/transport/request_transport.md:1-25](), [lmcache/v1/client/transport/factory.py:31-88]()

---

## 4.1 ZMQ Message Queue Transport

The ZMQ message queue transport provides a high-throughput, low-latency communication backend utilizing a DEALER-ROUTER socket pattern over TCP, IPC, or inproc channels. Client instances coordinate via a shared singleton polling loop (`ClientPollingLoop`) to multiplex socket reads and writes across background threads without spawning redundant system threads per client.

Wire serialization leverages `msgspec` for fast binary encoding of request payloads and object mappings, integrated with custom IPC and memory layout wrappers. Requests return asynchronous futures (`MessagingFuture`) or streaming responses (`MessagingStream`) to support non-blocking interactions between engine workers and the cache server.

For deep technical details, worker thread pools, affinity pools, and socket monitoring, see [ZMQ Message Queue Transport](#4.1).

Sources: [lmcache/v1/multiprocess/transport/zmq_impl/mq.py:1-40](), [docs/design/v1/multiprocess/transport/request_transport.md:26-39]()

---

## 4.2 gRPC Transports

The gRPC transport adapter exposes the uniform RPC contract over Protocol Buffers (`protobuf`), mapping snake-case descriptor methods directly to shared LMCache operations. It supports multiple server execution backends selectable via configuration: standard synchronous worker threads (`sync`), asynchronous event loops (`aio`), and a high-performance native Rust-backed server (`native`) built on `pygrpc-native`.

Error and shutdown semantics are unified across transports: connection drops or timeouts raise `MPServerUnavailableError`, while application-level failures surface as `MPRequestError`.

```mermaid
title "gRPC Server Execution Modes Architecture"
graph TD
    Inbound["Incoming gRPC Calls\n(HTTP/2)"] --> ModeSelect{"--grpc-server-mode"}
    
    ModeSelect -->|sync| SyncWorker["grpc_server_workers\n(GrpcMultiprocessServer)"]
    ModeSelect -->|aio| AioLoop["grpc.aio Event Loop\n(GrpcAioMultiprocessServer)"]
    ModeSelect -->|native| NativeRust["pygrpc-native / Tokio\n(GrpcNativeMultiprocessServer)"]
    
    SyncWorker --> Handler["Business Handlers\n(@request_handler)"]
    AioLoop --> Handler
    NativeRust --> Handler
```
Sources: [docs/design/v1/multiprocess/transport/request_transport.md:112-140](), [tests/v1/multiprocess/test_grpc_auth.py:18-30]()

For concrete implementation details, service definitions, generated stubs, and lifecycle management, see [gRPC Transports](#4.2).

---

## 4.3 Authentication and Package Boundaries

Transport security and authentication are handled via structured auth tokens using `APIKeyVerifier` and HTTP/gRPC authorization headers. The architectural boundaries strictly isolate the client SDK (`lmcache.v1.client`), transport adapters (`lmcache.v1.multiprocess.transport`), and common utility modules to prevent circular dependencies and maintain clean separation of concerns between storage drivers, client engines, and wire protocols.

For full validation rules, boundary enforcement policies, and token mechanics, see [Authentication and Package Boundaries](#4.3).

Sources: [docs/design/security/api_key_authentication.md:1-50](), [tests/v1/multiprocess/test_client.py:95-139]()

---

