<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 10 Embedded SDKs and Integrations · fetched 2026-11-16 -->

# Embedded SDKs and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/errors.rs](src/data/errors.rs)
- [src/embedded/control.rs](src/embedded/control.rs)
- [src/embedded/exec.rs](src/embedded/exec.rs)
- [src/embedded/handle.rs](src/embedded/handle.rs)
- [src/embedded/inflight.rs](src/embedded/inflight.rs)
- [src/embedded/mod.rs](src/embedded/mod.rs)
- [src/embedded/runtime.rs](src/embedded/runtime.rs)
- [src/image_seed.rs](src/image_seed.rs)

</details>



This page provides a high-level overview of SmolVM's embedded SDKs and integrations. These SDKs allow developers to integrate SmolVM microVMs directly into application processes, offering an in-process approach that bypasses the need for a separate daemon. The core mechanism runs the virtual machine monitor (VMM) and manages VM lifecycles locally through the Rust embedded runtime.

For details on specific implementations, see the child pages:
- [Rust Embedded Runtime](#10.1)
- [Node.js SDK (smolvm-embedded)](#10.2)
- [Kubernetes Runtime (containerd-shim-smolvm-v2)](#10.3)

---

## Core Concept: In-Process MicroVMs

The embedded architecture relies on process-local state management via `EmbeddedRuntime` [src/embedded/runtime.rs:84-89]() and `VmHandle` [src/embedded/handle.rs:8-12](). When a machine is started via an SDK, the host process invokes `libkrun` to spawn a microVM process, establishing a direct `vsock` channel to the guest agent.

"Embedded Architecture Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "EmbedderApp"["Embedding Application"]
        "ProcessVM"["In-Process MicroVM"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "EmbedderApp" --> |"invokes"| EmbeddedRuntime["EmbeddedRuntime [src/embedded/runtime.rs:84]"]
        EmbeddedRuntime --> |"spawns"| VmHandle["VmHandle [src/embedded/handle.rs:8]"]
        VmHandle --> |"manages"| AgentManager["AgentManager [src/embedded/handle.rs:10]"]
        AgentManager --> |"connects"| AgentClient["AgentClient [src/embedded/handle.rs:11]"]
    end
```
Sources: [src/embedded/runtime.rs:84-89](), [src/embedded/handle.rs:8-12]()

---

## 10.1 Rust Embedded Runtime

The foundation of all embedded SDKs is the `src/embedded` module within the core `smolvm` crate [src/embedded/runtime.rs:1-16](). It provides process-local orchestration through `EmbeddedRuntime`, persistent storage mapping via `MachineSpec` [src/embedded/control.rs:17-75](), and process execution through `VmHandle` [src/embedded/handle.rs:8-12]().

For deep technical details, implementation specifics, and control helpers, see [Rust Embedded Runtime](#10.1).

Sources: [src/embedded/runtime.rs:84-89](), [src/embedded/control.rs:17-75](), [src/embedded/handle.rs:8-12]()

---

## 10.2 Node.js SDK (`smolvm-embedded`)

The Node.js SDK exposes SmolVM capabilities to TypeScript and JavaScript applications via NAPI-RS bindings. It provides classes like `Machine` and utility functions such as `withMachine` to handle lifecycle management entirely in-process [sdks/node/smolvm-embedded/src/index.ts:1-34]().

"NodeJS NAPI Bridge"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "TSCode"["TypeScript Application"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "TSCode" --> |"instantiates"| NapiMachine["NapiMachine [sdks/node/smolvm-embedded/src/machine.ts]"]
        NapiMachine --> |"calls"| EmbRuntime["EmbeddedRuntime [src/embedded/runtime.rs:84]"]
    end
```
Sources: [src/embedded/runtime.rs:84-89](), [sdks/node/smolvm-embedded/src/machine.ts:1-10]()

For build workflows, presets, and platform packages, see [Node.js SDK (smolvm-embedded)](#10.2).

Sources: [src/embedded/runtime.rs:84-89](), [sdks/node/smolvm-embedded/src/machine.ts:1-10]()

---

## 10.3 Kubernetes Runtime (`containerd-shim-smolvm-v2`)

The `smolvm-shim` crate implements a containerd shim v2 service that orchestrates SmolVM microVMs as Kubernetes pod sandboxes [crates/smolvm-shim/src/service.rs:1-28](). It uses the embedded engine API (`smolvm::embedded`) to boot one VM per pod sandbox and routes container creation requests through `vsock` via `EnginePodBackend` [crates/smolvm-shim/src/engine.rs:1-22]().

For deployment manifests, RuntimeClass configurations, and shim v2 internals, see [Kubernetes Runtime (containerd-shim-smolvm-v2)](#10.3).

Sources: [crates/smolvm-shim/src/service.rs:1-28](), [crates/smolvm-shim/src/engine.rs:1-22]()

---

