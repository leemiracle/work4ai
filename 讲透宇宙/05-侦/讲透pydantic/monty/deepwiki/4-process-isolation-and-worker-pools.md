<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 4 Process Isolation and Worker Pools · fetched 2026-11-25 -->

# Process Isolation and Worker Pools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-js/__test__/mount.spec.ts](crates/monty-js/__test__/mount.spec.ts)
- [crates/monty-js/ts/mountDir.ts](crates/monty-js/ts/mountDir.ts)
- [crates/monty-pool/README.md](crates/monty-pool/README.md)
- [crates/monty-pool/src/checkout.rs](crates/monty-pool/src/checkout.rs)
- [crates/monty-pool/src/lib.rs](crates/monty-pool/src/lib.rs)
- [crates/monty-pool/src/worker.rs](crates/monty-pool/src/worker.rs)
- [crates/monty-pool/tests/pool_test.rs](crates/monty-pool/tests/pool_test.rs)
- [crates/monty-python/README.md](crates/monty-python/README.md)
- [crates/monty-python/python/pydantic_monty/_monty.pyi](crates/monty-python/python/pydantic_monty/_monty.pyi)
- [crates/monty-python/src/mount.rs](crates/monty-python/src/mount.rs)
- [crates/monty-python/src/pool.rs](crates/monty-python/src/pool.rs)
- [crates/monty-python/tests/test_mount_table.py](crates/monty-python/tests/test_mount_table.py)
- [crates/monty-runtime/Cargo.toml](crates/monty-runtime/Cargo.toml)
- [crates/monty-runtime/README.md](crates/monty-runtime/README.md)
- [crates/monty-runtime/src/main.rs](crates/monty-runtime/src/main.rs)
- [docs/cli.md](docs/cli.md)
- [docs/quickstart/rust.md](docs/quickstart/rust.md)

</details>



Monty is designed to execute untrusted Python code safely. Because a sandboxed Python interpreter cannot be made completely immune to fatal low-level failures (such as C-level stack overflows or global allocator aborts), Monty uses a process-isolated architecture where the core interpreter runs exclusively inside managed worker subprocesses or remote servers [crates/monty-pool/README.md:6-11](). 

The host application coordinates these workers through elastic pools, a protobuf-based wire protocol, and structured turn-based execution loops. This ensures that a crashed worker destroys only its own execution context while the parent pool transparently handles cleanup, worker replacement, and error propagation [crates/monty-pool/README.md:8-10]().

```mermaid
graph TD
    subgraph HostProcess ["Host Process"]
        P["Pool (crates/monty-pool/src/pool.rs)"] -->|checkouts| C["Checkout (crates/monty-pool/src/checkout.rs)"]
        C -->|transport dispatch| T["MontyTransport (crates/monty-pool/src/lib.rs)"]
    end
    
    T -->|framed protobuf over stdio| S["SubprocessWorker (crates/monty-pool/src/worker.rs)"]
    T -->|gRPC / HTTP2 stream| R["RemoteWorker (crates/monty-pool/src/remote.rs)"]
    
    subgraph SandboxWorker ["Worker Process"]
        S -->|monty subprocess| W["monty binary (crates/monty-runtime/src/main.rs)"]
    end
    
    W -->|monty-alloc limits| A["LimitedAllocator (crates/monty-alloc/)"]
```
*Sources: [crates/monty-pool/README.md:3-11](), [crates/monty-pool/src/lib.rs:33-48](), [crates/monty-pool/src/worker.rs:70-76](), [crates/monty-runtime/src/main.rs:18-19]()_*

---

## 4.1 Wire Protocol (monty-proto)

Communication between the host pool and worker processes is governed by a strict framing protocol implemented in `monty-proto`. This layer handles protobuf-based serialization, length-prefixed framing, version validation, and efficient zero-copy data exchange for arena graphs (`MontyGraph`). 

The protocol ensures that raw byte streams are safely decoded with strict allocation budgets (`DEFAULT_MAX_DECODE_BYTES`) to protect against malformed payloads or resource exhaustion attacks. Differential testing guarantees behavior parity across language bindings.

For details, see [Wire Protocol (monty-proto)](#4.1).

*Sources: [crates/monty-pool/README.md:112-116](), [crates/monty-python/src/pool.rs:48-51]()_*

---

## 4.2 Worker Pool (monty-pool)

The `monty-pool` crate provides an elastic worker manager implementing the core execution lifecycle. A `Pool` maintains a range of active workers (`min_processes` to `max_processes`), automatically replacing workers that crash, exceed checkout thresholds, or terminate unexpectedly [crates/monty-pool/README.md:18-21](). 

Callers acquire a worker via `Pool::checkout`, which maps to a single stateful REPL session (`ReplConfig`). Execution proceeds turn-by-turn through `Checkout::feed`, yielding a `TurnEvent` that represents either completion or a suspension requiring host intervention (such as an OS call, name lookup, or external function call).

```mermaid
graph TD
    CF["Checkout::feed"] --> VM["Worker Execution Loop"]
    VM -->|TurnEvent::Complete| RES["Return MontyObject"]
    VM -->|TurnEvent::FunctionCall| SUS["Suspension: External Call"]
    VM -->|TurnEvent::OsCall| OSC["Suspension: Mount/OS Access"]
    
    SUS --> RESUME["resume_futures() / resume()"]
    OSC --> RESUME
    RESUME --> VM
```
*Sources: [crates/monty-pool/README.md:23-36](), [crates/monty-pool/tests/pool_test.rs:136-173]()_*

For details, see [Worker Pool (monty-pool)](#4.2).

*Sources: [crates/monty-pool/README.md:16-37](), [crates/monty-pool/src/checkout.rs:1-128]()_*

---

## 4.3 Runtime Worker Binary (`monty-runtime`)

Worker subprocesses execute the compiled `monty` binary invoked with the `subprocess` subcommand (`crates/monty-runtime/src/main.rs`). In this mode, the binary disables standard CLI interactions and enters an event loop reading framed protobuf requests from `stdin` and writing responses to `stdout` [crates/monty-runtime/README.md:61-66]().

Memory allocations inside the worker are governed by the `monty-alloc` global allocator (`LimitedAllocator`). If sandboxed code hits memory ceilings, the allocator cleanly translates out-of-memory conditions into structured exit codes or `MemoryError` exceptions rather than aborting unsafely [crates/monty-runtime/src/main.rs:14-19]().

For details, see [Runtime Worker Binary](#4.3).

*Sources: [crates/monty-runtime/src/main.rs:14-123](), [crates/monty-runtime/README.md:61-70]()_*

---

## 4.4 Remote Servers and gRPC

Beyond local subprocesses, Monty supports distributed execution via gRPC and HTTP/2 transports (`MontyTransport::Remote`). Using `AsyncMontyRemote` or remote pool configurations, the client connects to an intermediary server (`monty-server`) which multiplexes sessions across remote worker nodes [crates/monty-pool/src/lib.rs:39-48]().

This transport mode enables secure scaling across containerized boundaries, maintaining protocol stream framing, distributed telemetry context propagation (`traceparent`), and strict request timeout safeguards.

For details, see [Remote Servers and gRPC](#4.4).

*Sources: [crates/monty-pool/README.md:112-116](), [crates/monty-pool/src/lib.rs:39-48](), [crates/monty-python/README.md:19-57]()_*

---

