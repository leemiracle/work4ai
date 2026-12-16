<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 7 Security and Sandboxing · fetched 2026-11-25 -->

# Security and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-js/__test__/node_remote.spec.ts](crates/monty-js/__test__/node_remote.spec.ts)
- [crates/monty-js/__test__/remote_servers.ts](crates/monty-js/__test__/remote_servers.ts)
- [crates/monty-js/ts/remote.ts](crates/monty-js/ts/remote.ts)
- [crates/monty-pool/Cargo.toml](crates/monty-pool/Cargo.toml)
- [crates/monty-pool/src/pool.rs](crates/monty-pool/src/pool.rs)
- [crates/monty-pool/src/remote.rs](crates/monty-pool/src/remote.rs)
- [crates/monty-pool/tests/remote.rs](crates/monty-pool/tests/remote.rs)
- [crates/monty-python/tests/test_remote.py](crates/monty-python/tests/test_remote.py)
- [docs/security.md](docs/security.md)

</details>



Monty is designed to securely execute **untrusted, potentially malicious Python code** written by language models without heavy container overhead [docs/security.md:1-4](). Isolation is enforced at the language level through the interpreter architecture, capability restrictions, and strict resource tracking [docs/security.md:10-16](). 

For detailed technical implementations, see the following child pages:
- [Sandbox Design](#7.1) — Suspension-based sandbox plus process isolation: blocked operations, controlled handolds, threat model
- [Resource Limits](#7.2) — ResourceLimits/ResourceTracker: memory soft limit and hard ceiling, time, recursion, suspensions
- [External Functions and Host Objects](#7.3) — External function calls and name lookups: detection, suspension, host resolution, host classes/proxies
- [Filesystem and OS Access](#7.4) — monty-fs mount table, overlay FS, path security, os module dispatch, open()/file handles

---

## 1. Sandbox Architecture and Threat Model

Monty operates as a **language-level sandbox** rather than an OS-level container [docs/security.md:10-12](). Because the bytecode virtual machine implements no native operations for touching the host filesystem, opening sockets, or spawning processes by default, unauthorized capabilities simply do not exist in the bytecode vocabulary [docs/security.md:12-25](). Process isolation is additionally enforced via worker pools (`Pool` in `crates/monty-pool/src/pool.rs`) to prevent memory leaks or panics from affecting the host process [crates/monty-pool/src/pool.rs:36-40]().

Title: "SandboxArchitectureBridge"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UntrustedCode["Untrusted Python Script"]
        HostMediation["Host Intervention"]
    end

    subgraph "CodeEntitySpace"
        Parser["ruff_python_parser"]
        VM["VM::run_module()"]
        Pool["Pool"]
        Worker["Worker"]
    end

    UntrustedCode --> Parser
    Parser --> VM
    VM -.-> HostMediation
    HostMediation --> Pool
    Pool --> Worker
```
Sources: [docs/security.md:10-32](), [crates/monty-pool/src/pool.rs:36-40]()

For a comprehensive review of blocked operations, threat models, and process isolation handoffs, see [Sandbox Design](#7.1).

---

## 2. Resource Limits and Tracking

Resource consumption is proactively governed by `ResourceLimits` and enforced by `ResourceTracker` [crates/monty-types/src/resource.rs:67-77](). At every bytecode boundary and heap allocation, limits on execution duration, stack recursion depth, and heap memory usage are evaluated [crates/monty-types/src/resource.rs:142-152](). When a boundary is breached, execution terminates immediately with uncatchable resource errors.

Title: "ResourceEnforcementBridge"
```mermaid
sequenceDiagram
    participant Script as "Python Bytecode"
    participant VM as "VM Loop"
    participant RT as "ResourceTracker"
    participant Pool as "Pool"

    Script->>VM: "Execute instruction"
    VM->>RT: "check_time() / check_memory()"
    alt "Limit Exceeded"
        RT-->>VM: "ResourceError"
        VM-->>Pool: "Worker Termination"
    end
```
Sources: [crates/monty-types/src/resource.rs:67-152](), [crates/monty-pool/src/pool.rs:36-45]()

For details on configuring soft limits, hard ceilings, time watchdogs, and recursion bounds, see [Resource Limits](#7.2).

---

## 3. External Functions and Host Objects

When sandboxed code needs to interact with the outside world, it cannot do so directly. Instead, any unbound name resolution triggers an external lookup suspension, yielding execution back to the host via `external_lookup` [docs/security.md:38-43](). Similarly, host objects or classes exposed via `ClassInstance` or `ClassType` wrappers allow controlled method invocation under explicit allow-lists (`allowed_methods`, `eager_attrs`) [docs/security.md:100-110]().

Sources: [docs/security.md:33-110]()

For deep dives into detection, suspension protocols, host resolution, and class proxies, see [External Functions and Host Objects](#7.3).

---

## 4. Filesystem and OS Access

The interpreter itself performs no direct disk I/O [docs/security.md:28-30](). All filesystem operations are virtualized through `monty-fs` mount tables and path security checks that prevent directory traversal attacks via `..` or symlinks [docs/security.md:28-30](). Unsandboxed file handles and OS interactions are completely abstracted away from the core bytecode execution loop.

Sources: [docs/security.md:28-32]()

For information on the overlay filesystem, path security normalization, and `open()` dispatch, see [Filesystem and OS Access](#7.4).

---

